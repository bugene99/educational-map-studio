"""Límites (bounds) de entidades seleccionadas y pertenencia de puntos de control del Sahara Occidental. Uso: python sahara_limites.py > sahara_limites.json"""
import json, os
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=os.environ.get("EMS_CHROMIUM","/usr/bin/chromium"));p=b.new_page();p.goto("http://127.0.0.1:3012/educational-map-studio/",timeout=120000)
    print(json.dumps(p.evaluate("""()=>{const f=c=>countries.find(x=>x.code===c);const r={};for(const c of ['SAH','MAR','UKR','RUS','ISR','PSX','IND','PAK','CHN']){const x=f(c);r[c]={bounds:x.bounds.map(v=>+v.toFixed(1)),pathLen:x.path.length}}
      const inv=(x,y)=>{/*buscar lon/lat aproximado*/return null};
      const pts=[[-12.5,24.5],[-14,25.5],[-11,26.3],[-16,22],[-13.5,23]];const el=document.createElementNS('http://www.w3.org/2000/svg','path');el.setAttribute('fill-rule','evenodd');map.append(el);
      r.puntos=pts.map(([lo,la])=>{const [x,y]=project(lo,la);const h=[];for(const c of countries){el.setAttribute('d',c.path);if(el.isPointInFill(new DOMPoint(x,y)))h.push(c.code)}return [lo,la,x.toFixed(1),y.toFixed(1),h]});el.remove();return r}"""),ensure_ascii=False))
    b.close()
