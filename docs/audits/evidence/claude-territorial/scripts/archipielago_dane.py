"""Extensión del departamento 88 y del contorno nacional embebidos (solo bounds). Requiere servidor.py en 127.0.0.1:3012."""
import json
import os
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=os.environ.get("EMS_CHROMIUM","/usr/bin/chromium"))
    p=b.new_page(); p.goto("http://127.0.0.1:3012/educational-map-studio/",timeout=180000)
    p.wait_for_function("typeof update==='function'",timeout=180000)
    r=p.evaluate("""()=>{const out={};const fs=(embeddedDepartments.features||embeddedDepartments);const f=fs.find(f=>String(f.properties.divipola_dep)==='88');
     const xs=[],ys=[];const walk=a=>{if(typeof a[0]==='number'){xs.push(a[0]);ys.push(a[1])}else a.forEach(walk)};walk(f.geometry.coordinates);
     out.nombre=f.properties.dpto_nombre;out.tipo=f.geometry.type;out.partes=f.geometry.coordinates.length;out.lon=[Math.min(...xs),Math.max(...xs)];out.lat=[Math.min(...ys),Math.max(...ys)];
     const n=embeddedNational;const xs2=[],ys2=[];walk2=a=>{if(typeof a[0]==='number'){xs2.push(a[0]);ys2.push(a[1])}else a.forEach(walk2)};const g=n.geometry||n.features?.[0]?.geometry||n;walk2(g.coordinates);out.nacional_lon=[Math.min(...xs2),Math.max(...xs2)];out.nacional_lat=[Math.min(...ys2),Math.max(...ys2)];return out}""")
    print(json.dumps(r,ensure_ascii=False)); b.close()
