"""Análisis estático de los datos embebidos en index.html (sin navegador). Sólo lectura.
Uso: python datos_v2.py index.html  -> escribe datos_v2.json (sin geometrías)."""
import gzip, json, re, sys, hashlib
from pathlib import Path
from shapely.geometry import shape, Polygon, MultiPolygon
from shapely.ops import unary_union
from shapely.validation import explain_validity

src = Path(sys.argv[1]).read_text(encoding="utf-8")
lines = src.split("\n")
dec = json.JSONDecoder()
R = {"sha256": hashlib.sha256(src.encode()).hexdigest(), "bytes": len(src.encode())}

def gz(s):
    return len(gzip.compress(s.encode() if isinstance(s, str) else s, compresslevel=6, mtime=0))

# 1. Inventario por bloque
blocks = {}
l44 = lines[43]
for gid in ["landLayer", "coastLayer", "riverLayer", "lakeLayer", "borderLayer"]:
    m = re.search(r'<g id="%s"[^>]*>(.*?)</g>' % gid, l44, re.S)
    blocks["svg:" + gid] = m.group(1)
def js_value(line, name, opener):
    i = line.index(name)
    return dec.raw_decode(line, line.index(opener, i))
countries, end = js_value(lines[63], "const countries", "[")
blocks["js:countries"] = lines[63][:end]
blocks["js:projTable"] = lines[63][end:]
for idx, name, op in [(89, "embeddedDepartments", "{"), (90, "embeddedNational", "{"), (106, "catalogRows", "["),
                      (112, "localContext", "{"), (113, "localCatalog", "["), (119, "bogotaGeometry", "{"), (346, "riverLines", "{")]:
    blocks["js:" + name] = lines[idx]
blocks["js:COLOMBIA_CONTEXT_PATH"] = lines[179]
total_bytes = len(src.encode())
data_bytes = sum(len(v.encode()) for v in blocks.values())
R["bloques"] = {k: {"bytes": len(v.encode()), "gzip6": gz(v)} for k, v in sorted(blocks.items(), key=lambda kv: -len(kv[1]))}
rest = src
for v in blocks.values():
    rest = rest.replace(v, "")
R["resto_codigo_html_css"] = {"bytes": len(rest.encode()), "gzip6": gz(rest)}
R["gzip6_total"] = gz(src)

# 2. Duplicación: ¿los trazados de países repiten la capa de tierra? Comparar conjuntos de coordenadas.
num = re.compile(r"-?\d+\.\d+")
def coordset(s, nd=2):
    vals = num.findall(s)
    return set((round(float(vals[i]), nd), round(float(vals[i+1]), nd)) for i in range(0, len(vals) - 1, 2))
land = coordset(blocks["svg:landLayer"]); coast = coordset(blocks["svg:coastLayer"])
ctry = coordset("".join(c["path"] for c in countries))
R["duplicacion"] = {
    "vertices_tierra": len(land), "vertices_costa": len(coast), "vertices_paises": len(ctry),
    "costa_en_tierra_pct": round(100 * len(coast & land) / len(coast), 1),
    "tierra_en_paises_pct": round(100 * len(land & ctry) / len(land), 1),
    "nota": "Coordenadas redondeadas a 0,01 unidades SVG para comparar conjuntos de vértices."}
cr = json.loads(lines[106][lines[106].index("["):lines[106].rindex("]") + 1])
lc = json.loads(lines[113][lines[113].index("["):lines[113].rindex("]") + 1])
R["duplicacion"]["catalogos_rios"] = {"catalogRows_registros": len(cr), "localCatalog_registros": len(lc),
    "mismos_nombres": [r["name"] for r in cr] == [r["name"] for r in lc]}

# 3. Precisión de coordenadas
def decimals(s):
    d = [len(x.split(".")[1]) for x in num.findall(s[:2_000_000])]
    return {str(k): d.count(k) for k in sorted(set(d))}
R["decimales"] = {"svg:landLayer": decimals(blocks["svg:landLayer"]), "js:countries": decimals(blocks["js:countries"]),
                  "js:embeddedDepartments": decimals(blocks["js:embeddedDepartments"])}

