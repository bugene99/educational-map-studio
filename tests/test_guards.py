"""Funciones sin aserción propia en T1 (RT1-01 y RT1-03): escala, rueda y PNG rápido."""

from PIL import Image, ImageChops
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError, expect
import pytest

from support import (INTERNAL_SYMBOLS, MutationAssertion, download, internals, save_download,
                     select_region, tab, view_box)
from test_exports import paper_options, validate_png

SCALE = '#mapDecorations [aria-label^="Escala gráfica"] text'


def test_internal_symbol_contract(page):
    # RT1-01: lista exacta de símbolos de index.html de los que dependen las pruebas. T3 debe
    # conservarlos (o exponer una interfaz equivalente) y adaptar `support.Internals` en el mismo PR.
    assert internals(page).symbol_types() == INTERNAL_SYMBOLS
    assert set(INTERNAL_SYMBOLS) == {"project", "svgBlob", "printLayout", "printLimit", "exportView",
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
    expected = ["0", bar, "Aprox. en el centro del mapa", ratio]
    if texts != expected:
        raise MutationAssertion(f"Escalas observadas: {texts}, esperadas: {expected}")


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
    if zoomed[2:] != pytest.approx(tuple(value * 0.85 for value in initial[2:]), rel=1e-6):
        raise MutationAssertion(f"La rueda no ajustó la escala esperada: {initial} → {zoomed}")
    wheel_at_center(page, 100)
    assert view_box(page)[2] == pytest.approx(initial[2], rel=1e-6)


def test_quick_png_matches_the_export_png(page, workdir):
    tab(page, "style")
    page.locator("#preset").select_option("physical")
    layout = paper_options(page, "a4", "landscape", 300, ratio=2)
    full = download(page, "png", workdir / "panel.png")
    clicked = False
    try:
        with page.expect_download(timeout=15_000) as event:
            page.locator("#quickPNG").click()
            clicked = True
    except PlaywrightTimeoutError as error:
        if clicked:
            raise MutationAssertion("El acceso rápido no inició la descarga PNG") from error
        raise
    quick = save_download(event.value, workdir / "rapido.png")
    validate_png(full, layout)
    validate_png(quick, layout)
    with Image.open(full) as panel_image, Image.open(quick) as quick_image:
        difference = ImageChops.difference(panel_image.convert("RGBA"), quick_image.convert("RGBA"))
        assert difference.getbbox(alpha_only=False) is None, "El contenido del PNG rápido difiere del panel"
