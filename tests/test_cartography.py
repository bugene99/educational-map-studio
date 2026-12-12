"""Línea base numérica y geométrica, con referencias sin trazados redistribuidos."""

from itertools import combinations
import json
from math import atan2, degrees, hypot
from pathlib import Path

from pyproj import Proj, Transformer
from pyproj.enums import TransformDirection
import pytest
from shapely import Point, union_all
from shapely.geometry import shape
from shapely.ops import transform

from support import (KnownBaselineFailure, internals, known_defect, layer_differences, select_region, tab,
                     view_box)


def test_robinson_matches_proj_including_wrap_and_poles(page):
    # Puntos de auditar.py y una muestra a ambos lados del corte en −170°.
    points = [(10, 0), (-74.07, 4.71), (-81.7, 12.58), (160, 60), (-170, -25),
              (179, 0), (-179, 0), (100, 80), (-169.99, 22), (-170.01, 22),
              (0, -89), (0, 89), (10, 90), (25, -90), (30, 44.025)]
    actual = internals(page).project(points)
    robinson = Proj("+proj=robin +lon_0=10 +datum=WGS84")
    metres_per_unit = robinson(11, 0)[0] / 5.367284321
    for (lon, lat), (u, v) in zip(points, actual, strict=True):
        x, y = robinson(lon, lat)
        # Ambos extremos del meridiano de corte son equivalentes. La app lo
        # asigna al borde izquierdo y PROJ puede representarlo en el derecho.
        if lon == -170:
            x = -abs(x)
        want = (1000 + x / metres_per_unit, 500 - y / metres_per_unit)
        # La tabla interpola cada 0,05°. Cerca del polo varía la fórmula cúbica.
        assert (u, v) == pytest.approx(want, rel=0, abs=0.002), (lon, lat)
    assert actual[8][0] < 200 and actual[9][0] > 1800


def test_colombia_matches_epsg_9377(page):
    select_region(page, "colombia")
    points = [(-73, 4), (-74.07, 4.71), (-75.58, 6.25), (-81.7, 12.58),
              (-66.87, 6.19), (-69.94, -4.21)]
    actual = internals(page).project(points)
    local = Transformer.from_crs(4326, 9377, always_xy=True)
    origin_x, origin_y = local.transform(-73, 4)
    for (lon, lat), (u, v) in zip(points, actual, strict=True):
        x, y = local.transform(lon, lat)
        error = hypot((u - 550) / 0.00005 - (x - origin_x), (480 - v) / 0.00005 - (y - origin_y))
        assert error <= 0.1, f"Error de proyección de {error:.3f} m en {(lon, lat)}"


def test_colombia_compass_checks_inverse_projection_indirectly(page):
    select_region(page, "colombia")
    tab(page, "style")
    page.locator("#showCompass").check()
    x, y, width, height = view_box(page)
    reference = Transformer.from_crs(4326, 9377, always_xy=True)
    false_east, false_north = reference.transform(-73, 4)
    east = false_east + (x + width / 2 - 550) / 0.00005
    north = false_north + (480 - y - height / 2) / 0.00005
    lon, lat = reference.transform(east, north, direction=TransformDirection.INVERSE)
    next_east, next_north = reference.transform(lon, lat + 0.01)
    want = degrees(atan2(next_east - east, next_north - north))
    compass = page.locator('#mapDecorations [aria-label^="Rosa de los vientos"] g[transform]').first
    rotation = compass.get_attribute("transform")
    assert rotation and rotation.startswith("rotate(")
    assert float(rotation.removeprefix("rotate(").split()[0]) == pytest.approx(want, abs=0.01)


def test_colombia_department_topology(page):
    # Estado interno mínimo necesario para comprobar topología con GEOS.
    departments, national = internals(page).geometries()
    regions = [shape(geometry) for geometry in departments]
    outline = shape(national)
    assert len(regions) == 33
    assert all(region.is_valid and not region.is_empty for region in regions)
    assert outline.is_valid and not outline.is_empty
    coverage = union_all(regions)
    assert coverage.geom_type in {"Polygon", "MultiPolygon"}
    polygons = coverage.geoms if coverage.geom_type == "MultiPolygon" else [coverage]
    assert all(not polygon.interiors for polygon in polygons), "Huecos en la unión departamental"

    local = Transformer.from_crs(4326, 9377, always_xy=True)
    projected = [transform(local.transform, region) for region in regions]
    assert all(a.intersection(b).area < 10_000 for a, b in combinations(projected, 2))
    assert transform(local.transform, coverage.symmetric_difference(outline)).area < 10_000


