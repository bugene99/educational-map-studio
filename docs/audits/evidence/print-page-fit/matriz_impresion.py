#!/usr/bin/env python3
"""Matriz reproducible de impresión nativa (PR #26). Solo lectura: no modifica index.html.

Procedencia: script NUEVO, escrito en la revisión independiente del PR #26 (Claude Code, 12-12-2026).
El script de las «270 combinaciones» de Codex no está versionado ni disponible; esta matriz no lo
reproduce literalmente, sino que cubre las mismas dimensiones con comprobaciones declaradas abajo.

Uso (Python 3.12, playwright, pymupdf, numpy; Chromium en EMS_CHROMIUM o el de Playwright):
    python docs/audits/evidence/print-page-fit/matriz_impresion.py --salida resultados.json [--html index.html]

Matriz principal: 3 regiones x 5 papeles x 3 orientaciones x 6 proporciones = 270. Comprobaciones:
página única, tamaño de hoja, proporción del mapa, caja del mapa y banda de créditos dentro del margen,
créditos de texto (WaterwayMap/OSM solo si hay río visible), contenido del mapa y márgenes del contenido.
Casos límite: ancho exacto en floor(máximo, 2 decimales) debe imprimir; +0,05 cm debe avisar, en el panel y en la hoja.
"""
import argparse, itertools, json, math, os, re, sys, datetime
from pathlib import Path

import fitz
import numpy as np
from playwright.sync_api import sync_playwright

REGIONES = [("mundo", "world", None), ("colombia", "colombia", None), ("antioquia", "department", "Antioquia")]
PAPELES = ["letter", "legal", "uslegal", "a4", "custom"]
ORIENTACIONES = ["auto", "portrait", "landscape"]
PROPORCIONES = ["auto", "2", "1.7777777777777777", "1.3333333333333333", "1", "0.75"]
EPS = 1e-6


def preparar(pg, scope, label, aspect, paper, orient, modo="fit", ancho=None):
    pg.locator("#tab-area").click()
    pg.locator("#scope").select_option(scope)
    if label:
        v = pg.locator("#regionSelect").get_by_role("option", name=re.compile(f"^{label}$", re.I)).get_attribute("value")
        pg.locator("#regionSelect").select_option(v)
    pg.locator("#aspect").select_option(aspect)
    pg.locator("#tab-export-section").click()
    pg.locator("#paper").select_option(paper)
    if paper == "custom":
        pg.locator("#paperW").fill("23")
        pg.locator("#paperH").fill("32")
    pg.locator("#orientation").select_option(orient)
    pg.locator("#marginCm").fill("1")
    pg.locator("#sizeMode").select_option(modo)
    if ancho is not None:
        pg.locator("#widthCm").fill(str(ancho))


def imprimir(pg):
    """Genera el PDF nativo y devuelve (pdf, variables CSS vistas tras beforeprint)."""
    pg.evaluate("""() => { window.__seen = null; window.addEventListener('beforeprint', () => {
        const s = document.querySelector('.mapwrap').style, root = document.documentElement;
        window.__seen = {w: parseFloat(s.getPropertyValue('--native-print-width')),
                         h: parseFloat(s.getPropertyValue('--native-print-height')),
                         invalid: root.classList.contains('native-print-invalid'),
                         space: nativePrintSpace(printLayout()), ratio: aspectRatio};
    }, {once: true}); }""")
    pdf = fitz.open(stream=pg.pdf(prefer_css_page_size=True, print_background=True), filetype="pdf")
    return pdf, pg.evaluate("() => window.__seen")


