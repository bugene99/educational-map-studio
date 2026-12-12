# Impresión nativa del mapa

Desde el menú de impresión del navegador, la página toma las medidas elegidas en Exportar e imprimir. El mapa usa el encuadre completo, aunque el editor esté ampliado, y recupera el encuadre del editor al cerrar la impresión. La vista previa y las descargas conservan su propio encuadre.

El modo «Ajustar a la hoja» reserva sitio para los créditos. En modo «Ancho exacto» se conserva el ancho seleccionado cuando mapa y créditos caben en la hoja. Si no caben, el panel lo indica al instante, con el ancho máximo para imprimir y un botón que lo propone sin cambiar nada por sí solo, y la impresión muestra un aviso. El panel y la impresión usan el mismo cálculo (`nativePrintSpace`, con la banda de créditos). Las descargas digitales (SVG, PNG, PDF directo) no cambian. En el diálogo del navegador, conserva el papel seleccionado y la escala al 100 %.

## Comprobaciones

```sh
./tests/run.sh -k native_print
```

La matriz original de Codex usó Playwright con Chromium 156.0.8078.79 (su script no está versionado). La matriz reproducible de este directorio usa el Chromium indicado en `matriz_resultados.json` (ver «Procedencia de las versiones»). Esa comprobación histórica rasterizó cada PDF con MuPDF y Poppler a 45 DPI (ver «Diferencias metodológicas de la evidencia»). Se comprobaron el tamaño de la hoja, el centrado y las dimensiones del fondo del mapa, la proporción, los márgenes, los títulos, las escalas, los puntos cardinales y los créditos. Las opciones automáticas de orientación y proporción forman parte de la matriz. Las capturas se rasterizaron con Poppler a 1050 px en el lado mayor.

La auditoría local comparó por SHA-256 los 16 bloques cartográficos contra `main` en `ffd44de`. Se usó el arnés de #19 en una copia temporal y las evidencias se generaron con el HTML posterior al retiro del CNMH.

## Resultados

- **270 combinaciones aprobadas**. Cinco papeles (Carta, Oficio, Legal, A4 y personalizado), tres opciones de orientación y seis de proporción, repetidas para mundo, Colombia y Antioquia.
- **Tres casos adicionales aprobados**. Personalizado vertical con ancho exacto de 12,3 cm y margen cero a 390 px, papel compacto horizontal de 8 × 12 cm y leyenda territorial en A4.
- **12 pruebas nativas aprobadas** en la rama. **60 pruebas reutilizadas del PR #19 y 8 comprobaciones finales aprobadas**, incluidas vista normal, vista previa, PNG, PDF directo y las huellas SVG.

## Capturas

| Mundo · A4 horizontal 4:3 | Colombia · Carta horizontal 1:1 | Antioquia · personalizado vertical 3:4 |
| --- | --- | --- |
| [Mapa impreso](mundo-a4.png) | [Mapa impreso](colombia-carta.png) | [Mapa impreso](antioquia-personalizado.png) |

## Límites

La verificación se hizo en PDF. Una impresora física puede imponer márgenes adicionales. Firefox ESR no pudo ejecutar el contenido en el entorno de pruebas y WebKit no estaba disponible.

## Corrección de la revisión independiente (12 de diciembre de 2026)

La revisión del PR #26 halló que el panel decía «El mapa cabe» en casos donde la impresión no cabía por la banda de créditos (A4 horizontal, 3:4, 14,2 cm). Ahora el panel y `beforeprint` comparten `nativePrintSpace()`. En modo exacto el panel avisa de inmediato, propone el ancho máximo (botón «Usar ancho máximo que cabe») y no modifica el ancho elegido. En «Ajustar a la hoja» no hay aviso, porque el ajuste es automático.

### Matriz reproducible

- Script: [`matriz_impresion.py`](matriz_impresion.py). Resultados: [`matriz_resultados.json`](matriz_resultados.json).
- **Procedencia:** script **nuevo**, escrito en esta revisión. El script original de las 270 combinaciones de Codex no está versionado ni disponible. Esta matriz cubre las mismas dimensiones (3 regiones × 5 papeles × 3 orientaciones × 6 proporciones = 270), pero no reproduce literalmente sus comprobaciones. Usa solo MuPDF.
- **Resultado en Chromium 158.0.8127.88** (`matriz_resultados.json`): 270 combinaciones principales sin fallos (hoja única, tamaño, proporción, mapa y créditos dentro del margen, créditos de texto, atribución de WaterwayMap/OSM solo si la capa del río Bogotá es visible, contenido y márgenes). 180 casos límite sin fallos: para 90 combinaciones de Colombia, el ancho exacto en `floor(máximo, 2 decimales)` imprime y `+0,05 cm` avisa, en el panel y en la hoja.
- Comando:

```sh
EMS_CHROMIUM=/ruta/a/chromium python docs/audits/evidence/print-page-fit/matriz_impresion.py --salida resultados.json
```

### Pruebas del árbol (`tests/` de `main`)

