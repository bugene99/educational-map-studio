"""Pruebas complementarias de la revisión de Claude (v2). Requiere servidor.py en 127.0.0.1:3012.
Sólo lectura sobre index.html. Escribe resultados en claude_v2.json en el directorio del script."""
import json, os, time
from pathlib import Path
import fitz
from playwright.sync_api import sync_playwright

OUT = Path(__file__).resolve().parent
URL = "http://127.0.0.1:3012/educational-map-studio/"
CH = os.environ.get("EMS_CHROMIUM", "/usr/bin/chromium")
R = {}

def page(b, w=1366, h=768):
    p = b.new_page(viewport={"width": w, "height": h})
    p.set_default_timeout(30000)
    errs = []
    p.on("pageerror", lambda e: errs.append(str(e)))
    p.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    p.goto(URL, timeout=120000)
    p.wait_for_function("typeof update==='function' && document.querySelector('#landLayer')")
    return p, errs

def pdfinfo(path):
    with fitz.open(path) as d:
        out = {"pages": len(d), "page_cm": [[round(pg.rect.width*2.54/72, 2), round(pg.rect.height*2.54/72, 2)] for pg in d]}
        imgs = []
        for pg in d:
            infos = pg.get_image_info()
            imgs.append([[round(v*2.54/72, 2) for v in i["bbox"]] for i in infos])
            # fraction of page with non-white pixels (coarse raster)
        out["image_bbox_cm"] = imgs
        ink = []
        for pg in d:
            pix = pg.get_pixmap(dpi=30)
            s = pix.samples
            n = pix.n
            dark = sum(1 for i in range(0, len(s), n) if s[i] < 200)
            ink.append(round(dark/(pix.width*pix.height), 4))
        out["dark_pixel_fraction_by_page"] = ink
    return out

def native_print(b):
    """Impresión nativa con la configuración por defecto (sin zoom ni papel personalizado)."""
    res = {}
    for scope in ("world", "colombia"):
        for fmt in ("Letter", "A4"):
            for css in (False, True):
                p, errs = page(b)
                if scope != "world":
                    p.select_option("#scope", scope)
                f = OUT / f"nativa-{scope}-{fmt}-{'css' if css else 'fmt'}.pdf"
                p.emulate_media(media="print")
                p.pdf(path=str(f), format=fmt, prefer_css_page_size=css, print_background=True)
                res[f"{scope}-{fmt}-{'preferCSSPageSize' if css else 'formato'}"] = pdfinfo(f)
                p.close()
    return res

PT_JS = r"""() => {
  // Tamaño impreso (pt) de cada texto del mapa según el encuadre de exportación y el ancho de mapa en cm.
  const L = printLayout(); const ev = exportView();
  const cmPerUnit = L.w / ev.w; // ancho en cm / ancho del viewBox exportado
  const rows = [];
  for (const t of document.querySelectorAll('#map text')) {
    if (!t.textContent.trim()) continue;
    let el = t, hidden = false;
    while (el && el !== map) { if (getComputedStyle(el).display === 'none') { hidden = true; break } el = el.parentNode }
    if (hidden) continue;
    const fsUnits = parseFloat(getComputedStyle(t).fontSize); // en SVG el tamaño computado está en unidades de usuario
    const ctm = t.getCTM(); const scale = Math.hypot(ctm.a, ctm.b) / Math.hypot(map.getCTM().a, map.getCTM().b);
    const units = fsUnits * scale;
    const pt = units * cmPerUnit / 2.54 * 72;
    const group = t.closest('g[id],g[aria-label]');
    rows.push({text: t.textContent.slice(0, 40), group: group ? (group.id || group.getAttribute('aria-label')) : '', pt: +pt.toFixed(2)});
  }
  return {paper: $('paper').value, orientation: L.land ? 'horizontal' : 'vertical', map_cm: [+L.w.toFixed(2), +L.h.toFixed(2)], rows};
}"""

def summarize(rows):
    d = {}
    for r in rows:
        g = r["group"]
        if g not in d or r["pt"] < d[g]["min_pt"]:
            d[g] = {"min_pt": r["pt"], "ejemplo": r["text"]}
    return d

def print_text_sizes(b):
    """Tamaño en puntos tipográficos de los textos al imprimir con la configuración por defecto (Carta, ajustar a la hoja)."""
    p, errs = page(b)
    res = {}
    for id in ("showMapTitle", "showMapScale", "showNumericScale", "showCompass"):
        p.evaluate(f"$('{id}').checked=true")
    p.evaluate("$('showLabels').checked=true; update()")
    for scope, extra in [("world", None), ("colombia", None), ("department", "ANTIOQUIA"), ("country", "Israel y Palestina")]:
        p.evaluate(f"$('scope').value='{scope}'; changeScope()")
        if extra:
            p.evaluate("""(n)=>{const o=[...$('regionSelect').options].find(o=>o.text.startsWith(n));$('regionSelect').value=o.value;chooseRegion();}""", extra)
            if scope == "country":
                p.evaluate("$('territoryVersion').value='un'; update()")
        for paper in ("letter", "a4"):
            p.evaluate(f"$('paper').value='{paper}'; $('sizeMode').value='fit'; update()")
            # Las etiquetas se generan con la vista actual; en modo automático la vista coincide con el encuadre exportado.
            out = p.evaluate(PT_JS)
            res[f"{scope}{'-'+extra if extra else ''}-{paper}"] = {"map_cm": out["map_cm"], "orientacion": out["orientation"], "por_grupo": summarize(out["rows"])}
    R["errores_texto"] = errs
    p.close()
    return res

