"""Pruebas independientes de línea base. Ejecutar con Chromium y Playwright."""
import itertools
import json
import os
from pathlib import Path
import re
import struct
from time import perf_counter
import xml.etree.ElementTree as ET

import fitz
from playwright.sync_api import sync_playwright, expect
from PIL import Image

OUT = Path(__file__).resolve().parent
AXE_PATH = Path(os.environ.get("EMS_AXE_PATH", "/tmp/ems-axe.min.js"))
URL = "http://127.0.0.1:3012/educational-map-studio/"
results = {}
errors = {}
ns = {"s": "http://www.w3.org/2000/svg"}

def run(name, test):
    try:
        results[name] = test()
        print(name, "OK", flush=True)
    except Exception as e:
        results[name] = {"error": str(e)}
        print(name, str(e)[:350], flush=True)
    (OUT / "resultados.json").write_text(json.dumps(results, ensure_ascii=False, indent=2))

def open_page(browser, name, viewport=(1440, 900), mobile=False):
    page = browser.new_page(viewport=dict(zip(("width","height"), viewport)),
                            is_mobile=mobile, has_touch=mobile)
    page.set_default_timeout(6500)
    errors[name] = []
    page.on("pageerror", lambda e: errors[name].append(str(e)))
    page.on("console", lambda m: errors[name].append(m.text) if m.type == "error" else None)
    response = page.goto(URL, timeout=60000)
    assert response.status == 200
    return page

def tab(p, id):
    p.click("#tab-"+id)

def view(p):
    return p.get_attribute("#map", "viewBox")

def options(p, id):
    return p.locator("#"+id+" option").evaluate_all("(xs)=>xs.map(x=>[x.value,x.text])")

def opt_name(p, id, pat):
    return next(k for k,n in options(p,id) if re.search(pat,n,re.I))

def geography(p):
    data = {}
    for scope, pat in [("continent","Europa"),("country","Japón"),("colombia",None),
                       ("department","Antioquia")]:
        p.select_option("#scope",scope)
        if pat:
            opts = options(p,"regionSelect")
            p.select_option("#regionSelect",opt_name(p,"regionSelect",pat))
        else:
            opts = []
        data[scope] = {"options":opts,"view":view(p),"name":p.inner_text("#zoomLabel"),
                       "projection":p.inner_text("#projectionInfo")}
    p.fill("#regionSearch","bogota")
    data["search_bogota"] = options(p,"regionSelect")
    p.fill("#regionSearch","zzzz")
    data["empty_search"] = {"options":options(p,"regionSelect"),
                            "map":p.inner_text("#zoomLabel"),"message":p.inner_text("#regionInfo")}
    p.fill("#regionSearch","")
    p.select_option("#scope","colombia")
    before=view(p)
    p.click("#plus")
    zoomed=view(p)
    p.click("#reset")
    assert before==view(p) and before!=zoomed
    p.click("#plus")
    p.click("#lockMap")
    b=p.locator("#map").bounding_box()
    zoomed=view(p)
    x,y=b["x"]+b["width"]/2,b["y"]+min(250,b["height"]/2)
    p.mouse.move(x,y); p.mouse.down(); p.mouse.move(x+50,y+10,steps=5); p.mouse.up()
    data["drag_changed_view"] = zoomed!=view(p)
    p.click("#reset")
    b1=view(p)
    p.uncheck("#showIslandInsets")
    data["insets"] = [b1,view(p)]
    p.uncheck("#showNeighbors")
    data["neighbors"] = p.evaluate("() => [...document.querySelectorAll('#map g[id]')].filter(e=>/neighbor|inset/i.test(e.id)).map(e=>[e.id,getComputedStyle(e).display,e.childElementCount])")
    p.check("#showNeighbors")
    p.check("#showIslandInsets")
    data["proj_sample"] = p.evaluate("""() => [[-73,4],[-74.07,4.71],[-75.58,6.25],[-81.7,12.58],[-66.87,6.19],[-69.94,-4.21]].map(([x,y])=>[x,y,...projectCol(x,y)])""")

    return data

