"""Entorno aislado por prueba y servidor de solo lectura bajo la ruta de Pages."""

import hashlib
import os
from pathlib import Path
import platform
import re
import sys
from tempfile import TemporaryDirectory
from threading import Thread
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright
import pytest

from appserver import PREFIX, AppServer

ROOT = Path(__file__).resolve().parents[1]
BASELINE_SHA256 = "9cbd8546eab649c9e40ffb1dba953bacd9ab687ef43c80eeabca0b58758e3a08"


def pytest_addoption(parser):
    parser.addoption("--baseline-v2", action="store_true", help="Exige el HTML original auditado")
    parser.addoption(
        "--record-svg", type=Path, help="Guarda nuevas huellas SVG en un JSON fuera del repositorio"
    )


def browser_version():
    """Versión del navegador que usarán las pruebas, con el mismo ejecutable que `launch_options`."""
    try:
        with sync_playwright() as playwright:
            options = {"headless": True}
            if executable := os.environ.get("EMS_CHROMIUM"):
                options["executable_path"] = executable
            with playwright.chromium.launch(**options) as browser:
                return f"Chromium {browser.version}" + (f" ({executable})" if executable else " (Playwright)")
    except Exception as error:  # Un informe sin navegador debe seguir mostrando el resto.
        return f"no disponible ({type(error).__name__})"


def pytest_report_header(config):
    html = (ROOT / "index.html").read_bytes()
    # Identidad del blob de git (sha1 de "blob <n>\0" + contenido) y SHA-256 del contenido.
    blob = hashlib.sha1(b"blob %d\0" % len(html) + html).hexdigest()
    try:
        from importlib.metadata import version

        playwright_version = version("playwright")
    except Exception:
        playwright_version = "no instalado"
    return [
        f"ems: navegador={browser_version()}",
        f"ems: python={platform.python_version()} playwright={playwright_version}",
        f"ems: index.html blob={blob} sha256={hashlib.sha256(html).hexdigest()}"
        f" ({'v2.0 auditado' if hashlib.sha256(html).hexdigest() == BASELINE_SHA256 else 'distinto de v2.0'})",
    ]


@pytest.fixture(scope="session", autouse=True)
def baseline(request):
    if request.config.getoption("--baseline-v2"):
        actual = hashlib.sha256((ROOT / "index.html").read_bytes()).hexdigest()
        if actual != BASELINE_SHA256:
            pytest.exit(f"El HTML no corresponde al blob v2.0 auditado (SHA-256: {actual})", 2)


@pytest.fixture(scope="session")
def app_url():
    with AppServer(("127.0.0.1", 0), ROOT) as server:
        # Precomprimir antes de medir, como en el servidor de la auditoría.
        server.warm("index.html")
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}{PREFIX}"
        finally:
            server.shutdown()
            thread.join()


@pytest.fixture(scope="session")
def artifacts():
    # Forzar una raíz temporal externa al checkout incluso con TMPDIR personalizado.
    external = Path("/tmp").resolve()
    if external.is_relative_to(ROOT):
        pytest.fail("Los artefactos de prueba requieren un directorio temporal externo")
    with TemporaryDirectory(prefix="ems-regression-", dir=external) as directory:
        yield Path(directory)


@pytest.fixture
def workdir(artifacts, request):
    """Directorio propio de cada prueba, dentro de la raíz temporal externa (sin colisiones de nombres)."""
    path = artifacts / re.sub(r"[^\w.-]+", "_", request.node.nodeid)[:120]
    path.mkdir(parents=True, exist_ok=False)
    return path


@pytest.fixture(scope="session")
def engine():
    expect.set_options(timeout=5_000)
    with sync_playwright() as playwright:
        yield playwright.chromium


@pytest.fixture(scope="session")
def launch_options(artifacts):
    options = {"headless": True, "downloads_path": artifacts}
    if executable := os.environ.get("EMS_CHROMIUM"):
        options["executable_path"] = executable
    return options


@pytest.fixture(scope="session")
def browser(engine, launch_options):
    with engine.launch(**launch_options) as browser:
        yield browser


@pytest.fixture
def visit(browser, app_url):
    pages = []

    def open_page(width=1440, height=900, *, mobile=False):
        context = browser.new_context(
            viewport={"width": width, "height": height},
            device_scale_factor=1,
            is_mobile=mobile,
            has_touch=mobile,
            accept_downloads=True,
        )
        console, external = [], []
        pages.append((context, console, external))

        def local_only(route):
            url = urlsplit(route.request.url)
            if url.netloc == urlsplit(app_url).netloc:
                route.continue_()
            else:
                external.append((url.scheme, url.hostname))
                route.abort()

        context.route("http*://**/*", local_only)
        page = context.new_page()
        page.on("pageerror", lambda error: console.append(str(error)))
        page.on("console", lambda event: console.append(event.text) if event.type == "error" else None)
        page.set_default_timeout(8_000)
        response = page.goto(app_url, timeout=60_000, wait_until="load")
        assert response is not None and response.ok, "La página principal debe responder con éxito"
        expect(page.locator("#map")).to_be_visible()
        return page

    yield open_page

    unexpected = []
    for context, console, external in pages:
        context.close()
        unexpected.extend(console + external)
    # Se ejecuta también tras un xfail, para que un error de consola nunca quede tapado.
    assert not unexpected, f"Errores de consola o peticiones externas: {unexpected}"


@pytest.fixture
def page(visit):
    return visit()


@pytest.fixture(scope="session")
def axe_script():
    default = Path(sys.prefix) / "node_modules" / "axe-core" / "axe.min.js"
    path = Path(os.environ.get("EMS_AXE_PATH", default))
    if not path.is_file():
        pytest.fail("Instala axe-core 4.10.3 según tests/README.md o configura EMS_AXE_PATH")
    return path
