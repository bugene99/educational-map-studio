"""Impresión nativa (Chromium a PDF, Carta) según la proporción del mapa. Escribe impresion_nativa_proporcion.json y tmp.pdf en el directorio actual."""
import json, os, fitz
from playwright.sync_api import sync_playwright
out={}
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=os.environ.get("EMS_CHROMIUM","/usr/bin/chromium"))
    for scope,aspect in [("colombia","2"),("colombia","1.3333333333333333"),("colombia","1"),("world","1"),("world","0.75")]:
        p=b.new_page(viewport={"width":1366,"height":768});p.goto("http://127.0.0.1:3012/educational-map-studio/",timeout=120000)
        p.evaluate(f"$('scope').value='{scope}';changeScope();$('aspect').value='{aspect}';fitRegion()")
        p.pdf(path="tmp.pdf",format="Letter")
        d=fitz.open("tmp.pdf"); out[f"{scope} {aspect}"]={"paginas":len(d),"pagina_cm":[round(d[0].rect.width*2.54/72,2),round(d[0].rect.height*2.54/72,2)],
            "mapframe_print":p.evaluate("(()=>{const s=getComputedStyle(document.querySelector('.mapframe'));return s.aspectRatio})()")}
        p.close()
    b.close()
print(json.dumps(out,ensure_ascii=False))
json.dump(out,open('impresion_nativa_proporcion.json','w'),ensure_ascii=False,indent=1)
