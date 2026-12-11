"""Cotejo de index.html con Natural Earth (sólo atributos; no exporta geometría).
Uso: python -I natural_earth_cotejo.py RUTA_INDEX_HTML DIR_NE
DIR_NE debe contener ne_10m_admin_0_countries.geojson y ne_10m_admin_0_disputed_areas.geojson,
descargados de https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/
Requiere shapely y pyproj para el cálculo de distancias de Serranilla/Bajo Nuevo."""
import json, re, sys
from shapely.geometry import shape
from pyproj import Geod

html, ne_dir = sys.argv[1], sys.argv[2]
s = open(html, encoding="utf-8").read()
st = re.search(r"const countries=\[", s).end() - 1
depth, i, instr = 0, st, False
while True:
    c = s[i]
    if instr:
        if c == "\\": i += 1
        elif c == '"': instr = False
    else:
        if c == '"': instr = True
        elif c == "[": depth += 1
        elif c == "]":
            depth -= 1
            if depth == 0: break
    i += 1
arr = json.loads(s[st:i + 1])
ne = json.load(open(f"{ne_dir}/ne_10m_admin_0_countries.geojson"))["features"]
byc = {f["properties"]["ADM0_A3"]: f for f in ne}
out = {"entidades_html": len(arr), "entidades_ne10m": len(ne),
       "codigos_solo_html": sorted({x["code"] for x in arr} - set(byc)),
       "codigos_solo_ne": sorted(set(byc) - {x["code"] for x in arr}),
       "nombres_distintos_de_NAME_ES": [(x["code"], x["name"], byc[x["code"]]["properties"]["NAME_ES"]) for x in arr
                                        if x["code"] in byc and byc[x["code"]]["properties"]["NAME_ES"] != x["name"]]}
g = Geod(ellps="WGS84")
ref = {"Serranilla (15°50'N 79°50'W)": (-79.833, 15.833), "Bajo Nuevo (15°53'N 78°38'W)": (-78.633, 15.883)}
dist = {}
for code in ("SER", "BJN"):
    rp = shape(byc[code]["geometry"]).representative_point()
    dist[code + " " + byc[code]["properties"]["NAME_ES"]] = {
        "punto_representativo": [round(rp.x, 4), round(rp.y, 4)],
        **{k: round(g.inv(rp.x, rp.y, *v)[2] / 1000, 1) for k, v in ref.items()}}
out["distancias_km_serranilla_bajo_nuevo"] = dist
print(json.dumps(out, ensure_ascii=False, indent=1))
