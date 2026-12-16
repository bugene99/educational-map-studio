"""El servidor de pruebas debe comprimir todo el texto como lo hace GitHub Pages (RT1-02)."""

import gzip
import http.client
import json
from pathlib import Path
import threading

import pytest

import scratch
from appserver import PREFIX, AppServer, content_type, is_text

SAMPLES = {
    "index.html": ("<!doctype html><p>" + "mapa " * 400, "text/html; charset=utf-8"),
    "app.js": ("const x = '" + "a" * 2000 + "';", "text/javascript; charset=utf-8"),
    "style.css": ("body{margin:0}" * 200, "text/css; charset=utf-8"),
    "data/a.json": (json.dumps({"k": list(range(500))}), "application/json"),
    "data/a.geojson": (json.dumps({"type": "FeatureCollection", "features": []}) * 100, "application/geo+json"),
    "data/a.topojson": (json.dumps({"type": "Topology", "arcs": [[0, 1]] * 300}), "application/json"),
    "img/a.svg": ("<svg xmlns='http://www.w3.org/2000/svg'>" + "<path d='M0 0'/>" * 300 + "</svg>", "image/svg+xml"),
    "notes.txt": ("texto " * 400, "text/plain; charset=utf-8"),
}


@pytest.fixture
def served(workdir):
    for name, (text, _) in SAMPLES.items():
        (workdir / name).parent.mkdir(parents=True, exist_ok=True)
        (workdir / name).write_text(text, encoding="utf-8")
    (workdir / "img" / "a.png").write_bytes(b"\x89PNG\r\n\x1a\n" + bytes(range(256)) * 20)
    (workdir / "tests").mkdir()
    (workdir / "tests" / "secreto.json").write_text("{}")
    (workdir / ".oculto.json").write_text("{}")
    with AppServer(("127.0.0.1", 0), workdir) as server:
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            yield server
        finally:
            server.shutdown()
            thread.join()


def fetch(server, path, accept="gzip"):
    connection = http.client.HTTPConnection("127.0.0.1", server.server_port, timeout=10)
    try:
        headers = {"Accept-Encoding": accept} if accept else {}
        connection.request("GET", PREFIX + path, headers=headers)
        response = connection.getresponse()
        return response.status, dict(response.getheaders()), response.read()
    finally:
        connection.close()


@pytest.mark.parametrize("name", list(SAMPLES))
def test_every_text_type_is_served_gzipped(served, name):
    text, kind = SAMPLES[name]
    status, headers, body = fetch(served, name)
    assert status == 200
    assert headers["Content-Type"] == kind
    assert headers["Content-Encoding"] == "gzip"
    assert headers["Vary"] == "Accept-Encoding"
    assert int(headers["Content-Length"]) == len(body) < len(text.encode())
    assert gzip.decompress(body).decode() == text


@pytest.mark.parametrize("name", ["index.html", "data/a.geojson", "data/a.topojson"])
def test_clients_without_gzip_get_identity_and_vary(served, name):
    status, headers, body = fetch(served, name, accept="")
    assert status == 200
    assert "Content-Encoding" not in headers
    assert headers["Vary"] == "Accept-Encoding"
    assert body.decode() == SAMPLES[name][0]


def test_binary_images_are_not_recompressed(served):
    status, headers, body = fetch(served, "img/a.png")
    assert status == 200 and headers["Content-Type"] == "image/png"
    assert "Content-Encoding" not in headers and "Vary" not in headers
    assert body.startswith(b"\x89PNG")


def test_geographic_extensions_have_explicit_types():
    assert content_type(Path("a.geojson")) == "application/geo+json"
    assert content_type(Path("a.topojson")) == "application/json"
    assert is_text("application/geo+json") and is_text("image/svg+xml") and not is_text("image/png")


@pytest.mark.parametrize("path", ["tests/secreto.json", ".oculto.json", "../x", "data/falta.json"])
def test_server_keeps_blocking_private_and_missing_paths(served, path):
    assert fetch(served, path)[0] == 404


def test_server_is_isolated_from_the_checkout(served, workdir):
    # Dos servidores con raíces distintas conviven en puertos efímeros propios.
    assert served.root == workdir.resolve()
    assert served.server_port > 0


def test_external_directory_cleanup_on_failure(monkeypatch):
    root = Path(__file__).resolve().parents[1]
    monkeypatch.setattr(scratch, "gettempdir", lambda: str(root / "tests"))
    with pytest.raises(RuntimeError, match="fallo simulado"):
        with scratch.external_directory("ems-cleanup-") as location:
            assert not location.resolve().is_relative_to(root)
            (location / "artifact.txt").write_text("test", encoding="utf-8")
            raise RuntimeError("fallo simulado")
    assert not location.exists()
