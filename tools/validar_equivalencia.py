#!/usr/bin/env python3
"""Pruebas de equivalencia cartográfica entre los datos vigentes y un candidato (T2 → T3/T6).

Uso:
  # Modo exacto (separación sin cambios, T3): las huellas de la forma normal deben coincidir.
  python3 tools/validar_equivalencia.py --html CANDIDATO.html
  python3 tools/validar_equivalencia.py --bloques DIR_CON_BLOQUES

  # Modo con tolerancia (niveles de detalle o cuantización, T6):
  python3 tools/validar_equivalencia.py --bloques DIR --tolerancia-mm 0.1 \\
      --mm-por-unidad js.countries=0.13 --area-minima-mm2 0.01 [--json informe.json]

Referencias:
  * Modo exacto: tools/referencia/huellas_actuales.json (sin coordenadas).
  * Modo con tolerancia: geometría del index.html vigente, leída de un archivo
    (--original) cuyo SHA-256 se verifica. Nunca se copia al repositorio.

Comprobaciones del modo con tolerancia, por entidad (país, departamento, río...):
  1. Mismos identificadores y mismos atributos no geométricos (nombres, códigos, rótulos).
  2. Mismo número de partes cerradas con área impresa ≥ --area-minima-mm2 (islas, lagos).
  3. Mismo número de partes abiertas con longitud impresa ≥ --longitud-minima-mm (ríos, costas).
  4. Distancia de Hausdorff simétrica sobre ambos trazados,
     con cotas adaptativas. Solo se acepta si la cota superior ≤ --tolerancia-mm.
  5. Desplazamiento de la extensión ≤ --tolerancia-mm.
La validez topológica, la cobertura departamental y los puntos territoriales se
comprueban además en el navegador con la suite T1 (tests/test_cartography.py).
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from typing import NamedTuple

sys.path.insert(0, str(Path(__file__).resolve().parent))

import ems_datos as ed  # noqa: E402


# --- Carga -----------------------------------------------------------------------


def candidate_blocks(args) -> dict[str, str]:
    if args.html:
        return ed.extract_blocks(ed.read_text(args.html))
    blocks = {}
    for spec in ed.BLOCKS:
        path = args.bloques / f"{spec.id}{spec.extension}"
        if path.exists():
            blocks[spec.id] = ed.read_text(path)
    return blocks


def original_blocks(args) -> dict[str, str]:
    text = ed.read_text(args.original)
    ed.require_reference_hash(ed.sha256_text(text))
    return ed.extract_blocks(text)


def entities(spec: ed.BlockSpec, value) -> dict[str, object]:
    items = ed.feature_items(spec, value)
    return dict(items) if items else {"*": value}


# --- Modo exacto -------------------------------------------------------------------


def selected(ids):
    return [ed.BLOCKS_BY_ID[i] for i in ids] if ids else list(ed.BLOCKS)


def exact(candidates: dict[str, str], reference: dict, ids=None) -> tuple[list[str], dict]:
    problems, report = [], {}
    for spec in selected(ids):
        ref = reference["bloques"][spec.id]
        if spec.id not in candidates:
            problems.append(f"{spec.id}: falta en el candidato")
            report[spec.id] = {"estado": "ausente"}
            continue
        value = ed.block_value(spec, candidates[spec.id])
        actual = ed.fingerprint(value)
        if actual == ref["bloque"]:
            report[spec.id] = {"estado": "idéntico"}
            continue
        detail = {"estado": "distinto"}
        if "entidades" in ref:
            current = {k: ed.fingerprint(v)[:16] for k, v in ed.feature_items(spec, value)}
            expected = ref["entidades"]
            detail["faltan"] = sorted(set(expected) - set(current))
            detail["sobran"] = sorted(set(current) - set(expected))
            detail["cambian"] = sorted(k for k in set(expected) & set(current) if expected[k] != current[k])
            if not any(detail[k] for k in ("faltan", "sobran", "cambian")):
                detail["nota"] = "Mismas entidades; cambia el orden o la estructura de la colección"
        problems.append(f"{spec.id}: la geometría o sus atributos cambiaron {detail}")
        report[spec.id] = detail
    return problems, report


# --- Geometría con tolerancia ------------------------------------------------------


def strip_geometry(value):
    """Forma normal sin coordenadas: conserva nombres, códigos y estructura de atributos."""
    if isinstance(value, dict):
        out = {}
        for k, v in value.items():
            if k in ("coordinates", "path", "paths", "bounds", "label", "anchor", "label_point"):
                out[k] = "<geometría>"
            else:
                out[k] = strip_geometry(v)
        return out
    if isinstance(value, list):
        if value and all(isinstance(v, list) for v in value):
            return "<geometría>"
        return [strip_geometry(v) for v in value]
    if ed.is_path(value):
        return "<geometría>"
    return ed.normal_form(value)


def segments(parts):
    for kind, points in parts:
        if len(points) == 1:
            yield points[0], points[0]
        yield from zip(points, points[1:])
        if kind == "cerrado" and len(points) > 1 and points[-1] != points[0]:
            yield points[-1], points[0]


class SegmentGrid:
    """Índice de segmentos en celdas de lado `cell` (recorrido conservador)."""

    def __init__(self, parts, cell):
        self.cell = cell
        self.cells: dict[tuple[int, int], list[int]] = {}
        self.segments = list(segments(parts))
        for index, (a, b) in enumerate(self.segments):
            length = math.dist(a, b)
            steps = max(1, math.ceil(2 * length / cell))
            occupied = {self._cell(interpolate(a, b, i / steps)) for i in range(steps + 1)}
            for key in occupied:
                self.cells.setdefault(key, []).append(index)

    def _cell(self, point):
        return tuple(math.floor(coordinate / self.cell) for coordinate in point)

    def nearest(self, point) -> tuple[float, int]:
        cx, cy = self._cell(point)
        # A distancia <= cell, el segmento más cercano tiene una muestra a
        # <= 1,25 celdas del punto: basta un radio de dos índices por eje.
        nearby = {
            index
            for dx in range(-2, 3)
            for dy in range(-2, 3)
            for index in self.cells.get((cx + dx, cy + dy), ())
        }
        best = self._nearest_in(point, nearby)
        return best if best[0] <= self.cell else self._nearest_in(point, range(len(self.segments)))

    def _nearest_in(self, point, indices) -> tuple[float, int]:
        return min(((point_segment(point, *self.segments[i]), i) for i in indices), default=(math.inf, -1))

    def distance(self, point) -> float:
        return self.nearest(point)[0]


def interpolate(a, b, fraction):
    if fraction == 0:
        return a
    if fraction == 1:
        return b
    return tuple(x + (y - x) * fraction for x, y in zip(a, b))


def point_segment(p, a, b) -> float:
    (px, py), (ax, ay), (bx, by) = p, a, b
    dx, dy = bx - ax, by - ay
    length2 = dx * dx + dy * dy
    t = 0.0 if length2 == 0 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / length2))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


class HausdorffBounds(NamedTuple):
    lower: float
    upper: float


def directed_bounds(source, target, tol, margin):
    lower, upper = 0.0, 0.0
    resolution = max(tol / 65536, margin)
    for a, b in source.segments:
        length = math.dist(a, b)
        pending = [(0.0, 1.0, target.nearest(a), target.nearest(b))]
        while pending:
            start, end, (d_a, segment_a), (d_b, segment_b) = pending.pop()
            span = length * (end - start)
            observed = max(d_a, d_b)
            lower = max(lower, observed - margin)
            # Distancia a un conjunto: 1-Lipschitz. Desde el extremo más próximo
            # del intervalo se recorren como máximo span/2.
            ceiling = observed + span / 2
            if segment_a == segment_b:
                # La distancia a un mismo segmento es convexa: basta el máximo
                # de los extremos, incluso si hay otros segmentos más próximos.
                ceiling = observed
            ceiling += margin
            if ceiling <= tol or (lower > tol and ceiling <= lower + resolution) or span <= resolution:
                upper = max(upper, ceiling)
                continue
            middle = (start + end) / 2
            sample = target.nearest(interpolate(a, b, middle))
            pending.append((middle, end, sample, (d_b, segment_b)))
            pending.append((start, middle, (d_a, segment_a), sample))
    return HausdorffBounds(lower, upper)


def hausdorff_bounds(parts_a, parts_b, tol) -> HausdorffBounds:
    """Acota Hausdorff simétrica para las polilíneas en las dos direcciones."""
    if not math.isfinite(tol) or tol <= 0:
        raise ValueError("La tolerancia de Hausdorff debe ser positiva y finita")
    # Margen de redondeo en las coordenadas cartográficas acotadas del inventario.
    scale = max((abs(c) for parts in (parts_a, parts_b) for _, pts in parts for p in pts for c in p),
                default=0.0)
    margin = 64 * math.ulp(max(scale, tol))
    grid_a, grid_b = SegmentGrid(parts_a, tol), SegmentGrid(parts_b, tol)
    if not grid_a.segments or not grid_b.segments:
        distance = math.inf if grid_a.segments or grid_b.segments else 0.0
        return HausdorffBounds(distance, distance)
    forward = directed_bounds(grid_a, grid_b, tol, margin)
    reverse = directed_bounds(grid_b, grid_a, tol, margin)
    return HausdorffBounds(max(forward.lower, reverse.lower), max(forward.upper, reverse.upper))


def hausdorff(parts_a, parts_b, tol) -> float:
    """Cota superior de Hausdorff para comprobar el umbral."""
    return hausdorff_bounds(parts_a, parts_b, tol).upper


def significant_parts(parts, area_min, length_min) -> tuple[int, int]:
    closed = sum(1 for kind, pts in parts if kind == "cerrado" and abs(ed.ring_area(pts)) >= area_min)
    open_ = sum(
        1 for kind, pts in parts
        if kind == "abierto" and sum(math.dist(a, b) for a, b in zip(pts, pts[1:])) >= length_min
    )
    return closed, open_


def bbox(parts):
    xs = [x for _, pts in parts for x, _ in pts]
    ys = [y for _, pts in parts for _, y in pts]
    return (min(xs), min(ys), max(xs), max(ys)) if xs else None


def tolerance(candidates, originals, args, ids=None) -> tuple[list[str], dict]:
    if not math.isfinite(args.tolerancia_mm) or args.tolerancia_mm <= 0:
        raise ValueError("--tolerancia-mm debe ser positivo y finito")
    scales = {key: float(value) for key, value in (item.split("=", 1) for item in args.mm_por_unidad)}
    if any(not math.isfinite(scale) or scale <= 0 for scale in scales.values()):
        raise ValueError("--mm-por-unidad requiere escalas positivas y finitas")
    problems, report = [], {}
    for spec in selected(ids):
        if spec.id not in candidates:
            problems.append(f"{spec.id}: falta en el candidato")
            continue
        cand_value = ed.block_value(spec, candidates[spec.id])
        ref_value = ed.block_value(spec, originals[spec.id])
        if ed.fingerprint(cand_value) == ed.fingerprint(ref_value):
            report[spec.id] = {"estado": "idéntico"}
            continue
        if spec.id not in scales:
            problems.append(f"{spec.id}: cambia y no tiene --mm-por-unidad; no se puede evaluar la tolerancia")
            report[spec.id] = {"estado": "sin escala"}
            continue
        mm_per_unit = scales[spec.id]
        tol = args.tolerancia_mm / mm_per_unit
        area_min = args.area_minima_mm2 / mm_per_unit ** 2
        length_min = args.longitud_minima_mm / mm_per_unit
        ref_entities, cand_entities = entities(spec, ref_value), entities(spec, cand_value)
        block = {"estado": "comparado", "tolerancia_unidades": tol, "entidades": {}}
        if set(ref_entities) != set(cand_entities):
            problems.append(f"{spec.id}: cambian las entidades {sorted(set(ref_entities) ^ set(cand_entities))}")
        worst_lower, worst_upper = 0.0, 0.0
        for key in sorted(set(ref_entities) & set(cand_entities)):
            ref_e, cand_e = ref_entities[key], cand_entities[key]
            if ed.fingerprint(ref_e) == ed.fingerprint(cand_e):
                continue
            entry = {}
            if strip_geometry(ref_e) != strip_geometry(cand_e):
                problems.append(f"{spec.id}/{key}: cambian atributos no geométricos")
                entry["atributos"] = "distintos"
            ref_parts = list(ed.iter_geometries(ref_e))
            cand_parts = list(ed.iter_geometries(cand_e))
            sig_ref = significant_parts(ref_parts, area_min, length_min)
            sig_cand = significant_parts(cand_parts, area_min, length_min)
            entry["partes_significativas"] = {"referencia": sig_ref, "candidato": sig_cand}
            if sig_ref != sig_cand:
                problems.append(f"{spec.id}/{key}: partes significativas {sig_ref} → {sig_cand} (islas, lagos o tramos)")
            lower, upper = hausdorff_bounds(ref_parts, cand_parts, tol)
            entry["hausdorff_cota_inferior_mm"] = lower * mm_per_unit
            entry["hausdorff_cota_superior_mm"] = upper * mm_per_unit
            worst_lower, worst_upper = max(worst_lower, lower), max(worst_upper, upper)
            if lower > tol:
                problems.append(f"{spec.id}/{key}: Hausdorff supera {args.tolerancia_mm:g} mm "
                                f"(cota inferior {lower * mm_per_unit:.6g} mm)")
            elif upper > tol:
                problems.append(f"{spec.id}/{key}: Hausdorff no concluyente frente a {args.tolerancia_mm:g} mm "
                                f"(cota superior {upper * mm_per_unit:.6g} mm)")
            b1, b2 = bbox(ref_parts), bbox(cand_parts)
            shift = max(abs(u - v) for u, v in zip(b1, b2)) if b1 and b2 else math.inf
            entry["desplazamiento_extension_mm"] = round(shift * mm_per_unit, 4)
            if shift > tol:
                problems.append(f"{spec.id}/{key}: la extensión se desplaza {shift * mm_per_unit:.3f} mm")
            entry["vertices"] = {"referencia": sum(len(p) for _, p in ref_parts),
                                 "candidato": sum(len(p) for _, p in cand_parts)}
            block["entidades"][key] = entry
        block["hausdorff_cota_inferior_mm"] = worst_lower * mm_per_unit
        block["hausdorff_cota_superior_mm"] = worst_upper * mm_per_unit
        report[spec.id] = block
    return problems, report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--html", type=Path, help="HTML candidato con los bloques embebidos")
    source.add_argument("--bloques", type=Path, help="Directorio con <id>.json|.txt por bloque")
    parser.add_argument("--huellas", type=Path, default=ed.FINGERPRINTS)
    parser.add_argument("--tolerancia-mm", type=float, help="Activa el modo con tolerancia")
    parser.add_argument("--mm-por-unidad", action="append", default=[], metavar="BLOQUE=MM",
                        help="Escala impresa máxima de uso del bloque (mm por unidad de coordenada)")
    parser.add_argument("--area-minima-mm2", type=float, default=0.01)
    parser.add_argument("--longitud-minima-mm", type=float, default=0.5)
    ref = parser.add_mutually_exclusive_group()
    ref.add_argument("--original", type=Path, default=ed.ROOT / "index.html", help="index.html vigente de referencia geométrica (SHA-256 verificado)")
    parser.add_argument("--json", type=Path, help="Guarda el informe (sin coordenadas)")
    args = parser.parse_args()

    candidates = candidate_blocks(args)
    try:
        if args.tolerancia_mm is None:
            problems, report = exact(candidates, json.loads(args.huellas.read_text(encoding="utf-8")))
            mode = "exacto"
        else:
            problems, report = tolerance(candidates, original_blocks(args), args)
            mode = "tolerancia"
    except (ed.DataError, ValueError) as error:
        parser.error(str(error))
    if args.json:
        args.json.write_text(json.dumps({"modo": mode, "problemas": problems, "bloques": report},
                                        ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for bid, entry in report.items():
        detail = ""
        if "hausdorff_cota_superior_mm" in entry:
            lower = entry["hausdorff_cota_inferior_mm"]
            upper = entry["hausdorff_cota_superior_mm"]
            detail = f"  Hausdorff máx. entre {lower:.6g} y {upper:.6g} mm"
        print(f"{bid:32} {entry.get('estado')}{detail}")
    for p in problems:
        print("FALLO:", p)
    print(f"Modo {mode}: {'EQUIVALENTE' if not problems else f'{len(problems)} problema(s)'}")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
