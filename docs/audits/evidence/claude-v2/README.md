# Evidencias de la revisión de Claude (v2)

Material complementario de [REVISION_CLAUDE_V2.md](../../REVISION_CLAUDE_V2.md). La revisión cubre el [PR #3](https://github.com/bugene99/educational-map-studio/pull/3) en el commit `3a76c116ee818a30168a1d8127672be70f6044de` y el `index.html` de `main` (`417e1a8a663ba50b129ac26fde991632f4637060`), blob `ff903cf5d0a32161b52bd58d0c1fdf76342dcf5b`, SHA-256 `9cbd8546eab649c9e40ffb1dba953bacd9ab687ef43c80eeabca0b58758e3a08`.

## Qué contiene esta carpeta

Solo hay scripts y resultados JSON sin geometrías. Las capturas con cartografía, los PDF, PNG y SVG exportados y las copias del HTML se quedaron fuera del repositorio. El motivo es que los permisos de redistribución de los datos todavía no están verificados ([CREDITOS.md](../../../../CREDITOS.md)).

| Resultado | Script | Contenido |
| --- | --- | --- |
| [reproduccion_codex.json](resultados/reproduccion_codex.json) | `auditar.py` y `complementar.py` de Codex | 39 comparaciones funcionales con los resultados publicados por Codex. Incluye las medianas de rendimiento de ambas ejecuciones. |
| [rendimiento-repeticion.json](resultados/rendimiento-repeticion.json) · [rendimiento-red-repeticion.json](resultados/rendimiento-red-repeticion.json) | `rendimiento.py` y `rendimiento-red.py` de Codex | Muestras completas de la repetición. |
| [proyecciones-repeticion.json](resultados/proyecciones-repeticion.json) | `proyecciones.py` de Codex | Discrepancias con PROJ. Coinciden byte a byte con las de Codex tras normalizar el JSON. |
| [claude_v2.json](resultados/claude_v2.json) | [claude_v2.py](scripts/claude_v2.py) | Impresión nativa con la configuración por defecto, tamaño impreso de los textos en puntos tipográficos, títulos y nombres, pertenencia de puntos en territorios disputados, tamaño del SVG por región, píxeles de lienzo por papel y DPI, e importación sintética de 20 MB. |
| [impresion_nativa_proporcion.json](resultados/impresion_nativa_proporcion.json) | [impresion_proporcion.py](scripts/impresion_proporcion.py) | Número de páginas de la impresión nativa según la proporción del mapa. |
| [sahara_limites.json](resultados/sahara_limites.json) | [sahara_limites.py](scripts/sahara_limites.py) | Límites de entidades seleccionadas y puntos de control del Sahara Occidental. |
| [alcance_catalogo_robinson.json](resultados/alcance_catalogo_robinson.json) | [alcance_catalogo.py](scripts/alcance_catalogo.py) | Si los trazados CNMH en Robinson llegan a mostrarse en algún estado seleccionable. |
| [datos_v2.json](resultados/datos_v2.json) | [datos_v2.py](scripts/datos_v2.py) | Tamaño de cada bloque de datos, duplicación de vértices, decimales, simulación de reducción y topología departamental con Shapely. |

## Entorno

Contenedor Linux x86_64 (kernel 6.18), Intel Xeon a 2,10 GHz, 4 vCPU y 15 GiB de RAM. Python 3.13.18, Playwright para Python 1.66.0 y Chrome for Testing 158.0.8127.88 en modo headless. Además: PyMuPDF (`importlib.metadata` informa 2.2), Pillow 13.0.0, pyproj 3.8.0, Shapely 2.2.0 y axe-core 4.10.3, obtenido de npm como indica el índice de Codex. No había GDAL, Firefox ni WebKit disponibles.

## Reproducción

1. Sigue la sección «Regeneración en local» de las [evidencias de Codex](https://github.com/bugene99/educational-map-studio/blob/3a76c116ee818a30168a1d8127672be70f6044de/docs/audits/evidence/codex-v2/README.md). El único cambio que hice en los scripts de Codex fue sustituir la ruta `/usr/bin/chromium` por la del ejecutable local.
2. Copia los scripts de esta carpeta al mismo directorio temporal, que debe quedar fuera del repositorio, y define `EMS_CHROMIUM` con la ruta del ejecutable de Chromium.
3. Con `servidor.py` activo en `127.0.0.1:3012`, ejecuta en serie y sin otras pruebas simultáneas:

```sh
python claude_v2.py
python impresion_proporcion.py
python sahara_limites.py > sahara_limites.json
python alcance_catalogo.py
python datos_v2.py index.html
```

`claude_v2.py` y `impresion_proporcion.py` generan PDF de impresión nativa con cartografía (`nativa-*.pdf`, `tmp.pdf`). No los incorpores al repositorio. `datos_v2.py` no usa navegador. Lee el HTML localmente y solo escribe métricas.

## Limitaciones

- `topologia.py` de Codex no se ejecutó porque requiere GDAL. La validez y los huecos departamentales se comprobaron con Shapely, que usa la misma biblioteca GEOS.
- `firefox.py` no se ejecutó porque no había Firefox. No hubo WebKit, Safari, dispositivos físicos, impresora ni lector de pantalla.
- Las áreas en km² de `datos_v2.json` son aproximadas, calculadas como grados² × 111,32². Sirven para detectar discrepancias, no para medir superficie oficial.
- La simulación de reducción opera sobre el texto del HTML. No es un conjunto de datos optimizado ni demuestra que haya equivalencia visual.
