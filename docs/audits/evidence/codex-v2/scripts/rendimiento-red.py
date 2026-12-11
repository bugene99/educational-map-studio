"""Perfil de carga fría en Chromium. Ejecutar sin otras pruebas en paralelo."""
import json
from pathlib import Path
from time import perf_counter
from playwright.sync_api import sync_playwright

out = Path(__file__).resolve().parent
url = "http://127.0.0.1:3012/educational-map-studio/"
samples = {}
with sync_playwright() as w:
    for rate in (4,):
        series = []
        for i in range(3):
            b = w.chromium.launch(executable_path="/usr/bin/chromium")
            p = b.new_page(viewport={"width":390,"height":844})
            d = p.context.new_cdp_session(p)
            d.send("Network.enable")
            d.send("Network.setCacheDisabled", {"cacheDisabled": True})
            d.send("Network.emulateNetworkConditions", {"offline":False,"latency":80,"downloadThroughput":1250000,"uploadThroughput":625000,"connectionType":"cellular4g"})
            d.send("Emulation.setCPUThrottlingRate", {"rate":rate})
            d.send("Performance.enable")
            t0 = perf_counter()
            p.goto(url,timeout=90000)
            p.click("#plus",timeout=20000)
            assert "133" in p.inner_text("#zoomLabel")
            interactive = round((perf_counter()-t0)*1000)
            nav = p.evaluate("""() => {
              const n=performance.getEntriesByType('navigation')[0];
              return Object.fromEntries(['responseEnd','domInteractive','domContentLoadedEventEnd',
                'loadEventEnd','transferSize','encodedBodySize','decodedBodySize'].map(k=>[k,Math.round(n[k])]));
            }""")
            paint = p.evaluate("Object.fromEntries(performance.getEntriesByType('paint').map(x=>[x.name,Math.round(x.startTime)]))")
            metrics = {m["name"]:m["value"] for m in d.send("Performance.getMetrics")["metrics"]}
            mem = {k:round(metrics[k]/1048576,2) for k in ("JSHeapUsedSize","JSHeapTotalSize")}
            d.send("Memory.getDOMCounters")
            before=perf_counter()
            p.select_option("#scope","colombia")
            assert "Colombia" in p.inner_text("#zoomLabel")
            switch=round((perf_counter()-before)*1000)
            nav2 = p.evaluate("performance.getEntriesByType('resource').map(r=>r.name)")
            series.append(nav|paint|mem|{"playwright_ms":interactive,"colombia_ms":switch,"resource":nav2,
                                                "Nodes":metrics["Nodes"]})
            b.close()
        samples[rate]=series
        (out/"rendimiento-red.json").write_text(json.dumps(samples,indent=2))
        print(rate, series, flush=True)
