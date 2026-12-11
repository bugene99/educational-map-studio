"""Reconstruye las imágenes de impresión y los recortes en el directorio local de pruebas."""
from pathlib import Path

import fitz
from PIL import Image

out = Path(__file__).resolve().parent

for name in ("a4-vertical-300", "impresion-navegador"):
    with fitz.open(out / f"{name}.pdf") as pdf:
        for number, page in enumerate(pdf, start=1):
            page.get_pixmap(matrix=fitz.Matrix(1, 1)).save(out / f"{name}-p{number}.png")

for source, box, target in (
    ("mundo-320.png", (14, 355, 306, 508), "capas-320-recorte.png"),
    ("contraste-guardar-320.png", (14, 359, 306, 508), "guardar-320-recorte.png"),
):
    with Image.open(out / source) as image:
        fragment = image.crop(box)
        clean = Image.new("RGB", fragment.size)
        clean.paste(fragment)
        clean.save(out / target)
