"""Exportaciones reales y salida de impresión de Chromium, en archivos temporales."""

from dataclasses import dataclass
from itertools import product
import math
import re
import xml.etree.ElementTree as ET

import fitz
import numpy as np
from PIL import Image
from playwright.sync_api import expect
import pytest

from support import KnownBaselineFailure, MutationAssertion, download, known_defect, select_region, tab, view_box

PAPERS_CM = {
    "letter": (21.59, 27.94),
    "legal": (21.59, 33.02),
    "uslegal": (21.59, 35.56),
    "a4": (21.0, 29.7),
    "custom": (23.0, 32.0),
}
SVG = "{http://www.w3.org/2000/svg}"


@dataclass(frozen=True)
class PaperLayout:
    width: float
    height: float
    map_width: float
    map_height: float
    dpi: int

    @property
    def pixels(self):
        return tuple(math.floor(cm * self.dpi / 2.54 + 0.5)
                     for cm in (self.map_width, self.map_height))


def paper_options(page, paper, orientation, dpi, ratio, margin=1):
    tab(page, "export-section")
    page.locator("#paper").select_option(paper)
    short, long = PAPERS_CM[paper]
    if paper == "custom":
        page.locator("#paperW").fill(str(short))
        page.locator("#paperH").fill(str(long))
    page.locator("#orientation").select_option(orientation)
    page.locator("#marginCm").fill(str(margin))
    page.locator("#sizeMode").select_option("fit")
    page.locator("#dpi").select_option(str(dpi))
    expect(page.locator("#printValidation")).to_contain_text("El mapa cabe")
    w, h = (long, short) if orientation == "landscape" else (short, long)
    map_width = min(w - 2 * margin, (h - 2 * margin) * ratio)
    return PaperLayout(w, h, map_width, map_width / ratio, dpi)


def svg_root(file, layout):
    root = ET.parse(file).getroot()
    assert root.tag == f"{SVG}svg"
    for axis, cm in (("width", layout.map_width), ("height", layout.map_height)):
        length = re.fullmatch(r"([\d.]+)cm", root.attrib[axis])
        assert length and float(length[1]) == pytest.approx(cm, abs=0.001)
    assert root.find(f".//{SVG}path") is not None
    desc = root.findtext(f"{SVG}desc", default="")
    assert "Natural Earth" in desc
    return root


def validate_png(file, layout):
    with Image.open(file) as png:
        assert png.format == "PNG"
        assert png.size == layout.pixels
        # Pillow lee pHYs y convierte píxeles/metro a DPI.
        assert png.info["dpi"] == pytest.approx((layout.dpi, layout.dpi), abs=0.013)
        assert any(low < 210 for low, _ in png.convert("RGB").getextrema()), "Mapa PNG vacío"


def assert_pdf(file, layout):
    def cm(points):
        return points * 2.54 / 72

    with fitz.open(file) as pdf:
        assert len(pdf) == 1
        sheet = pdf[0]
        assert (cm(sheet.rect.width), cm(sheet.rect.height)) == pytest.approx(
            (layout.width, layout.height), abs=0.002
        )
        image, = sheet.get_image_info()
        assert (image["width"], image["height"]) == layout.pixels
        x0, y0, x1, y1 = image["bbox"]
        assert (cm(x1 - x0), cm(y1 - y0)) == pytest.approx(
            (layout.map_width, layout.map_height), abs=0.002
        )
        left, top = (layout.width - layout.map_width) / 2, (layout.height - layout.map_height) / 2
        assert tuple(map(cm, (x0, y0, sheet.rect.width - x1, sheet.rect.height - y1))) == pytest.approx(
            (left, top, left, top), abs=0.002
        )
        assert min(sheet.get_pixmap(dpi=60, colorspace=fitz.csGRAY).samples) < 230


@pytest.mark.parametrize(("paper", "orientation", "dpi"),
                         product(PAPERS_CM, ("portrait", "landscape"), (300, 600)))
def test_export_matrix(page, workdir, paper, orientation, dpi):
    layout = paper_options(page, paper, orientation, dpi, ratio=2)
    frame = view_box(page)
    svg = svg_root(download(page, "svg", workdir / "map.svg"), layout)
    assert tuple(map(float, svg.attrib["viewBox"].split())) == pytest.approx(frame)
    validate_png(download(page, "png", workdir / "map.png"), layout)
    assert_pdf(download(page, "pdfDirect", workdir / "map.pdf"), layout)
    assert view_box(page) == pytest.approx(frame)


