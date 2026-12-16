"""Pruebas de las herramientas de datos T2. Sin navegador; solo biblioteca estándar y pytest.

Ejecutar desde la raíz:  python3 -m pytest -q -p no:cacheprovider tools/tests
Los directorios temporales de pytest quedan fuera del checkout; ningún archivo con
geometrías se escribe en el repositorio.
"""

from __future__ import annotations

import json
import math
import re
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

TOOLS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(TOOLS))

import ems_datos as ed  # noqa: E402
import evaluar_compresion as ec  # noqa: E402
import inventario_datos as inv  # noqa: E402
import validar_equivalencia as ve  # noqa: E402
from ems_proyecciones import Robinson, project_col, unproject_col  # noqa: E402

HTML = ed.ROOT / "index.html"


@pytest.fixture(scope="module")
def text():
    return ed.read_text(HTML)


@pytest.fixture(scope="module")
def blocks(text):
    return ed.extract_blocks(text)


def test_localiza_los_16_bloques_sin_superposicion(text):
    spans = ed.locate_all(text)
    assert len(spans) == len(ed.BLOCKS) == 16
    ordered = sorted(spans.values())
    assert all(a[1] <= b[0] for a, b in zip(ordered, ordered[1:]))
    # Los bloques suman más del 99 % del archivo (tests/BASELINE.md: el código ocupa ~0,14 MB).
    assert sum(e - s for s, e in spans.values()) / len(text) > 0.99


def test_ancla_duplicada_falla(text):
    spec = ed.BlockSpec("prueba", "const labels=", "json")  # aparece dos veces en index.html
    with pytest.raises(ed.DataError, match="aparece 2 veces"):
        ed.locate(text, spec)


def test_reconstruccion_identica_byte_a_byte(text, blocks):
    shell = ed.skeleton(text)
    assert shell.count(ed.PLACEHOLDER.format(id="")[:-1]) == 16
    rebuilt = ed.rebuild(shell, blocks)
    assert ed.sha256_text(rebuilt) == ed.sha256_text(text)


def test_cli_extrae_fuera_del_repo_y_reconstruye(tmp_path, text):
    assert not ed.inside_repository(tmp_path)
    out = tmp_path / "extraccion"
    run = lambda *a: subprocess.run([sys.executable, *a], capture_output=True, text=True)  # noqa: E731
    first = run(str(TOOLS / "extraer_datos.py"), str(out))
    assert first.returncode == 0, first.stderr
    record = json.loads((out / "extraccion.json").read_text(encoding="utf-8"))
    assert len(record["bloques"]) == 16
    second = run(str(TOOLS / "reconstruir_html.py"), str(out), str(tmp_path / "index.html"))
    assert second.returncode == 0, second.stdout + second.stderr
    assert (tmp_path / "index.html").read_bytes() == HTML.read_bytes()


def test_cli_se_niega_a_extraer_dentro_del_repo():
    target = ed.ROOT / "data" / "no-crear"
    result = subprocess.run([sys.executable, str(TOOLS / "extraer_datos.py"), str(target)],
                            capture_output=True, text=True)
    assert result.returncode != 0 and "dentro del repositorio" in result.stderr
    assert not target.exists()


def test_extraccion_rechaza_html_no_vigente_antes_de_escribir(tmp_path, text):
    candidate = tmp_path / "candidato.html"
    candidate.write_text(text + "<!-- bloque sintético no inventariado -->", encoding="utf-8")
    out = tmp_path / "extraccion"
    result = subprocess.run([sys.executable, str(TOOLS / "extraer_datos.py"),
                             str(out), "--html", str(candidate)], capture_output=True, text=True)
    assert result.returncode != 0 and "SHA-256" in result.stderr
    assert not out.exists()


def test_reconstruccion_rechaza_esqueleto_y_registro_modificados(tmp_path):
    source = tmp_path / "extraccion"
    subprocess.run([sys.executable, str(TOOLS / "extraer_datos.py"), str(source)],
                   check=True, capture_output=True)
    skeleton = source / "esqueleto.html"
    altered = ed.read_text(skeleton) + "<!-- bloque sintético no inventariado -->"
    skeleton.write_bytes(altered.encode("utf-8"))
    manifest = source / "extraccion.json"
    record = json.loads(manifest.read_text(encoding="utf-8"))
    record["esqueleto_sha256"] = ed.sha256_text(altered)
    manifest.write_text(json.dumps(record), encoding="utf-8")

    out = tmp_path / "salida" / "index.html"
    result = subprocess.run([sys.executable, str(TOOLS / "reconstruir_html.py"),
                             str(source), str(out)], capture_output=True, text=True)
    assert result.returncode != 0 and "SHA-256" in result.stderr
    assert not out.parent.exists()


def test_reconstruccion_detecta_bloque_alterado(tmp_path, text):
    out = tmp_path / "x"
    subprocess.run([sys.executable, str(TOOLS / "extraer_datos.py"), str(out)], check=True, capture_output=True)
    target = out / "bloques" / "js.labels.json"
    target.write_text(target.read_text(encoding="utf-8").replace("Indonesia", "Indonesiaa", 1), encoding="utf-8")
    result = subprocess.run([sys.executable, str(TOOLS / "reconstruir_html.py"), str(out), str(tmp_path / "i.html")],
                            capture_output=True, text=True)
    assert result.returncode != 0 and "SHA-256" in result.stderr


