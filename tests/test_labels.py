"""Cartelas, nombres y escalas. La medida impresa se expresa en puntos tipográficos."""

from math import isfinite

from playwright.sync_api import expect
import pytest

from support import KnownBaselineFailure, internals, known_defect, select_region, tab

TITLE = '#mapDecorations [aria-label="Título del mapa"]'
LABELS = "#labelLayer text"
SCALE = '#mapDecorations [aria-label^="Escala gráfica"]'


def enable_titles(page):
    tab(page, "style")
    page.locator("#showMapTitle").check()


def title_overflow(page):
    return page.locator(TITLE).evaluate("""group => {
        const plate = group.querySelector('rect').getBBox();
        const lines = [...group.querySelectorAll('text')].map(t => t.getBBox());
        if (!lines.length) throw new Error('Falta el texto del título');
        return Math.max(...lines.map(b => Math.max(
          plate.x - b.x, b.x + b.width - plate.x - plate.width,
          plate.y - b.y, b.y + b.height - plate.y - plate.height)));
    }""")


def test_title_scale_compass_and_labels(page):
    select_region(page, "colombia")
    enable_titles(page)
    title = "Ríos & relieve <región Andina>"
    page.locator("#mapTitleInput").fill(title)
    assert " ".join(page.locator(f"{TITLE} text").all_text_contents()) == title
    assert title_overflow(page) <= 0.1
    page.locator("#showMapScale").check()
    page.locator("#showNumericScale").check()
    page.locator("#showCompass").check()
    expect(page.locator(SCALE)).to_contain_text("500 km")
    expect(page.locator(SCALE)).to_contain_text("1 : 13.542.160")
    compass = page.locator('#mapDecorations [aria-label^="Rosa de los vientos"] text')
    assert set(compass.all_text_contents()) == {"N", "E", "S", "O"}
    page.locator("#plus").click()
    expect(page.locator(SCALE)).to_contain_text("200 km")
    expect(page.locator(SCALE)).to_contain_text("1 : 10.156.620")
    page.locator("#reset").click()

    tab(page, "layers")
    page.locator("#showLabels").check()
    labels = page.locator(LABELS)
    assert "Amazonas" in labels.all_text_contents()
    before = labels.first.evaluate("text => parseFloat(getComputedStyle(text).fontSize)")
    page.locator("#labelSize").select_option("1.25")
    after = labels.first.evaluate("text => parseFloat(getComputedStyle(text).fontSize)")
    assert after > before
    page.locator("#showLabels").uncheck()
    expect(labels).to_have_count(0)


@pytest.mark.parametrize(("scope", "label", "minimum"), [
    ("colombia", None, 15), ("world", None, 1), ("country", "Japón", 1), ("department", "Antioquia", 1),
], ids=["colombia", "mundo", "japon", "antioquia"])
def test_labels_do_not_overlap_one_another(page, scope, label, minimum):
    select_region(page, scope, label)
    tab(page, "layers")
    page.locator("#showLabels").check()
    sizes = page.locator(LABELS).evaluate_all("""labels => labels.map(label => {
        const box = label.getBBox();
        return {x:box.x, y:box.y, w:box.width, h:box.height};
    })""")
    assert len(sizes) >= minimum
    for i, a in enumerate(sizes):
        assert a["w"] > 0 and a["h"] > 0
        for b in sizes[:i]:
            width = min(a["x"] + a["w"], b["x"] + b["w"]) - max(a["x"], b["x"])
            height = min(a["y"] + a["h"], b["y"] + b["h"]) - max(a["y"], b["y"])
            assert min(width, height) <= 0.05, "Dos rótulos se solapan"


@known_defect("H-19: 80 caracteres anchos desbordan la placa")
def test_wide_title_fits_plate(page):
    select_region(page, "colombia")
    enable_titles(page)
    page.locator("#plus").click()
    page.locator("#mapTitleInput").fill("W" * 80)
    expect(page.locator(TITLE)).to_contain_text("W" * 80)
    overflow = title_overflow(page)
    if overflow > 0.1:
        raise KnownBaselineFailure(f"Desborde horizontal o vertical de {overflow:.2f} unidades SVG")


@pytest.mark.parametrize(("name", "original", "corrected"), [
    ("Bogotá, D.C.", "Mapa de Bogotá, D.c.", "Mapa de Bogotá, D.C."),
    ("Norte de Santander", "Mapa de Norte De Santander", "Mapa de Norte de Santander"),
    ("Valle del Cauca", "Mapa de Valle Del Cauca", "Mapa de Valle del Cauca"),
    ("Archipiélago de San Andrés, Providencia y Santa Catalina",
     "Mapa de Archipiélago De San Andrés, Providencia Y Santa Catalina",
     "Mapa de Archipiélago de San Andrés, Providencia y Santa Catalina"),
])
@known_defect("H-11: capitalización automática del título departamental")
def test_department_title_capitalization(page, name, original, corrected):
    select_region(page, "department", name)
    enable_titles(page)
    title = " ".join(page.locator(f"{TITLE} text").all_text_contents())
    if title == original:
        raise KnownBaselineFailure(title)
    assert title == corrected


@known_defect("H-11: dos entidades se muestran como San Martín sin distinguirse")
def test_country_options_disambiguate_san_martin(page):
    select_region(page, "country", "Japón")
    names = page.locator("#regionSelect option").all_text_contents()
    matches = [name for name in names if "San Martín" in name]
    if matches == ["San Martín", "San Martín"]:
        raise KnownBaselineFailure("Las dos opciones tienen la misma etiqueta")
    assert len(matches) == 2 and len(set(matches)) == 2


@pytest.mark.parametrize(("scope", "name", "selector", "observed"), [
    ("world", None, "#labelLayer text", (5.4, 5.7)),
    ("colombia", None, '#sanAndresInsetLayer text', (4.6, 5.0)),
    ("country", "Israel y Palestina (región)", "#territorialLegend text", (5.3, 5.7)),
])
@known_defect("H-10: texto inferior al umbral provisional de 6 pt en Carta")
def test_printed_text_reaches_six_points(page, scope, name, selector, observed):
    select_region(page, scope, name)
    if scope == "country":
        page.locator("#territoryVersion").select_option("un")
    tab(page, "layers")
    page.locator("#showLabels").check()
    tab(page, "export-section")
    page.locator("#paper").select_option("letter")
    page.locator("#orientation").select_option("auto")
    page.locator("#sizeMode").select_option("fit")

    # Conversión de REVISION_CLAUDE_V2: unidades SVG × cm/unidad × 72/2,54.
    sizes = page.locator(selector).evaluate_all("""(texts, ptPerUnit) => {
        const map = document.querySelector('#map');
        const scale = transform => Math.hypot(transform.a, transform.b);
        return texts.filter(t => t.getBBox().width > 0).map(t =>
            parseFloat(getComputedStyle(t).fontSize) * scale(t.getCTM()) /
            scale(map.getCTM()) * ptPerUnit);
    }""", internals(page).print_points_per_unit())
    assert sizes and all(isfinite(size) and size > 0 for size in sizes)
    minimum = min(sizes)
    if observed[0] <= minimum <= observed[1]:
        raise KnownBaselineFailure(f"Mínimo medido: {minimum:.2f} pt")
    assert minimum >= 6, f"Mínimo {minimum:.2f} pt fuera del fallo ya documentado"