def style_and_hydro(p):
    tab(p,"style")
    data={}
    for style in ("blue","political","physical","mono"):
        p.select_option("#preset",style)
        data[style] = p.get_attribute("#ocean","fill")
    for id in ("showMapTitle","showMapScale","showNumericScale","showCompass"):
        p.check("#"+id)
    p.fill("#mapTitleInput","Mapa & relieve <Colombia>")
    tab(p,"layers")
    p.check("#showLabels")
    data["decorations"] = p.locator("#mapDecorations text").all_text_contents()
    p.click("#lineAdvanced summary")
    p.click("button[aria-label='Recomendaciones de grosor de costas']")
    expect(p.locator("#widthDialog")).to_be_visible()
    p.click("#guideApply")
    data["guide"] = p.input_value("#coastWidthNumber")
    tab(p,"water-section")
    data["hydro_tabs"] = options(p,"riverMode")
    p.select_option("#riverMode","one")
    p.fill("#riverSearch","bogota")
    p.select_option("#riverCatalog",opt_name(p,"riverCatalog","Bogot"))
    data["catalog"] = [p.inner_text("#catalogStatus"),p.locator("#catalogHighlight path").count()]
    p.fill("#riverSearch","magdalena")
    p.select_option("#riverCatalog",opt_name(p,"riverCatalog","Magdalena"))
    p.click("#riverSourceOptions summary")
    for key,_ in options(p,"riverRepresentation"):
        p.select_option("#riverRepresentation",key)
        data["repr_"+key] = [p.inner_text("#catalogStatus"),p.locator("#catalogHighlight path").count(),
                             p.locator("#catalogHighlight path").first.get_attribute("d")[:55]]
    p.locator("details:has(#hydroFile) > summary").click()
    def feature(points):
        return dict(type="FeatureCollection",features=[dict(type="Feature",geometry=dict(type="LineString",coordinates=points),properties={})])
    def upload(obj):
        p.set_input_files("#hydroFile",{"name":"auditoria.geojson","mimeType":"application/json","buffer":json.dumps(obj).encode()})
        expect(p.locator("#hydroStatus")).not_to_have_text("Procesando…")
        return p.inner_text("#hydroStatus")
    data["valid"] = upload(feature([[-74.1,4.5],[-74,4.6]]))
    data["invalid_type"] = upload({"type":"Point","coordinates":[-74,4]})
    data["previous_retained"] = p.locator("#localRivers path").count()
    data["invalid_wgs84_local"] = upload(feature([[-181,4],[-181,5]]))
    data["imported_out_of_range_paths"] = p.locator("#localRivers path").count()
    p.click("#clearHydro")
    data["clear"] = p.locator("#localRivers path").count()
    return data

def territorial(p):
    tab(p,"area")
    p.select_option("#scope","country")
    p.select_option("#regionSelect",opt_name(p,"regionSelect",r"Israel y Palestina"))
    data={}
    for mode in ("standard","un","region"):
        p.select_option("#territoryVersion",mode)
        data[mode] = [p.locator("#territorialOverlay path").count(),
                      p.inner_text("#territoryNote"),p.locator("#territorialLegend text").all_text_contents()]
    p.click("#territorySources")
    data["dialog"] = p.locator("#territoryDialog").is_visible()
    data["sources"] = p.locator("#territoryDialog a").evaluate_all("(a)=>a.map(x=>x.href)")
    p.keyboard.press("Escape")
    data["escape"] = not p.locator("#territoryDialog").is_visible()
    return data

def department_import(p):
    p.select_option("#scope","department")
    p.locator("#deptImport summary").click()
    poly = {"type":"Polygon","coordinates":[[[-74,4],[-73.9,4],[-73.9,4.1],[-74,4.1],[-74,4]]]}
    def send(count):
        features=[{"type":"Feature","geometry":poly,"properties":{"name":f"Unidad sintética {i:02d}"}} for i in range(count)]
        p.set_input_files("#deptFile",{"name":f"unidades-{count}.geojson","mimeType":"application/json",
                          "buffer":json.dumps({"type":"FeatureCollection","features":features}).encode()})
        expect(p.locator("#deptStatus")).not_to_have_text("Procesando geometrías…")
        return p.inner_text("#deptStatus")
    return {"32":send(32),"33_identical_geometries":send(33),
            "options":len(options(p,"regionSelect")),"view":view(p)}

def download(p, id, target):
    start=perf_counter()
    with p.expect_download(timeout=45000) as result:
        p.click("#"+id)
    dl=result.value
    dl.save_as(OUT/target)
    return {"filename":dl.suggested_filename,"bytes":(OUT/target).stat().st_size,"ms":round((perf_counter()-start)*1000)}

def pdf_info(file):
    with fitz.open(OUT/file) as d:
        p=d[0]
        x=p.get_image_info()
        a=x[0]
        bb=list(a["bbox"])
        return dict(pages=len(d),cm=[p.rect.width*2.54/72,p.rect.height*2.54/72],
                    images=len(x),px=[a["width"],a["height"]], image_cm=[(bb[2]-bb[0])*2.54/72,(bb[3]-bb[1])*2.54/72],
                    margins_cm=[round(v*2.54/72,4) for v in [bb[0],bb[1],p.rect.width-bb[2],p.rect.height-bb[3]]],
                    extracted_text=p.get_text(),vector_paths=len(p.get_drawings()))

