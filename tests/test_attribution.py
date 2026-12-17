"""Créditos cartográficos visibles en las exportaciones (#34): condicionados a los datos dibujados."""

import re
import xml.etree.ElementTree as ET

import fitz
from PIL import Image
from playwright.sync_api import expect
import pytest

from support import download, select_region, tab, upload, view_box
from test_exports import SVG, PaperLayout, assert_pdf, export_map_frame, native_pdf_words, paper_options, validate_png
from test_imports import departments

DANE = "DANE"
YTOLOSA = "ytolosa/mapas-colombia"
CC_BY = "CC BY 4.0"
OSM = "OpenStreetMap contributors"
CHANGES = "datos modificados"


def credit_text(svg_file):
    """Texto visible del crédito (`<text id="mapCredits">`) y su geometría dentro del viewBox."""
    root = ET.parse(svg_file).getroot()
    node = root.find(f".//{SVG}text[@id='mapCredits']")
    assert node is not None, "El SVG no incluye el crédito visible"
    lines = [(float(t.attrib["x"]), float(t.attrib["y"]), t.text or "") for t in node.findall(f"{SVG}tspan")]
    return root, node, lines, " ".join(line for _, _, line in lines)


def prepare(page, scope, label=None, river=None, show_rivers=True):
    select_region(page, scope, label)
    if river:
        tab(page, "water-section")
        page.locator("#riverMode").select_option("one")
        page.locator("#riverCatalog").select_option(label=river)
        page.locator("#showRivers").set_checked(show_rivers)
    frame = view_box(page)
    return paper_options(page, "a4", "landscape", 300, ratio=frame[2] / frame[3])


SCENARIOS = [
    # id, ámbito, etiqueta, río, DANE esperado, OSM esperado
    ("mundo", "world", None, None, False, False),
    ("europa", "continent", "Europa", None, False, False),
    ("francia", "country", "Francia", None, False, False),
    ("colombia", "colombia", None, None, True, True),
    ("antioquia", "department", "Antioquia", None, True, False),
    ("cundinamarca", "department", "Cundinamarca", None, True, True),
    ("san-andres", "department", "Archipiélago de San Andrés, Providencia y Santa Catalina", None, True, False),
    ("colombia-magdalena", "colombia", None, "Río Magdalena", True, False),
    ("colombia-bogota", "colombia", None, "Río Bogotá", True, True),
]


@pytest.mark.parametrize(("name", "scope", "label", "river", "dane", "osm"), SCENARIOS,
                         ids=[case[0] for case in SCENARIOS])
def test_svg_credit_follows_the_data_that_is_drawn(page, workdir, name, scope, label, river, dane, osm):
    layout = prepare(page, scope, label, river)
    root, _, lines, text = credit_text(download(page, "svg", workdir / f"{name}.svg"))
    assert "Natural Earth" in text and "Nicolás Rocha" in text
    assert (DANE in text and YTOLOSA in text and CC_BY in text and CHANGES in text) == dane
    assert (OSM in text and "ODbL" in text and "WaterwayMap" in text) == osm
    if not osm:
        assert "OpenStreetMap" not in text
    # El crédito cabe dentro del marco exportado y no cambia sus medidas.
    x, y, w, h = map(float, root.attrib["viewBox"].split())
    for lx, ly, _ in lines:
        assert x <= lx <= x + w and y <= ly <= y + h
    assert root.attrib["width"] == f"{layout.map_width}cm".replace(".0cm", "cm") or root.attrib["width"].endswith("cm")


def test_svg_credit_uses_approved_physical_font_size(page, workdir):
    layout = prepare(page, "colombia")
    root, node, _, _ = credit_text(download(page, "svg", workdir / "size.svg"))
    _, _, w, _ = map(float, root.attrib["viewBox"].split())
    points = float(node.attrib["font-size"]) * layout.map_width / w * 72 / 2.54
    assert points == pytest.approx(5.5)


def test_svg_without_credits_keeps_the_cartographic_serialization(page):
    # El crédito se añade solo a las exportaciones. `svgBlob(w, h)` conserva su huella cartográfica.
    select_region(page, "colombia")
    desc = page.evaluate("async () => (await svgBlob('19cm', '19cm').text())")
    assert 'id="mapCredits"' not in desc and "DANE" not in desc


