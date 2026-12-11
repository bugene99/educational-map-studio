"""Controles y comprobaciones comunes adaptados de auditar.py (auditoría v2)."""

import json
import re

import pytest
from playwright.sync_api import expect


class KnownBaselineFailure(AssertionError):
    """Síntoma específico de v2.0; otros errores deben fallar normalmente."""


def known_defect(reason):
    return pytest.mark.xfail(reason=reason, strict=True, raises=KnownBaselineFailure)


def tab(page, name):
    page.locator(f"#tab-{name}").click()


def select_region(page, scope, label=None):
    tab(page, "area")
    page.locator("#scope").select_option(scope)
    if label:
        region = page.locator("#regionSelect").get_by_role(
            "option", name=re.compile(rf"^{re.escape(label)}$", re.IGNORECASE)
        )
        expect(region).to_have_count(1)
        value = region.get_attribute("value")
        page.locator("#regionSelect").select_option(value)


def view_box(page):
    return tuple(map(float, page.locator("#map").get_attribute("viewBox").split()))


def download(page, control, destination):
    with page.expect_download(timeout=45_000) as event:
        page.locator(f"#{control}").click()
    downloaded = event.value
    assert downloaded.failure() is None
    downloaded.save_as(destination)
    assert destination.stat().st_size > 0
    return destination


def feature(kind, coordinates, **properties):
    return {
        "type": "Feature",
        "properties": properties,
        "geometry": {"type": kind, "coordinates": coordinates},
    }


def collection(*features):
    return {"type": "FeatureCollection", "features": features}


def upload(page, field, document):
    contents = document if isinstance(document, bytes) else json.dumps(document).encode()
    page.locator(f"#{field}").set_input_files(
        {"name": "prueba-sintetica.geojson", "mimeType": "application/geo+json", "buffer": contents}
    )