`./tests/run.sh`: 109 aprobadas y 14 XFAIL (93 antes de esta corrección más 16 pruebas nuevas, de las que 7 fallaban con `2b4cd77` y 9 ya pasaban), incluidas las pruebas de exportación PNG, SVG y PDF directo y las huellas SVG sin cambios. Los 16 bloques cartográficos conservan el SHA-256 de `main`.

### Adaptación pendiente del PR #19 (sin modificar esa rama)

Al integrar este PR con el arnés del #19 hay que adaptar, en una tarea de Codex:

1. **`tests/test_exports.py`:** conflicto de contenido. El #19 usa `page.pdf(format=paper)`; aquí se usa `prefer_css_page_size=True`, que respeta la hoja, la orientación y el margen de `printLayout()`.
2. **Márgenes:** las pruebas del #19 esperan 7–9 mm laterales e inferior (el `@page` de 8 mm de v2.0). Ahora el margen es el elegido en el panel (1 cm por defecto). Deben leerlo de `printLayout()`.
3. **Mutación M4:** `mutation_check.py` busca `@page{size:landscape;margin:8mm}`, que ya no existe. Debe mutar el margen de `printLayout()` (por ejemplo, el valor por defecto de `#marginCm`) y esperar `MutationAssertion` en las pruebas de márgenes.
4. **XFAIL H-04:** al corregirse la paginación, las marcas `TWO_PAGES` del #19 dejan de aplicar (serían XPASS estrictos y fallarían).

### Decisiones del proyecto aplicadas

Las pruebas con impresoras físicas son opcionales y no condicionan la aprobación. Se prioriza la calidad de los archivos digitales (SVG, PNG, PDF) para Word, Google Docs y Canva, que no cambian. Un solo mensaje describe cada situación.

## Corrección de la segunda revisión (commit posterior a `2b4cd77`)

La revisión de Codex sobre `2b4cd77` halló tres problemas.

1. **Hoja sin espacio.** Con papel de 3 × 3 cm y margen de 1 cm, el panel decía «El mapa cabe» aunque, tras reservar los créditos, no quedaba espacio, y el PDF mostraba un aviso recortado. Ahora `setPaper()` usa el mismo cálculo que `beforeprint`: si `printLimit()` es menor que 0,1 cm, el panel dice «En esta hoja no queda espacio para el mapa y sus créditos», deshabilita «Imprimir» y oculta el botón de ancho máximo. El aviso de impresión usa el mismo texto y se adapta al tamaño de la hoja (relleno y tipografía), sin recortarse. Medidas vacías, negativas o con margen igual o mayor que la mitad de la hoja se declaran inválidas en ambos sitios. Las descargas digitales no cambian.
2. **Atribución hidrográfica.** El crédito de WaterwayMap/OpenStreetMap (ODbL) del río Bogotá se añadía siempre que había ríos visibles en Colombia. Ahora `bogotaVisible()` lo exige solo si esa capa se dibuja: ríos activados, modo «Un río» o «Resaltar un río» y río Bogotá elegido. Con solo el Magdalena, con todos los ríos (ejes de Natural Earth) o sin ríos no aparece. Natural Earth y la autoría se mantienen siempre. Casos probados: Magdalena, Bogotá, Bogotá resaltado sobre los demás ríos, todos los ríos y sin ríos. **Pendiente (DECISIONES.md):** el crédito ODbL dentro del PNG y del PDF directo sigue sin implementarse; este cambio solo afecta a la impresión nativa. **Limitación:** la descripción `<desc>` de los metadatos SVG (texto no visible, fijado por las huellas `svg-after-cnmh.json` y por `test_river_catalog_and_representations`) sigue citando WaterwayMap/OSM siempre que haya ríos en Colombia: sobreatribuye, no omite nada exigido por la licencia. Ajustarla exigiría volver a registrar las huellas SVG; queda como decisión pendiente.
3. **Versión de Chromium.** Dos entornos distintos generaron evidencias. Codex verificó con Chromium 156.0.8078.79. El `matriz_resultados.json` del commit `7a190b7` lo generó el entorno de Claude Code con Chromium **158.0.8127.88** (`/opt/pw-browsers/chromium`), pero este README decía 156 por error. Se corrige el texto, no el resultado: el JSON anterior se conserva sin cambios como `matriz_resultados_2b4cd77.json` (270 y 180 sin fallos, solo con el script de entonces). `matriz_resultados.json` es la nueva ejecución, con las comprobaciones nuevas, y registra versión y ejecutable. No se afirma que 156 y 158 den resultados idénticos; la comparación entre ambas versiones queda como pendiente de Codex si la quiere.

### Procedencia de las versiones

| Evidencia | Chromium | Quién |
| --- | --- | --- |
| Matriz original de 270 combinaciones (script no versionado) | 156.0.8078.79 | Codex |
| `matriz_resultados_2b4cd77.json` | 158.0.8127.88 | Claude Code |
| `matriz_resultados.json` (esta corrección) | 158.0.8127.88 | Claude Code |