@pytest.mark.parametrize(("name", "point", "known_distance"), [
    ("San Andrés", (-81.722, 12.530), None),
    ("Providencia", (-81.366, 13.346), None),
    pytest.param("Malpelo", (-81.607, 3.997), (3.39, 3.41), marks=known_defect(
        "§7.2.8, pendiente de decisión cartográfica: el contorno nacional v2.0 no cubre el punto de control "
        "de Malpelo; si debe cubrirlo lo decide Nicolás, no esta prueba"
    )),
    pytest.param("Gorgona", (-78.181, 2.969), (0.28, 0.30), marks=known_defect(
        "§7.2.8, pendiente de decisión cartográfica: el contorno nacional v2.0 no cubre el punto de control "
        "de Gorgona; si debe cubrirlo lo decide Nicolás, no esta prueba"
    )),
], ids=["san-andres", "providencia", "malpelo", "gorgona"])
def test_island_control_points(page, name, point, known_distance):
    # Coordenadas de control redondeadas en WGS 84; la distancia se usa solo para reconocer el
    # síntoma observado en v2.0, no como distancia métrica. Es cobertura geométrica del contorno
    # embebido: no afirma soberanía ni afecta la decisión sobre estas islas.
    outline = shape(internals(page).national())
    island = Point(point)
    distance = outline.distance(island)
    if known_distance and known_distance[0] <= distance <= known_distance[1]:
        raise KnownBaselineFailure(f"{name}: el contorno queda a {distance:.3f} grados del punto")
    assert outline.covers(island), name


def test_v2_de_facto_control_points(page):
    # Clasificación observada en v2.0 (H-01). No expresa soberanía ni un criterio ONU.
    points = [
        (34.1, 44.95, "RUS"), (35.75, 33.0, "ISR"), (35.235, 31.78, "ISR"),
        (35.2, 31.9, "PSX"), (34.45, 31.5, "PSX"), (74.8, 34.08, "IND"),
        (74.3, 35.9, "PAK"), (79.5, 35.3, "CHN"), (-13.2, 27.15, "MAR"),
        (-57.85, -51.7, "FLK"), (-59.5, 6, "GUY"), (121.56, 25.03, "TWN"),
        (21.16, 42.66, "KOS"), (33.32, 35.33, "CYN"), (41.02, 43.0, "GEO"),
        (44.06, 9.56, "SOL"), (147.9, 45, "RUS"), (37.8, 48, "UKR"),
        (35.14, 47.84, "UKR"), (-81.7, 12.55, "COL"), (-11.66, 26.74, "MAR"),
        (-15.93, 23.7, None),
    ]
    hits = internals(page).country_hits([point[:2] for point in points])
    for (lon, lat, code), actual in zip(points, hits, strict=True):
        assert actual == ([code] if code else []), (lon, lat)


def test_serranilla_and_bajo_nuevo_polygons_and_names(page):
    # RT1-08 / T-02 del PR #12. Es cobertura geométrica de los polígonos de Natural Earth tal como
    # están embebidos en v2.0 (de facto); no afirma soberanía ni redefine el criterio territorial.
    # Cada punto cae dentro de su polígono diminuto. El polígono «Isla Serranilla» está sobre las
    # coordenadas publicadas de Bajo Nuevo (15°53′N 78°38′W) y el llamado «Bajo Nuevo» a ~17 km de
    # las de Serranilla (15°50′N 79°50′W): según la revisión territorial, los nombres parecen
    # intercambiados. Esta prueba fija la situación observada, no la corrige.
    # Si T3 corrige datos o nombres, esta prueba debe fallar y revisarse con la decisión territorial.
    internal = internals(page)
    assert internal.country_names(["SER", "BJN"]) == ["Isla Serranilla", "Bajo Nuevo"]
    assert internal.country_hits([(-78.638, 15.8645), (-79.988, 15.795)]) == [["SER"], ["BJN"]]
    # El punto que antes se etiquetaba «Bajo Nuevo» queda a ~1,6 km del polígono y no lo toca.
    assert internal.country_hits([(-78.64, 15.88)]) == [[]]