def comprobar(pg, etiqueta):
    L = pg.evaluate("() => { const L = printLayout(); return {pw: L.pw, ph: L.ph, m: L.m}; }")
    rios = pg.evaluate("() => regionalHydro() && $('showRivers').checked")
    escala = pg.evaluate("() => $('showNumericScale').checked")
    pdf, seen = imprimir(pg)
    fallos = []
    if len(pdf) != 1:
        return [f"{etiqueta}: {len(pdf)} páginas"], None
    hoja = pdf[0]
    ancho, alto = hoja.rect.width * 2.54 / 72, hoja.rect.height * 2.54 / 72
    if abs(ancho - L["pw"]) > .06 or abs(alto - L["ph"]) > .06:
        fallos.append(f"{etiqueta}: hoja {ancho:.2f}x{alto:.2f} frente a {L['pw']}x{L['ph']}")
    if seen["invalid"]:
        fallos.append(f"{etiqueta}: la impresión se marcó como no válida")
    else:
        if abs(seen["w"] / seen["h"] - seen["ratio"]) > 1e-6:
            fallos.append(f"{etiqueta}: proporción {seen['w'] / seen['h']:.4f} frente a {seen['ratio']:.4f}")
        banda = seen["space"]["creditH"] + seen["space"]["gap"]
        if seen["w"] + 2 * L["m"] > L["pw"] + EPS or seen["h"] + 2 * (L["m"] + banda) > L["ph"] + EPS:
            fallos.append(f"{etiqueta}: mapa o créditos fuera del margen")
    texto = hoja.get_text()
    for clave in ("Natural Earth", "Nicolás Rocha"):
        if clave not in texto:
            fallos.append(f"{etiqueta}: falta «{clave}»")
    if rios and not ("WaterwayMap" in texto and "OpenStreetMap" in texto):
        fallos.append(f"{etiqueta}: falta la atribución de WaterwayMap/OpenStreetMap")
    if not rios and "WaterwayMap" in texto:
        fallos.append(f"{etiqueta}: atribución de WaterwayMap sin río visible")
    pix = hoja.get_pixmap(dpi=50, colorspace=fitz.csGRAY)
    g = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.h, pix.w)
    if g.min() >= 200:
        fallos.append(f"{etiqueta}: hoja sin contenido visible")
    ys, xs = np.where(g < 235)  # 235 evita el borde gris de redondeo de A4 (244)
    mm = 25.4 / 50
    margenes = [xs.min() * mm, ys.min() * mm, (pix.w - 1 - xs.max()) * mm, (pix.h - 1 - ys.max()) * mm]
    if min(margenes) < L["m"] * 10 - 1.2:
        fallos.append(f"{etiqueta}: contenido a {min(margenes):.1f} mm del borde (margen {L['m'] * 10} mm)")
    return fallos, {"ancho_cm": round(seen["w"], 3), "alto_cm": round(seen["h"], 3), "creditos_cm": round(seen["space"]["creditH"], 3),
                    "rios": bool(rios), "escala_numerica": bool(escala) and "1 :" in texto}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--html", type=Path, default=Path("index.html"))
    ap.add_argument("--salida", type=Path, required=True)
    args = ap.parse_args()
    html = args.html.resolve()
    resultado = {"procedencia": "Script nuevo de la revisión independiente del PR #26; no es el script original de Codex",
                 "fecha": datetime.date.today().isoformat(), "principal": [], "limites": [], "fallos": []}
    with sync_playwright() as p:
        opciones = {"executable_path": os.environ["EMS_CHROMIUM"]} if os.environ.get("EMS_CHROMIUM") else {}
        nav = p.chromium.launch(**opciones)
        resultado["navegador"] = f"Chromium {nav.version}"
        pg = nav.new_page(viewport={"width": 1440, "height": 900})
        pg.goto(html.as_uri())
        for nombre, scope, label in REGIONES:
            for paper, orient, aspect in itertools.product(PAPELES, ORIENTACIONES, PROPORCIONES):
                etiqueta = f"{nombre}/{paper}/{orient}/{aspect}"
                preparar(pg, scope, label, aspect, paper, orient)
                fallos, datos = comprobar(pg, etiqueta)
                resultado["fallos"] += fallos
                resultado["principal"].append({"caso": etiqueta, "ok": not fallos, **(datos or {})})
        # Casos límite en Colombia: ancho exacto en el máximo y 0,05 cm por encima.
        for paper, orient, aspect in itertools.product(PAPELES, ORIENTACIONES, PROPORCIONES):
            for delta in (0.0, 0.05):
                preparar(pg, "colombia", None, aspect, paper, orient, modo="exact", ancho=1)
                limite = pg.evaluate("() => printLimit(printLayout())")
                ancho = math.floor(limite * 100) / 100 + delta
                pg.locator("#widthCm").fill(str(ancho))
                panel = pg.locator("#printValidation").inner_text()
                etiqueta = f"limite/{paper}/{orient}/{aspect}/{'+0.05' if delta else 'maximo'}"
                pdf, seen = imprimir(pg)
                texto = pdf[0].get_text()
                cabe = delta == 0 and "El mapa cabe" in panel and not seen["invalid"] and "no caben" not in texto
                avisa = delta > 0 and "El mapa cabe" not in panel and seen["invalid"] and "no caben" in texto
                if not (cabe or avisa) or len(pdf) != 1:
                    resultado["fallos"].append(f"{etiqueta}: panel «{panel[:60]}», invalido={seen['invalid']}, páginas={len(pdf)}")
                resultado["limites"].append({"caso": etiqueta, "ancho_cm": round(ancho, 2), "ok": cabe or avisa})
        nav.close()
    resultado["resumen"] = {"principal": len(resultado["principal"]), "limites": len(resultado["limites"]),
                            "fallos": len(resultado["fallos"])}
    args.salida.write_text(json.dumps(resultado, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(resultado["resumen"]), *resultado["fallos"][:20], sep="\n")
    return 1 if resultado["fallos"] else 0


if __name__ == "__main__":
    sys.exit(main())
