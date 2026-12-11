"""Prueba territorial ampliada (revisión Claude de la auditoría territorial).
Sólo lectura sobre index.html. Requiere servidor.py en 127.0.0.1:3012.
Salida: territorial.json (sólo nombres y códigos; no exporta geometría)."""
import json, os
from pathlib import Path
from playwright.sync_api import sync_playwright

OUT = Path(__file__).resolve().parent
URL = "http://127.0.0.1:3012/educational-map-studio/"
CH = os.environ.get("EMS_CHROMIUM", "/usr/bin/chromium")

# (lon, lat). Coordenadas aproximadas de referencia de localidades/rasgos; fuente indicada en el informe.
PTS = {
 # Palestina / Israel / Golán / Líbano
 "Jerusalén, Ciudad Vieja": [35.234, 31.777], "Belén": [35.20, 31.705], "Hebrón": [35.10, 31.53],
 "Ramala": [35.2, 31.9], "Gaza (ciudad)": [34.45, 31.5], "Golán (Katzrin)": [35.69, 32.99],
 "Golán (Majdal Shams)": [35.77, 33.27], "Granjas de Shebaa": [35.75, 33.31],
 # Ucrania
 "Simferópol": [34.1, 44.95], "Sebastopol": [33.52, 44.6], "Donetsk": [37.8, 48.0], "Lugansk": [39.3, 48.57],
 "Mariúpol": [37.55, 47.1], "Melitópol": [35.37, 46.85], "Zaporiyia (ciudad)": [35.14, 47.84],
 "Jersón, orilla izquierda (Oleshky)": [32.72, 46.62],
 # Cáucaso / Moldavia
 "Sujumi": [41.02, 43.0], "Tsjinvali": [43.96, 42.23], "Tiraspol": [29.63, 46.84], "Jankendi/Stepanakert": [46.75, 39.82],
 # Sahara Occidental
 "El Aaiún": [-13.2, 27.15], "Smara": [-11.66, 26.74], "Dajla": [-15.93, 23.7], "Bir Lehlu": [-9.6, 26.35], "Tifariti": [-10.6, 26.15],
 # Asia meridional
 "Srinagar": [74.8, 34.08], "Gilgit": [74.3, 35.9], "Muzaffarabad": [73.47, 34.37], "Leh": [77.58, 34.16],
 "Aksai Chin": [79.5, 35.3], "Glaciar de Siachen": [77.1, 35.4], "Itanagar (Arunachal Pradesh)": [93.6, 27.1],
 "Valle de Shaksgam": [76.5, 36.1],
 # Asia oriental
 "Taipéi": [121.56, 25.03], "Kinmen": [118.35, 24.45], "Iturup": [147.9, 45.0], "Kunashir": [145.9, 44.0],
 "Shikotan": [146.75, 43.8], "Senkaku/Diaoyu (Uotsuri)": [123.47, 25.74], "Dokdo/Takeshima": [131.87, 37.24],
 "Paracel (isla Woody)": [112.33, 16.83], "Spratly (Itu Aba)": [114.36, 10.38], "Scarborough (Bajo de Masinloc)": [117.75, 15.15],
 # Europa / Mediterráneo
 "Pristina": [21.16, 42.66], "Kyrenia": [33.32, 35.33], "Nicosia norte": [33.37, 35.19], "Akrotiri": [32.98, 34.6],
 "Dekelia": [33.75, 35.0], "Gibraltar": [-5.35, 36.14], "Ceuta": [-5.32, 35.89], "Melilla": [-2.94, 35.29],
 # África
 "Hargeisa": [44.06, 9.56], "Las Anod (Sool)": [47.36, 8.48], "Abyei": [28.44, 9.6], "Halaib": [36.6, 22.2], "Bir Tawil": [33.7, 21.85],
 "Triángulo de Ilemi": [35.5, 4.9], "Mayotte": [45.15, -12.8],
 # Océano Índico / Atlántico Sur / Antártida
 "Diego García (Chagos)": [72.42, -7.32], "Puerto Argentino/Stanley": [-57.85, -51.7], "Georgias del Sur (Grytviken)": [-36.5, -54.28],
 "Antártida, sector reclamado (Base Esperanza)": [-56.99, -63.4],
 # América
 "Esequibo (centro)": [-59.5, 6.0], "Esequibo (Anna Regina)": [-58.5, 7.26], "Isla de Aves": [-63.62, 15.67],
 "San Andrés": [-81.7, 12.55], "Providencia": [-81.37, 13.35], "Serranilla (15°50'N 79°50'W)": [-79.833, 15.833],
 "Bajo Nuevo (15°53'N 78°38'W)": [-78.633, 15.883], "Quitasueño": [-81.15, 14.3], "Roncador": [-80.08, 13.57],
 "Serrana": [-80.3, 14.3], "Alburquerque": [-81.85, 12.16],
 "NE BJN punto representativo": [-79.9879, 15.7956], "NE SER punto representativo": [-78.6378, 15.8656],
 "Guantánamo (base)": [-75.15, 19.93], "Belice (sur, reclamación guatemalteca)": [-88.8, 16.5],
}