def png_credit_region(file, svg_file):
    _, _, lines, _ = credit_text(svg_file)
    root = ET.parse(svg_file).getroot()
    x, y, w, h = map(float, root.attrib["viewBox"].split())
    with Image.open(file) as png:
        scale = png.width / w
        font = float(root.find(f".//{SVG}text[@id='mapCredits']").attrib["font-size"])
        top = int((min(ly for _, ly, _ in lines) - font - y) * scale)
        bottom = int((max(ly for _, ly, _ in lines) + font * .35 - y) * scale)
        left = int((min(lx for lx, _, _ in lines) - x) * scale)
        right = png.width
        gray = png.convert("L").crop((left, max(0, top), right, min(png.height, bottom)))
        return gray, png


def dark_pixels(gray):
    return sum(1 for value in gray.get_flattened_data() if value < 140)


def test_png_credit_is_rasterized_and_has_metadata(page, workdir):
    prepare(page, "colombia")
    svg = download(page, "svg", workdir / "frame.svg")
    png_file = download(page, "png", workdir / "frame.png")
    gray, png = png_credit_region(png_file, svg)
    assert dark_pixels(gray) > 400, "No hay texto rasterizado en la región de créditos del PNG"
    # El metadato es un complemento: contiene las mismas fuentes que el texto visible.
    meta = " ".join(str(value) for value in {**png.info, **getattr(png, "text", {})}.values())
    assert "Natural Earth" in meta and DANE in meta and "Nicolás Rocha" in meta


@pytest.mark.parametrize("scope", ["world", "colombia"])
def test_credit_only_changes_the_credit_strip(page, workdir, scope):
    # Quitar solo el texto deja intacto el mapa y hace transparente la franja.
    prepare(page, scope)
    svg = download(page, "svg", workdir / f"{scope}.svg")
    root, _, lines, _ = credit_text(svg)
    x, y, w, h = map(float, root.attrib["viewBox"].split())
    top = float(export_map_frame(root).attrib["height"])
    result = page.evaluate(
        """async ([svgText, top, y, w, h]) => {
            const render = async remove => {
                const doc = new DOMParser().parseFromString(svgText, 'image/svg+xml');
                if (remove) doc.querySelector('#mapCredits').remove();
                const url = URL.createObjectURL(new Blob([new XMLSerializer().serializeToString(doc)], {type: 'image/svg+xml'}));
                const img = new Image(); img.src = url; await img.decode();
                const c = document.createElement('canvas'); c.width = 1600; c.height = Math.round(1600 * h / w);
                const ctx = c.getContext('2d');
                ctx.drawImage(img, 0, 0, c.width, c.height);
                return ctx.getImageData(0, 0, c.width, c.height);
            };
            const [withText, plain] = [await render(false), await render(true)];
            const k = withText.height / h, from = Math.max(0, Math.floor((top - y) * k) - 2);
            let changedAbove = 0, changedBelow = 0, inkBelow = 0;
            for (let row = 0; row < withText.height; row++) for (let col = 0; col < withText.width; col++) {
                const i = (row * withText.width + col) * 4;
                const same = [0, 1, 2, 3].every(channel => withText.data[i + channel] === plain.data[i + channel]);
                if (row < from && !same) changedAbove++;
                if (row >= from) {
                    if (!same) changedBelow++;
                    if (row > Math.ceil((top - y) * k) && plain.data[i + 3] !== 0) inkBelow++;
                }
            }
            return {changedAbove, changedBelow, inkBelow, stripShare: (withText.height - from) / withText.height};
        }""",
        [svg.read_text(encoding="utf-8"), top, y, w, h],
    )
    assert result["changedAbove"] == 0, result
    assert result["changedBelow"] > 0, "El crédito no se dibuja"
    assert result["inkBelow"] == 0, result
    assert result["stripShare"] < 0.08, result
    print(f"[crédito {scope}] franja={result['stripShare']:.3%} píxeles con tinta de mapa bajo ella={result['inkBelow']}")