def svg_info(file):
    root=ET.parse(OUT/file).getroot()
    return {k:root.get(k) for k in ("width","height","viewBox")} | {
        "desc":root.findtext("s:desc",namespaces=ns),
        "text": [x.text for x in root.findall(".//s:text",ns) if x.text][:60],
        "paths":len(root.findall(".//s:path",ns))}

def exports(p):
    p.select_option("#scope","colombia")
    tab(p,"style")
    for id in ("showMapTitle","showMapScale","showCompass"):
        p.check("#"+id)
    tab(p,"layers")
    p.check("#showLabels")
    tab(p,"export-section")
    data={"paper_options":options(p,"paper"),"modes":options(p,"sizeMode")}
    p.select_option("#paper","a4")
    p.select_option("#orientation","portrait")
    p.select_option("#sizeMode","fit")
    p.select_option("#dpi","300")
    p.click("#quickPreview")
    expect(p.locator("#printImage")).to_have_js_property("complete",True,timeout=20000)
    assert p.locator("#printImage").evaluate("(e)=>e.naturalWidth")>0
    data["preview"]={k:p.inner_text("#"+k) for k in ["previewPaper","previewMapSize","previewMargin","previewDpi","previewFrame"]}
    p.locator("#printDialog").screenshot(path=OUT/"vista-previa.png",timeout=20000)
    data["pdf_download"]=download(p,"previewPDF","a4-vertical-300.pdf")
    data["pdf_a4"]=pdf_info("a4-vertical-300.pdf")
    p.keyboard.press("Escape")
    data["focus_return"]=p.evaluate("document.activeElement.id")
    p.select_option("#orientation","landscape")
    p.select_option("#dpi","600")
    data["png_download"]=download(p,"quickPNG","a4-horizontal-600.png")
    with Image.open(OUT/"a4-horizontal-600.png") as im:
        data["png"]={"px":im.size,"dpi":im.info.get("dpi"),"extrema":im.convert("RGB").getextrema()}
    data["pdf_land_download"]=download(p,"pdfDirect","a4-horizontal-600.pdf")
    data["pdf_land"]=pdf_info("a4-horizontal-600.pdf")
    p.select_option("#dpi","300")
    before=view(p)
    p.click("#plus")
    manual=view(p)
    download(p,"svg","colombia-auto.svg")
    data["svg_auto"]=svg_info("colombia-auto.svg")
    p.select_option("#exportFrame","manual")
    download(p,"svg","colombia-manual.svg")
    data["svg_manual"]=svg_info("colombia-manual.svg")
    data["views"]=[before,manual,view(p)]
    p.select_option("#sizeMode","exact")
    p.fill("#widthCm","60")
    data["invalid"]={i:p.locator("#"+i).is_disabled() for i in ["pdfDirect","print","quickPNG","svg"]}
    data["invalid"]["text"]=p.inner_text("#printValidation")
    p.click("#fitPrint")
    data["fit"] = p.inner_text("#printValidation")
    p.select_option("#paper","custom")
    p.fill("#paperW","30")
    p.fill("#paperH","40")
    p.fill("#marginCm","2")
    p.click("#fitPrint") if p.locator("#fitPrint").is_visible() else None
    download(p,"pdfDirect","personalizado.pdf")
    data["pdf_custom"]=pdf_info("personalizado.pdf")
    p.pdf(path=OUT/"impresion-navegador.pdf",format="A4",print_background=True)
    try:
        data["browser_print"]=pdf_info("impresion-navegador.pdf")
    except (IndexError, ValueError):
        with fitz.open(OUT/"impresion-navegador.pdf") as d:
            data["browser_print"]={"pages":len(d),"text":[p.get_text()[:250] for p in d],"path_count":[len(p.get_drawings()) for p in d]}
    return data

def dimensions(p):
    return p.evaluate("""() => {
      const rect=e=>{const r=e.getBoundingClientRect();return [r.x,r.y,r.width,r.height].map(x=>+x.toFixed(2))};
      const pair=(a,b)=>a[0]<b[0]+b[2]&&b[0]<a[0]+a[2]&&a[1]<b[1]+b[3]&&b[1]<a[1]+a[3];
      const svg=document.querySelector('#map'),sr=rect(svg);
      const nodes=[...svg.querySelectorAll('#labelLayer text,#mapDecorations text,#territorialLegend text,#sanAndresInsetLayer text')]
        .filter(e=>e.getBoundingClientRect().width&&e.getBoundingClientRect().height)
        .map(e=>({text:e.textContent,r:rect(e),parent:e.parentElement.id||e.parentElement.getAttribute('aria-label'),
                  px:+(parseFloat(getComputedStyle(e).fontSize)*Math.hypot(e.getScreenCTM().a,e.getScreenCTM().b)).toFixed(2)}));
      const boxes=[...svg.querySelectorAll('#mapDecorations > g,#territorialLegend,#sanAndresInsetLayer > g')].map(e=>[e.getAttribute('aria-label')||e.id,rect(e)]).filter(x=>x[1][2]>0&&x[1][3]>0);
      let overlaps=[];
      for(let i=0;i<nodes.length;i++)for(let j=i+1;j<nodes.length;j++)if(pair(nodes[i].r,nodes[j].r))overlaps.push([nodes[i].text,nodes[j].text]);
      const tabs=[...document.querySelectorAll('[role=tab]')].map(t=>[t.textContent.trim(),rect(t),getComputedStyle(t).fontSize]);
      return {width:innerWidth,scrollWidth:document.documentElement.scrollWidth,map:sr,tabs,
        map_text:nodes,overlaps,boxes,tooSmall:[...document.querySelectorAll('button, input, select')]
         .map(e=>[e.id||e.textContent.trim(),rect(e)]).filter(([,r])=>r[2]>0&&r[3]>0&&(r[2]<24||r[3]<24)).slice(0,35)};
    }""")

