# Evidencias de la revisión T1 · Claude Code

Material de apoyo de [REVISION_T1_CLAUDE.md](../../REVISION_T1_CLAUDE.md). No contiene geometrías, capturas, exportaciones ni copias de `index.html`. Los archivos JUnit completos, los registros de pytest y las copias mutadas se generaron en `/tmp` y no se versionan.

| Archivo | Contenido |
| --- | --- |
| `mutate.py` | Crea, fuera del repositorio, cinco copias de `index.html` con un único cambio cada una (M1–M5). Verifica que cada fragmento sustituido aparece exactamente una vez. |
| `extra_checks.py` | Comprobaciones que la suite no hace: accesibilidad de los símbolos internos que usan las pruebas, escala gráfica en vista mundial y de país, zoom con rueda y tamaño del SVG exportado de un país. |
| `resumir_junit.py` | Resume archivos JUnit por identificador de prueba y lista las diferencias frente a la primera ejecución. |
| `resultados/ejecuciones.json` | Resultado por grupo de las dos ejecuciones funcionales, la de rendimiento y las cinco mutaciones. |
| `resultados/rendimiento.json` | Mínimo, mediana y máximo de cinco muestras frías por perfil y la importación sintética de unos 20 MB. |
| `resultados/comprobaciones_adicionales.json` | Salida de `extra_checks.py` sobre el blob `ff903cf5…`. |
| `resultados/mutante_M1_escala.json` | Escala de Japón con la mutación M1, para demostrar que no es un mutante equivalente. |

## Reproducción

Entorno: Linux x86_64 (4 CPU, 15 GiB), Python 3.12.3, dependencias de `tests/requirements.txt` sin cambios, axe-core 4.10.3 y Chrome for Testing **158.0.8127.88** (`/opt/pw-browsers/chromium`). `python -m playwright install chromium` no pudo descargar el navegador de Playwright 1.62.0 (Chrome for Testing 151.0.7922.34) porque el proxy del entorno bloquea `cdn.playwright.dev`.

```sh
python3.12 -m venv /tmp/ems-test-venv && . /tmp/ems-test-venv/bin/activate
python -m pip install -r tests/requirements.txt
npm install --prefix "$VIRTUAL_ENV" --no-audit --no-fund --save-exact axe-core@4.10.3
export EMS_CHROMIUM=/opt/pw-browsers/chromium

./tests/run.sh --baseline-v2 -q --junitxml=/tmp/ems-run1.xml
./tests/run.sh --baseline-v2 -q --junitxml=/tmp/ems-run2.xml
./tests/run.sh --baseline-v2 -m performance -q -s --junitxml=/tmp/ems-perf.xml

python -I docs/audits/evidence/claude-t1/mutate.py "$PWD" /tmp/ems-mutants
for m in /tmp/ems-mutants/*/; do "$m/tests/run.sh" -q --junitxml="/tmp/ems-mut-$(basename "$m").xml"; done

python -I docs/audits/evidence/claude-t1/extra_checks.py "$PWD" /tmp/ems-extra.json
```

Las mutaciones solo existen en `/tmp/ems-mutants`. Ninguna se aplicó al repositorio.
