"""GeoJSON sintético pequeño; las pruebas no dependen de descargas ni de licencias de terceros."""

import re

from playwright.sync_api import expect

from support import KnownBaselineFailure, collection, feature, known_defect, select_region, tab, upload


def open_hydro_import(page):
    select_region(page, "colombia")
    tab(page, "water-section")
    page.locator("details:has(#hydroFile) > summary").click()
    return page.locator("#hydroStatus")


def polygon(x=-74, y=4):
    d = 0.01
    return [[[x, y], [x + d, y], [x + d, y + d], [x, y + d], [x, y]]]


def departments(*, count=33, repeated_geometry=False, repeated_name=False):
    return collection(*(
        feature("Polygon", polygon(-74 if repeated_geometry else -74 + i * 0.02),
                name=f"Unidad sintética {0 if repeated_name else i:02d}")
        for i in range(count)
    ))


def test_import_line_lake_and_keep_last_valid_layer(page):
    status = open_hydro_import(page)
    upload(page, "hydroFile", collection(
        feature("LineString", [[-74.1, 4.5], [-74, 4.6]]),
        feature("Polygon", polygon()),
    ))
    expect(status).to_contain_text("1 registros de líneas y 1 registros de agua superficial")
    line = page.locator("#localRivers path")
    lake = page.locator("#localLakes path")
    expect(line).to_have_count(1)
    expect(lake).to_have_count(1)
    previous = (line.get_attribute("d"), lake.get_attribute("d"))
    upload(page, "hydroFile", {"type": "Point", "coordinates": [-74, 4]})
    expect(status).to_contain_text("Error:")
    assert (line.get_attribute("d"), lake.get_attribute("d")) == previous
    page.locator("#clearHydro").click()
    expect(line).to_have_count(0)
    expect(lake).to_have_count(0)


def test_import_wide_river_polygon(page):
    status = open_hydro_import(page)
    page.locator("#riverPolygons").check()
    upload(page, "hydroFile", collection(feature("Polygon", polygon())))
    expect(status).to_contain_text("1 registros de líneas y 0 registros de agua superficial")
    expect(page.locator("#localRivers path")).to_have_count(1)
    expect(page.locator("#localLakes path")).to_have_count(0)


@known_defect("H-08: Colombia acepta longitudes fuera de WGS 84")
def test_hydro_import_rejects_out_of_range_longitude(page):
    status = open_hydro_import(page)
    upload(page, "hydroFile", collection(feature("LineString", [[-181, 4], [-181, 5]])))
    expect(status).to_have_text(re.compile(r"^(Error:|Capa local:)"))
    if status.inner_text().startswith("Capa local:"):
        expect(page.locator("#localRivers path")).to_have_count(1)
        raise KnownBaselineFailure("Se aceptó la línea fuera de rango")
    expect(page.locator("#localRivers path")).to_have_count(0)


def test_import_department_geometry_and_reject_invalid_collections(page):
    select_region(page, "department", "Antioquia")
    page.locator("#deptImport summary").click()
    status = page.locator("#deptStatus")
    upload(page, "deptFile", departments())
    expect(status).to_contain_text("33 unidades cargadas")
    options = page.locator("#regionSelect option")
    expect(options).to_have_count(33)
    expect(options.first).to_have_text("Unidad sintética 00")
    upload(page, "deptFile", departments(count=32))
    expect(status).to_contain_text("32 unidades")
    expect(options).to_have_count(33)
    upload(page, "deptFile", departments(repeated_name=True))
    expect(status).to_contain_text("nombres se repiten")
    expect(options.first).to_have_text("Unidad sintética 00")


@known_defect("H-08: se aceptan 33 geometrías departamentales idénticas con nombres distintos")
def test_department_import_rejects_duplicate_geometry(page):
    select_region(page, "department", "Antioquia")
    page.locator("#deptImport summary").click()
    upload(page, "deptFile", departments(repeated_geometry=True))
    status = page.locator("#deptStatus")
    expect(status).to_have_text(re.compile(r"^(Error:|33 unidades cargadas)"))
    if status.inner_text().startswith("33 unidades cargadas"):
        expect(page.locator("#regionSelect option").first).to_have_text("Unidad sintética 00")
        raise KnownBaselineFailure("Se sustituyó la capa por 33 copias del mismo polígono")
    expect(page.locator("#regionSelect").get_by_role("option", name="ANTIOQUIA")).to_have_count(1)