def names_and_titles(b):
    p, errs = page(b)
    res = {}
    p.evaluate("$('showMapTitle').checked=true; $('scope').value='department'; changeScope()")
    titles = {}
    for n in ["BOGOTÁ, D.C.", "NORTE DE SANTANDER", "VALLE DEL CAUCA", "ARCHIPIÉLAGO DE SAN ANDRÉS, PROVIDENCIA Y SANTA CATALINA", "LA GUAJIRA"]:
        titles[n] = p.evaluate("""(n)=>{const o=[...$('regionSelect').options].find(o=>o.text===n);$('regionSelect').value=o.value;chooseRegion();
            return [...document.querySelectorAll('#mapDecorations [aria-label="Título del mapa"] text')].map(t=>t.textContent).join(' / ')}""", n)
    res["titulos_automaticos"] = titles
    res["opciones_departamento_muestra"] = p.evaluate("[...$('regionSelect').options].slice(0,4).map(o=>o.text)")
    p.evaluate("$('scope').value='country'; changeScope()")
    res["nombres_pais_duplicados"] = p.evaluate("""()=>{const c={};for(const o of $('regionSelect').options)c[o.text]=(c[o.text]||0)+1;return Object.entries(c).filter(([k,v])=>v>1)}""")
    res["nombres_seleccionados"] = p.evaluate("""()=>{const want=['TWN','FLK','SAH','KOS','CYN','SOL','PSX','ESH','SDS'];return countries.filter(c=>want.includes(c.code)).map(c=>[c.code,c.name])}""")
    # Título realista largo
    p.evaluate("$('scope').value='colombia'; changeScope(); $('mapTitleInput').value='Ríos principales y departamentos de la región Andina de Colombia'; update()")
    res["titulo_realista"] = p.evaluate("""()=>{const g=document.querySelector('#mapDecorations [aria-label="Título del mapa"]');const r=g.querySelector('rect').getBBox();
        const ts=[...g.querySelectorAll('text')].map(t=>t.getBBox());return {placa_ancho:+r.width.toFixed(2),lineas:ts.length,texto_ancho_max:+Math.max(...ts.map(b=>b.width)).toFixed(2)}}""")
    R["errores_nombres"] = errs
    p.close()
    return res

def disputed(b):
    p, errs = page(b)
    pts = {"Crimea (Simferópol)": [34.1, 44.95], "Altos del Golán": [35.75, 33.0], "Jerusalén Oriental": [35.235, 31.78],
           "Cisjordania (Ramala)": [35.2, 31.9], "Gaza": [34.45, 31.5], "Cachemira (Srinagar)": [74.8, 34.08],
           "Cachemira (Gilgit)": [74.3, 35.9], "Aksai Chin": [79.5, 35.3], "Sahara Occidental (El Aaiún)": [-13.2, 27.15],
           "Malvinas (Puerto Argentino)": [-57.85, -51.7], "Esequibo": [-59.5, 6.0], "Taiwán (Taipéi)": [121.56, 25.03],
           "Kosovo (Pristina)": [21.16, 42.66], "Chipre del Norte (Kyrenia)": [33.32, 35.33], "Abjasia (Sujumi)": [41.02, 43.0],
           "Osetia del Sur (Tsjinvali)": [43.96, 42.23], "Transnistria (Tiraspol)": [29.63, 46.84], "Somalilandia (Hargeisa)": [44.06, 9.56],
           "Islas Kuriles del sur (Iturup)": [147.9, 45.0], "Donetsk": [37.8, 48.0], "Zaporiyia (ciudad)": [35.14, 47.84],
           "Nagorno Karabaj (Stepanakert)": [46.75, 39.82], "San Andrés (Colombia)": [-81.7, 12.55], "Bajo Nuevo": [-78.64, 15.88], "Sahara Occidental (Smara)": [-11.66, 26.74], "Sahara Occidental (Dajla)": [-15.93, 23.7], "Sahara Occidental (El Aaiún, interior)": [-13.0, 27.1]}
    res = p.evaluate("""(pts)=>{const svg=map,out={};const NS='http://www.w3.org/2000/svg';const el=document.createElementNS(NS,'path');el.setAttribute('fill-rule','evenodd');el.style.opacity=0;svg.append(el);
      for(const [k,[lo,la]] of Object.entries(pts)){const [x,y]=project(lo,la);const pt=new DOMPoint(x,y);const hits=[];
        for(const c of countries){el.setAttribute('d',c.path);if(el.isPointInFill(pt))hits.push(c.name+' ('+c.code+')')}out[k]=hits}
      el.remove();return out}""", pts)
    p.close()
    return res

