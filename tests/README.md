# Regresión de Educational Map Studio · T1

El arnés ejecuta la aplicación real en Chromium headless. Pytest aísla y clasifica los casos. Playwright acciona los controles, comprueba el DOM y descarga las exportaciones. La aplicación se sirve en un puerto efímero de loopback bajo `/educational-map-studio/`. El servidor, los navegadores y sus contextos se cierran al finalizar. Las salidas que pueden contener cartografía se crean en un directorio temporal externo al checkout y se eliminan al terminar.

El punto de partida es el [Issue #5](https://github.com/bugene99/educational-map-studio/issues/5), la [auditoría de Codex](../docs/audits/AUDITORIA_CODEX_V2.md) y la [revisión de Claude](../docs/audits/REVISION_CLAUDE_V2.md). Las funciones del servidor, la navegación, las exportaciones y los perfiles CDP se adaptaron de las [evidencias de Codex](../docs/audits/evidence/codex-v2/README.md). La matriz de impresión, los puntos territoriales, los tamaños en pt y la topología se adaptaron de las [evidencias de Claude](../docs/audits/evidence/claude-v2/README.md). Los scripts y archivos originales de esas auditorías se conservan.

## Instalar

Desde la raíz del repositorio, con Python 3.12, npm y las bibliotecas del sistema que requiere Chromium:

```sh
python3.12 -m venv /tmp/ems-test-venv
. /tmp/ems-test-venv/bin/activate
python -m pip install -r tests/requirements.txt
npm install --prefix "$VIRTUAL_ENV" --no-audit --no-fund --save-exact axe-core@4.10.3
python -m playwright install chromium
```

`python -m playwright install chromium` instala el navegador que Playwright 1.62.0 asocia a su paquete: según la [revisión de T1](https://github.com/bugene99/educational-map-studio/pull/15) es **Chrome for Testing 151.0.7922.34**, no el Chromium 156 con el que Codex fijó la línea base, y no se comprobó aquí. Para elegir el navegador usa `export EMS_CHROMIUM=/ruta/a/chromium`. La línea base se verificó con **Chromium 156.0.8078.79** (Codex) y con **Chrome for Testing 158.0.8127.88** (T1.1): las 20 huellas SVG y todos los resultados coincidieron, así que la dependencia de la versión exacta es menor de lo que se suponía. La cabecera de pytest identifica Python, Playwright y el blob y SHA-256 de `index.html`. El resumen muestra la versión del Chromium que usaron las pruebas si se abrió un navegador (`ems: …`). Si axe-core se instaló en otra ruta, define `EMS_AXE_PATH` con la ubicación de `axe.min.js`. Un paquete axe ausente o de otra versión falla cuando se prueba accesibilidad.

Las versiones de Python y de sus paquetes de prueba se documentan en [resultados de línea base](BASELINE.md) y [requirements.txt](requirements.txt). Las herramientas se instalan localmente para el arnés. Playwright y pyproj se distribuyen bajo Apache-2.0 y MIT, respectivamente. PyMuPDF se usa bajo AGPL y axe-core bajo MPL-2.0. No se añaden paquetes a la aplicación ni se copian sus distribuciones al repo.

## Ejecutar

```sh
./tests/run.sh
```

`run.sh` comprueba que las dependencias se importan con el `python` activo (o `EMS_PYTHON`) y falla con un mensaje claro si no. La suite se elige con `EMS_SUITE=functional|performance|all`; no pases `-m` ni `-n`. **No se admite ejecución en paralelo** (`pytest-xdist`): las pruebas comparten navegador y servidor por sesión. Cada prueba escribe en su propio subdirectorio de la raíz temporal externa (fixture `workdir`), de modo que no colisionan los nombres.

Para verificar que se está ejecutando el **HTML original** de v2.0, añade `--baseline-v2`. Esa opción comprueba el SHA-256 antes de abrir el navegador. En revisiones de desarrollo se omite la opción para probar el checkout actual contra los mismos contratos. Puedes pasar opciones de pytest como `-k svg_reference` o `--junitxml=/tmp/ems.xml`.

Ejecuta rendimiento por separado, sin otras cargas concurrentes:

```sh
EMS_SUITE=performance ./tests/run.sh --baseline-v2 -s
```

Un servidor local (`tests/appserver.py`) sirve el checkout bajo `/educational-map-studio/` y comprime con gzip **todo el texto** (HTML, CSS, JS, JSON, GeoJSON, TopoJSON, SVG y `text/*`), con `Vary: Accept-Encoding`, como GitHub Pages; las imágenes ráster no se recomprimen. `test_server.py` lo prueba en un directorio temporal aislado. Así los datos de T3 en `data/*.json` se medirán comprimidos.

La transferencia se registra con **tres cifras separadas**: `transferSize` (incluye cabeceras HTTP, ~300 B; es la del presupuesto de v2.0, 12.482.753 B), `encodedBodySize` (cuerpo gzip, 12.482.453 B; es el valor comparable con la meta de 3 MB de T6) y `decodedBodySize` (contenido descomprimido). La referencia de v2.0 no cambia.

El perfil usa cinco cargas frías por escenario con Chromium nuevo y caché desactivada. El perfil `movil-10mbps` emula móvil (viewport 390 × 844, `is_mobile` y toque) con CPU ×4 y red 10/5 Mbit/s. Registra mínimo, mediana y máximo de los bytes iniciales y los del cambio a Colombia, DCL, primera acción comprobada, cambio de región, heap JS tras GC y tiempos de descarga de PNG/PDF de 300 DPI. Incluye CPU ×1, CPU ×4 y viewport de 390 × 844 con CPU ×4, 10/5 Mbit/s y 80 ms por CDP. El límite de transferencia de **13.000.000 bytes** protege la referencia de v2.0 con margen. Para la importación sintética de unos 20 MB se usa un límite amplio de **10 s** entre fotogramas como detector de deterioro grave. Son presupuestos de prueba de esta línea base. El objetivo futuro de 3 MB y los tiempos objetivo de producto no se usan como condición de paso de T1.

## Contrato con T3: símbolos internos de `index.html`

Las pruebas leen siete símbolos globales de `index.html`, y **solo** a través de `support.Internals` (función `internals(page)`): `project`, `svgBlob`, `printLayout`, `exportView`, `countries`, `embeddedDepartments` y `embeddedNational`. `test_internal_symbol_contract` fija la lista y el tipo de cada uno. Si T3 los encapsula (módulos ES, IIFE, carga asíncrona de `data/`), debe **conservarlos con la misma firma y semántica** como globales de script clásico o exponer una interfaz de pruebas mínima y documentada, y adaptar `support.py` en el mismo PR. Cualquier otro cambio de `tests/` en T3 requiere revisión aparte. Si los datos pasan a cargarse de forma asíncrona, la aplicación necesitará una señal de disponibilidad (p. ej. `data-ready`), cambio que debe aprobarse en T3; este PR no toca la aplicación.

## Sensibilidad del arnés

`python tests/mutation_check.py` reproduce en copias temporales fuera del repositorio las cinco mutaciones M1–M5 de la revisión (inversa de Robinson, rueda, PNG rápido, margen de impresión y cita de Freire) y exige que falle la aserción prevista en el cuerpo de la prueba objetivo. Un error de configuración, recolección, preparación o cierre invalida el resultado. `--full` ejecuta la suite funcional completa sobre cada copia. No se guardan copias mutadas.

## Huellas SVG y diagnóstico por capa

`svg-baseline.json` guarda, por escenario, la huella total (`states`) y un resumen semántico por capa sin geometrías (`layers`: grupo, número de `path`, vértices, bbox redondeado, textos y atributos de estilo). Si una huella cambia, el fallo nombra las capas afectadas. Hay **20 estados distintos** (comprueba `test_svg_reference_states_are_distinct`). `estilo-mono` se sustituyó por `colombia-azul` porque era idéntico a `mundo`; las otras 19 huellas no cambiaron. Para regenerar con justificación: `./tests/run.sh -k serialized_svg_reference --record-svg /tmp/huellas.json` y copiar el resultado a `svg-baseline.json`, explicando cada diferencia.

## Cobertura y resultados esperados

| Grupo de la revisión | Aserción o evidencia mantenida |
| --- | --- |
| Inventario funcional y consola | Estado inicial y firma, cinco ámbitos geográficos, búsqueda, estilos, capas, catálogo y variantes de ríos, zoom mediante botones, arrastre con ratón y toque, centrado, vista ampliada y diálogos. Se registran errores JS, errores de consola e intentos de red a terceros en los recorridos. |
| Referencia cartográfica | Tamaño y SHA-256 de la salida de `svgBlob` en 20 estados, incluidos continentes, países, Colombia, departamentos, variantes territoriales y estilos. Hash del SVG en lugar de capturas con datos sin permiso confirmado. |
| Proyecciones | PROJ como referencia de Robinson con meridiano 10° E y EPSG:9377. Se incluyen polos, corte e interpolación. El ángulo de la rosa y la escala visible ejercitan la inversa y sus consumidores. |
| Exportaciones | 20 casos de Carta, Oficio, Legal, A4 y personalizado, en ambas orientaciones a 300/600 DPI, más 4:3 y 3:4 en A4 y un tamaño `exact` válido. Se activan los tres botones de exportación y se verifican página, medidas, imagen, centrado, márgenes, dimensiones en píxeles, pHYs, `viewBox` y rutas SVG. La vista previa y los encuadres íntegro y manual tienen casos independientes. |
| Impresión nativa | Carta y A4 con cinco proporciones, más configuración predeterminada de Colombia. Se comprueban papel y contenido visible en alguna página antes de evaluar la paginación. Cada combinación de Carta y A4 reutiliza ese PDF para comprobar los márgenes. |
| Texto impreso y superposiciones | Conversión de SVG a puntos, medida de placas, ausencia de solape entre las cajas de rótulos departamentales y control de título largo. El mínimo de 6 pt es provisional y se usa para documentar H-10. |
| Importación | GeoJSON sintético, líneas, polígonos de agua y ríos anchos, capa departamental válida, valores fuera de rango, datos duplicados, tipo incorrecto y conservación de la última capa válida. La prueba de rendimiento mide el archivo grande. |
| Puntos territoriales | Controles de pertenencia de la vista de facto observada en el blob de v2.0, y los polígonos «Isla Serranilla» (`SER`) y «Bajo Nuevo» (`BJN`) con sus nombres y puntos interiores, que fallan si cambian. Son una referencia de regresión geométrica. El tratamiento jurídico y la versión por defecto requieren aprobación separada. |
| Topología e islas | 33 geometrías válidas, unión sin huecos internos, diferencia de área y umbral de solape de 0,01 km², y cuatro puntos de control insulares. |
| Funciones sin aserción previa (RT1-03) | Escala gráfica y numérica en mundo, Japón, un departamento y Colombia; rueda con el mapa bloqueado y desbloqueado; PNG rápido frente al botón PNG con comparación de píxeles RGBA; márgenes de la impresión nativa (banda de 7–9 mm en 10 combinaciones). |
| Accesibilidad y adaptación | Ocho anchuras, navegación por teclado, foco al cerrar el diálogo, acceso a PNG en el ancho mínimo y reglas A/AA de axe en pestañas y vista previa móvil. La prueba automática cubre una parte de WCAG. |

### Cómo interpretar los fallos

- **PASS** indica que se verificó un contrato de la referencia.
- **XFAIL** identifica un síntoma comprobado de v2.0. Cada marca es estricta y se limita a la excepción `KnownBaselineFailure`, que la prueba solo emite al reconocer ese síntoma. Un timeout, un error de consola o un resultado inesperado siguen siendo fallos.
- **XPASS** falla la ejecución. Al corregir un defecto, elimina su marca y conserva la aserción del resultado esperado.

Casos marcados: H-04 (paginación nativa), H-08 (rango y duplicación), H-10 (legibilidad impresa), H-11 (capitalización y etiquetas ambiguas), H-16 (búsqueda sin resultados), H-19 (título extremo), los dos casos independientes de créditos ausentes de PNG y PDF (T5) y los dos puntos insulares de Malpelo y Gorgona, que el contorno de v2.0 no cubre. Estos dos últimos están **pendientes de decisión cartográfica** de Nicolás: la prueba mide cobertura geométrica y no afirma soberanía ni qué debe contener el contorno.

## Alcance pendiente (RT1-06)

El arnés ejecuta solo Chromium. Firefox y WebKit (y la opción `--browser` con el marcador `chromium_only` para CDP, `page.pdf()` y rendimiento) quedan para una tarea posterior: no se ejecutaron pruebas en esos motores y no se afirma nada sobre ellos. Tampoco se probó en dispositivos físicos. Un perfil móvil emulado no equivale a uno real. El resto de hallazgos de arquitectura, fuentes y licencia siguen en las auditorías.

### Revisar un cambio de huellas

Un cambio de huella señala una diferencia en el SVG exportado. Investiga el estado afectado y contrasta las salidas en privado. Para un cambio deliberado y aprobado, genera las huellas candidatas fuera del repo y revisa su diff antes de sustituir el JSON:

```sh
./tests/run.sh -k test_serialized_svg_reference --record-svg /tmp/ems-svg-candidate.json
diff -u tests/svg-baseline.json /tmp/ems-svg-candidate.json
```

El registro contiene únicamente bytes y SHA-256 por estado. No uses la regeneración para convertir una diferencia inexplicada en una referencia aprobada. Para PNG y PDF se comparan propiedades semánticas, ya que fecha, codificación u otros metadatos pueden variar.

## Limitaciones

El arnés actual usa Chromium. Firefox, WebKit, dispositivos físicos, impresión en papel y lector de pantalla requieren pruebas separadas. La topología comprueba el conjunto embebido y los puntos insulares comprueban cobertura en coordenadas concretas. Los resultados no certifican la fecha, procedencia, licencia ni exactitud limítrofe de la fuente. La equivalencia de Hausdorff a escala impresa será necesaria al cambiar o simplificar geometrías. El heap de JS no representa memoria residente total, memoria GPU ni picos de 600 DPI. La simulación de red no reproduce un dispositivo físico.

Consulta las dos ejecuciones de referencia en [BASELINE.md](BASELINE.md).