def responsive(browser,w,h):
    p=open_page(browser,f"mobile{w}",(w,h),w<=780)
    data={"initial":dimensions(p)}
    tab(p,"style")
    for id in ("showMapTitle","showMapScale","showNumericScale","showCompass"):
        p.check("#"+id)
    tab(p,"layers")
    p.check("#showLabels")
    data["world"]=dimensions(p)
    p.evaluate("scrollTo(0,0)")
    p.screenshot(path=OUT/f"mundo-{w}.png")
    tab(p,"area")
    p.select_option("#scope","colombia")
    data["colombia"]=dimensions(p)
    p.locator("#map").screenshot(path=OUT/f"colombia-{w}.png")
    p.select_option("#scope","country")
    p.select_option("#regionSelect",opt_name(p,"regionSelect","Israel y Palestina"))
    p.select_option("#territoryVersion","un")
    data["territory"]=dimensions(p)
    p.locator("#map").screenshot(path=OUT/f"territorio-{w}.png")
    p.click("#expandView")
    data["expanded"]=dimensions(p)
    p.keyboard.press("Escape")
    data["escape"]=p.get_attribute("#expandView","aria-pressed")
    p.close()
    return data

def accessibility(p):
    data={}
    p.focus("#tab-area")
    p.keyboard.press("ArrowRight")
    data["arrow"] = p.evaluate("document.activeElement.id")
    p.keyboard.press("End")
    data["end"] = p.evaluate("document.activeElement.id")
    p.keyboard.press("Home")
    data["home"] = p.evaluate("document.activeElement.id")
    data["lang"] = p.locator("html").get_attribute("lang")
    data["visible_skiplinks"] = p.locator('a[href^="#"]').count()
    data["preview_status_attrs"] = p.locator("#previewStatus").evaluate("e=>[e.getAttribute('role'),e.getAttribute('aria-live')]")
    if AXE_PATH.is_file():
        p.add_script_tag(path=AXE_PATH)
        for tabid in ("area","style","layers","water-section","export-section"):
            tab(p,tabid)
            axe=p.evaluate("""async () => {
              const r=await axe.run({runOnly:{type:'tag',values:['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}});
              return {violations:r.violations.map(x=>({id:x.id,impact:x.impact,nodes:x.nodes.map(n=>[n.target,n.failureSummary])})),
                      incomplete:r.incomplete.map(x=>x.id),passed:r.passes.length};
            }""")
            data[tabid]=axe
    return data

if __name__ == "__main__":
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path="/usr/bin/chromium")
        p=open_page(b,"funcional")
        requests=[]
        p.on("request",lambda r:requests.append(r.url))
        results["initial_requests"] = p.evaluate("performance.getEntriesByType('resource').map(x=>x.name)")
        results["tabs"] = p.locator("[role=tab]").evaluate_all("xs=>xs.map(x=>[x.id,x.textContent.trim()])")
        print(results["tabs"],flush=True)
        run("regiones",lambda:geography(p))
        run("estilos_hidrografia",lambda:style_and_hydro(p))
        run("territorio",lambda:territorial(p))
        run("import_departamentos",lambda:department_import(p))
        p.close()
        p=open_page(b,"exportaciones")
        run("exportaciones",lambda:exports(p))
        p.close()
        p=open_page(b,"accesibilidad")
        run("accesibilidad",lambda:accessibility(p))
        p.close()
        for w,h in [(320,568),(360,800),(390,844),(768,1024),(780,900),(781,900),(1024,768),(1440,900)]:
            run(f"responsive_{w}",lambda:responsive(b,w,h))
        results["network_interaction"]=[x for x in requests if not x.startswith(URL) and not x.startswith("blob:")]
        run("browser_errors",lambda:errors)
        b.close()
