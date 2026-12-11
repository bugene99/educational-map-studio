"""Perfiles separados de la regresión funcional, adaptados de las dos auditorías."""

import json
import os
import re
from statistics import median
from time import perf_counter

from playwright.sync_api import expect
import pytest

from support import collection, download, feature, select_region, tab, upload

pytestmark = pytest.mark.performance

# Margen sobre los 12.482.753 bytes transferidos en v2.0. La meta de 3 MB es futura.
BASELINE_TRANSFER_LIMIT = 13_000_000


def transfer(page):
    return page.evaluate("""() => performance.getEntriesByType('navigation')
        .concat(performance.getEntriesByType('resource'))
        .reduce((total, request) => total + request.transferSize, 0)""")


@pytest.mark.parametrize("profile", ["escritorio", "cpu-x4", "movil-10mbps"])
def test_cold_load_and_export_budget(engine, launch_options, app_url, artifacts, profile):
    samples = []
    count = int(os.environ.get("EMS_PERF_SAMPLES", 5))
    assert count >= 1, "Se requiere al menos una muestra"
    for _ in range(count):
        problems = []
        with engine.launch(**launch_options) as browser:
            mobile = profile == "movil-10mbps"
            page = browser.new_page(viewport={"width": 390, "height": 844} if mobile else
                                    {"width": 1440, "height": 900}, accept_downloads=True)
            page.on("pageerror", lambda error: problems.append(str(error)))
            page.on("console", lambda event: problems.append(event.text) if event.type == "error" else None)

            def block_external(route):
                problems.append("Petición externa durante el recorrido")
                route.abort()

            page.route(re.compile(r"^https?://(?!127\.0\.0\.1:)"), block_external)
            cdp = page.context.new_cdp_session(page)
            cdp.send("Network.enable")
            cdp.send("Network.setCacheDisabled", {"cacheDisabled": True})
            cdp.send("Performance.enable")
            if profile != "escritorio":
                cdp.send("Emulation.setCPUThrottlingRate", {"rate": 4})
            if mobile:
                cdp.send("Network.emulateNetworkConditions", {
                    "offline": False, "latency": 80, "downloadThroughput": 1_250_000,
                    "uploadThroughput": 625_000, "connectionType": "cellular4g",
                })
            start = perf_counter()
            response = page.goto(app_url, timeout=90_000)
            assert response is not None and response.ok
            page.locator("#plus").click()
            expect(page.locator("#zoomLabel")).to_contain_text("133")
            interactive_ms = round((perf_counter() - start) * 1000)
            initial_bytes = transfer(page)
            assert 0 < initial_bytes <= BASELINE_TRANSFER_LIMIT
            dcl_ms = page.evaluate("performance.getEntriesByType('navigation')[0].domContentLoadedEventEnd")
            assert 0 < dcl_ms <= interactive_ms + 10
            cdp.send("HeapProfiler.collectGarbage")
            metrics = {row["name"]: row["value"] for row in cdp.send("Performance.getMetrics")["metrics"]}
            heap_mib = round(metrics["JSHeapUsedSize"] / 2**20, 2)
            assert heap_mib > 0

            start = perf_counter()
            select_region(page, "colombia")
            expect(page.locator("#zoomLabel")).to_contain_text("Colombia")
            colombia_ms = round((perf_counter() - start) * 1000)
            colombia_bytes = transfer(page) - initial_bytes
            assert colombia_bytes >= 0

            tab(page, "export-section")
            page.locator("#sizeMode").select_option("fit")
            page.locator("#dpi").select_option("300")
            export_times = {}
            for format, control in [("png", "png"), ("pdf", "pdfDirect")]:
                start = perf_counter()
                download(page, control, artifacts / f"timing.{format}")
                export_times[f"{format}_300_ms"] = round((perf_counter() - start) * 1000)

            assert not problems
            samples.append({
                "initial_bytes": initial_bytes, "dcl_ms": round(dcl_ms),
                "first_action_ms": interactive_ms, "colombia_ms": colombia_ms,
                "colombia_bytes": colombia_bytes, "js_heap_mib": heap_mib, **export_times,
            })

    summary = {}
    for name in samples[0]:
        values = [sample[name] for sample in samples]
        summary[name] = {"min": min(values), "median": median(values), "max": max(values)}
    print(json.dumps({"profile": profile, "samples": samples, "summary": summary}))


def test_large_synthetic_import_blocking_budget(page):
    select_region(page, "colombia")
    tab(page, "water-section")
    page.locator("details:has(#hydroFile) > summary").click()
    # Misma escala (~20 MB) que la medición H-09. Geometría íntegramente sintética.
    coordinates = [[round(-74 + i / 1000, 6), round(4 + i / 2000, 6)] for i in range(400)]
    line = feature("LineString", coordinates)
    copies = 20_000_000 // (len(json.dumps(line)) + 2)
    payload = json.dumps(collection(*([line] * copies))).encode()
    assert 19_900_000 <= len(payload) <= 20_100_000
    page.evaluate("""() => {
        let last = performance.now(), maxGap = 0, request;
        const frame = now => {
            maxGap = Math.max(maxGap, now - last);
            last = now;
            request = requestAnimationFrame(frame);
        };
        request = requestAnimationFrame(frame);
        window.emsStopFrameMonitor = async () => {
            await new Promise(resolve => requestAnimationFrame(resolve));
            cancelAnimationFrame(request);
            return maxGap;
        };
    }""")
    start = perf_counter()
    upload(page, "hydroFile", payload)
    expect(page.locator("#hydroStatus")).to_contain_text(f"{copies} registros de líneas", timeout=30_000)
    blocking_ms = page.evaluate("emsStopFrameMonitor()")
    elapsed_ms = round((perf_counter() - start) * 1000)
    # Detector de deterioro grave de la referencia local; H-09 sigue abierto.
    assert 0 < blocking_ms <= 10_000
    print(json.dumps({"import_bytes": len(payload), "max_frame_gap_ms": round(blocking_ms),
                      "import_elapsed_ms": elapsed_ms}))