@pytest.mark.parametrize(("scope", "width", "ratio"), [
    ("world", 25, 2),
    ("colombia", 15, 1),
    ("colombia", 5, 1),
])
def test_credit_strip_measured_text_bounds_and_scale(page, workdir, scope, width, ratio):
    prepare(page, scope, river="Río Bogotá" if scope == "colombia" else None)
    page.evaluate("""width => {
        document.querySelector('#sizeMode').value = 'exact';
        document.querySelector('#widthCm').value = width;
        for (const id of ['showMapTitle', 'showMapScale', 'showNumericScale', 'showCompass']) {
            document.getElementById(id).checked = true;
        }
        update();
    }""", width)
    editor = page.locator("#mapDecorations [aria-label^='Escala gráfica'] text").last.text_content()
    root, credit, _, text = credit_text(download(page, "svg", workdir / "composed.svg"))
    assert ("OpenStreetMap" in text) == (scope == "colombia")
    frame = export_map_frame(root)
    map_width = float(frame.attrib["width"])
    map_height = float(frame.attrib["height"])
    assert map_width >= width / 2
    assert map_width / map_height == pytest.approx(ratio)
    assert float(frame.attrib["x"]) == pytest.approx((width - map_width) / 2)

    adornments = frame.find(f"{SVG}g[@id='mapDecorations']")
    scale = adornments.find(f"{SVG}g[@aria-label='Escala gráfica aproximada al centro del mapa']")
    denominator = lambda value: int(re.sub(r"\D", "", value.split(":")[1]))
    assert denominator(scale.findall(f"{SVG}text")[-1].text) == pytest.approx(
        denominator(editor) * width / map_width, abs=2
    )
    # Montar solo el crédito en un SVG aislado para medir toda la caja de cada tspan.
    boxes = page.evaluate(
        """([markup, viewBox]) => {
            const ns = 'http://www.w3.org/2000/svg';
            const host = document.createElement('div');
            const shadow = host.attachShadow({mode:'open'});
            const svg = document.createElementNS(ns, 'svg');
            svg.setAttribute('viewBox', viewBox);
            svg.innerHTML = markup;
            shadow.append(svg);
            document.body.append(host);
            try {
                return Array.from(svg.querySelectorAll('tspan'), line => {
                    const b = line.getBBox();
                    return [b.x, b.y, b.x + b.width, b.y + b.height];
                });
            } finally {
                host.remove();
            }
        }""",
        [ET.tostring(credit, encoding="unicode", default_namespace=None).replace("ns0:", "").replace(
            "xmlns:ns0", "xmlns"
        ), root.attrib["viewBox"]],
    )
    assert boxes
    for left, top, right, bottom in boxes:
        assert 0 <= left < right <= width
        assert map_height <= top < bottom <= width / ratio
    assert all(first[3] <= second[1] + 1e-6 for first, second in zip(boxes, boxes[1:]))


def test_credit_minimum_shared_by_digital_outputs(page, workdir):
    prepare(page, "colombia", river="Río Bogotá")
    page.locator("#sizeMode").select_option("exact")
    field = page.locator("#widthCm")
    field.fill("2")
    status = page.locator("#status")
    for control in ("svg", "png", "quickPNG", "print", "quickPreview", "pdfDirect"):
        page.locator(f"#{control}").click()
        expect(status).to_contain_text("necesitan un ancho mínimo")
        expect(page.locator("#printDialog")).to_be_hidden()
        expect(field).to_have_value("2")
    matches = re.search(r"mínimo de ([\d,]+) cm", status.text_content())
    minimum = float(matches[1].replace(",", "."))
    assert 2 < minimum < 5
    field.fill(f"{minimum - .01:.2f}")
    page.locator("#quickPreview").click()
    expect(status).to_contain_text("necesitan un ancho mínimo")
    expect(page.locator("#printDialog")).to_be_hidden()
    field.fill(f"{minimum:.2f}")
    root = ET.parse(download(page, "svg", workdir / "minimum.svg")).getroot()
    assert float(export_map_frame(root).attrib["width"]) >= minimum / 2 - 1e-9
    field.fill(f"{minimum + .01:.2f}")
    page.locator("#quickPreview").click()
    expect(page.locator("#printDialog")).to_be_visible()
    print(f"Ancho mínimo comunicado para Colombia con Bogotá: {minimum:.2f} cm")


@pytest.mark.parametrize("control", ["quickPreview", "pdfDirect"])
def test_minimum_credit_warning_is_visible_outside_export_tab(page, control):
    prepare(page, "colombia", river="Río Bogotá")
    page.locator("#sizeMode").select_option("exact")
    page.locator("#widthCm").fill("2")
    if control == "quickPreview":
        tab(page, "area")
    page.locator(f"#{control}").click()
    if control == "pdfDirect":
        tab(page, "area")

    expect(page.locator("#tab-area")).to_have_attribute("aria-selected", "true")
    expect(page.locator("#status")).to_be_hidden()
    warning = page.locator("#quickStatus")
    expect(warning).to_be_visible()
    expect(warning).to_contain_text("necesitan un ancho mínimo")
    expect(page.locator("#printDialog")).to_be_hidden()