def test_preview_pdf_and_invalid_fit(page, workdir):
    select_region(page, "colombia")
    layout = paper_options(page, "a4", "portrait", 300, ratio=1)
    frame = view_box(page)
    page.locator("#quickPreview").click()
    expect(page.locator("#printDialog")).to_be_visible()
    expect(page.locator("#previewDpi")).to_contain_text("300 DPI")
    expect(page.locator("#previewFrame")).to_contain_text("Territorio completo")
    image_size = page.locator("#printImage").evaluate(
        "async image => { await image.decode(); return [image.naturalWidth, image.naturalHeight]; }"
    )
    assert tuple(image_size) == layout.pixels
    assert_pdf(download(page, "previewPDF", workdir / "preview.pdf"), layout)
    page.keyboard.press("Escape")
    expect(page.locator("#printDialog")).to_be_hidden()
    expect(page.locator("#quickPreview")).to_be_focused()
    assert view_box(page) == pytest.approx(frame)

    page.locator("#sizeMode").select_option("exact")
    page.locator("#widthCm").fill("60")
    expect(page.locator("#printValidation")).to_contain_text("no cabe")
    expect(page.locator("#pdfDirect")).to_be_disabled()
    expect(page.locator("#print")).to_be_disabled()
    expect(page.locator("#svg")).to_be_enabled()
    expect(page.locator("#png")).to_be_enabled()
    page.locator("#fitPrint").click()
    expect(page.locator("#printValidation")).to_contain_text("El mapa cabe")
    expect(page.locator("#pdfDirect")).to_be_enabled()


def test_auto_and_manual_svg_after_zoom(page, workdir):
    select_region(page, "colombia")
    initial = view_box(page)
    layout = paper_options(page, "a4", "landscape", 300, ratio=1)
    page.locator("#plus").click()
    zoomed = view_box(page)
    assert zoomed != initial
    automatic = svg_root(download(page, "svg", workdir / "auto.svg"), layout)
    assert tuple(map(float, automatic.attrib["viewBox"].split())) == pytest.approx(initial)
    page.locator("#exportFrame").select_option("manual")
    manual = svg_root(download(page, "svg", workdir / "manual.svg"), layout)
    assert tuple(map(float, manual.attrib["viewBox"].split())) == pytest.approx(zoomed)
    assert view_box(page) == pytest.approx(zoomed)


TWO_PAGES = known_defect("H-04: la proporción de mapa produce dos páginas en la impresión nativa")
NATIVE_ASPECTS = [
    pytest.param("2", id="2-1"),
    pytest.param("1.7777777777777777", id="16-9"),
    pytest.param("1.3333333333333333", marks=TWO_PAGES, id="4-3"),
    pytest.param("1", marks=TWO_PAGES, id="1-1"),
    pytest.param("0.75", marks=TWO_PAGES, id="3-4"),
]


NATIVE_PRINT_DPI = 100


def assert_native_paper(pdf, paper):
    assert len(pdf) > 0, "El PDF no tiene páginas"
    expected = PAPERS_CM[paper.lower()][::-1]
    for sheet in pdf:
        assert tuple(value * 2.54 / 72 for value in (sheet.rect.width, sheet.rect.height)) == pytest.approx(
            expected, abs=0.05
        )


def native_print_pixels(sheet):
    pixels = sheet.get_pixmap(dpi=NATIVE_PRINT_DPI, colorspace=fitz.csGRAY)
    return np.frombuffer(pixels.samples, dtype=np.uint8).reshape(pixels.h, pixels.w)


def assert_native_content(pdf, first_page):
    assert first_page.min() < 200 or any(
        native_print_pixels(pdf[index]).min() < 200 for index in range(1, len(pdf))
    ), "Ninguna página de la impresión tiene contenido visible"


def assert_native_print_margins(gray):
    ys, xs = np.where(gray < 250)
    assert xs.size, "La primera página no tiene contenido para medir los márgenes"
    height, width = gray.shape
    mm = 25.4 / NATIVE_PRINT_DPI
    left, top, right, bottom = (
        round(value * mm, 1) for value in (xs.min(), ys.min(), width - 1 - xs.max(), height - 1 - ys.max())
    )
    if not 7.0 <= min(left, right, bottom) <= 9.0 or not 7.0 <= top <= 12.5:
        raise MutationAssertion(f"Márgenes izq/sup/der/inf fuera del intervalo: {left}/{top}/{right}/{bottom} mm")