def svg_sizes(b):
    p, errs = page(b)
    res = {}
    for scope, extra in [("world", None), ("colombia", None), ("department", "BOGOTÁ, D.C.")]:
        p.evaluate(f"$('scope').value='{scope}'; changeScope()")
        if extra:
            p.evaluate("""(n)=>{const o=[...$('regionSelect').options].find(o=>o.text===n);$('regionSelect').value=o.value;chooseRegion();}""", extra)
        res[scope + (('-'+extra) if extra else '')] = p.evaluate("""()=>{const t=performance.now();const bl=svgBlob('19cm','19cm');return {mb:+(bl.size/1e6).toFixed(2),ms:Math.round(performance.now()-t)}}""")
    p.close()
    return res

def canvas_pixels(b):
    p, errs = page(b)
    res = []
    for scope in ("world", "colombia"):
        p.evaluate(f"$('scope').value='{scope}'; changeScope()")
        for paper in ("letter", "legal", "uslegal", "a4"):
            for dpi in ("300", "600"):
                p.evaluate(f"$('paper').value='{paper}'; $('dpi').value='{dpi}'; $('sizeMode').value='fit'; update()")
                L = p.evaluate("(()=>{const L=printLayout();return {w:Math.round(L.w/2.54*L.dpi),h:Math.round(L.h/2.54*L.dpi)}})()")
                res.append({"region": scope, "papel": paper, "dpi": int(dpi), "px": [L["w"], L["h"]], "megapixeles": round(L["w"]*L["h"]/1e6, 2),
                            "supera_16_7_MP": L["w"]*L["h"] > 16777216})
    p.close()
    return res

def big_import(b):
    """Importación hidrográfica sintética de ~20 MB: mide el bloqueo del hilo principal."""
    import random
    random.seed(1)
    feats = []
    size = 0
    while size < 20_000_000:
        lon, lat = -74 + random.random()*4, 2 + random.random()*6
        coords = [[round(lon + i*0.001, 6), round(lat + i*0.0007, 6)] for i in range(400)]
        f = {"type": "Feature", "properties": {}, "geometry": {"type": "LineString", "coordinates": coords}}
        s = json.dumps(f)
        size += len(s)
        feats.append(f)
    buf = json.dumps({"type": "FeatureCollection", "features": feats}).encode()
    p, errs = page(b)
    p.evaluate("$('scope').value='colombia'; changeScope(); window.emsTab('water-section')")
    p.locator("details:has(#hydroFile) > summary").click()
    # Monitor de bloqueo: registra el mayor intervalo entre fotogramas.
    p.evaluate("""()=>{window.__gap=0;let last=performance.now();function f(t){window.__gap=Math.max(window.__gap,t-last);last=t;requestAnimationFrame(f)}requestAnimationFrame(f)}""")
    t0 = time.perf_counter()
    p.set_input_files("#hydroFile", {"name": "sintetico-20mb.geojson", "mimeType": "application/json", "buffer": buf})
    p.wait_for_function("!/Procesando/.test(document.getElementById('hydroStatus').textContent)", timeout=180000)
    t1 = time.perf_counter()
    out = {"bytes": len(buf), "features": len(feats), "ms_total": round((t1-t0)*1000), "max_frame_gap_ms": round(p.evaluate("window.__gap")),
           "status": p.inner_text("#hydroStatus"), "svg_paths_localRivers": p.locator("#localRivers path").count(),
           "heap_mb": p.evaluate("performance.memory ? +(performance.memory.usedJSHeapSize/1e6).toFixed(1) : null"), "errores": errs}
    p.close()
    return out

if __name__ == "__main__":
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=CH)
        R["navegador"] = b.version
        for name, fn in [("impresion_nativa_por_defecto", native_print), ("tamano_texto_impreso_pt", print_text_sizes),
                         ("nombres_y_titulos", names_and_titles), ("territorios_en_disputa", disputed),
                         ("svg_por_region", svg_sizes), ("pixeles_canvas", canvas_pixels), ("importacion_20mb", big_import)]:
            t = time.perf_counter()
            try:
                R[name] = fn(b)
                print(name, "OK", round(time.perf_counter()-t, 1), "s", flush=True)
            except Exception as e:
                R[name] = {"error": str(e)[:500]}
                print(name, "ERROR", str(e)[:300], flush=True)
            (OUT / "claude_v2.json").write_text(json.dumps(R, ensure_ascii=False, indent=2))
        b.close()
