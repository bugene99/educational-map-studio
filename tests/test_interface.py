"""Recorridos de interfaz con aserciones independientes y consola supervisada."""

import re

from playwright.sync_api import expect
import pytest

from support import KnownBaselineFailure, MutationAssertion, internals, known_defect, select_region, tab, view_box


def test_load_and_signature(page):
    expect(page).to_have_title(re.compile("Educational Map Studio"))
    expect(page.locator("html")).to_have_attribute("lang", "es")
    expect(page.locator("#scope")).to_have_value("world")
    expect(page.locator("#zoomLabel")).to_contain_text("Mundo")
    assert view_box(page) == (0, 0, 2000, 1000)
    assert page.locator("#landLayer path").count() > 0
    assert page.locator("#coastLayer path").count() > 0
    expect(page.locator("#authorFooter")).to_contain_text("Nicolás Rocha")
    expect(page.locator("#authorFooter")).to_contain_text("Hecho para el pensamiento crítico.")
    page.locator("#authorOpen").click()
    dialog = page.locator("#authorDialog")
    expect(dialog).to_be_visible()
    expect(dialog.locator("blockquote + p")).to_have_text("Paulo Freire")
    quote = dialog.locator("blockquote").inner_text()
    if "La lectura del mundo precede a la lectura de la palabra" not in " ".join(quote.split()):
        raise MutationAssertion(f"La cita de Freire cambió: {quote!r}")
    page.locator("#authorClose").click()
    expect(dialog).to_be_hidden()


@pytest.mark.parametrize(("scope", "name", "projection"), [
    ("continent", "Europa", "Robinson"),
    ("country", "Japón", "Robinson"),
    ("colombia", None, "Origen Nacional"),
    ("department", "Antioquia", "Origen Nacional"),
])
def test_select_region(page, scope, name, projection):
    before = view_box(page)
    select_region(page, scope, name)
    expect(page.locator("#zoomLabel")).to_contain_text(re.compile(name or "Colombia", re.I))
    expect(page.locator("#projectionInfo")).to_contain_text(projection)
    assert view_box(page) != before
    assert all(size > 0 for size in view_box(page)[2:])


def test_department_search_and_islands(page):
    select_region(page, "department", "Antioquia")
    assert page.locator("#regionSelect option").count() == 33
    page.locator("#regionSearch").fill("bogota")
    expect(page.locator("#regionSelect option")).to_have_text("BOGOTÁ, D.C.")
    expect(page.locator("#zoomLabel")).to_contain_text("BOGOTÁ")
    select_region(page, "colombia")
    islands = page.locator("#sanAndresInsetLayer text")
    expect(islands.first).to_be_attached()
    assert any("San Andrés" in text for text in islands.all_text_contents())
    assert any("Providencia" in text for text in islands.all_text_contents())
    before = view_box(page)
    page.locator("#showIslandInsets").uncheck()
    expect(islands).to_have_count(0)
    assert view_box(page) != before
    page.locator("#showIslandInsets").check()
    assert view_box(page) == pytest.approx(before)

    neighbors = page.locator("#showNeighbors")
    expect(neighbors).to_be_checked()
    neighbors.uncheck()
    expect(neighbors).not_to_be_checked()
    # Con aislamiento activo, los vecinos se recortan al contorno nacional.
    assert page.locator("#landLayer").get_attribute("clip-path") == "url(#regionClip)"
    page.locator("#isolate").uncheck()
    assert page.locator("#landLayer").get_attribute("clip-path") is None
    page.locator("#outlineRegion").check()
    expect(page.locator("#regionOutline")).to_be_visible()
    page.locator("#showDept").uncheck()
    expect(page.locator("#deptLayer")).to_be_hidden()


