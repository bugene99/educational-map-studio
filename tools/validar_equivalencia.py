#!/usr/bin/env python3
"""Pruebas de equivalencia cartográfica entre los datos de v2.0 y un candidato (T2 → T3/T6).

Uso:
  # Modo exacto (separación sin cambios, T3): las huellas de la forma normal deben coincidir.
  python3 tools/validar_equivalencia.py --html CANDIDATO.html
  python3 tools/validar_equivalencia.py --bloques DIR_CON_BLOQUES

  # Modo con tolerancia (niveles de detalle o cuantización, T6):
  python3 tools/validar_equivalencia.py --bloques DIR --tolerancia-mm 0.1 \\
      --mm-por-unidad js.countries=0.13 --area-minima-mm2 0.01 [--json informe.json]

Referencias:
  * Modo exacto: tools/referencia/huellas_v2.json (sin coordenadas).
  * Modo con tolerancia: geometría del blob v2.0, leída de Git (--original-git) o de un
    archivo (--original). Nunca se copia al repositorio.

Comprobaciones del modo con tolerancia, por entidad (país, departamento, río...):
  1. Mismos identificadores y mismos atributos no geométricos (nombres, códigos, rótulos).
  2. Mismo número de partes cerradas con área impresa ≥ --area-minima-mm2 (islas, lagos).
  3. Mismo número de partes abiertas con longitud impresa ≥ --longitud-minima-mm (ríos, costas).
  4. Distancia de Hausdorff simétrica, muestreada cada tolerancia/2 sobre ambos trazados,
     ≤ --tolerancia-mm (error de muestreo ≤ tolerancia/4).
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
    text = ed.read_text(args.original) if args.original else ed.git_blob_text(args.original_git)
    if ed.sha256_text(text) != ed.V2_SHA256:
        raise SystemExit("La referencia geométrica no es el blob v2.0 auditado")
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


class SegmentGrid:
    """Índice de segmentos en celdas de lado `cell` (recorrido conservador)."""

    def __init__(self, parts, cell):
        self.cell = cell
        self.cells: dict[tuple[int, int], list] = {}
        self.segments = []
        for kind, pts in parts:
            seq = pts + pts[:1] if kind == "cerrado" and len(pts) > 1 and pts[0] != pts[-1] else pts
            if len(seq) == 1:
                seq = seq * 2
            for a, b in zip(seq, seq[1:]):
                self._add(a, b)

    def _add(self, a, b):
        index = len(self.segments)
        self.segments.append((a, b))
        length = math.dist(a, b)
        steps = max(1, int(length / (self.cell / 2)) + 1)
        seen = set()
        for i in range(steps + 1):
            t = i / steps
            cx = int(math.floor((a[0] + (b[0] - a[0]) * t) / self.cell))
            cy = int(math.floor((a[1] + (b[1] - a[1]) * t) / self.cell))
            if (cx, cy) not in seen:
                seen.add((cx, cy))
                self.cells.setdefault((cx, cy), []).append(index)

    def distance(self, p) -> float:
        cx, cy = int(math.floor(p[0] / self.cell)), int(math.floor(p[1] / self.cell))
        best = math.inf
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for index in self.cells.get((cx + dx, cy + dy), ()):
                    best = min(best, point_segment(p, *self.segments[index]))
        if best <= self.cell:
            return best
        # Más lejos que una celda: búsqueda completa (solo ocurre ante discrepancias reales).
        return min(point_segment(p, a, b) for a, b in self.segments) if self.segments else math.inf


def point_segment(p, a, b) -> float:
    (px, py), (ax, ay), (bx, by) = p, a, b
    dx, dy = bx - ax, by - ay
    length2 = dx * dx + dy * dy
    t = 0.0 if length2 == 0 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / length2))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))


def samples(parts, spacing):
    for kind, pts in parts:
        seq = pts + pts[:1] if kind == "cerrado" and len(pts) > 1 and pts[0] != pts[-1] else pts
        if len(seq) == 1:
            yield seq[0]
        for a, b in zip(seq, seq[1:]):
            n = max(1, int(math.dist(a, b) / spacing))
            for i in range(n):
                t = i / n
                yield (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        if seq:
            yield seq[-1]


def hausdorff(parts_a, parts_b, tol) -> float:
    if not parts_a or not parts_b:
        return 0.0 if not parts_a and not parts_b else math.inf
    grid_b, grid_a = SegmentGrid(parts_b, tol), SegmentGrid(parts_a, tol)
    spacing = tol / 2
    return max(
        max((grid_b.distance(p) for p in samples(parts_a, spacing)), default=0.0),
        max((grid_a.distance(p) for p in samples(parts_b, spacing)), default=0.0),
    )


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
    scales = dict(item.split("=", 1) for item in args.mm_por_unidad)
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
        mm_per_unit = float(scales[spec.id])
        tol = args.tolerancia_mm / mm_per_unit
        area_min = args.area_minima_mm2 / mm_per_unit ** 2
        length_min = args.longitud_minima_mm / mm_per_unit
        ref_entities, cand_entities = entities(spec, ref_value), entities(spec, cand_value)
        block = {"estado": "comparado", "tolerancia_unidades": tol, "entidades": {}}
        if set(ref_entities) != set(cand_entities):
            problems.append(f"{spec.id}: cambian las entidades {sorted(set(ref_entities) ^ set(cand_entities))}")
        worst = 0.0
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
            h = hausdorff(ref_parts, cand_parts, tol)
            entry["hausdorff_mm"] = round(h * mm_per_unit, 4)
            worst = max(worst, h)
            if h > tol:
                problems.append(f"{spec.id}/{key}: Hausdorff {h * mm_per_unit:.3f} mm > {args.tolerancia_mm} mm")
            b1, b2 = bbox(ref_parts), bbox(cand_parts)
            shift = max(abs(u - v) for u, v in zip(b1, b2)) if b1 and b2 else math.inf
            entry["desplazamiento_extension_mm"] = round(shift * mm_per_unit, 4)
            if shift > tol:
                problems.append(f"{spec.id}/{key}: la extensión se desplaza {shift * mm_per_unit:.3f} mm")
            entry["vertices"] = {"referencia": sum(len(p) for _, p in ref_parts),
                                 "candidato": sum(len(p) for _, p in cand_parts)}
            block["entidades"][key] = entry
        block["hausdorff_max_mm"] = round(worst * mm_per_unit, 4)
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
    ref.add_argument("--original", type=Path, help="Archivo HTML v2.0 de referencia geométrica")
    ref.add_argument("--original-git", default=ed.V2_GIT_BLOB, help="Blob de Git v2.0 (por defecto)")
    parser.add_argument("--json", type=Path, help="Guarda el informe (sin coordenadas)")
    args = parser.parse_args()

    candidates = candidate_blocks(args)
    if args.tolerancia_mm is None:
        problems, report = exact(candidates, json.loads(args.huellas.read_text(encoding="utf-8")))
        mode = "exacto"
    else:
        problems, report = tolerance(candidates, original_blocks(args), args)
        mode = "tolerancia"
    if args.json:
        args.json.write_text(json.dumps({"modo": mode, "problemas": problems, "bloques": report},
                                        ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for bid, entry in report.items():
        print(f"{bid:32} {entry.get('estado')}" + (f"  Hausdorff máx. {entry['hausdorff_max_mm']} mm"
                                                    if "hausdorff_max_mm" in entry else ""))
    for p in problems:
        print("FALLO:", p)
    print(f"Modo {mode}: {'EQUIVALENTE' if not problems else f'{len(problems)} problema(s)'}")
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
