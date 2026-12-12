#!/usr/bin/env python3
"""Inventario medido de los bloques de datos geográficos de index.html (T2).

Uso:
  python3 tools/inventario_datos.py                 # muestra el inventario resumido
  python3 tools/inventario_datos.py --json SALIDA   # guarda el inventario completo (sin geometrías)
  python3 tools/inventario_datos.py --actualizar    # reescribe las medidas de data/manifiesto.json
                                                    # y tools/referencia/huellas_actuales.json
  python3 tools/inventario_datos.py --comprobar     # falla si el manifiesto no corresponde al HTML

Solo lee el HTML. No escribe geometrías: guarda tamaños, recuentos, extensiones y SHA-256.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import ems_datos as ed  # noqa: E402


def inventory(html: Path, *, with_brotli: bool = False) -> dict:
    text = ed.read_text(html)
    data = text.encode("utf-8")
    spans = ed.locate_all(text)
    blocks = {}
    for spec in ed.BLOCKS:
        start, end = spans[spec.id]
        raw = text[start:end]
        entry = {"linea": ed.line_of(text, start), "ancla": spec.anchor, "tipo_literal": spec.kind}
        entry.update(ed.measure_block(spec, raw, with_brotli=with_brotli))
        blocks[spec.id] = entry
    rest = ed.skeleton(text)
    for spec in ed.BLOCKS:
        rest = rest.replace(ed.PLACEHOLDER.format(id=spec.id), "")
    data_bytes = sum(b["bytes"] for b in blocks.values())
    return {
        "archivo": html.name,
        "sha256": ed.sha256_bytes(data),
        "bytes": len(data),
        "gzip6": ed.gzip_size(text, 6),
        "gzip9": ed.gzip_size(text, 9),
        "brotli11": ed.brotli_size(text) if with_brotli else None,
        "lineas": text.count("\n"),
        "bloques": blocks,
        "datos_bytes": data_bytes,
        "datos_fraccion": round(data_bytes / len(data), 5),
        "resto": {
            "descripcion": "HTML, CSS, JS y textos sin los 16 bloques",
            "bytes": len(rest.encode("utf-8")),
            "gzip6": ed.gzip_size(rest, 6),
        },
    }


def feature_fingerprints(html: Path) -> dict:
    text = ed.read_text(html)
    result = {}
    for spec in ed.BLOCKS:
        start, end = ed.locate(text, spec)
        value = ed.block_value(spec, text[start:end])
        items = ed.feature_items(spec, value)
        entry = {"bloque": ed.fingerprint(value)}
        if items:
            entry["entidades"] = {k: ed.fingerprint(v)[:16] for k, v in items}
        result[spec.id] = entry
    return {
        "descripcion": (
            "Huellas de la forma normal geométrica del index.html vigente (tools/ems_datos.py). "
            "Las de entidad son los 16 primeros caracteres hexadecimales del SHA-256. "
            "No contienen coordenadas."
        ),
        "origen_sha256": ed.sha256_bytes(text.encode("utf-8")),
        "bloques": result,
    }


MEASURED_KEYS = (
    "bytes", "gzip6", "gzip9", "sha256", "huella_geometrica", "numeros", "decimales",
    "escritura", "escritura_coordenadas", "vertices", "partes_cerradas", "partes_abiertas", "extension", "entidades",
)


def manifest_measures(inv: dict) -> tuple[dict, dict]:
    origin = {k: inv[k] for k in ("sha256", "bytes", "gzip6", "lineas")}
    origin["datos_bytes"] = inv["datos_bytes"]
    origin["resto_bytes"] = inv["resto"]["bytes"]
    origin["resto_gzip6"] = inv["resto"]["gzip6"]
    per_block = {}
    for bid, b in inv["bloques"].items():
        per_block[bid] = {
            "ubicacion": {"linea": b["linea"], "ancla": b["ancla"], "tipo_literal": b["tipo_literal"]},
            "medidas": {k: b[k] for k in MEASURED_KEYS if k in b},
        }
    return origin, per_block


def update_manifest(inv: dict, manifest_path: Path) -> None:
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    origin, per_block = manifest_measures(inv)
    manifest["origen"]["medidas"] = origin
    known = {b["id"] for b in manifest["bloques"]}
    missing = set(per_block) - known
    if missing:
        raise SystemExit(f"Faltan en el manifiesto los bloques: {sorted(missing)}")
    for block in manifest["bloques"]:
        block.update(per_block[block["id"]])
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def check_manifest(inv: dict, manifest_path: Path, fingerprints_path: Path, html: Path) -> list[str]:
    problems = []
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    origin, per_block = manifest_measures(inv)
    if manifest["origen"].get("medidas") != origin:
        problems.append("origen.medidas no coincide con el HTML")
    ids = [b["id"] for b in manifest["bloques"]]
    if sorted(ids) != sorted(per_block):
        problems.append(f"Bloques del manifiesto {sorted(ids)} ≠ bloques medidos {sorted(per_block)}")
    for block in manifest["bloques"]:
        expected = per_block.get(block["id"])
        if expected is None:
            continue
        for key in ("ubicacion", "medidas"):
            if block.get(key) != expected[key]:
                problems.append(f"{block['id']}.{key} no coincide con el HTML")
        for source in block.get("fuentes", []):
            if source not in {s["id"] for s in manifest["fuentes"]}:
                problems.append(f"{block['id']}: fuente desconocida {source}")
    stored = json.loads(fingerprints_path.read_text(encoding="utf-8"))
    if stored != feature_fingerprints(html):
        problems.append("tools/referencia/huellas_actuales.json no coincide con el HTML")
    return problems


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--html", type=Path, default=ed.ROOT / "index.html")
    parser.add_argument("--json", type=Path, help="Guarda el inventario completo en este archivo")
    parser.add_argument("--brotli", action="store_true", help="Mide también Brotli 11 (requiere el paquete brotli)")
    parser.add_argument("--actualizar", action="store_true", help="Actualiza las medidas del manifiesto y las huellas")
    parser.add_argument("--comprobar", action="store_true", help="Comprueba que el manifiesto corresponde al HTML")
    args = parser.parse_args()

    inv = inventory(args.html, with_brotli=args.brotli)
    if args.json:
        args.json.write_text(json.dumps(inv, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if args.actualizar:
        if inv["sha256"] != ed.REFERENCE_SHA256:
            print("Aviso: el HTML no es el index.html de referencia; las huellas dejarán de ser la referencia vigente.")
        update_manifest(inv, ed.MANIFEST)
        ed.FINGERPRINTS.parent.mkdir(parents=True, exist_ok=True)
        ed.FINGERPRINTS.write_text(
            json.dumps(feature_fingerprints(args.html), ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
        )
    if args.comprobar:
        problems = check_manifest(inv, ed.MANIFEST, ed.FINGERPRINTS, args.html)
        for p in problems:
            print("ERROR:", p)
        if problems:
            return 1
        print(f"Manifiesto coherente con {args.html.name} ({inv['sha256'][:12]}…), {len(inv['bloques'])} bloques.")

    print(f"{'bloque':32} {'línea':>5} {'bytes':>11} {'gzip6':>10} {'vértices':>9}  escritura")
    for bid, b in sorted(inv["bloques"].items(), key=lambda kv: -kv[1]["bytes"]):
        print(f"{bid:32} {b['linea']:>5} {b['bytes']:>11,} {b['gzip6']:>10,} {b['vertices']:>9,}  {b['escritura']}")
    print(f"{'datos (16 bloques)':32} {'':>5} {inv['datos_bytes']:>11,}   ({inv['datos_fraccion']:.2%} del archivo)")
    print(f"{'resto (HTML/CSS/JS)':32} {'':>5} {inv['resto']['bytes']:>11,} {inv['resto']['gzip6']:>10,}")
    print(f"{'index.html':32} {'':>5} {inv['bytes']:>11,} {inv['gzip6']:>10,}  sha256 {inv['sha256'][:16]}…")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