@known_defect("H-16: búsqueda sin coincidencias conserva el mapa sin aviso")
def test_empty_search_announces_no_matches(page):
    select_region(page, "department", "Bogotá, D.C.")
    previous = page.locator("#zoomLabel").inner_text()
    page.locator("#regionSearch").fill("zzzz-sin-coincidencias")
    expect(page.locator("#regionSelect option")).to_have_count(0)
    panel = page.locator("#area").inner_text()
    if not re.search(r"sin (resultados|coincidencias)|no (hay|se encontr)", panel, re.I):
        if page.locator("#zoomLabel").inner_text() == previous:
            raise KnownBaselineFailure("El selector está vacío y la vista anterior sigue sin aviso")
        pytest.fail("La búsqueda vacía tampoco anuncia un resultado")


@pytest.mark.parametrize(("style", "water"), [
    ("mono", "#ffffff"), ("political", "#ffffff"), ("blue", "#b2d9ee"), ("physical", "#c6e5f3"),
])
def test_presets(page, style, water):
    tab(page, "style")
    page.locator("#preset").select_option(style)
    expect(page.locator("#ocean")).to_have_attribute("fill", water)
    border = page.locator("#borderLayer")
    if style in {"blue", "political"}:
        expect(border).to_be_visible()
    else:
        expect(border).to_be_hidden()


def test_layers_and_width_guide(page):
    tab(page, "layers")
    for control, layer in (("showLand", "landLayer"), ("showCoast", "coastLayer"), ("showBorders", "borderLayer")):
        checkbox = page.locator(f"#{control}")
        group = page.locator(f"#{layer}")
        checkbox.uncheck()
        expect(group).to_be_hidden()
        checkbox.check()
        expect(group).to_be_visible()
    page.locator("#lineAdvanced summary").click()
    page.get_by_role("button", name="Recomendaciones de grosor de costas").click()
    expect(page.locator("#widthDialog")).to_be_visible()
    page.locator("#guideApply").click()
    expect(page.locator("#widthDialog")).to_be_hidden()
    expect(page.locator("#coastWidthNumber")).to_have_value("1.2")


def test_river_catalog_and_representations(page, pytestconfig):
    select_region(page, "colombia")
    tab(page, "water-section")
    for control, layer in (("showRivers", "embeddedRivers"), ("showLakes", "lakeLayer")):
        page.locator(f"#{control}").uncheck()
        expect(page.locator(f"#{layer}")).to_be_hidden()
        page.locator(f"#{control}").check()
        expect(page.locator(f"#{layer}")).to_be_visible()
    page.locator("#riverMode").select_option("one")
    catalog = page.locator("#riverCatalog")
    search = page.locator("#riverSearch")
    paths = page.locator("#catalogHighlight path")
    if pytestconfig.getoption("--baseline-v2"):
        assert_historical_river_representations(page, catalog, paths)
        return
    names = [
        "Elige un río", "Río Amazonas", "Río Atrato", "Río Caquetá", "Río Cauca",
        "Río Magdalena", "Río Meta", "Río Orinoco", "Río Putumayo", "Río Vaupés",
        "Río Bogotá",
    ]
    expect(catalog.locator("option")).to_have_text(names)
    search.fill("murindo")
    expect(catalog.locator("option")).to_have_text(["Elige un río"])
    search.fill("bogota")
    catalog.select_option(label="Río Bogotá")
    expect(paths).to_have_count(4)
    expect(page.locator("#catalogStatus")).to_contain_text("WaterwayMap")
    page.locator("#riverMode").select_option("highlight")
    expect(page.locator("#catalogHighlight")).to_have_attribute("stroke", "#c05a18")
    search.fill("magdalena")
    catalog.select_option(label="Río Magdalena")
    page.locator("#riverSourceOptions summary").click()
    representation = page.locator("#riverRepresentation")
    expect(representation.locator("option:not([hidden])")).to_have_text(["Escolar · trazados disponibles"])
    assert representation.locator("option[value=detail]").evaluate("option => option.hidden && option.disabled")
    representation.focus()
    representation.press("ArrowDown")
    expect(representation).to_have_value("school")
    notice = page.locator("#riverCoverageNote")
    expect(notice).to_be_visible()
    expect(notice).to_contain_text("Cobertura hidrográfica parcial: 10 ríos")
    expect(notice).to_contain_text("Partial river coverage: 10 rivers")
    expect(catalog.locator("option:checked")).to_have_text("Río Magdalena")
    expect(paths).to_have_count(2)
    expect(page.locator("#catalogStatus")).to_contain_text("Natural Earth")
    assert paths.evaluate_all("paths => paths.every(path => path.getAttribute('fill') === 'none')")
    school_paths = paths.evaluate_all("paths => paths.map(path => path.getAttribute('d'))")
    description = internals(page).svg_description()
    assert "CNMH" not in description
    assert "Natural Earth" in description
    assert "OpenStreetMap contributors (ODbL)" in description
    assert "Cobertura parcial: 10 ríos / Partial coverage: 10 rivers" in description
    assert "Modo seleccionado: school" in description
    select_region(page, "world")
    expect(page.locator("#embeddedRivers")).to_be_hidden()
    expect(page.locator("#riverLayer")).to_be_visible()
    select_region(page, "colombia")
    tab(page, "water-section")
    expect(paths).to_have_count(2)
    assert paths.evaluate_all("paths => paths.map(path => path.getAttribute('d'))") == school_paths
    page.locator("#riverMode").select_option("all")
    expect(page.locator("#catalogHighlight")).to_be_hidden()
    expect(page.locator("#embeddedRivers path[data-line-river]")).to_have_count(19)