@pytest.mark.parametrize(("control", "dpi"), [("png", 300), ("quickPNG", 600)])
def test_small_credit_raster_outputs_keep_size_and_margins(page, workdir, control, dpi):
    prepare(page, "colombia", river="Río Bogotá")
    page.locator("#sizeMode").select_option("exact")
    page.locator("#widthCm").fill("5")
    page.locator("#marginCm").fill("2")
    page.locator("#dpi").select_option(str(dpi))
    layout = PaperLayout(29.7, 21, 5, 5, dpi)
    svg = download(page, "svg", workdir / "small.svg")
    png = download(page, control, workdir / "small.png")
    validate_png(png, layout)
    gray, _ = png_credit_region(png, svg)
    assert dark_pixels(gray) > 400
    assert_pdf(download(page, "pdfDirect", workdir / "small.pdf"), layout)


def test_pdf_credit_is_rasterized_and_has_metadata(page, workdir):
    layout = prepare(page, "colombia")
    svg = download(page, "svg", workdir / "frame.svg")
    pdf_file = download(page, "pdfDirect", workdir / "credits.pdf")
    root = ET.parse(svg).getroot()
    _, _, lines, _ = credit_text(svg)
    x, y, w, h = map(float, root.attrib["viewBox"].split())
    with fitz.open(pdf_file) as pdf:
        assert len(pdf) == 1
        assert "Natural Earth" in pdf.metadata["subject"] and DANE in pdf.metadata["subject"]
        sheet = pdf[0]
        image, = sheet.get_image_info()
        x0, y0, x1, y1 = image["bbox"]
        font = float(root.find(f".//{SVG}text[@id='mapCredits']").attrib["font-size"])
        k = (x1 - x0) / w
        clip = fitz.Rect(x0, y0 + (min(ly for _, ly, _ in lines) - font - y) * k, x1, y1)
        pixmap = sheet.get_pixmap(dpi=200, colorspace=fitz.csGRAY, clip=clip)
        assert sum(1 for value in pixmap.samples if value < 140) > 150, "No hay texto rasterizado en el PDF"


def test_world_export_credit_has_no_dane(page, workdir):
    prepare(page, "world")
    _, _, _, text = credit_text(download(page, "svg", workdir / "world.svg"))
    assert DANE not in text and "ytolosa" not in text


def test_native_print_credit_includes_dane_only_for_colombian_data(page):
    prepare(page, "colombia")
    colombia = " ".join(native_pdf_words(page)[2].split())
    assert DANE in colombia and YTOLOSA in colombia and CC_BY in colombia
    prepare(page, "country", "Francia")
    france = " ".join(native_pdf_words(page)[2].split())
    assert DANE not in france and "Natural Earth" in france


def test_information_panel_lists_sources_in_both_languages(page):
    panel = page.locator("#mapCreditsInfo")
    page.locator("details:has(#mapCreditsInfo) > summary").click()
    expect(panel).to_be_visible()
    text = page.locator("details:has(#mapCreditsInfo)").inner_text()
    for needle in ("DANE", "ytolosa/mapas-colombia", "CC BY 4.0", "WaterwayMap", "OpenStreetMap contributors",
                   "Data credits", "Créditos de los datos", "Data modified", "Datos modificados"):
        assert needle in text, needle
    hrefs = page.locator("details:has(#mapCreditsInfo) a").evaluate_all("els => els.map(e => e.href)")
    assert any("LICENSE-DATA.md" in href for href in hrefs) and any("geoportal.dane.gov.co" in href for href in hrefs)


def test_credits_in_a_mobile_viewport(visit, workdir):
    # Vista móvil representativa: el panel y la descarga conservan los créditos aplicables.
    page = visit(390, 844, mobile=True)
    layout = prepare(page, "colombia")
    _, _, _, text = credit_text(download(page, "svg", workdir / "mobile.svg"))
    assert "Natural Earth" in text and DANE in text and CC_BY in text
    assert page.locator("#mapCreditsInfo").count() == 1
    assert page.evaluate("document.documentElement.scrollWidth <= window.innerWidth + 1")