@pytest.mark.parametrize("paper", ["Letter", "A4"])
@pytest.mark.parametrize("aspect", NATIVE_ASPECTS)
def test_native_print_single_page(page, paper, aspect):
    page.locator("#aspect").select_option(aspect)
    with fitz.open(stream=page.pdf(format=paper, print_background=True), filetype="pdf") as pdf:
        assert_native_paper(pdf, paper)
        first_page = native_print_pixels(pdf[0])
        assert_native_print_margins(first_page)
        assert_native_content(pdf, first_page)
        if len(pdf) == 2:
            raise KnownBaselineFailure(f"{paper}, aspecto {aspect}: se generaron dos páginas")
        assert len(pdf) == 1


@TWO_PAGES
def test_native_print_colombia_default(page):
    select_region(page, "colombia")
    with fitz.open(stream=page.pdf(format="A4", print_background=True), filetype="pdf") as pdf:
        assert_native_paper(pdf, "A4")
        assert_native_content(pdf, native_print_pixels(pdf[0]))
        if len(pdf) == 2:
            raise KnownBaselineFailure("La vista de Colombia por defecto se imprime en dos páginas")
        assert len(pdf) == 1


@pytest.mark.parametrize("orientation", ["portrait", "landscape"])
@pytest.mark.parametrize(("aspect", "ratio"), [("1.3333333333333333", 4 / 3), ("0.75", 0.75)], ids=["4-3", "3-4"])
def test_export_matrix_other_aspect_ratios(page, workdir, aspect, ratio, orientation):
    # RT1-07: la matriz principal solo usa 2:1. Las demás proporciones, en A4 a 300 DPI.
    select_region(page, "colombia")
    page.locator("#aspect").select_option(aspect)
    layout = paper_options(page, "a4", orientation, 300, ratio=ratio)
    frame = view_box(page)
    svg_root(download(page, "svg", workdir / "map.svg"), layout)
    validate_png(download(page, "png", workdir / "map.png"), layout)
    assert_pdf(download(page, "pdfDirect", workdir / "map.pdf"), layout)
    assert view_box(page) == pytest.approx(frame)


def test_export_exact_size_valid(page, workdir):
    # RT1-07: caso `exact` válido (el único probado era el inválido de 60 cm).
    tab(page, "export-section")
    page.locator("#paper").select_option("a4")
    page.locator("#orientation").select_option("landscape")
    page.locator("#marginCm").fill("1")
    page.locator("#dpi").select_option("300")
    page.locator("#sizeMode").select_option("exact")
    page.locator("#widthCm").fill("20")
    expect(page.locator("#printValidation")).to_contain_text("El mapa cabe")
    layout = PaperLayout(29.7, 21.0, 20.0, 10.0, 300)
    svg_root(download(page, "svg", workdir / "exact.svg"), layout)
    validate_png(download(page, "png", workdir / "exact.png"), layout)
    assert_pdf(download(page, "pdfDirect", workdir / "exact.pdf"), layout)


def test_credits_in_svg(page, workdir):
    layout = paper_options(page, "a4", "landscape", 300, ratio=2)
    svg = svg_root(download(page, "svg", workdir / "credits.svg"), layout)
    assert "public domain" in svg.findtext(f"{SVG}desc")


@known_defect("T5: el PNG de v2.0 no incluye el crédito de Natural Earth en sus metadatos")
def test_credits_in_png(page, workdir):
    paper_options(page, "a4", "landscape", 300, ratio=2)
    with Image.open(download(page, "png", workdir / "credits.png")) as png:
        assert png.format == "PNG"
        assert any(low < 210 for low, _ in png.convert("RGB").getextrema()), "Mapa PNG vacío"
        png_text = " ".join(str(value) for value in {**png.info, **getattr(png, "text", {})}.values())
    if "Natural Earth" not in png_text:
        raise KnownBaselineFailure("T5: PNG sin crédito de Natural Earth en metadatos")


@known_defect("T5: el PDF de v2.0 no incluye el crédito de Natural Earth en texto ni metadatos")
def test_credits_in_pdf(page, workdir):
    paper_options(page, "a4", "landscape", 300, ratio=2)
    with fitz.open(download(page, "pdfDirect", workdir / "credits.pdf")) as pdf:
        assert len(pdf) == 1
        pdf_text = pdf[0].get_text() + " ".join(str(value) for value in pdf.metadata.values())
    if "Natural Earth" not in pdf_text:
        raise KnownBaselineFailure("T5: PDF sin crédito de Natural Earth en texto o metadatos")
