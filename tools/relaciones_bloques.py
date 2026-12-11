#!/usr/bin/env python3
"""Relaciones, duplicados y extensiones entre bloques de index.html (T2). Solo lectura.

Uso:
  python3 tools/relaciones_bloques.py [--html index.html] [--json SALIDA]

Comprueba con los propios datos, sin fuentes externas:
  1. Si js.catalogRows (Robinson) se deriva de js.localCatalog (EPSG:9377).
  2. Si js.riverLines proyectado en Robinson coincide con svg.riverLayer.
  3. Si js.SAN_ANDRES_PATH repite la geometría de js.islandCards.
  4. Extensión geográfica de localContext, localCatalog y COLOMBIA_CONTEXT_PATH.
  5. Cuántos vértices comparten tierra, costa y países (redondeo a 0,01 unidades).
  6. Atributos de datos que el código no lee.
La salida contiene recuentos, distancias y extensiones, nunca coordenadas de trazados.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import ems_datos as ed  # noqa: E402
from ems_proyecciones import Robinson, unproject_col  # noqa: E402
from validar_equivalencia import SegmentGrid  # noqa: E402


def percentiles(values):
    values = sorted(values)
    pick = lambda q: values[min(len(values) - 1, int(len(values) * q))]  # noqa: E731
    return {"n": len(values), "p50": round(pick(0.5), 6), "p95": round(pick(0.95), 6), "max": round(values[-1], 6)}


def extent(points):
    xs, ys = [p[0] for p in points], [p[1] for p in points]
    return [round(min(xs), 3), round(min(ys), 3), round(max(xs), 3), round(max(ys), 3)]


def analyse(text: str) -> dict:
    raw = ed.extract_blocks(text)
    v = {bid: ed.block_value(ed.BLOCKS_BY_ID[bid], r) for bid, r in raw.items()}
    rob = Robinson(v["js.projTable"])
    out = {"origen_sha256": ed.sha256_text(text)}

    # 1. catalogRows desde localCatalog
    worst, count, same_structure = 0.0, 0, True
    for world, local in zip(v["js.catalogRows"], v["js.localCatalog"]):
        same_structure &= world["name"] == local["name"] and len(world["paths"]) == len(local["paths"])
        for pw, pl in zip(world["paths"], local["paths"]):
            for sw, sl in zip(ed.parse_path(pw), ed.parse_path(pl)):
                same_structure &= len(sw["points"]) == len(sl["points"]) and sw["closed"] == sl["closed"]
                for (x1, y1), (x2, y2) in zip(sw["points"], sl["points"]):
                    X, Y = rob.project(*unproject_col(float(x2), float(y2)))
                    worst = max(worst, abs(X - float(x1)), abs(Y - float(y1)))
                    count += 1
    out["catalogRows_derivado_de_localCatalog"] = {
        "misma_estructura": same_structure, "vertices": count, "max_diferencia_unidades": worst,
        "lectura": "Invertir EPSG:9377 y proyectar en Robinson reproduce catalogRows dentro del redondeo de 5 decimales.",
    }

    # 2. riverLines frente a svg.riverLayer
    grid = SegmentGrid(list(ed.iter_geometries(v["svg.riverLayer"])), 0.5)
    rivers = {}
    for name, lines in v["js.riverLines"].items():
        rivers[name] = percentiles([grid.distance(rob.project(float(x), float(y))) for line in lines for x, y in line])
    out["riverLines_frente_a_riverLayer_unidades"] = rivers

    # 3. SAN_ANDRES_PATH frente a islandCards
    sa = sorted(p for _, pts in ed.iter_geometries(v["js.SAN_ANDRES_PATH"]) for p in pts)
    ic = sorted(p for _, pts in ed.iter_geometries(v["js.islandCards"]) for p in pts)
    out["SAN_ANDRES_PATH_frente_a_islandCards"] = {
        "vertices": [len(sa), len(ic)],
        "max_diferencia_unidades": max(max(abs(a[0] - b[0]), abs(a[1] - b[1])) for a, b in zip(sa, ic)) if len(sa) == len(ic) else None,
    }

    # 4. Extensiones geográficas (grados, por inversión de EPSG:9377 en una muestra de vértices)
    for bid in ("js.localContext", "js.localCatalog"):
        sample = [unproject_col(x, y) for _, pts in ed.iter_geometries(v[bid]) for x, y in pts[::10]]
        out[f"{bid}_extension_grados"] = extent(sample)
    ctx = list(ed.iter_geometries(v["js.COLOMBIA_CONTEXT_PATH"]))
    window = lambda p: 440 <= p[0] <= 660 and 380 <= p[1] <= 580  # noqa: E731
    total = sum(len(p) for _, p in ctx)
    out["COLOMBIA_CONTEXT_PATH_ventana"] = {
        "ventana_unidades": [440, 380, 660, 580],
        "anillos": len(ctx),
        "anillos_fuera": sum(1 for _, p in ctx if not any(window(q) for q in p)),
        "vertices": total,
        "fraccion_vertices_dentro": round(sum(1 for _, p in ctx for q in p if window(q)) / total, 4),
    }

    # 5. Vértices compartidos entre tierra, costa y países (como datos_v2.py)
    def coordset(bid):
        return {(round(x, 2), round(y, 2)) for _, pts in ed.iter_geometries(v[bid]) for x, y in pts}
    land, coast, ctry = coordset("svg.landLayer"), coordset("svg.coastLayer"), coordset("js.countries")
    out["vertices_compartidos_redondeo_0_01"] = {
        "costa_en_tierra": round(len(coast & land) / len(coast), 4),
        "tierra_en_paises": round(len(land & ctry) / len(land), 4),
        "fronteras_en_paises": round(len(coordset("svg.borderLayer") & ctry) / len(coordset("svg.borderLayer")), 4),
    }

    # 6. Atributos sin lectura en el código (búsqueda textual fuera de los bloques)
    code = ed.skeleton(text)
    unused = {}
    for attribute in ("label", "area_km2", "divipola_dep_n", "continent", "count", "anchor", "box"):
        refs = len(re.findall(r"\." + attribute + r"\b|\['" + attribute + r"'\]", code))
        unused[attribute] = refs
    out["referencias_en_codigo"] = unused
    out["referencias_en_codigo_nota"] = (
        "Número de accesos .atributo en el código. «label» cuenta los de departamentos (d.label); "
        "countries[].label no se lee. area_km2 y divipola_dep_n no tienen accesos."
    )
    out["variables_sin_referencias"] = {
        name: len(re.findall(r"\b" + name + r"\b", re.sub("\u27e6[^\u27e7]*\u27e7", "", code))) - 1
        for name in ("SAN_ANDRES_PATH", "SAN_ANDRES_BOUNDS")
    }
    return out


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--html", type=Path, default=ed.ROOT / "index.html")
    parser.add_argument("--json", type=Path)
    args = parser.parse_args()
    result = analyse(ed.read_text(args.html))
    text = json.dumps(result, ensure_ascii=False, indent=1)
    if args.json:
        args.json.write_text(text + "\n", encoding="utf-8")
    print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