def test_manifiesto_y_huellas_coinciden_con_el_html():
    measured = inv.inventory(HTML)
    assert inv.check_manifest(measured, ed.MANIFEST, ed.FINGERPRINTS, HTML) == []


def test_manifiesto_no_inventa_fuentes():
    manifest = json.loads(ed.MANIFEST.read_text(encoding="utf-8"))
    ids = {s["id"] for s in manifest["fuentes"]}
    for block in manifest["bloques"]:
        assert block["fuentes"] and set(block["fuentes"]) <= ids, block["id"]
    for source in manifest["fuentes"]:
        # Ninguna versión externa se declara verificada sin evidencia: o «pendiente» o con notas.
        if source["id"] != "ems-propio":
            assert "pendiente" in json.dumps(source, ensure_ascii=False)
    assert "cnmh-rios" not in ids
    assert [r["id"] for r in manifest["fuentes_retiradas"]] == ["cnmh-rios"]


def test_los_datos_retirados_del_cnmh_no_estan_ni_se_pueden_reintroducir(text):
    assert "js.catalogRows" not in ed.BLOCKS_BY_ID and "js.localCatalog" not in ed.BLOCKS_BY_ID
    assert re.search(r"const catalogRows=\[", text) is None  # ahora se calcula con makeRiverCatalog
    assert ed.sha256_text(text) == ed.REFERENCE_SHA256
    # Ninguna herramienta ni documento operativo conserva el identificador del blob retirado ni ofrece leerlo de Git.
    old_blob = "ff903cf5d0a32161b52bd58d0c1fdf76342dcf5b"
    operative = [*TOOLS.glob("*.py"), TOOLS / "README.md", *(ed.ROOT / "data").glob("*.json"),
                 *(ed.ROOT / "docs" / "architecture").glob("*.md")]
    for path in operative:
        content = path.read_text(encoding="utf-8")
        assert old_blob not in content and "--git-blob" not in content and "--original-git" not in content, path
        assert not hasattr(ed, "git_blob_text")


def test_huella_no_depende_de_la_escritura(blocks):
    spec = ed.BLOCKS_BY_ID["js.embeddedNational"]
    value = json.loads(blocks[spec.id])
    rewritten = json.dumps({"coordinates": value["coordinates"], "type": value["type"]}, indent=1)
    assert ed.fingerprint(ed.block_value(spec, rewritten)) == ed.fingerprint(ed.block_value(spec, blocks[spec.id]))
    border = blocks["svg.borderLayer"]
    padded = re.sub(r"(\d+\.\d)(?=[,LMZ]|$)", r"\g<1>0", border, count=50)
    assert padded != border
    assert ed.fingerprint(padded) == ed.fingerprint(border)


def _move_first_vertex(raw: str, dx: str) -> str:
    # Primer par de coordenadas del primer anillo: «[[[x,y]» → x + dx (texto exacto).
    match = re.search(r"\[\[\[(-?\d+\.\d+),", raw)
    moved = format(ed.Decimal(match.group(1)) + ed.Decimal(dx), "f")
    return raw[: match.start(1)] + moved + raw[match.end(1):]


def test_modo_exacto_localiza_la_entidad_cambiada(blocks):
    reference = json.loads(ed.FINGERPRINTS.read_text(encoding="utf-8"))
    candidate = dict(blocks)
    candidate["js.embeddedDepartments"] = _move_first_vertex(blocks["js.embeddedDepartments"], "0.0001")
    ids = ["js.embeddedDepartments", "js.islandCards"]
    problems, report = ve.exact(candidate, reference, ids)
    assert report["js.islandCards"]["estado"] == "idéntico"
    assert report["js.embeddedDepartments"]["cambian"] == ["05"]  # Antioquia, primer departamento
    assert len(problems) == 1


DEGREE_MM = 1.475 * 5.55  # Colombia nacional en Carta: ≈1,48 mm por unidad EPSG:9377; ≈5,55 unidades por grado


def _tolerance(candidate, original, ids, tol=0.1):
    options = SimpleNamespace(mm_por_unidad=[f"{i}={DEGREE_MM}" for i in ids], tolerancia_mm=tol,
                              area_minima_mm2=0.01, longitud_minima_mm=0.5)
    return ve.tolerance(candidate, original, options, ids)


def test_tolerancia_acepta_desplazamiento_menor(blocks):
    candidate = dict(blocks)
    candidate["js.embeddedDepartments"] = _move_first_vertex(blocks["js.embeddedDepartments"], "0.001")
    problems, report = _tolerance(candidate, blocks, ["js.embeddedDepartments"])
    assert problems == []
    assert 0 < report["js.embeddedDepartments"]["hausdorff_cota_superior_mm"] <= 0.1