JS = """(pts)=>{const NS='http://www.w3.org/2000/svg';const el=document.createElementNS(NS,'path');el.setAttribute('fill-rule','evenodd');el.style.opacity=0;map.append(el);const out={};
 for(const [k,[lo,la]] of Object.entries(pts)){const [x,y]=project(lo,la);const pt=new DOMPoint(x,y);const hits=[];
   for(const c of countries){el.setAttribute('d',c.path);if(el.isPointInFill(pt))hits.push(c.code+' '+c.name)}
   // entidad más cercana si no hay coincidencia (distancia a bounds en unidades SVG)
   let near=null; if(!hits.length){let best=1e9;for(const c of countries){const [a,b,cc,d]=c.bounds;const dx=Math.max(a-x,0,x-cc),dy=Math.max(b-y,0,y-d);const dd=Math.hypot(dx,dy);if(dd<best){best=dd;near=c.code+' '+c.name+' @'+dd.toFixed(3)}}}
   out[k]={xy:[+x.toFixed(3),+y.toFixed(3)],hits,near}}
 el.remove();return out}"""

def main():
    R = {}
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=CH)
        R["navegador"] = b.version
        p = b.new_page(viewport={"width": 1366, "height": 768})
        errs = []
        p.on("pageerror", lambda e: errs.append(str(e)))
        p.goto(URL, timeout=180000)
        p.wait_for_function("typeof update==='function' && document.querySelector('#landLayer')", timeout=180000)
        R["puntos"] = p.evaluate(JS, PTS)
        # Entidades sin continente "real" y opciones del selector de regiones
        R["continentes"] = p.evaluate("""()=>{const o={};for(const c of countries){(o[c.continent]=o[c.continent]||[]).push(c.code)}return o}""")
        R["scope_opciones"] = p.evaluate("()=>[...$('scope').options].map(o=>o.value+'|'+o.textContent)")
        # Opciones del selector en ámbito país
        R["selector_pais"] = p.evaluate("""()=>{$('scope').value='country';changeScope();return [...$('regionSelect').options].map(o=>o.textContent)}""")
        # Panel Israel/Palestina: textos y fuentes
        R["territorio_israel_palestina"] = p.evaluate("""()=>{const s=$('regionSelect');const i=[...s.options].findIndex(o=>/Palestina/.test(o.textContent));if(i<0)return 'sin opción';s.selectedIndex=i;s.dispatchEvent(new Event('change'));
          return {visible:!$('territoryBox').hidden,modos:[...$('territoryVersion').options].map(o=>o.value+'|'+o.textContent),nota:$('territoryNote').textContent,fuentes:$('territorySources')?$('territorySources').textContent.slice(0,1500):null}}""")
        R["errores"] = errs
        b.close()
    (OUT / "territorial.json").write_text(json.dumps(R, ensure_ascii=False, indent=1))
    print("OK", len(R["puntos"]))

if __name__ == "__main__":
    main()
