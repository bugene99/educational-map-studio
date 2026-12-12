"""Exportaciones reales y salida de impresión de Chromium, en archivos temporales."""

from dataclasses import dataclass
from itertools import product
import math
import re
import xml.etree.ElementTree as ET

import fitz
from PIL import Image
from playwright.sync_api import expect
import pytest

from support import download, select_region, tab, view_box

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
def test_export_matrix(page, artifacts, paper, orientation, dpi):
    layout = paper_options(page, paper, orientation, dpi, ratio=2)
    frame = view_box(page)
    svg = svg_root(download(page, "svg", artifacts / "map.svg"), layout)
    assert tuple(map(float, svg.attrib["viewBox"].split())) == pytest.approx(frame)
    validate_png(download(page, "png", artifacts / "map.png"), layout)
    assert_pdf(download(page, "pdfDirect", artifacts / "map.pdf"), layout)
    assert view_box(page) == pytest.approx(frame)


def test_preview_pdf_and_invalid_fit(page, artifacts):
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
    assert_pdf(download(page, "previewPDF", artifacts / "preview.pdf"), layout)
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


def test_auto_and_manual_svg_after_zoom(page, artifacts):
    select_region(page, "colombia")
    initial = view_box(page)
    layout = paper_options(page, "a4", "landscape", 300, ratio=1)
    page.locator("#plus").click()
    zoomed = view_box(page)
    assert zoomed != initial
    automatic = svg_root(download(page, "svg", artifacts / "auto.svg"), layout)
    assert tuple(map(float, automatic.attrib["viewBox"].split())) == pytest.approx(initial)
    page.locator("#exportFrame").select_option("manual")
    manual = svg_root(download(page, "svg", artifacts / "manual.svg"), layout)
    assert tuple(map(float, manual.attrib["viewBox"].split())) == pytest.approx(zoomed)
    assert view_box(page) == pytest.approx(zoomed)


NATIVE_ASPECTS = [
    pytest.param("2", 2, id="2-1"),
    pytest.param("1.7777777777777777", 16 / 9, id="16-9"),
    pytest.param("1.3333333333333333", 4 / 3, id="4-3"),
    pytest.param("1", 1, id="1-1"),
    pytest.param("0.75", 3 / 4, id="3-4"),
]


def assert_native_sheet(page, layout):
    with fitz.open(stream=page.pdf(prefer_css_page_size=True, print_background=True), filetype="pdf") as pdf:
        assert len(pdf) == 1
        sheet = pdf[0]
        assert tuple(v * 2.54 / 72 for v in (sheet.rect.width, sheet.rect.height)) == pytest.approx(
            (layout.width, layout.height), abs=0.05
        )
        text = sheet.get_text()
        assert "Natural Earth" in text and "Nicolás Rocha" in text
        # Check map pixels separately from the attribution, which could survive a blank map.
        map_area = sheet.rect + (36, sheet.rect.height / 5, -36, -sheet.rect.height / 5)
        assert min(sheet.get_pixmap(dpi=60, colorspace=fitz.csGRAY, clip=map_area).samples) < 200


@pytest.mark.parametrize("paper", ["letter", "a4"])
@pytest.mark.parametrize(("aspect", "ratio"), NATIVE_ASPECTS)
def test_native_print_single_page(page, paper, aspect, ratio):
    page.locator("#aspect").select_option(aspect)
    layout = paper_options(page, paper, "landscape", 300, ratio=ratio)
    assert_native_sheet(page, layout)


def test_native_print_colombia_default(page):
    select_region(page, "colombia")
    initial = view_box(page)
    layout = paper_options(page, "a4", "portrait", 300, ratio=initial[2] / initial[3])
    assert_native_sheet(page, layout)


def test_native_print_exact_restores_editor_view(page):
    select_region(page, "department", "Antioquia")
    page.locator("#aspect").select_option("0.75")
    initial = view_box(page)
    layout = paper_options(page, "custom", "portrait", 300, ratio=0.75)
    page.locator("#sizeMode").select_option("exact")
    page.locator("#widthCm").fill("12")
    page.locator("#plus").click()
    zoomed = view_box(page)
    assert zoomed != initial
    page.evaluate("""() => window.addEventListener('beforeprint', () => {
        const map = document.querySelector('#map');
        const style = map.closest('.mapwrap').style;
        const view = map.getAttribute('viewBox').split(' ').map(Number);
        const size = ['width', 'height'].map(axis => parseFloat(style.getPropertyValue('--native-print-' + axis)));
        globalThis.printedMap = {view, size};
    }, {once:true})""")
    assert_native_sheet(page, layout)
    printed = page.evaluate("() => globalThis.printedMap")
    assert printed["view"] == pytest.approx(initial)
    assert printed["size"] == pytest.approx((12, 16))
    assert view_box(page) == pytest.approx(zoomed)


