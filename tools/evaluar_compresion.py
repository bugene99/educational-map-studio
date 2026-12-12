#!/usr/bin/env python3
"""Evaluación de compresión, recodificación sin pérdida y niveles de detalle (T2). Solo mide.

Uso:
  python3 tools/evaluar_compresion.py [--html index.html] [--json SALIDA] [--validar-lod]

Mide, sin escribir geometrías:
  1. gzip -6/-9 y Brotli 11 (si está instalado el paquete brotli) de cada bloque.
  2. Recodificación sin pérdida: coordenadas como enteros escalados a la precisión
     ya almacenada (10^decimales) y diferencias entre vértices consecutivos. Verifica
     que la decodificación reproduce exactamente el texto de cada coordenada de los
     trazados SVG (condición para conservar las huellas SVG de T1) y el valor numérico
     exacto en GeoJSON.
  3. Paquetes por escenario de carga (inicial / Colombia bajo demanda).
  4. Niveles de detalle (Douglas-Peucker por anillo) para la vista mundial, con
     tolerancias derivadas de 0,1 mm impresos. Con --validar-lod, compara el nivel
     más grueso con la referencia usando tools/validar_equivalencia.py.
Los tamaños de cada archivo se comprimen por separado, como los serviría un
alojamiento estático. Son estimaciones de laboratorio, no medidas de GitHub Pages.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import ems_datos as ed  # noqa: E402

WORLD_INITIAL = ("svg.landLayer", "svg.borderLayer", "svg.riverLayer", "svg.lakeLayer", "svg.coastLayer",
                 "js.labels", "js.countries", "js.projTable")
COLOMBIA = ("js.embeddedDepartments", "js.embeddedNational", "js.localContext",
            "js.bogotaGeometry", "js.COLOMBIA_CONTEXT_PATH", "js.islandCards", "js.riverLines")
UNUSED = ("js.SAN_ANDRES_PATH",)
DERIVABLE: tuple[str, ...] = ()  # catalogRows y localCatalog se retiraron (PR #22)
MM_PER_UNIT_WORLD_LETTER = 259.4 / 2000  # mapamundi 2:1 en Carta horizontal con 1 cm de margen


def sizes(text: str) -> dict:
    return {"bytes": len(text.encode("utf-8")), "gzip6": ed.gzip_size(text, 6),
            "gzip9": ed.gzip_size(text, 9), "brotli11": ed.brotli_size(text)}


# --- Recodificación sin pérdida ------------------------------------------------------


def coordinate_scale(spec, value) -> int:
    decimals = 0
    for _, pts in ed.iter_raw_geometries(value):
        for pair in pts:
            for c in pair:
                decimals = max(decimals, len(c.split(".")[1]) if "." in c else 0)
    return decimals


def format_rule(spec, value) -> str:
    coords = [c for _, pts in ed.iter_raw_geometries(value) for pair in pts for c in pair]
    return ed.number_format(coords)


def to_int(text: str, k: int) -> int:
    scaled = Decimal(text).scaleb(k)
    if scaled != scaled.to_integral_value():
        raise ValueError(f"{text} tiene más de {k} decimales")
    return int(scaled)


def from_int(n: int, k: int, rule: str) -> str:
    if k == 0:
        return str(n)
    sign = "-" if n < 0 else ""
    whole, frac = divmod(abs(n), 10**k)
    text = f"{sign}{whole}.{frac:0{k}d}"
    if rule.startswith("minimo"):
        text = text.rstrip("0").rstrip(".")
        if text in ("-0", ""):
            text = "0"
    return text


def encode_points(points, k: int) -> list[int]:
    out, px, py = [], 0, 0
    for x, y in points:
        ix, iy = to_int(x, k), to_int(y, k)
        out += [ix - px, iy - py]
        px, py = ix, iy
    return out


def decode_points(deltas: list[int]) -> list[tuple[int, int]]:
    pts, x, y = [], 0, 0
    for i in range(0, len(deltas), 2):
        x += deltas[i]
        y += deltas[i + 1]
        pts.append((x, y))
    return pts


def recode(value, k: int, check: dict, rule: str):
    """Sustituye trazados y listas de coordenadas por enteros diferenciales; verifica ida y vuelta."""
    if isinstance(value, dict):
        out = {}
        for key, item in value.items():
            if key == "coordinates":
                out[key] = recode_coordinates(item, k, check)
            elif key in ("bounds", "label", "anchor", "box", "label_point"):
                out[key] = item
            else:
                out[key] = recode(item, k, check, rule)
        return out
    if isinstance(value, list):
        if (value and isinstance(value[0], list) and value[0] and isinstance(value[0][0], list)
                and value[0][0] and not isinstance(value[0][0][0], list)):
            return recode_coordinates(value, k, check)  # riverLines: lista de líneas
        return [recode(item, k, check, rule) for item in value]
    if ed.is_path(value):
        encoded = []
        for sp in ed.parse_path(value):
            deltas = encode_points(sp["points"], k)
            decoded = [(from_int(x, k, rule), from_int(y, k, rule)) for x, y in decode_points(deltas)]
            check["coordenadas"] += 2 * len(decoded)
            check["texto_distinto"] += sum((a != c) + (b != d) for (a, b), (c, d) in zip(decoded, sp["points"]))
            encoded.append([1 if sp["closed"] else 0] + deltas)
        return encoded
    return value


def recode_coordinates(coords, k: int, check: dict):
    if coords and isinstance(coords[0], (int, float, Decimal)):
        raise ValueError("Se esperaba una lista de posiciones")
    if coords and isinstance(coords[0], list) and coords[0] and not isinstance(coords[0][0], list):
        pts = [(str(x), str(y)) for x, y in coords]
        deltas = encode_points(pts, k)
        back = decode_points(deltas)
        check["coordenadas"] += 2 * len(pts)
        check["valor_distinto"] += sum(
            (Decimal(x) != Decimal(bx).scaleb(-k)) + (Decimal(y) != Decimal(by).scaleb(-k))
            for (x, y), (bx, by) in zip(pts, back)
        )
        return deltas
    return [recode_coordinates(c, k, check) for c in coords]


def lossless(spec, raw: str) -> dict:
    value = ed.block_value(spec, raw)
    k = coordinate_scale(spec, value)
    rule = format_rule(spec, value)
    check = {"coordenadas": 0, "texto_distinto": 0, "valor_distinto": 0}
    encoded = recode(value, k, check, rule)
    text = json.dumps(encoded, ensure_ascii=False, separators=(",", ":"), default=str)
    return {"decimales_escala": k, "escritura": rule, **check, **{f"recodificado_{k2}": v for k2, v in sizes(text).items()}}


# --- Niveles de detalle ---------------------------------------------------------------


def douglas_peucker(points, epsilon, closed):
    if len(points) <= 2:
        return points[:]
    if closed:
        # Partir el anillo en el vértice más alejado del primero y simplificar ambas mitades.
        far = max(range(len(points)), key=lambda i: math.dist(points[0], points[i]))
        first = douglas_peucker(points[: far + 1], epsilon, False)
        second = douglas_peucker(points[far:] + points[:1], epsilon, False)
        return first[:-1] + second[:-1]
    keep = [False] * len(points)
    keep[0] = keep[-1] = True
    stack = [(0, len(points) - 1)]
    while stack:
        start, end = stack.pop()
        (ax, ay), (bx, by) = points[start], points[end]
        dx, dy = bx - ax, by - ay
        norm = math.hypot(dx, dy)
        best, index = -1.0, None
        for i in range(start + 1, end):
            px, py = points[i]
            d = abs(dy * px - dx * py + bx * ay - by * ax) / norm if norm else math.hypot(px - ax, py - ay)
            if d > best:
                best, index = d, i
        if index is not None and best > epsilon:
            keep[index] = True
            stack += [(start, index), (index, end)]
    return [p for p, k in zip(points, keep) if k]


def simplify_path(d: str, epsilon: float, decimals: int) -> str:
    out = []
    for sp in ed.parse_path(d):
        pts = [(float(x), float(y)) for x, y in sp["points"]]
        simple = douglas_peucker(pts, epsilon, sp["closed"])
        fmt = lambda v: f"{v:.{decimals}f}".rstrip("0").rstrip(".") or "0"  # noqa: E731
        out.append("M" + "L".join(f"{fmt(x)},{fmt(y)}" for x, y in simple) + ("Z" if sp["closed"] else ""))
    return "".join(out)


def simplify_block(spec, raw: str, epsilon: float, decimals: int) -> str:
    value = json.loads(raw) if spec.kind == "json" else raw
    if spec.kind == "svg-d":
        return simplify_path(value, epsilon, decimals)
    if spec.id == "js.countries":
        for c in value:
            c["path"] = simplify_path(c["path"], epsilon, decimals)
        return json.dumps(value, ensure_ascii=False, separators=(",", ":"))
    raise ValueError(spec.id)


def count_vertices(spec, raw: str) -> int:
    return sum(len(p) for _, p in ed.iter_geometries(ed.block_value(spec, raw)))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--html", type=Path, default=ed.ROOT / "index.html")
    parser.add_argument("--json", type=Path)
    parser.add_argument("--validar-lod", action="store_true")
    args = parser.parse_args()

    text = ed.read_text(args.html)
    blocks = ed.extract_blocks(text)
    shell = ed.skeleton(text)
    for bid in blocks:
        shell = shell.replace(ed.PLACEHOLDER.format(id=bid), "")
    result = {"origen_sha256": ed.sha256_text(text), "monolito": sizes(text), "codigo_sin_datos": sizes(shell),
              "bloques": {}}
    for spec in ed.BLOCKS:
        entry = sizes(blocks[spec.id])
        if spec.id not in ("js.labels", "js.projTable"):
            entry["sin_perdida"] = lossless(spec, blocks[spec.id])
        result["bloques"][spec.id] = entry
        print(f"{spec.id:30} gzip6 {entry['gzip6']:>10,}  brotli {entry['brotli11'] or 0:>10,}"
              + (f"  recodificado br {entry['sin_perdida']['recodificado_brotli11'] or 0:>10,}"
                 f"  difs {entry['sin_perdida']['texto_distinto'] + entry['sin_perdida']['valor_distinto']}"
                 if "sin_perdida" in entry else ""))

    def package(ids, codec, recoded=False):
        total = 0
        for bid in ids:
            b = result["bloques"][bid]
            total += b["sin_perdida"][f"recodificado_{codec}"] if recoded and "sin_perdida" in b else b[codec]
        return total

    codecs = ["gzip6"] + (["brotli11"] if result["monolito"]["brotli11"] is not None else [])
    scenarios = {}
    for codec in codecs:
        code = result["codigo_sin_datos"][codec]
        scenarios[codec] = {
            "actual_monolito": result["monolito"][codec],
            "T3_separacion_sin_cambios": {
                "inicial": code + package(WORLD_INITIAL, codec) + package(DERIVABLE, codec),
                "colombia_bajo_demanda": package(COLOMBIA, codec) + package(UNUSED, codec),
                "nota": "SAN_ANDRES_PATH se conserva",
            },
            "A_sin_bloques_muertos": {
                "inicial": code + package(WORLD_INITIAL, codec),
                "colombia_bajo_demanda": package(COLOMBIA, codec),
                "nota": "Sin SAN_ANDRES_PATH",
            },
            "B_A_mas_recodificacion_sin_perdida": {
                "inicial": code + package(WORLD_INITIAL, codec, True),
                "colombia_bajo_demanda": package(COLOMBIA, codec, True),
                "nota": "Enteros diferenciales a la precisión almacenada; requiere decodificador en JS (no medido)",
            },
        }

    # Niveles de detalle de la vista mundial (Robinson)
    lods = {}
    for tol_mm, mm_per_unit, label in ((0.1, MM_PER_UNIT_WORLD_LETTER, "mundo_carta"), (0.1, 0.3, "mundo_60cm"),
                                       (0.1, 1.0, "continente_aprox")):
        epsilon = tol_mm / mm_per_unit
        decimals = max(0, math.ceil(-math.log10(epsilon / 10)))
        level = {"epsilon_unidades": round(epsilon, 4), "decimales": decimals, "bloques": {}}
        for bid in ("js.countries", "svg.landLayer", "svg.coastLayer", "svg.borderLayer", "svg.riverLayer", "svg.lakeLayer"):
            spec = ed.BLOCKS_BY_ID[bid]
            simple = simplify_block(spec, blocks[bid], epsilon, decimals)
            level["bloques"][bid] = {"vertices": count_vertices(spec, simple),
                                     "vertices_originales": count_vertices(spec, blocks[bid]),
                                     **sizes(simple), "sin_perdida": lossless(spec, simple)}
            if args.validar_lod and label == "mundo_carta" and bid == "js.countries":
                level["validacion_countries"] = validate_lod(spec, simple, mm_per_unit)
        for codec in codecs:
            level[f"inicial_{codec}"] = (result["codigo_sin_datos"][codec] + package(("js.labels", "js.projTable"), codec)
                                         + sum(b["sin_perdida"][f"recodificado_{codec}"] for b in level["bloques"].values()))
        lods[label] = level
        print(f"LOD {label}: ε={epsilon:.3f} u, inicial gzip6 {level['inicial_gzip6']:,}"
              + (f", brotli {level.get('inicial_brotli11', 0):,}" if "inicial_brotli11" in level else ""))
    result["escenarios"] = scenarios
    result["niveles_de_detalle"] = lods
    result["limitaciones"] = [
        "Douglas-Peucker por anillo no comparte vértices entre países vecinos: puede abrir huecos o solapes de hasta ε. "
        "Una implementación final debe simplificar arcos compartidos (topología tipo TopoJSON) y conservar islas.",
        "Los tamaños son de archivos comprimidos por separado con Python (zlib, Brotli); el alojamiento real puede comprimir de otro modo.",
        "No se mide el decodificador JS ni el tiempo de análisis en el navegador.",
    ]
    if args.json:
        args.json.write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(scenarios, ensure_ascii=False, indent=1))
    return 0


def validate_lod(spec, simple: str, mm_per_unit: float) -> dict:
    from types import SimpleNamespace

    import validar_equivalencia as ve

    original = ed.extract_blocks(ed.read_text(ed.ROOT / "index.html"))
    candidates = dict(original)
    candidates[spec.id] = simple
    options = SimpleNamespace(mm_por_unidad=[f"{spec.id}={mm_per_unit}"], tolerancia_mm=0.1,
                              area_minima_mm2=0.01, longitud_minima_mm=0.5)
    problems, report = ve.tolerance(candidates, original, options)
    entities = report[spec.id]["entidades"]
    return {
        "tolerancia_mm": 0.1, "mm_por_unidad": mm_per_unit, "area_minima_mm2": 0.01,
        "hausdorff_cota_inferior_mm": report[spec.id]["hausdorff_cota_inferior_mm"],
        "hausdorff_cota_superior_mm": report[spec.id]["hausdorff_cota_superior_mm"],
        "entidades_cambiadas": len(entities),
        "problemas": len(problems),
        "problemas_por_tipo": {
            "partes_significativas": sum("partes significativas" in p for p in problems),
            "hausdorff_supera": sum("Hausdorff supera" in p for p in problems),
            "hausdorff_no_concluyente": sum("Hausdorff no concluyente" in p for p in problems),
            "extension": sum("extensión" in p for p in problems),
        },
        "ejemplos": problems[:8],
    }


if __name__ == "__main__":
    raise SystemExit(main())
