#!/usr/bin/env python3
"""Reconstruye index.html a partir de una extracción y verifica que es idéntico byte a byte.

Uso:
  python3 tools/reconstruir_html.py ORIGEN_EXTRACCION SALIDA.html [--sha256 ESPERADO]

ORIGEN_EXTRACCION es el directorio que produjo tools/extraer_datos.py. El script
comprueba el SHA-256 de cada bloque y del esqueleto antes de ensamblar. Verifica
el origen y el resultado frente al SHA-256 vigente antes de escribir. SALIDA
debe quedar fuera del repositorio.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import ems_datos as ed  # noqa: E402


def load_extraction(source: Path) -> tuple[str, dict[str, str]]:
    record = json.loads((source / "extraccion.json").read_text(encoding="utf-8"))
    ed.require_reference_hash(record["origen_sha256"])
    shell = ed.read_text(source / "esqueleto.html")
    if ed.sha256_text(shell) != record["esqueleto_sha256"]:
        raise SystemExit("El esqueleto no coincide con extraccion.json")
    blocks = {}
    for bid, meta in record["bloques"].items():
        if bid not in ed.BLOCKS_BY_ID:
            raise SystemExit(f"Bloque desconocido en la extracción: {bid}")
        raw = ed.read_text(source / meta["archivo"])
        if ed.sha256_text(raw) != meta["sha256"]:
            raise SystemExit(f"{bid}: el archivo no coincide con su SHA-256 registrado")
        blocks[bid] = raw
    missing = set(ed.BLOCKS_BY_ID) - set(blocks)
    if missing:
        raise SystemExit(f"Faltan bloques: {sorted(missing)}")
    return shell, blocks


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("origen", type=Path)
    parser.add_argument("salida", type=Path)
    parser.add_argument("--sha256", help="Aserción adicional del SHA-256 vigente")
    args = parser.parse_args()

    if ed.inside_repository(args.salida):
        raise SystemExit("La salida contiene geometrías sin autorización de redistribución; escríbela fuera del repositorio")
    try:
        if args.sha256 is not None:
            ed.require_reference_hash(args.sha256)
        shell, blocks = load_extraction(args.origen)
        data = ed.rebuild(shell, blocks).encode("utf-8")
        actual = ed.sha256_bytes(data)
        ed.require_reference_hash(actual)
    except ed.DataError as error:
        parser.error(str(error))

    args.salida.parent.mkdir(parents=True, exist_ok=True)
    args.salida.write_bytes(data)
    print(f"Reconstruido {args.salida} ({len(data):,} B) sha256 {actual}")
    print("Idéntico byte a byte al origen.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
