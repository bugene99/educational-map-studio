# Impresión nativa del mapa

Desde el menú de impresión del navegador, la página toma las medidas elegidas en Exportar e imprimir. El mapa usa el encuadre completo, aunque el editor esté ampliado, y recupera el encuadre del editor al cerrar la impresión. La vista previa y las descargas conservan su propio encuadre.

El modo «Ajustar a la hoja» reserva sitio para los créditos. En modo «Ancho exacto» se conserva el ancho seleccionado cuando mapa y créditos caben en la hoja. Si no caben, el panel lo indica al instante, con el ancho máximo para imprimir y un botón que lo propone sin cambiar nada por sí solo, y la impresión muestra un aviso. El panel y la impresión usan el mismo cálculo (`nativePrintSpace`, con la banda de créditos). Las descargas digitales (SVG, PNG, PDF directo) no cambian. En el diálogo del navegador, conserva el papel seleccionado y la escala al 100 %.

## Comprobaciones

```sh
./tests/run.sh -k native_print
```

La matriz de impresión usa Playwright con Chromium 156.0.8078.79. Cada PDF se rasterizó con MuPDF y Poppler a 45 DPI. Se comprobaron el tamaño de la hoja, el centrado y las dimensiones del fondo del mapa, la proporción, los márgenes, los títulos, las escalas, los puntos cardinales y los créditos. Las opciones automáticas de orientación y proporción forman parte de la matriz. Las capturas se rasterizaron con Poppler a 1050 px en el lado mayor.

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
- **Resultado en Chromium 156:** 270 combinaciones principales sin fallos (hoja única, tamaño, proporción, mapa y créditos dentro del margen, créditos de texto, atribución de WaterwayMap/OSM solo con río visible, contenido y márgenes). 180 casos límite sin fallos: para 90 combinaciones de Colombia, el ancho exacto en `floor(máximo, 2 decimales)` imprime y `+0,05 cm` avisa, en el panel y en la hoja.
- Comando:

```sh
EMS_CHROMIUM=/ruta/a/chromium python docs/audits/evidence/print-page-fit/matriz_impresion.py --salida resultados.json
```

### Pruebas del árbol (`tests/` de `main`)

`./tests/run.sh`: 93 aprobadas y 14 XFAIL, incluida la prueba nueva `test_native_print_exact_width_near_limit_matches_panel`. Los 16 bloques cartográficos conservan el SHA-256 de `main`.

### Adaptación pendiente del PR #19 (sin modificar esa rama)

Al integrar este PR con el arnés del #19 hay que adaptar, en una tarea de Codex:

1. **`tests/test_exports.py`:** conflicto de contenido. El #19 usa `page.pdf(format=paper)`; aquí se usa `prefer_css_page_size=True`, que respeta la hoja, la orientación y el margen de `printLayout()`.
2. **Márgenes:** las pruebas del #19 esperan 7–9 mm laterales e inferior (el `@page` de 8 mm de v2.0). Ahora el margen es el elegido en el panel (1 cm por defecto). Deben leerlo de `printLayout()`.
3. **Mutación M4:** `mutation_check.py` busca `@page{size:landscape;margin:8mm}`, que ya no existe. Debe mutar el margen de `printLayout()` (por ejemplo, el valor por defecto de `#marginCm`) y esperar `MutationAssertion` en las pruebas de márgenes.
4. **XFAIL H-04:** al corregirse la paginación, las marcas `TWO_PAGES` del #19 dejan de aplicar (serían XPASS estrictos y fallarían).

### Decisiones del proyecto aplicadas

Las pruebas con impresoras físicas son opcionales y no condicionan la aprobación. Se prioriza la calidad de los archivos digitales (SVG, PNG, PDF) para Word, Google Docs y Canva, que no cambian. Un solo mensaje describe cada situación.
