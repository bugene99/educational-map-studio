"""Servidor de solo lectura para la auditoría, con gzip opcional."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
import gzip
import sys

source = Path(sys.argv[1]).read_bytes()
compressed = gzip.compress(source, compresslevel=6, mtime=0)
print(f"HTML {len(source)} bytes; gzip -6 {len(compressed)} bytes", flush=True)

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        path = urlsplit(self.path).path
        if path.endswith("/favicon.ico"):
            self.send_response(204)
            self.end_headers()
            return
        if path not in ("/", "/index.html", "/educational-map-studio/", "/educational-map-studio/index.html"):
            self.send_error(404)
            return
        use_gzip = "gzip" in self.headers.get("Accept-Encoding", "")
        data = compressed if use_gzip else source
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        if use_gzip:
            self.send_header("Content-Encoding", "gzip")
        self.end_headers()
        self.wfile.write(data)

ThreadingHTTPServer(("127.0.0.1", 3012), Handler).serve_forever()