def assert_historical_river_representations(page, catalog, paths):
    page.locator("#riverSearch").fill("bogota")
    catalog.select_option(label="Río Bogotá")
    expect(paths).to_have_count(4)
    expect(page.locator("#catalogStatus")).to_contain_text("WaterwayMap")
    page.locator("#riverMode").select_option("highlight")
    expect(page.locator("#catalogHighlight")).to_have_attribute("stroke", "#c05a18")
    page.locator("#riverSearch").fill("magdalena")
    catalog.select_option(label="Río Magdalena")
    page.locator("#riverSourceOptions summary").click()
    page.locator("#riverRepresentation").select_option("school")
    expect(paths).to_have_count(2)
    expect(page.locator("#catalogStatus")).to_contain_text("Natural Earth")
    school = paths.first.get_attribute("d")
    page.locator("#riverRepresentation").select_option("detail")
    expect(paths).to_have_count(2)
    assert paths.first.get_attribute("d") != school
    page.locator("#riverMode").select_option("all")
    expect(page.locator("#catalogHighlight")).to_be_hidden()


@pytest.mark.parametrize(("mode", "paths", "note"), [
    ("standard", 0, "Natural Earth"),
    ("un", 1, "Referencia ONU"),
    ("region", 2, "aproximación"),
])
def test_territorial_variants_and_sources(page, mode, paths, note):
    select_region(page, "country", "Israel y Palestina (región)")
    expect(page.locator("#territoryVersion")).to_be_visible()
    page.locator("#territoryVersion").select_option(mode)
    expect(page.locator("#territorialOverlay path")).to_have_count(paths)
    expect(page.locator("#territoryNote")).to_contain_text(note)
    page.locator("#territorySources").click()
    dialog = page.locator("#territoryDialog")
    expect(dialog).to_be_visible()
    expect(dialog.locator('a[href*="un.org"]')).to_be_visible()
    page.keyboard.press("Escape")
    expect(dialog).to_be_hidden()