REGIONAL_SCENARIOS = [
    ("mundo", "world", None, None, None),
    ("europa", "continent", "Europa", None, None),
    ("africa", "continent", "África", None, None),
    ("eeuu", "country", "Estados Unidos", None, None),
    ("rusia", "country", "Rusia", None, None),
    ("fiyi", "country", "Fiyi", None, None),
    ("japon", "country", "Japón", None, None),
    ("francia", "country", "Francia", None, None),
    ("colombia", "colombia", None, None, None),
    ("antioquia", "department", "Antioquia", None, None),
    ("bogota", "department", "Bogotá, D.C.", None, None),
    ("san-andres", "department", "Archipiélago de San Andrés, Providencia y Santa Catalina", None, None),
    ("territorial-estandar", "country", "Israel y Palestina (región)", "standard", None),
    ("territorial-onu", "country", "Israel y Palestina (región)", "un", None),
    ("territorial-historica", "country", "Israel y Palestina (región)", "region", None),
    *((f"estilo-{style}", "world", None, None, style) for style in ("political", "blue", "physical")),
    ("colombia-fisico", "colombia", None, None, "physical"),
    # Sustituye a «estilo-mono», que era idéntico a «mundo» (el estilo inicial es mono).
    ("colombia-azul", "colombia", None, None, "blue"),
]


def read_svg_reference(config):
    path = Path(__file__).with_name("svg-baseline.json")
    reference = json.loads(path.read_text(encoding="utf-8"))
    if not config.getoption("--baseline-v2"):
        overlay_path = path.with_name("svg-after-cnmh.json")
        overlay = json.loads(overlay_path.read_text(encoding="utf-8"))
        changed = overlay["states"].keys()
        assert changed and changed == overlay["layers"].keys() and changed <= reference["states"].keys()
        for section in ("states", "layers"):
            reference[section].update(overlay[section])
    return reference


@pytest.fixture(scope="session")
def svg_baselines(request):
    reference = Path(__file__).with_name("svg-baseline.json")
    target = request.config.getoption("--record-svg")
    if target is None:
        yield read_svg_reference(request.config), False
        return

    if target.resolve().is_relative_to(reference.parents[1]):
        pytest.fail("--record-svg requiere una ruta fuera del repositorio")
    recorded = {"states": {}, "layers": {}}
    yield recorded, True
    assert len(recorded["states"]) == len(REGIONAL_SCENARIOS), (
        "Para grabar huellas, ejecuta todos los escenarios SVG"
    )
    target.write_text(json.dumps(recorded, ensure_ascii=False, sort_keys=True, indent=1) + "\n")


@pytest.mark.parametrize(("name", "scope", "label", "territory", "style"),
                         REGIONAL_SCENARIOS, ids=[case[0] for case in REGIONAL_SCENARIOS])
def test_serialized_svg_reference(page, svg_baselines, name, scope, label, territory, style):
    select_region(page, scope, label)
    if territory:
        page.locator("#territoryVersion").select_option(territory)
    if style:
        tab(page, "style")
        page.locator("#preset").select_option(style)
    initial = view_box(page)
    report = internals(page).svg("19cm", "19cm")
    actual = {"bytes": report["bytes"], "sha256": report["sha256"]}
    assert actual["bytes"] > 0 and len(actual["sha256"]) == 64
    assert view_box(page) == pytest.approx(initial)
    reference, recording = svg_baselines
    if recording:
        reference["states"][name] = actual
        reference["layers"][name] = report["layers"]
        return
    if actual != reference["states"][name]:
        # Diagnóstico semántico: indica qué capas cambiaron sin volcar geometrías.
        changed = layer_differences(reference["layers"][name], report["layers"])
        detail = {layer: (reference["layers"][name].get(layer), report["layers"].get(layer))
                  for layer in changed}
        names = changed or "ninguna del resumen (¿atributos raíz, <desc> o título?)"
        pytest.fail(f"Cambió el SVG serializado del escenario {name}; capas afectadas: {names}. Detalle: {detail}")


def test_svg_reference_states_are_distinct(pytestconfig):
    # RT1-04: 20 estados SVG realmente distintos; un duplicado delata una referencia redundante.
    reference = read_svg_reference(pytestconfig)
    states = reference["states"]
    assert states.keys() == reference["layers"].keys()
    assert set(states) == {case[0] for case in REGIONAL_SCENARIOS}
    assert len(states) == 20
    assert len({state["sha256"] for state in states.values()}) == 20


def test_svg_layer_diagnostic_localizes_a_single_layer_change(page):
    # RT1-04: un cambio inducido en una sola capa debe nombrarla en el informe.
    internal = internals(page)
    before = internal.svg("19cm", "19cm")
    page.evaluate("document.querySelector('#coastLayer').setAttribute('stroke-width', '3.7')")
    after = internal.svg("19cm", "19cm")
    assert before["sha256"] != after["sha256"]
    assert layer_differences(before["layers"], after["layers"]) == ["coastLayer"]