# 4. Simulación de reducción (solo medición; no produce datos distribuibles)
def rnd(s, nd):
    return num.sub(lambda m: f"{float(m.group()):.{nd}f}".rstrip("0").rstrip("."), s)
sim = {}
# Escenario A: eliminar duplicados exactos (costa = contorno de tierra; tierra = unión de países; catálogo local se proyecta en el navegador)
a_removed = ["svg:coastLayer", "svg:landLayer", "js:localCatalog"]
a = src
for k in a_removed:
    a = a.replace(blocks[k], "")
sim["A_sin_duplicados"] = {"bytes": len(a.encode()), "gzip6": gz(a), "quitado": a_removed}
# Escenario B: A + vista mundial con 3 decimales en unidades SVG (≈20 m en el ecuador) y Colombia intacta
b = a
for k in ["svg:riverLayer", "svg:lakeLayer", "svg:borderLayer", "js:countries", "js:catalogRows"]:
    b = b.replace(blocks[k], rnd(blocks[k], 3))
sim["B_A_mas_mundo_3_decimales"] = {"bytes": len(b.encode()), "gzip6": gz(b)}
# Escenario C: carga inicial solo mundo (sin capas de Colombia, que se cargarían bajo demanda)
col = ["js:embeddedDepartments", "js:embeddedNational", "js:catalogRows", "js:localContext", "js:bogotaGeometry", "js:riverLines", "js:COLOMBIA_CONTEXT_PATH"]
c = b
for k in col:
    c = c.replace(rnd(blocks[k], 3) if k == "js:catalogRows" else blocks[k], "")
colpkg = "".join(blocks[k] for k in col if k != "js:catalogRows") + rnd(blocks["js:catalogRows"], 3)
sim["C_inicial_solo_mundo"] = {"bytes": len(c.encode()), "gzip6": gz(c), "paquete_colombia_gzip6": gz(colpkg)}
R["simulacion_reduccion"] = sim
R["simulacion_nota"] = ("Estimación de orden de magnitud sobre texto. No evalúa topología, TopoJSON, niveles de detalle ni "
                        "equivalencia visual; 3 decimales sólo se aplican a capas mundiales en unidades Robinson (1 unidad ≈ 20 km).")

# 5. Departamentos: validez, huecos y cobertura frente al contorno nacional (EPSG:4326, áreas en grados² y km² aproximados)
dep = json.loads(lines[89][lines[89].index("{"):lines[89].rindex("}") + 1])
nat = json.loads(lines[90][lines[90].index("{"):lines[90].rindex("}") + 1])
geoms = [shape(f["geometry"]) for f in dep["features"]]
names = [f["properties"]["dpto_nombre"] for f in dep["features"]]
inval = [(n, explain_validity(g)) for n, g in zip(names, geoms) if not g.is_valid]
U = unary_union([g.buffer(0) for g in geoms])
N = shape(nat).buffer(0)
KM2 = 111.32 ** 2  # aproximación cerca del ecuador
def holes(geom):
    polys = geom.geoms if isinstance(geom, MultiPolygon) else [geom]
    hs = [Polygon(r) for p in polys for r in p.interiors]
    return hs
hs = holes(U)
diff1 = N.difference(U); diff2 = U.difference(N)
R["departamentos"] = {
    "unidades": len(geoms), "invalidas": inval,
    "huecos_internos_en_union": len(hs), "huecos_area_total_km2_aprox": round(sum(h.area for h in hs) * KM2, 3),
    "huecos_mayores_km2": sorted([round(h.area * KM2, 3) for h in hs], reverse=True)[:5],
    "nacional_no_cubierto_por_departamentos_km2": round(diff1.area * KM2, 1),
    "departamentos_fuera_del_nacional_km2": round(diff2.area * KM2, 1),
    "area_union_km2": round(U.area * KM2), "area_nacional_km2": round(N.area * KM2),
    "nota": "Áreas aproximadas en grados² × 111,32²; sirven para detectar discrepancias, no para medir superficie oficial."}
props = dep["features"][0]["properties"]
R["departamentos"]["propiedades"] = sorted(props.keys())
Path("datos_v2.json").write_text(json.dumps(R, ensure_ascii=False, indent=2))
print(json.dumps(R, ensure_ascii=False, indent=1)[:6000])
