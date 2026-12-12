"""Servidor local de solo lectura bajo la ruta de GitHub Pages, con gzip para texto."""

import gzip
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import mimetypes
from pathlib import Path, PurePosixPath
from threading import Lock
from urllib.parse import unquote, urlsplit

PREFIX = "/educational-map-studio/"
BLOCKED_ROOTS = {"tests", "docs"}
# Python no conoce estas extensiones de datos geográficos; GitHub Pages las sirve como JSON.
EXTRA_TYPES = {".geojson": "application/geo+json", ".topojson": "application/json"}
TEXT_TYPES = {
    "application/json", "application/geo+json", "application/javascript", "application/xml",
    "application/xhtml+xml", "application/manifest+json", "image/svg+xml", "image/x-icon-text",
}


def content_type(path):
    guessed = EXTRA_TYPES.get(path.suffix.lower()) or mimetypes.guess_type(path)[0]
    return guessed or "application/octet-stream"


def is_text(kind):
    # Tipos de texto y sufijos estructurados (+json, +xml). Imágenes raster y binarios no se comprimen.
    return kind.startswith("text/") or kind in TEXT_TYPES or kind.endswith(("+json", "+xml"))


class AppHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        path = unquote(urlsplit(self.path).path)
        if path in ("/favicon.ico", f"{PREFIX}favicon.ico"):
            self.send_response(204)
            self.end_headers()
            return
        if not path.startswith(PREFIX):
            self.send_error(404)
            return
        root = self.server.root
        relative = PurePosixPath(path.removeprefix(PREFIX) or "index.html")
        asset = (root / relative).resolve()
        if (
            not asset.is_relative_to(root)
            or any(part.startswith(".") for part in relative.parts)
            or not relative.parts
            or relative.parts[0] in BLOCKED_ROOTS
            or not asset.is_file()
        ):
            self.send_error(404)
            return
        kind = content_type(asset)
        compress = is_text(kind) and "gzip" in self.headers.get("Accept-Encoding", "")
        data = self.server.gzipped(asset) if compress else asset.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", kind + ("; charset=utf-8" if kind.startswith("text/") else ""))
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        # Toda respuesta que puede variar por codificación lo declara, esté o no comprimida.
        if is_text(kind):
            self.send_header("Vary", "Accept-Encoding")
        if compress:
            self.send_header("Content-Encoding", "gzip")
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *_):
        pass


class AppServer(ThreadingHTTPServer):
    """Sirve `root`. La compresión se calcula una vez por archivo y versión, fuera de las mediciones."""

    def __init__(self, address, root):
        super().__init__(address, AppHandler)
        self.root = Path(root).resolve()
        self._cache = {}
        self._lock = Lock()

    def gzipped(self, asset):
        stat = asset.stat()
        key = (asset, stat.st_mtime_ns, stat.st_size)
        with self._lock:
            if key not in self._cache:
                self._cache[key] = gzip.compress(asset.read_bytes(), compresslevel=6, mtime=0)
            return self._cache[key]

    def warm(self, *relative):
        for name in relative:
            self.gzipped(self.root / name)
