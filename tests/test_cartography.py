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

from support import KnownBaselineFailure, known_defect, select_region, tab, view_box


def test_robinson_matches_proj_including_wrap_and_poles(page):
    # Puntos de auditar.py y una muestra a ambos lados del corte en −170°.
    points = [(10, 0), (-74.07, 4.71), (-81.7, 12.58), (160, 60), (-170, -25),
              (179, 0), (-179, 0), (100, 80), (-169.99, 22), (-170.01, 22),
              (0, -89), (0, 89), (10, 90), (25, -90), (30, 44.025)]
    actual = page.evaluate("(points) => points.map(([lon, lat]) => project(lon, lat))", points)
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
    actual = page.evaluate("(points) => points.map(([lon, lat]) => project(lon, lat))", points)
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
    departments, national = page.evaluate(
        "() => [embeddedDepartments.features.map(feature => feature.geometry), embeddedNational]"
    )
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
        "§7.2.8: el contorno nacional v2.0 queda lejos del punto de control de Malpelo"
    )),
    pytest.param("Gorgona", (-78.181, 2.969), (0.28, 0.30), marks=known_defect(
        "§7.2.8: el contorno nacional v2.0 queda lejos del punto de control de Gorgona"
    )),
], ids=["san-andres", "providencia", "malpelo", "gorgona"])
def test_island_control_points(page, name, point, known_distance):
    # Coordenadas de control redondeadas en WGS 84; la distancia se usa solo
    # para reconocer el síntoma baseline, no como distancia métrica.
    outline = shape(page.evaluate("embeddedNational"))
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
        (-15.93, 23.7, None), (-78.64, 15.88, None),
    ]
    hits = page.evaluate("""points => {
        const path = document.createElementNS('http://www.w3.org/2000/svg', 'path');
        path.style.opacity = '0';
        path.setAttribute('fill-rule', 'evenodd');
        document.querySelector('#map').append(path);
        try {
            return points.map(([lon, lat]) => {
                const point = new DOMPoint(...project(lon, lat));
                return countries.filter(country => {
                    path.setAttribute('d', country.path);
                    return path.isPointInFill(point);
                }).map(country => country.code).sort();
            });
        } finally {
            path.remove();
        }
    }""", points)
    for (lon, lat, code), actual in zip(points, hits, strict=True):
        assert actual == ([code] if code else []), (lon, lat)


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
    *((f"estilo-{style}", "world", None, None, style) for style in ("mono", "political", "blue", "physical")),
    ("colombia-fisico", "colombia", None, None, "physical"),
]


@pytest.fixture(scope="session")
def svg_baselines(request):
    reference = Path(__file__).with_name("svg-baseline.json")
    target = request.config.getoption("--record-svg")
    if target is None:
        states = json.loads(reference.read_text())["states"]
        if not request.config.getoption("--baseline-v2"):
            updated = reference.with_name("svg-after-cnmh.json")
            states.update(json.loads(updated.read_text()))
        yield states, False
        return

    if target.resolve().is_relative_to(reference.parents[1]):
        pytest.fail("--record-svg requiere una ruta fuera del repositorio")
    states = {}
    yield states, True
    assert len(states) == len(REGIONAL_SCENARIOS), "Para grabar huellas, ejecuta todos los escenarios SVG"
    target.write_text(json.dumps({"states": states}, ensure_ascii=False, sort_keys=True, indent=2) + "\n")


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
    actual = page.evaluate("""async () => {
        const svg = svgBlob('19cm', '19cm');
        const data = await svg.arrayBuffer();
        const sha = new Uint8Array(await crypto.subtle.digest('SHA-256', data));
        return {bytes: svg.size, sha256: Array.from(sha, n => n.toString(16).padStart(2, '0')).join('')};
    }""")
    assert actual["bytes"] > 0 and len(actual["sha256"]) == 64
    assert view_box(page) == pytest.approx(initial)
    states, recording = svg_baselines
    if recording:
        states[name] = actual
    else:
        assert actual == states[name], f"Cambió el SVG serializado del escenario {name}"
