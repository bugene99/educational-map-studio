from auditar import *
import auditar
from collections import Counter

def check(p):
    data = {}
    p.select_option("#scope","colombia")
    data["initial_colombia_paper"] = p.locator("#printValidation").text_content()
    p.click("#quickPreview")
    data["open_quick_preview"] = p.locator("#printDialog").is_visible()
    if data["open_quick_preview"]: p.keyboard.press("Escape")
    tab(p,"area")
    p.select_option("#scope","world")
    data["world_projection"] = p.evaluate("""() => [[10,0],[-74.07,4.71],[-81.7,12.58],[160,60],[-170,-25],[179,0],[-179,0],[100,80]].map(([x,y])=>[x,y,...project(x,y)])""")
    p.select_option("#scope","country")
    data["scope_selected"]={}
    for name in ["Rusia","Estados Unidos","Fiyi","Nueva Zelanda","Francia","Colombia","Palestina"]:
        try:
            k=opt_name(p,"regionSelect","^"+name+"$")
        except StopIteration:
            continue
        p.select_option("#regionSelect",k)
        data["scope_selected"][name] = p.evaluate("""() => ({name:activeRegion.name, box:activeRegion.bounds,
            view:[view.x,view.y,view.w,view.h], title:map.getAttribute('aria-label'), projection:localProjection})""")
    p.select_option("#scope","colombia")
    data["departments_bad_anchor"] = p.evaluate("""() => {
      const n=document.createElementNS('http://www.w3.org/2000/svg','path');
      map.append(n);n.setAttribute('fill-rule','evenodd');n.style.opacity=0;
      const a=departments.map(d=>{n.setAttribute('d',d.path);return [d.name,n.isPointInFill(new DOMPoint(...d.label))]});
      n.remove();return a;
    }""")
    data["inset_before"] = p.locator("#sanAndresInsetLayer text").all_text_contents()
    p.uncheck("#showIslandInsets")
    data["inset_after"]=p.locator("#sanAndresInsetLayer text").all_text_contents()
    p.check("#showIslandInsets")
    tab(p,"style")
    for id in ["showMapTitle","showMapScale","showNumericScale","showCompass"]:
        p.check("#"+id)
    data["scale_base"] = p.locator("#mapDecorations [aria-label^='Escala'] text").all_text_contents()
    p.click("#plus")
    data["scale_zoom"] = p.locator("#mapDecorations [aria-label^='Escala'] text").all_text_contents()
    p.fill("#mapTitleInput","W"*80)
    data["title_width"] = p.evaluate("""() => {
        const g=document.querySelector('#mapDecorations [aria-label="Título del mapa"]');
        const t=g.querySelector('text'), r=g.querySelector('rect');return [t.getBBox().width,r.getBBox().width,view.w];
    }""")
    p.locator("#map").screenshot(path=OUT/"titulo-desborde.png")
    p.fill("#mapTitleInput","")
    tab(p,"layers")
    p.check("#showLabels")
    data["labels_sizes"]={}
    for size in ("0.8","1","1.25"):
        p.select_option("#labelSize",size)
        data["labels_sizes"][size]=p.locator("#labelLayer text").all_text_contents()
    p.click("#reset")
    data["labels_full"] = p.locator("#labelLayer text").all_text_contents()
    data["design_options"] = p.evaluate("""() => ({
        languages:[...document.querySelectorAll('[lang]')].map(x=>[x.tagName,x.lang]),
        external:[...document.querySelectorAll('link[href],script[src], iframe[src]')].map(x=>x.src||x.href),
        openTargets:[...document.querySelectorAll('a[target="_blank"]')].map(x=>[x.rel,new URL(x.href).hostname]),
        status:document.getElementById('status').outerHTML.slice(0,240)
    })""")
    return data

with sync_playwright() as w:
    b=w.chromium.launch(executable_path="/usr/bin/chromium")
    p=open_page(b,"hidro")
    p.select_option("#scope","colombia")
    data={}
    for k,t in [("estilos_hidrografia",lambda:style_and_hydro(p)),
                ("complementario",lambda:check(open_page(b,"geo-extra")))]:
        try:
            data[k]=t()
        except Exception as e:
            data[k]={"error":str(e)}
    data["errores_navegador"]=auditar.errors
    (OUT/"complementario.json").write_text(json.dumps(data,ensure_ascii=False,indent=2))
    print(json.dumps(data,ensure_ascii=False,indent=2),flush=True)
    b.close()