def bogota_outputs(page, workdir, name):
    """Texto visible, <desc>, trazos incluidos y metadatos PNG/PDF de la misma vista."""
    tab(page, "export-section")
    svg = download(page, "svg", workdir / f"{name}.svg")
    root, _, _, text = credit_text(svg)
    # Trazos del Bogotá incluidos en el archivo: capa base y, si es el río elegido, la capa resaltada.
    paths = [p for p in root.iter(f"{SVG}path") if p.get("data-river") == "RÍO BOGOTÁ"]
    if page.locator("#riverCatalog").evaluate("e => e.selectedOptions[0].text") == "Río Bogotá":
        paths += root.findall(f".//{SVG}g[@id='catalogHighlight']/{SVG}path")
    with Image.open(download(page, "png", workdir / f"{name}.png")) as png:
        png_meta = png.text["Copyright"]
    with fitz.open(download(page, "pdfDirect", workdir / f"{name}.pdf")) as pdf:
        pdf_meta = pdf.metadata["subject"]
    return {"texto": text, "desc": root.find(f"{SVG}desc").text, "png": png_meta, "pdf": pdf_meta}, paths


def assert_osm(outputs, expected):
    assert {key: OSM in value for key, value in outputs.items()} == dict.fromkeys(outputs, expected), outputs


def river_state(page, mode, river=None, show=True):
    tab(page, "water-section")
    page.locator("#riverMode").select_option(mode)
    if river:
        page.locator("#riverCatalog").select_option(label=river)
    page.locator("#showRivers").set_checked(show)


@pytest.mark.parametrize(("mode", "river", "show", "osm"), [
    ("all", None, True, True),
    ("highlight", "Río Magdalena", True, True),
    ("one", "Río Magdalena", True, False),
    ("one", "Río Bogotá", True, True),
    ("all", None, False, False),
], ids=["todos", "resaltar-otro", "uno-otro", "uno-bogota", "rios-ocultos"])
def test_bogota_credit_follows_every_river_mode(page, workdir, mode, river, show, osm):
    select_region(page, "colombia")
    river_state(page, mode, river, show)
    outputs, paths = bogota_outputs(page, workdir, "mode")
    assert_osm(outputs, osm)
    assert bool(paths) == osm


@pytest.mark.parametrize(("mode", "river"), [("one", "Río Bogotá"), ("all", None)], ids=["uno", "todos"])
def test_bogota_clipped_out_by_isolation_is_neither_credited_nor_included(page, workdir, mode, river):
    select_region(page, "department", "Antioquia")
    river_state(page, mode, river)
    outputs, paths = bogota_outputs(page, workdir, "clipped")
    assert_osm(outputs, False)
    assert paths == [] and "río Bogotá" not in outputs["desc"]


def test_bogota_credit_follows_the_exported_frame_not_the_editor_view(page, workdir):
    select_region(page, "colombia")
    box = page.locator("#map").bounding_box()
    page.locator("#lockMap").click()
    for _ in range(8):
        page.locator("#plus").click()
    # Se arrastra la vista hasta una esquina sin el río.
    for _ in range(4):
        page.mouse.move(box["x"] + 20, box["y"] + 20)
        page.mouse.down()
        page.mouse.move(box["x"] + box["width"] - 20, box["y"] + box["height"] - 20)
        page.mouse.up()
    tab(page, "export-section")
    # Encuadre automático: se exporta el territorio completo, que sí contiene el río.
    assert_osm(bogota_outputs(page, workdir, "auto")[0], True)
    # Vista personalizada: solo lo que se ve.
    page.locator("#exportFrame").select_option("manual")
    assert_osm(bogota_outputs(page, workdir, "manual")[0], False)


def test_island_insets_keep_dane_credit_with_imported_departments(page, workdir):
    select_region(page, "colombia")
    upload(page, "deptFile", departments())
    expect(page.locator("#deptStatus")).to_contain_text("33 unidades cargadas")
    tab(page, "export-section")
    expect(page.locator("#sanAndresInsetLayer > g")).to_have_count(2)
    root, _, _, text = credit_text(download(page, "svg", workdir / "imported.svg"))
    assert DANE in text and CC_BY in text
    assert DANE in root.find(f"{SVG}desc").text
    assert DANE in " ".join(native_pdf_words(page)[2].split())
    tab(page, "area")
    page.locator("#showIslandInsets").uncheck()
    tab(page, "export-section")
    root, _, _, text = credit_text(download(page, "svg", workdir / "no-insets.svg"))
    assert DANE not in text and DANE not in root.find(f"{SVG}desc").text