def test_native_print_exact_width_near_limit_matches_panel(page):
    # El panel y la impresión comparten el mismo cálculo, créditos incluidos (A4 horizontal, 3:4).
    select_region(page, "colombia")
    page.locator("#aspect").select_option("0.75")
    paper_options(page, "a4", "landscape", 300, ratio=0.75)
    page.locator("#sizeMode").select_option("exact")
    width = page.locator("#widthCm")
    width.fill("14.2")
    status, propose = page.locator("#printValidation"), page.locator("#fitPrint")
    expect(status).to_contain_text("Ancho máximo para imprimir")
    expect(propose).to_be_visible()
    maximum = page.evaluate("() => Math.floor(printLimit(printLayout()) * 100) / 100")
    assert 13 < maximum < 14.2
    assert width.input_value() == "14.2"  # solo se propone; no se modifica
    with fitz.open(stream=page.pdf(prefer_css_page_size=True, print_background=True), filetype="pdf") as pdf:
        assert len(pdf) == 1 and "no caben" in pdf[0].get_text()
    propose.click()
    assert float(width.input_value()) == maximum
    expect(status).to_contain_text("El mapa cabe")
    expect(propose).to_be_hidden()
    with fitz.open(stream=page.pdf(prefer_css_page_size=True, print_background=True), filetype="pdf") as pdf:
        assert len(pdf) == 1 and "no caben" not in pdf[0].get_text() and "Natural Earth" in pdf[0].get_text()
    # Las descargas digitales no dependen de la banda de créditos del navegador.
    width.fill("14.2")
    expect(page.locator("#pdfDirect")).to_be_enabled()
    expect(page.locator("#svg")).to_be_enabled()


def native_pdf_words(page):
    with fitz.open(stream=page.pdf(prefer_css_page_size=True, print_background=True), filetype="pdf") as pdf:
        assert len(pdf) == 1
        sheet = pdf[0]
        return sheet.rect, sheet.get_text("words"), sheet.get_text()


def small_sheet(page, width, height, margin):
    tab(page, "export-section")
    page.locator("#paper").select_option("custom")
    page.locator("#paperW").fill(str(width))
    page.locator("#paperH").fill(str(height))
    page.locator("#orientation").select_option("portrait")
    page.locator("#marginCm").fill(str(margin))
    page.locator("#sizeMode").select_option("fit")


@pytest.mark.parametrize(("width", "height", "margin"), [(3, 3, 1), (3, 3, 0.9), (3.5, 3.5, 1.2), (4, 3, 1.4)])
def test_native_print_without_room_is_consistent(page, width, height, margin):
    # Hoja diminuta: el panel no puede decir que cabe cuando el PDF nativo no dibuja el mapa.
    small_sheet(page, width, height, margin)
    status = page.locator("#printValidation")
    expect(status).to_contain_text("no queda espacio")
    expect(status).not_to_contain_text("cabe y quedará")
    expect(page.locator("#print")).to_be_disabled()
    assert page.evaluate("() => printLimit(printLayout())") < 0.1
    rect, words, text = native_pdf_words(page)
    assert "no queda espacio" in " ".join(text.split())
    assert "no caben" not in text and "Ajustar a la hoja" not in text  # sin mensajes contradictorios
    for x0, y0, x1, y1, *_ in words:  # aviso sin recortar
        assert -0.5 <= x0 and x1 <= rect.width + 0.5 and -0.5 <= y0 and y1 <= rect.height + 0.5


@pytest.mark.parametrize(("width", "height", "margin"), [(3, 3, 1.5), (3, 3, -1), (2, 5, 0), (3, 3, ""), ("", 10, 1)])
def test_native_print_invalid_dimensions_are_reported(page, width, height, margin):
    small_sheet(page, width, height, margin)
    status = page.locator("#printValidation")
    expect(status).to_have_class(re.compile(r"\binvalid\b"))
    expect(status).not_to_contain_text("cabe y quedará")
    expect(page.locator("#fitPrint")).to_be_hidden()
    assert page.evaluate("() => printLimit(printLayout())") == 0
    rect, words, text = native_pdf_words(page)
    assert "no caben" in " ".join(text.split())
    for x0, y0, x1, y1, *_ in words:
        assert -0.5 <= x0 and x1 <= rect.width + 0.5 and -0.5 <= y0 and y1 <= rect.height + 0.5


def test_native_print_small_sheet_with_room_still_prints(page):
    small_sheet(page, 8, 8, 1)
    expect(page.locator("#printValidation")).to_contain_text("El mapa cabe")
    expect(page.locator("#print")).to_be_enabled()
    rect, words, text = native_pdf_words(page)
    text = " ".join(text.split())
    assert "Natural Earth" in text and "no caben" not in text and "no queda" not in text


BOGOTA_CREDIT = "WaterwayMap"


def river_credit_state(page, mode, river, show=True):
    select_region(page, "colombia")
    tab(page, "water-section")
    page.locator("#riverMode").select_option(mode)  # al cambiar de modo se activan los ríos
    if river:
        page.locator("#riverCatalog").select_option(label=river)
    page.locator("#showRivers").set_checked(show)
    paper_options(page, "a4", "portrait", 300, ratio=page.evaluate("() => aspectRatio"))
    return native_pdf_words(page)[2]


@pytest.mark.parametrize(
    ("mode", "river", "show", "bogota"),
    [
        ("one", "Río Magdalena", True, False),
        ("highlight", "Río Magdalena", True, False),
        ("one", "Río Bogotá", True, True),
        ("highlight", "Río Bogotá", True, True),
        ("all", None, True, False),
        ("one", "Río Bogotá", False, False),
    ],
    ids=["magdalena", "magdalena-resaltado", "bogota", "bogota-resaltado", "todos-sin-bogota", "ninguno"],
)
def test_native_print_credit_follows_visible_river_layer(page, mode, river, show, bogota):
    text = " ".join(river_credit_state(page, mode, river, show).split())
    assert "Natural Earth" in text and "Nicolás Rocha" in text  # créditos obligatorios permanentes
    assert (BOGOTA_CREDIT in text and "OpenStreetMap contributors" in text and "ODbL" in text) == bogota
    if not bogota:
        assert "OpenStreetMap" not in text