### Resultados de esta corrección

- Matriz: 270 principales, 180 límite, 6 de atribución y 10 de hojas pequeñas o inválidas, sin fallos.
- Pruebas de regresión nuevas en `tests/test_exports.py` (hojas sin espacio, medidas inválidas, hoja pequeña válida y seis combinaciones de ríos). **Control contra `2b4cd77`** (Codex, mismas 16 pruebas en copia temporal): **7 fallaban** (cuatro de hoja sin espacio, Magdalena solo, Magdalena resaltado y todos sin Bogotá) y **9 ya pasaban**. Corrige la afirmación anterior de que las 16 fallaban con el código previo; las 16 pasan con el código actual.

## Diferencias metodológicas de la evidencia

Hay dos evidencias de rasterización que no son equivalentes ni comparables en tolerancias:

| Aspecto | Comprobación histórica (matriz original de Codex) | Matriz actual (`matriz_impresion.py`) |
| --- | --- | --- |
| Rasterizadores | MuPDF y Poppler | Solo MuPDF (`fitz`) |
| Resolución | 45 DPI | 50 DPI, en escala de grises |
| Script | No versionado ni disponible | Versionado en este directorio |
| Chromium | 156.0.8078.79 | 158.0.8127.88 |
| Reproducida por | No reproducible desde el repositorio | Codex reprodujo 466/466 sin diferencias con los JSON versionados |

- Las tolerancias en píxeles (márgenes, centrado, tamaño del fondo) dependen de la resolución: a 50 DPI un píxel equivale a menos superficie que a 45 DPI. Un resultado de una matriz no valida literalmente al de la otra.
- La matriz actual no incluye Poppler. Codex tampoco reprodujo Poppler, Firefox, WebKit ni impresoras físicas. La comprobación con Poppler queda como evidencia histórica, no como resultado reproducido.
- Las capturas PNG se rasterizaron con Poppler a 1050 px en el lado mayor y son ilustrativas, no entran en las comprobaciones numéricas.

## Procedimiento de integración posterior con #19 y #16

Este PR no modifica las ramas de #19 ni de #16. Procedimiento propuesto, sujeto a la autorización de Nicolás para cada merge y a revisión independiente:

1. **Orden recomendado:** integrar primero #26 (arreglo funcional acotado) y después reconciliar #19 y #16 sobre el `main` resultante. Si Nicolás decide otro orden, repetir los pasos de reconciliación en el PR que se integre después.
2. **#19 (`87df15f`)**, `tests/` únicamente. Ambas ramas modifican líneas coincidentes de `tests/test_exports.py`:
   - Conservar las 29 pruebas nativas de #26 (13 anteriores y 16 nuevas).
   - Adaptar las 11 pruebas nativas del arnés de #19 (6 fallan por márgenes y 5 por esperar orientación horizontal) para leer papel, orientación y margen de `printLayout()`, y usar `prefer_css_page_size=True`.
   - Revisar las marcas XFAIL H-04 (`TWO_PAGES`): al corregirse la paginación serían XPASS estrictos.
   - Sustituir el ancla de la mutación M4 en `tests/mutation_check.py` (`@page{size:landscape;margin:8mm}` ya no existe) por una mutación del margen de `printLayout()`.
   - Repetir la suite completa y las mutaciones M1–M5. Codex no ejecutó mutaciones en su revisión.
3. **#16 (`fdf5f87`)**: no comparte archivos con #26. Su `REFERENCE_SHA256` corresponde a `ffd44de`. Tras integrar #26, actualizar la referencia y las evidencias derivadas según el procedimiento de ese PR sobre el HTML que Nicolás autorice, preservando los 16 bloques cartográficos (que no cambian en #26). El SHA-256 del HTML completo de esta rama es `c393f09ef6cfc460bb1c920a43a2613ed09468956b0e047adaa4fb9339113835`.
4. GitHub indicaba que cada PR era integrable por separado con `main`. **No se probó un árbol fusionado** con los tres PR; hay que hacerlo antes de aprobar.

## Pendientes de atribución y metadatos

Estos puntos **no se resuelven en este PR** y no constituyen excepción de licencia ni de criterio cartográfico:

- **Metadatos SVG (`<desc>`):** sigue citando WaterwayMap/OpenStreetMap siempre que haya ríos en Colombia, aunque la capa del río Bogotá no se dibuje (sobreatribución; no omite nada exigido). Corregirlo requiere volver a registrar las huellas SVG (`svg-after-cnmh.json`) y ajustar `test_river_catalog_and_representations`. Tarea separada, con revisión independiente.
- **Crédito ODbL en PNG y PDF directo:** falta incorporar y verificar un crédito ODbL legible dentro del PNG y del PDF directo, según DECISIONES.md. Este PR solo cubre la impresión nativa. Los créditos visibles dentro del ráster no se verifican hoy (requerirían OCR); el XFAIL estricto de créditos de #19 (T5) lo recoge.
- Este documento no autoriza publicación ni merge.
