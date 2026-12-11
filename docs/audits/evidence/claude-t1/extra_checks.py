"""Comprobaciones adicionales de la revisión T1 (Claude). Sin geometrías en la salida.
Uso: python extra_checks.py <raíz del repo> <json de salida>"""
import json, os, sys, gzip, hashlib
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright

root = Path(sys.argv[1]).resolve(); out = Path(sys.argv[2])

class H(SimpleHTTPRequestHandler):
    def translate_path(self, path):
        p = path.split('?')[0]
        p = p.removeprefix('/educational-map-studio')
        return str(root / (p.lstrip('/') or 'index.html'))
    def log_message(self, *a): pass

srv = ThreadingHTTPServer(('127.0.0.1', 0), H)
Thread(target=srv.serve_forever, daemon=True).start()
url = f"http://127.0.0.1:{srv.server_port}/educational-map-studio/"
res = {"sha256_index": hashlib.sha256((root/'index.html').read_bytes()).hexdigest()}
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=os.environ.get("EMS_CHROMIUM"))
    res["chromium"] = b.version
    pg = b.new_page(viewport={"width": 1440, "height": 900})
    errors = []
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.goto(url, timeout=90_000)
    # 1. Alcance de los símbolos internos que usa la suite.
    names = ["project", "svgBlob", "printLayout", "exportView", "countries", "embeddedDepartments", "embeddedNational", "inverseAt", "kmPerUnit"]
    res["simbolos_globales"] = pg.evaluate("names => Object.fromEntries(names.map(n => [n, (() => { try { return typeof eval(n); } catch (e) { return 'no accesible'; } })()]))", names)
    # 2. Escala gráfica en vista mundial y de país (no la ejercita la suite).
    pg.locator('#tab-style').click(); pg.locator('#showMapScale').check(); pg.locator('#showNumericScale').check()
    res["escala_mundo"] = pg.locator('#mapDecorations [aria-label^="Escala gráfica"]').text_content()
    pg.locator('#tab-area').click(); pg.locator('#scope').select_option('country')
    opt = pg.locator('#regionSelect').get_by_role('option', name='Japón', exact=True).get_attribute('value')
    pg.locator('#regionSelect').select_option(opt)
    pg.locator('#tab-style').click()
    res["escala_japon"] = pg.locator('#mapDecorations [aria-label^="Escala gráfica"]').text_content()
    # 3. Zoom con rueda (la suite solo usa botones y arrastre).
    pg.locator('#reset').click()
    pg.locator('#lockMap').click()  # el mapa arranca bloqueado
    res["bloqueo_inicial"] = pg.locator('#lockMap').get_attribute('aria-pressed')
    before = pg.locator('#map').get_attribute('viewBox')
    box = pg.locator('#map').bounding_box()
    pg.mouse.move(box['x'] + box['width']/2, box['y'] + box['height']/2)
    pg.mouse.wheel(0, -100); pg.wait_for_timeout(200)
    after = pg.locator('#map').get_attribute('viewBox')
    w0, w1 = float(before.split()[2]), float(after.split()[2])
    res["rueda"] = {"antes": before, "despues": after, "factor": round(w1 / w0, 4)}
    # 4. Huellas SVG: ¿el SVG exportado incluye geometría fuera del encuadre?
    res["svg_paths_japon"] = pg.evaluate("""async () => {
        const t = await svgBlob('19cm','19cm').text();
        return {bytes: t.length, paths: (t.match(/<path/g)||[]).length};
    }""")
    res["errores_consola"] = errors
    b.close()
srv.shutdown()
out.write_text(json.dumps(res, ensure_ascii=False, indent=2) + "\n")
print(json.dumps(res, ensure_ascii=False, indent=2))
