#!/usr/bin/env python3
"""Extracción reproducible de los bloques de datos de index.html (T2).

Uso:
  python3 tools/extraer_datos.py DESTINO [--html index.html] [--git-blob BLOB]

Escribe en DESTINO, que debe estar FUERA del repositorio:
  bloques/<id>.json|.txt   texto exacto de cada bloque, sin modificar
  esqueleto.html           index.html con cada bloque sustituido por ⟦EMS-DATOS:<id>⟧
  extraccion.json          SHA-256 de origen, posiciones, tamaños y SHA-256 por bloque

La salida contiene geometrías de terceros cuya redistribución no está autorizada
(CREDITOS.md, AUDITORIA_LICENCIAS_2026.md). Por eso el script se niega a escribir
dentro del checkout. No la incorpores al repositorio ni la publiques.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import ems_datos as ed  # noqa: E402


def extract(text: str, destination: Path) -> dict:
    if ed.inside_repository(destination):
        raise SystemExit(
            f"Destino {destination} dentro del repositorio: la extracción contiene geometrías "
            "sin autorización de redistribución. Usa un directorio externo, por ejemplo /tmp/ems-datos."
        )
    spans = ed.locate_all(text)
    blocks_dir = destination / "bloques"
    blocks_dir.mkdir(parents=True, exist_ok=True)
    record = {
        "origen_sha256": ed.sha256_text(text),
        "origen_bytes": len(text.encode("utf-8")),
        "marcador": ed.PLACEHOLDER,
        "bloques": {},
    }
    for spec in ed.BLOCKS:
        start, end = spans[spec.id]
        raw = text[start:end]
        target = blocks_dir / f"{spec.id}{spec.extension}"
        # newline="" evita traducir finales de línea: los bytes deben coincidir.
        with open(target, "w", encoding="utf-8", newline="") as handle:
            handle.write(raw)
        record["bloques"][spec.id] = {
            "archivo": f"bloques/{target.name}",
            "tipo_literal": spec.kind,
            "inicio": start,
            "fin": end,
            "linea": ed.line_of(text, start),
            "bytes": len(raw.encode("utf-8")),
            "sha256": ed.sha256_text(raw),
        }
    shell = ed.skeleton(text)
    with open(destination / "esqueleto.html", "w", encoding="utf-8", newline="") as handle:
        handle.write(shell)
    record["esqueleto_sha256"] = ed.sha256_text(shell)
    record["esqueleto_bytes"] = len(shell.encode("utf-8"))
    (destination / "extraccion.json").write_text(
        json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return record


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("destino", type=Path)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--html", type=Path, default=ed.ROOT / "index.html")
    source.add_argument("--git-blob", help=f"Lee el HTML de un blob de Git (v2.0: {ed.V2_GIT_BLOB})")
    args = parser.parse_args()

    text = ed.git_blob_text(args.git_blob) if args.git_blob else ed.read_text(args.html)
    record = extract(text, args.destino)
    print(f"Origen {record['origen_sha256']} ({record['origen_bytes']:,} B)")
    print(f"{len(record['bloques'])} bloques y esqueleto de {record['esqueleto_bytes']:,} B en {args.destino}")
    if record["origen_sha256"] != ed.V2_SHA256:
        print("Aviso: el origen no es el blob v2.0 auditado.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
