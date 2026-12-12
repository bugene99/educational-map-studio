"""Controles y comprobaciones comunes adaptados de auditar.py (auditoría v2)."""

import hashlib
import json
import re

import pytest
from playwright.sync_api import expect


class KnownBaselineFailure(AssertionError):
    """Síntoma específico de v2.0; otros errores deben fallar normalmente."""


class MutationAssertion(AssertionError):
    """Fallo del contrato específico que una mutación debe provocar."""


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


def save_download(downloaded, destination):
    assert downloaded.failure() is None
    downloaded.save_as(destination)
    assert destination.stat().st_size > 0
    return destination


def download(page, control, destination):
    with page.expect_download(timeout=45_000) as event:
        page.locator(f"#{control}").click()
    return save_download(event.value, destination)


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


# --- Contrato de acceso a los símbolos internos de index.html (RT1-01) -----------------------
#
# Es el ÚNICO lugar de las pruebas que nombra símbolos internos de la aplicación. Hoy viven en el
# ámbito global de un script clásico. Si T3 los mueve (módulos ES, IIFE, carga asíncrona), basta
# adaptar `_INTERNALS_JS` en el mismo PR, conservando firma y semántica. Véase tests/README.md.
INTERNAL_SYMBOLS = {
    "project": "function",             # (lon, lat) -> [x, y] en unidades del mapa
    "svgBlob": "function",             # (ancho, alto) -> Blob SVG serializado
    "printLayout": "function",         # () -> {w, ...} medidas de impresión en cm
    "printLimit": "function",          # (layout) -> ancho máximo con créditos, en cm
    "exportView": "function",          # () -> {w, ...} encuadre de exportación
    "countries": "object",             # [{code, name, path, label, bounds, ...}]
    "embeddedDepartments": "object",   # FeatureCollection de 33 departamentos (WGS 84)
    "embeddedNational": "object",      # geometría del contorno nacional (WGS 84)
}

_INTERNALS_JS = {
    "types": "() => Object.fromEntries(%s.map(name => [name, typeof eval(name)]))"
             % json.dumps(list(INTERNAL_SYMBOLS)),
    "project": "(points) => points.map(([lon, lat]) => project(lon, lat))",
    "geometries": "() => [embeddedDepartments.features.map(feature => feature.geometry), embeddedNational]",
    "national": "() => embeddedNational",
    "country_hits": """points => {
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
    }""",
    "country_names": "codes => codes.map(code => (countries.find(c => c.code === code) || {}).name || null)",
    "print_limit": "() => printLimit(printLayout())",
    "print_points_per_unit": "() => printLayout().w / exportView().w / 2.54 * 72",
    "svg_description": """async () => {
        const text = await svgBlob('19cm', '19cm').text();
        return new DOMParser().parseFromString(text, 'image/svg+xml').querySelector('desc').textContent;
    }""",
    "svg": """async ([width, height]) => {
        const svg = svgBlob(width, height);
        const text = await svg.text();
        const data = new TextEncoder().encode(text);
        const sha = new Uint8Array(await crypto.subtle.digest('SHA-256', data));
        return {bytes: svg.size, sha256: Array.from(sha, n => n.toString(16).padStart(2, '0')).join(''),
                layers: SVG_LAYERS_JS(text)};
    }""",
}

SVG_LAYERS_JS = """(text) => {
    const root = new DOMParser().parseFromString(text, 'image/svg+xml').documentElement;
    const number = /-?\\d*\\.?\\d+(?:e[-+]?\\d+)?/gi;
    const out = {};
    const visit = (group, name) => {
        let paths = 0, vertices = 0, texts = 0, glyphs = 0;
        let box = [Infinity, Infinity, -Infinity, -Infinity];
        for (const node of group.querySelectorAll('path, text')) {
            if (node.tagName === 'text') { texts += 1; glyphs += node.textContent.length; continue; }
            paths += 1;
            const values = (node.getAttribute('d') || '').match(number) || [];
            vertices += Math.floor(values.length / 2);
            for (let i = 0; i + 1 < values.length; i += 2) {
                box = [Math.min(box[0], +values[i]), Math.min(box[1], +values[i + 1]),
                       Math.max(box[2], +values[i]), Math.max(box[3], +values[i + 1])];
            }
        }
        const style = ['fill', 'stroke', 'stroke-width', 'opacity', 'fill-opacity', 'stroke-opacity',
                       'stroke-dasharray', 'display', 'visibility']
            .map(key => group.getAttribute(key) ? key + '=' + group.getAttribute(key) : null).filter(Boolean);
        out[name] = {paths, vertices, texts, glyphs,
                     bbox: paths ? box.map(v => Math.round(v)) : null, style};
    };
    let unnamed = 0;
    for (const child of root.children) {
        if (child.tagName !== 'g') continue;
        visit(child, child.getAttribute('id') || 'g#' + (unnamed++));
    }
    return out;
}"""


class Internals:
    """Envoltorio tipado de los símbolos internos; toda prueba pasa por aquí."""

    def __init__(self, page):
        self.page = page

    def symbol_types(self):
        return self.page.evaluate(_INTERNALS_JS["types"])

    def project(self, points):
        return self.page.evaluate(_INTERNALS_JS["project"], points)

    def geometries(self):
        """(geometrías de los 33 departamentos, contorno nacional), en GeoJSON WGS 84."""
        return self.page.evaluate(_INTERNALS_JS["geometries"])

    def national(self):
        return self.page.evaluate(_INTERNALS_JS["national"])

    def country_hits(self, points):
        """Códigos de país cuyo relleno contiene cada punto (lon, lat) de la proyección actual."""
        return self.page.evaluate(_INTERNALS_JS["country_hits"], points)

    def country_names(self, codes):
        return self.page.evaluate(_INTERNALS_JS["country_names"], codes)

    def print_limit(self):
        return self.page.evaluate(_INTERNALS_JS["print_limit"])

    def print_points_per_unit(self):
        return self.page.evaluate(_INTERNALS_JS["print_points_per_unit"])

    def svg_description(self):
        return self.page.evaluate(_INTERNALS_JS["svg_description"])

    def svg(self, width="19cm", height="19cm"):
        """Huella total del SVG serializado y resumen semántico por capa, sin geometrías."""
        script = _INTERNALS_JS["svg"].replace("SVG_LAYERS_JS", f"({SVG_LAYERS_JS})")
        return self.page.evaluate(script, [width, height])


def internals(page):
    return Internals(page)


def layer_differences(expected, actual):
    """Capas cuyo resumen difiere; sirve para localizar un cambio cuando la huella total falla."""
    changed = []
    for name in sorted(set(expected) | set(actual)):
        if expected.get(name) != actual.get(name):
            changed.append(name)
    return changed
