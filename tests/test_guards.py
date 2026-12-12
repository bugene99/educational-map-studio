"""Funciones sin aserción propia en T1 (RT1-01 y RT1-03): escala, rueda, PNG rápido y márgenes."""

import re

import fitz
from playwright.sync_api import expect
import numpy as np
import pytest

from support import (INTERNAL_SYMBOLS, KnownBaselineFailure, download, internals, known_defect, select_region,
                     tab, view_box)
from test_exports import paper_options, validate_png

SCALE = '#mapDecorations [aria-label^="Escala gráfica"] text'


def test_internal_symbol_contract(page):
    # RT1-01: lista exacta de símbolos de index.html de los que dependen las pruebas. T3 debe
    # conservarlos (o exponer una interfaz equivalente) y adaptar `support.Internals` en el mismo PR.
    assert internals(page).symbol_types() == INTERNAL_SYMBOLS
    assert set(INTERNAL_SYMBOLS) == {"project", "svgBlob", "printLayout", "exportView",
                                     "countries", "embeddedDepartments", "embeddedNational"}


def scale_texts(page):
    tab(page, "style")
    for control in ("#showMapScale", "#showNumericScale"):
        page.locator(control).check()
    return page.locator(SCALE).all_text_contents()


@pytest.mark.parametrize(("scope", "label", "bar", "ratio"), [
    # 1440 × 900. Mundo y país usan la inversa de Robinson; el departamento, EPSG:9377.
    ("world", None, "5.000 km", "1 : 159.910.371"),
    ("country", "Japón", "500 km", "1 : 13.998.387"),
    ("department", "Antioquia", "50 km", "1 : 2.287.519"),
    ("colombia", None, "500 km", "1 : 13.542.160"),
], ids=["mundo", "japon", "antioquia", "colombia"])
def test_graphic_and_numeric_scale(page, scope, label, bar, ratio):
    select_region(page, scope, label)
    texts = scale_texts(page)
    assert texts == ["0", bar, "Aprox. en el centro del mapa", ratio]


def wheel_at_center(page, delta):
    box = page.locator("#map").bounding_box()
    page.mouse.move(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
    page.mouse.wheel(0, delta)
    page.wait_for_timeout(150)


def test_wheel_zoom_only_when_map_is_unlocked(page):
    select_region(page, "colombia")
    initial = view_box(page)
    expect(page.locator("#lockMap")).to_have_attribute("aria-pressed", "true")
    wheel_at_center(page, -100)
    assert view_box(page) == pytest.approx(initial)
    page.locator("#lockMap").click()
    expect(page.locator("#lockMap")).to_have_attribute("aria-pressed", "false")
    wheel_at_center(page, -100)
    zoomed = view_box(page)
    assert zoomed[2] == pytest.approx(initial[2] * 0.85, rel=1e-6)
    assert zoomed[3] == pytest.approx(initial[3] * 0.85, rel=1e-6)
    wheel_at_center(page, 100)
    assert view_box(page)[2] == pytest.approx(initial[2], rel=1e-6)


def test_quick_png_matches_the_export_png(page, workdir):
    layout = paper_options(page, "a4", "landscape", 300, ratio=2)
    full = download(page, "png", workdir / "panel.png")
    quick = download(page, "quickPNG", workdir / "rapido.png")
    validate_png(full, layout)
    validate_png(quick, layout)
    assert quick.stat().st_size > 0


def content_margins_mm(sheet, dpi=100):
    pixels = sheet.get_pixmap(dpi=dpi, colorspace=fitz.csGRAY)
    gray = np.frombuffer(pixels.samples, dtype=np.uint8).reshape(pixels.h, pixels.w)
    ys, xs = np.where(gray < 250)
    assert xs.size, "La hoja nativa está vacía"
    mm = 25.4 / dpi
    # izquierda, arriba, derecha, abajo
    return tuple(round(value * mm, 1) for value in
                 (xs.min(), ys.min(), pixels.w - 1 - xs.max(), pixels.h - 1 - ys.max()))


@pytest.mark.parametrize("paper", ["Letter", "A4"])
@pytest.mark.parametrize("aspect", ["2", "1.7777777777777777", "1.3333333333333333", "1", "0.75"],
                         ids=["2-1", "16-9", "4-3", "1-1", "3-4"])
def test_native_print_margins(page, paper, aspect):
    # `@page` de v2.0 declara 8 mm. La parte del contenido más cercana al borde queda en esa banda;
    # arriba hay además el encabezado de la página. Un margen distinto (p. ej. 25 mm) debe fallar en
    # las 10 combinaciones, incluidas las de paginación defectuosa (H-04), de las que se mide la
    # primera hoja sin tocar su xfail propio.
    page.locator("#aspect").select_option(aspect)
    with fitz.open(stream=page.pdf(format=paper, print_background=True), filetype="pdf") as pdf:
        left, top, right, bottom = content_margins_mm(pdf[0])
        tightest = min(left, right, bottom)
        assert 7.0 <= tightest <= 9.0, f"márgenes izq/der/inf: {left}/{right}/{bottom} mm"
        assert 7.0 <= top <= 12.5, f"margen superior {top} mm"