@pytest.mark.parametrize("mobile", [False, True], ids=["raton", "tactil"])
def test_zoom_lock_pan_and_center(visit, mobile):
    page = visit(390, 844, mobile=True) if mobile else visit()
    press = (lambda name: page.locator(name).tap()) if mobile else (lambda name: page.locator(name).click())
    initial = view_box(page)
    press("#plus")
    zoomed = view_box(page)
    assert zoomed[2:] == pytest.approx(tuple(v * 0.75 for v in initial[2:]))
    press("#minus")
    assert view_box(page) == pytest.approx(initial)
    press("#plus")

    if mobile:
        session = page.context.new_cdp_session(page)

    def drag():
        box = page.locator("#map").bounding_box()
        assert box is not None
        x, y = box["x"] + box["width"] / 2, box["y"] + box["height"] / 2
        if mobile:
            session.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": x, "y": y}]})
            for dx in (12, 30, 50):
                session.send("Input.dispatchTouchEvent", {
                    "type": "touchMove", "touchPoints": [{"x": x + dx, "y": y + 10}],
                })
                page.wait_for_timeout(80)
            session.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
            # Dar tiempo a Chromium para completar el gesto antes del siguiente toque.
            page.wait_for_timeout(80)
        else:
            page.mouse.move(x, y)
            page.mouse.down()
            page.mouse.move(x + 50, y + 10, steps=5)
            page.mouse.up()

    drag()
    assert view_box(page) == pytest.approx(zoomed)
    press("#lockMap")
    expect(page.locator("#lockMap")).to_have_attribute("aria-pressed", "false")
    drag()
    assert view_box(page)[:2] != pytest.approx(zoomed[:2])
    assert view_box(page)[2:] == pytest.approx(zoomed[2:])
    press("#reset")
    assert view_box(page) == pytest.approx(initial)


@pytest.mark.parametrize(("width", "height"), [
    (320, 568), (360, 800), (390, 844), (768, 1024), (780, 900), (781, 900), (1024, 768), (1440, 900),
])
def test_responsive_controls(visit, width, height):
    page = visit(width, height, mobile=width <= 780)
    assert page.evaluate("document.documentElement.scrollWidth") == width
    expect(page.locator("#map")).to_be_visible()
    page.locator("#expandView").click()
    expect(page.locator("#expandView")).to_have_attribute("aria-pressed", "true")
    page.keyboard.press("Escape")
    expect(page.locator("#expandView")).to_have_attribute("aria-pressed", "false")
    if width == 320:
        expect(page.locator("#quickPNG")).to_be_hidden()
        tab(page, "export-section")
        expect(page.locator("#png")).to_be_visible()
        expect(page.locator("#png")).to_be_enabled()


def check_axe(page):
    results = page.evaluate("""async () => {
        const audit = await axe.run({runOnly: {type: 'tag',
          values: ['wcag2a','wcag2aa','wcag21a','wcag21aa','wcag22aa']}});
        return {violations: audit.violations.map(v => [v.id, v.nodes.map(n => n.target)]),
                passed: audit.passes.length};
    }""")
    assert results["passed"] > 0, "axe debe haber evaluado reglas"
    assert results["violations"] == []


def test_keyboard_and_accessibility(visit, axe_script):
    page = visit()
    page.add_script_tag(path=axe_script)
    assert page.evaluate("axe.version") == "4.10.3"
    start = page.locator("#tab-area")
    start.focus()
    page.keyboard.press("ArrowRight")
    expect(page.locator("#tab-style")).to_be_focused()
    page.keyboard.press("End")
    expect(page.locator("#tab-export-section")).to_be_focused()
    page.keyboard.press("Home")
    expect(start).to_be_focused()
    for name in ("area", "style", "layers", "water-section", "export-section"):
        tab(page, name)
        # Esperar la transición de color antes de medir el estado seleccionado.
        page.locator(f"#tab-{name}").evaluate(
            "el => Promise.all(el.getAnimations().map(animation => animation.finished))"
        )
        check_axe(page)

    mobile = visit(390, 844, mobile=True)
    mobile.add_script_tag(path=axe_script)
    mobile.locator("#quickPreview").tap()
    expect(mobile.locator("#printDialog")).to_be_visible()
    check_axe(mobile)
    mobile.keyboard.press("Escape")
    expect(mobile.locator("#quickPreview")).to_be_focused()