def test_tolerancia_rechaza_desplazamiento_mayor(blocks):
    candidate = dict(blocks)
    candidate["js.embeddedDepartments"] = _move_first_vertex(blocks["js.embeddedDepartments"], "0.05")
    problems, _ = _tolerance(candidate, blocks, ["js.embeddedDepartments"])
    assert any("Hausdorff" in p and "/05:" in p for p in problems)


def test_hausdorff_captura_maximo_entre_los_extremos():
    # El muestreo anterior solo veía los extremos: medía 0,095 mm.
    # En el punto medio la distancia a cualquiera de los tramos supera 0,1 mm.
    block = "js.bogotaGeometry"
    reference = [[[0, 0], [0.099, 0]]]
    candidate = [[[x, 0.090], [x, 0.095]] for x in (0, 0.099)]
    original = {block: json.dumps({"type": "MultiLineString", "coordinates": reference})}
    modified = {block: json.dumps({"type": "MultiLineString", "coordinates": candidate})}
    options = SimpleNamespace(mm_por_unidad=[f"{block}=1"], tolerancia_mm=0.1,
                              area_minima_mm2=0.01, longitud_minima_mm=0.5)

    problems, report = ve.tolerance(modified, original, options, [block])
    expected = math.hypot(0.099 / 2, 0.090)
    assert report[block]["hausdorff_cota_inferior_mm"] > 0.1
    assert report[block]["hausdorff_cota_inferior_mm"] <= expected <= report[block]["hausdorff_cota_superior_mm"]
    assert len(problems) == 1 and "Hausdorff supera" in problems[0]


@pytest.mark.parametrize("distance, passes", [(0.099999, True), (0.1, False), (0.100001, False)])
def test_hausdorff_cotas_proximas_al_umbral(distance, passes):
    reference = [("abierto", [(0.0, 0.0), (1.0, 0.0)])]
    candidate = [("abierto", [(0.0, distance), (1.0, distance)])]

    lower, upper = ve.hausdorff_bounds(reference, candidate, 0.1)
    assert lower <= distance <= upper
    assert (upper <= 0.1) is passes
    if distance == 0.1:
        assert lower <= 0.1 < upper
    elif not passes:
        assert lower > 0.1


def test_tolerancia_rechaza_isla_eliminada(blocks):
    value = json.loads(blocks["js.embeddedDepartments"])
    archipelago = next(f for f in value["features"] if f["properties"]["divipola_dep"] == "88")
    parts = archipelago["geometry"]["coordinates"]
    assert archipelago["geometry"]["type"] == "MultiPolygon" and len(parts) == 3
    largest = max(range(3), key=lambda i: abs(ed.ring_area([tuple(p) for p in parts[i][0]])))
    parts.pop(largest)  # San Andrés
    candidate = dict(blocks)
    candidate["js.embeddedDepartments"] = json.dumps(value, ensure_ascii=False, separators=(",", ":"))
    problems, _ = _tolerance(candidate, blocks, ["js.embeddedDepartments"])
    assert any("partes significativas" in p and "/88:" in p for p in problems)


def test_tolerancia_rechaza_cambio_de_nombre(blocks):
    candidate = dict(blocks)
    candidate["js.islandCards"] = blocks["js.islandCards"].replace('"San Andrés"', '"San Andres"')
    options = SimpleNamespace(mm_por_unidad=["js.islandCards=100"], tolerancia_mm=0.1,
                              area_minima_mm2=0.01, longitud_minima_mm=0.5)
    problems, _ = ve.tolerance(candidate, blocks, options, ["js.islandCards"])
    assert any("cambian las entidades" in p for p in problems)


@pytest.mark.parametrize("block", ["svg.borderLayer", "js.islandCards", "js.SAN_ANDRES_PATH", "js.bogotaGeometry"])
def test_recodificacion_entera_sin_perdida(blocks, block):
    result = ec.lossless(ed.BLOCKS_BY_ID[block], blocks[block])
    assert result["coordenadas"] > 0
    assert result["texto_distinto"] == 0 and result["valor_distinto"] == 0


def test_douglas_peucker_respeta_tolerancia():
    line = [(0.0, 0.0), (1.0, 0.05), (2.0, -0.04), (3.0, 1.0), (4.0, 0.0)]
    simple = ec.douglas_peucker(line, 0.1, False)
    assert simple[0] == line[0] and simple[-1] == line[-1] and (3.0, 1.0) in simple and len(simple) < len(line)
    assert ve.hausdorff([("abierto", line)], [("abierto", simple)], 0.1) <= 0.1


def test_proyecciones_python_reproducen_la_aplicacion(blocks):
    assert project_col(-73, 4) == pytest.approx((550, 480), abs=1e-9)
    lon, lat = unproject_col(*project_col(-74.08, 4.6))
    assert (lon, lat) == pytest.approx((-74.08, 4.6), abs=1e-9)
    rob = Robinson(json.loads(blocks["js.projTable"]))
    assert rob.project(10, 0) == pytest.approx((1000, 500))
    assert rob.project(-170, 0)[0] == pytest.approx(rob.project(190, 0)[0])
