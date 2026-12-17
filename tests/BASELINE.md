# Resultados de la línea base v2.0

> HTML anterior al retiro del CNMH — histórico, no reproducible; no recuperar. Los comandos con `--baseline-v2` registran ejecuciones pasadas. Para probar la versión vigente, sigue [el README](README.md).

**Tarea:** [Issue #5](https://github.com/bugene99/educational-map-studio/issues/5). **Base de la rama:** `74be5c56b0b428dd012b72a83bb8e722f2e27d6b` de `main`. **HTML:** blob `ff903cf5d0a32161b52bd58d0c1fdf76342dcf5b`, SHA-256 `9cbd8546eab649c9e40ffb1dba953bacd9ab687ef43c80eeabca0b58758e3a08`.

## Entorno y comandos

11 de diciembre de 2026, Linux x86_64 6.18.64 en Codex Cloud, AMD EPYC 9V74 con cuota de 4 CPU y 32 GiB. Python 3.12.14, pytest 9.0.2, Playwright 1.62.0, Chromium 156.0.8078.79 headless, axe-core 4.10.3, PyMuPDF 1.26.6, Pillow 13.0.0, PROJ 9.5.1 (pyproj 3.7.2) y GEOS 3.13.1 (Shapely 2.1.2).

```sh
export EMS_CHROMIUM=/usr/bin/chromium
./tests/run.sh --baseline-v2 -q
./tests/run.sh --baseline-v2 -m performance -q -s
```

## Dos ejecuciones completas

| Ejecución | Funcionales aprobadas | XFAIL estrictos | Fallos o XPASS | Rendimiento aprobado |
| --- | ---: | ---: | ---: | ---: |
| 1 | 84 | 21 | 0 | 4 |
| 2 | 84 | 21 | 0 | 4 |

Hubo **105 contratos funcionales** y **4 pruebas de rendimiento** en cada ejecución, en dos invocaciones de pytest. La comparación de JUnit por identificador dio los mismos resultados y ningún error de consola detectado en ambos recorridos. La ejecución funcional selecciona 105 casos. La invocación de rendimiento selecciona los 4 restantes.

### Rendimiento medido

Mediana (mín.–máx.) de cinco muestras frías por perfil. Tiempos en milisegundos y heap JS en MiB, tomado tras forzar GC. Las 30 muestras transfirieron **12.482.753 bytes** en la carga inicial y **0 bytes adicionales** al cambiar a Colombia. El presupuesto de la línea base era de 13.000.000 bytes.

| Ejecución y perfil | DCL | Primera acción | Cambio a Colombia | PNG 300 DPI | PDF 300 DPI | Heap JS |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 · escritorio | 827 (768–1.024) | 1.129 (1.009–1.371) | 137 (124–208) | 590 (533–633) | 558 (507–634) | 22,32 (22,31–22,4) |
| 1 · cpu-x4 | 3.905 (3.279–4.289) | 4.114 (3.601–4.560) | 577 (469–827) | 2.275 (2.139–2.529) | 2.412 (2.272–2.836) | 22,4 (22,3–22,48) |
| 1 · movil-10mbps | 11.705 (11.339–11.878) | 11.932 (11.581–12.077) | 450 (435–510) | 2.237 (2.061–2.308) | 2.295 (2.026–2.774) | 22,4 (22,16–22,48) |
| 2 · escritorio | 829 (789–997) | 1.091 (974–1.191) | 152 (138–215) | 583 (544–685) | 513 (502–649) | 22,32 (22,3–22,32) |
| 2 · cpu-x4 | 3.974 (3.613–4.299) | 4.245 (3.814–4.854) | 582 (447–818) | 2.382 (2.203–2.880) | 2.229 (2.074–2.741) | 22,38 (22,21–22,4) |
| 2 · movil-10mbps | 11.821 (11.437–11.940) | 12.046 (11.631–12.182) | 501 (419–556) | 2.435 (2.144–2.551) | 2.434 (2.112–2.958) | 22,55 (22,46–22,55) |

Con un GeoJSON sintético de **19.998.261 bytes**, el máximo intervalo entre fotogramas fue **2.233 ms** y **2.617 ms**, y la importación completa tardó **7.439 ms** y **7.115 ms**, respectivamente. Ambos casos pasan el límite de 10 s de la línea base para el intervalo. H-09 sigue documentado como un bloqueo perceptible.

## Aserciones de especial interés

- Las exportaciones pasaron los 20 cruces de papel, orientación y DPI y las 20 huellas de SVG. El [JSON de huellas](svg-baseline.json) es la evidencia geométrica versionada. Los archivos descargados, los PDF nativos, el HTML auditado y los JUnit completos permanecen fuera del cambio del PR.
- **H-04.** Se reprodujeron dos páginas al imprimir 4:3, 1:1 y 3:4 en Carta y A4, y en la vista inicial de Colombia. **2:1 y 16:9 sí dieron una hoja** en ambos formatos en Chromium 156. El resultado de 16:9 acota la afirmación de la revisión que atribuía el fallo a todas las proporciones distintas de 2:1.
- **H-08.** Se aceptó una línea con longitud fuera de rango bajo la proyección departamental y un conjunto con 33 polígonos idénticos. Las cargas sintéticas válidas, el rechazo de tipos y nombres duplicados y la preservación de la última capa se verificaron por separado.
- **H-10.** Los tres grupos bajo el umbral provisional son los nombres del mundo, las cartelas insulares y la leyenda territorial. La medida es tipográfica, en puntos al imprimir en Carta con el mapa ajustado.
- **H-11, H-16 y H-19.** Cuatro títulos departamentales presentan capitalización incorrecta, y «San Martín» figura dos veces con el mismo nombre. El buscador conserva el mapa sin anunciar que no hay resultados. La placa del título es demasiado estrecha para la entrada de 80 caracteres anchos.
- **Revisión §7.2.8.** Los puntos de control de San Andrés y Providencia están cubiertos. Los puntos de Malpelo y Gorgona quedan fuera del contorno nacional embebido. Son dos casos esperados separados de la prueba de topología de los 33 departamentos. Se comprobó cobertura en esos puntos, sin certificar la presencia o ausencia en todas las capas de datos ni el alcance jurídico de los polígonos.

Los casos de rendimiento y las limitaciones están descritos en el [README](README.md). Los perfiles temporales no equivalen a una medición en dispositivos físicos. La revisión de fuentes y el criterio territorial quedan sujetos a las decisiones del proyecto.

# T1.1 · Endurecimiento del arnés ([Issue #17](https://github.com/bugene99/educational-map-studio/issues/17))

**Rama:** `test/regression-v2-hardening` desde `main` (`02676c2`). **HTML sin cambios:** blob `ff903cf5d0a32161b52bd58d0c1fdf76342dcf5b`, SHA-256 `9cbd8546…8a08`. Solo se modificó `tests/`.

**Entorno:** 12 de diciembre de 2026, Linux x86_64, Python 3.12.3, pytest 9.0.2, Playwright 1.62.0, **Chrome for Testing 158.0.8127.88** (`EMS_CHROMIUM=/opt/pw-browsers/chromium`; no se usó el Chromium 156 de la línea base), axe-core 4.10.3. Cada ejecución imprime esos datos en su cabecera.

```sh
./tests/run.sh --baseline-v2 -q
EMS_SUITE=performance ./tests/run.sh --baseline-v2 -q -s
python tests/mutation_check.py
```

## Recuentos (dos ejecuciones por suite, invocaciones separadas)

| Ejecución | Funcionales aprobadas | XFAIL estrictos | Fallos o XPASS | Rendimiento aprobado |
| --- | ---: | ---: | ---: | ---: |
| 1 | 130 | 22 | 0 | 4 |
| 2 | 130 | 22 | 0 | 4 |

Pasan de 84 + 21 (105) a **130 + 22 (152)** funcionales. La comparación por identificador de JUnit dio resultados idénticos en ambas. Los 84 + 21 originales mantienen su resultado salvo dos cambios de identificador: `estilo-mono` → `colombia-azul` y el punto `(-78.64, 15.88)` pasó de `test_v2_de_facto_control_points` a una prueba propia de SER/BJN. El **único XFAIL nuevo** es `test_credits_in_svg_png_and_pdf` (T5: PNG y PDF sin crédito en texto ni metadatos). Los XFAIL de Malpelo y Gorgona conservan la marca estricta con la razón redactada como «pendiente de decisión cartográfica».

Pruebas nuevas: 18 de servidor gzip, contrato de símbolos, 4 de escala, rueda, PNG rápido, 10 de márgenes nativos, 4 de solape de rótulos (3 nuevas), 4:3 y 3:4 en A4 (4 casos), `exact` válido, créditos, huellas distintas y diagnóstico por capa, y SER/BJN.

## Huellas SVG

Las 19 huellas anteriores **no cambiaron**. `estilo-mono` era idéntico a `mundo` (el estilo inicial es mono) y se sustituyó por `colombia-azul`, con huella nueva registrada. Hay 20 huellas distintas. Se añadió el resumen por capa al mismo JSON. No hay diferencias que justificar en datos ni en la aplicación.

## Mutaciones (copias temporales, `tests/mutation_check.py`)

| ID | Resultado |
| --- | --- |
| M1 inversa de Robinson | Detectada: falla la escala de Japón (1 prueba de 4) |
| M2 rueda desactivada | Detectada (1 fallo) |
| M3 PNG rápido sin efecto | Detectada (1 fallo) |
| M4 margen de 25 mm | Detectada en las **10** combinaciones |
| M5 cita de Freire alterada | Detectada (1 fallo) |

Se ejecutó la prueba correspondiente a cada mutación, no la suite completa (`--full` la ejecuta).

## Transferencia y rendimiento

Cuatro pruebas de rendimiento aprobadas en cada ejecución. En los 30 muestreos de cada una: `transferSize` **12.482.753 B** (igual que v2.0), `encodedBodySize` **12.482.453 B**, `decodedBodySize` 36.099.407 B, y 0 B adicionales al cambiar a Colombia. Medianas de cinco muestras (ms; heap en MiB). El perfil móvil ahora usa `is_mobile` y toque, por lo que no es comparable con el de la línea base de Codex.

| Ejecución y perfil | DCL | Primera acción | Colombia | PNG 300 | PDF 300 | Heap JS |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 · escritorio | 730 | 891 | 127 | 516 | 472 | 22,35 |
| 1 · cpu-x4 | 3.585 | 3.772 | 455 | 2.026 | 2.021 | 22,63 |
| 1 · movil-10mbps | 11.531 | 11.761 | 461 | 2.015 | 1.960 | 22,66 |
| 2 · escritorio | 684 | 859 | 119 | 530 | 475 | 22,35 |
| 2 · cpu-x4 | 3.646 | 3.841 | 462 | 2.036 | 2.045 | 22,63 |
| 2 · movil-10mbps | 11.595 | 11.821 | 469 | 2.014 | 2.122 | 22,66 |

Importación sintética de 19.998.261 bytes: intervalo máximo entre fotogramas 1.567 ms y 1.650 ms; importación completa 5.581 ms y 5.634 ms.

## Limitaciones

- Solo Chromium; **Firefox y WebKit no se ejecutaron** (RT1-06, tarea posterior). No hay dispositivos reales.
- No se verificó la presencia visible de créditos dentro del ráster del PNG ni del PDF (requeriría OCR); solo texto y metadatos.
- Los tiempos no son comparables con los de Codex (otro navegador y otra máquina). Solo los bytes y los contratos lo son.
- El instalador de Playwright no se ejecutó (la red del entorno no alcanza su CDN); lo que el README afirma sobre su versión procede de la revisión del PR #15.

## Verificación dirigida de las correcciones del PR #19

12 de diciembre de 2026. Chromium 156.0.8078.79, Python 3.12.14, pytest 9.0.2 y Playwright 1.62.0. HTML histórico `ff903cf5d0a32161b52bd58d0c1fdf76342dcf5b`. Las huellas SVG versionadas se conservaron íntegramente.

- `./tests/run.sh --baseline-v2 -k 'native_print or credits_in or quick_png or load_and_signature'` dio **7 aprobadas, 7 XFAIL y 2 fallos ordinarios**. A4 4:3 y Carta 1:1 produjeron dos hojas del tamaño solicitado, con intensidad mínima de 232 en ambas a 100 DPI, por encima del umbral de contenido visible (inferior a 200). La prueba conserva la marca estricta de H-04 y reporta la falta de contenido como un fallo ordinario.
- SVG pasó la comprobación de atribución. PNG y PDF dieron XFAIL independientes en los metadatos o texto. Los píxeles RGBA del PNG rápido coincidieron con los de la descarga del panel con el estilo físico.
- Las ejecuciones dirigidas de M1–M5 identificaron la aserción prevista, con M4 detectada en las diez combinaciones. Con `PYTEST_ADDOPTS=--ems-invalid-option`, pytest devolvió 4 y el comprobador devolvió 1, con cinco errores de ejecución y cero detecciones. Una comprobación sintética confirmó que un fallo de cierre invalida incluso una aserción objetivo detectada.
- Una prueba de servidor pasó con `EMS_CHROMIUM` apuntando a una ruta inexistente, confirmando que una sesión sin pruebas de navegador prescinde de arrancar Chromium. El perfil de escritorio de rendimiento aprobó con una muestra en una ejecución separada.

## Integración con main tras retirar el CNMH

Base integrada: `ffd44de`. HTML actual: blob `d0d226f7747a184975355befc026a7b301dbcfff`. El archivo histórico de huellas conserva sus bytes. El suplemento actual usa las cinco huellas verificadas del PR #22 y añade sus resúmenes por capa sin guardar SVG ni trazados.

### Impresión nativa

Reproducción en Chromium 156.0.8078.79 con el HTML actual, mapa del mundo y viewport 1440 × 900:

```sh
./tests/run.sh 'test_exports.py::test_native_print_single_page[4-3-A4]' \
  'test_exports.py::test_native_print_single_page[1-1-Letter]'
```

`page.pdf(format=paper, print_background=True)` produce dos hojas del formato solicitado en ambas configuraciones. A 100 DPI, MuPDF y Poppler registraron cero píxeles por debajo del nivel gris 200 en ambas hojas. Carta 2:1, con la misma configuración, dio una hoja con el mapa visible. En el mismo Chromium, limitar solo el ancho de `.mapframe` durante la impresión a 233,333 mm para A4 4:3 y 175 mm para Carta 1:1 produjo una hoja con contenido visible en los dos rasterizadores. La alteración se hizo en memoria, solo como diagnóstico.

La evidencia atribuye el defecto al diseño CSS de impresión de la aplicación en Chromium, que ensancha `.mapframe` al 100 % en impresión y provoca desbordamiento en esas proporciones. Con márgenes de 8 mm, ocupar todo el ancho exige unos 211 mm de alto en A4 4:3 frente a 194 mm disponibles, y 263 mm en Carta 1:1 frente a 200 mm disponibles. Como corrección posterior, ajustar la caja del mapa al menor límite de ancho y de alto imprimibles, respetando la relación de aspecto y los márgenes. Validar de nuevo Carta, A4 y Colombia. Los dos fallos de contenido siguen siendo ordinarios. La marca estricta H-04 sigue cubriendo solo la paginación cuando se verifican papel y contenido.

### Resultados sobre el árbol integrado

Python 3.12.14, pytest 9.0.2, Playwright 1.62.0, Chromium 156.0.8078.79 y axe-core 4.10.3.

- `./tests/run.sh`: **121 aprobadas, 21 XFAIL estrictos y 2 fallos ordinarios de impresión**, con 4 casos de rendimiento deseleccionados. Las 20 huellas y la prueba del catálogo pasaron.
- `python tests/mutation_check.py`: **5/5 detectadas**, con M4 detectada en las diez combinaciones de impresión. El comprobador terminó con código 0.

## T1.1 tras #26 · Windows · #17 y #19

Codex integró `e962613` en el worktree de `test/regression-v2-hardening` sobre `87df15f`. El HTML de Git conserva el blob `4f6743cc47bf886c090b07e3bb1b7f895fdff9e1` (SHA-256 `c393f09ef6cfc460bb1c920a43a2613ed09468956b0e047adaa4fb9339113835`). La copia que leyó pytest tenía 569 finales CRLF (SHA-256 `87415478944a132b5316110863b798a8f1a7d206b67cd5572bb8feecc2343338`). La normalización en memoria a LF confirmó la identidad con Git.

**Entorno** — Windows, Python 3.12.10, pytest 9.0.2, Playwright 1.62.0 y Chromium 151.0.7922.34 de Playwright. Entorno existente en `$env:LOCALAPPDATA\EMS\test-venv`. Comandos de PowerShell en [README.md](README.md). Cada ejecución se hizo por separado.

- Intento preliminar antes de añadir el caso de limpieza y centralizar el acceso a `printLimit` — 145 aprobadas, 16 XFAIL y dos errores en un caso (946,94 s). En la preparación de Bogotá, la navegación local agotó 60 s y en el cierre se registró `net::ERR_NETWORK_IO_SUSPENDED`. No se elevó el timeout ni se marcó el caso como XFAIL.
- Dos pasadas funcionales posteriores — **147 aprobadas, 16 XFAIL estrictos, 4 de rendimiento excluidas**, sin errores ni fallos inesperados en ambas (795,80 y 794,57 s). Pasaron las 29 nativas de #26, las 20 huellas SVG intactas y la limpieza tras una excepción. H-04 retirado. Los dos XFAIL de créditos comprueban Natural Earth en metadatos o texto, sin certificar la atribución visible de todas las fuentes.
- Mutaciones dirigidas — **5/5** con código 0, incluida la repetición con el entorno temporal de los hijos aislado. M1 detectada en Japón, M2 en rueda, M3 en PNG rápido, M4 en las diez combinaciones al pasar de 10 a 25 mm y M5 en la cita. Sin `--full`. Tras la última ejecución no quedaron directorios de sesión, mutación o limpieza del arnés en el temporal del sistema.
- Rendimiento — **4/4** en cada pasada (387,62 y 416,55 s). Cinco cargas frías por perfil. Medianas en ms salvo la última columna.

| Pasada | Perfil | DOMContentLoaded | Primera acción | Colombia | PNG 300 DPI | PDF 300 DPI | Heap JS (MiB) |
|---|---|---:|---:|---:|---:|---:|---:|
| 1 | escritorio | 1828 | 2128 | 558 | 1533 | 2129 | 17.27 |
| 1 | cpu-x4 | 17054 | 18511 | 3033 | 7224 | 8828 | 17.19 |
| 1 | movil-10mbps | 12588 | 13303 | 2562 | 5912 | 6974 | 17.36 |
| 2 | escritorio | 1879 | 2180 | 557 | 1637 | 2125 | 17.27 |
| 2 | cpu-x4 | 17255 | 20055 | 3632 | 7614 | 9165 | 17.11 |
| 2 | movil-10mbps | 12532 | 13289 | 2793 | 6437 | 8082 | 17.34 |

Transferencia inicial de 8.704.137 bytes, cuerpo gzip de 8.703.837 bytes y 25.211.858 bytes decodificados. Al cambiar a Colombia se midieron 0 bytes adicionales. Para la importación de 19.998.261 bytes las duraciones fueron 15.319 y 13.534 ms, con intervalos máximos entre fotogramas de 6.766 y 6.533 ms. El presupuesto de 10 s se aplica al intervalo. Los tiempos son locales y variables. No se evaluó el rendimiento de un teléfono físico.

No se ejecutaron Linux, Actions, Firefox, WebKit ni impresoras físicas. La instalación desde cero queda sin probar. No se recuperó el HTML histórico del CNMH ni se regeneraron huellas.

## Evidencia de #34 (atribuciones cartográficas)

Rama `fix/cartographic-attribution` sobre `main` `2a322af`; `index.html` SHA-256 `c0f3c15a…65613a` (LF, 25.216.992 B). Chromium 151 (Playwright 1.62.0), Windows 11. Firefox y WebKit no instalados en este entorno: no ejecutados.

- Antes del cambio, `test_credits_in_png` y `test_credits_in_pdf` figuraban como XFAIL estricto (T5: sin crédito en PNG/PDF). Con los créditos de #34 pasan; se retiró solo su marca `known_defect`, sin reducir aserciones. Los demás XFAIL no se modificaron.
- Pruebas dirigidas (`test_attribution.py`, `test_exports.py`, `test_guards.py`, `test_cartography.py`, sin rendimiento): 114 passed, 2 xfailed (Malpelo y Gorgona, preexistentes). Incluye las 20 huellas SVG sin cambios (`svgBlob(w,h)` sin créditos es idéntico) y el contrato de 8 símbolos internos.
- `test_attribution.py`: 18 pruebas (8 escenarios SVG, tamaño del crédito, PNG con texto rasterizado y metadatos tEXt, PDF con crédito rasterizado y `/Subject`, crédito limitado a su franja inferior, impresión nativa, panel ES/EN, vista móvil).
- `tools/tests`: 27 passed. `inventario_datos.py --comprobar`, reconstrucción byte a byte y equivalencia exacta/tolerancia: correctas. Los 16 literales de datos son idénticos antes y después.
- Limitación: el crédito se superpone con halo blanco en el borde inferior del marco; en el mapamundi puede tocar el océano o la Antártida.

### Correcciones tras la revisión de Codex (`f6100a0`)

`index.html` SHA-256 `c1ef52ae…aafa6f` (LF, 25.218.896 B). Chromium 151, Windows 11; Firefox, WebKit y dispositivos reales no probados.

- Bogotá: se acredita según su visibilidad efectiva (capa base y resaltada, modos, aislamiento y encuadre). Si no es visible, sus trazos tampoco se incluyen en la copia exportada. Texto visible, `<desc>`, PNG y PDF usan el mismo criterio.
- DANE: las ampliaciones insulares mantienen el crédito con una capa departamental importada.
- Con Colombia por defecto el crédito ahora incluye OSM; el ancho máximo de impresión nativa en A4 horizontal 3:4 pasa de más de 13 cm a 12,99 cm (mismo cálculo).
- Pruebas dirigidas: `test_attribution.py` 28 passed. Junto con `test_exports.py`, `test_guards.py`, `test_cartography.py` y `test_imports.py`, sus fallos de la primera pasada se corrigieron y se repitieron los casos afectados; la regresión completa la ejecuta la CI. `tools/tests` y las comprobaciones T2: ver el PR.
- Pendiente de decisión (hallazgo 3): recorte y superposición del crédito. Sin cambios.

### Franja inferior en las exportaciones (#35)

`index.html` SHA-256 `c5eebf8a…f96bc3` (LF, 25.221.397 B). Chromium 151.0.7922.34, Windows 11.

- 62 pruebas dirigidas aprobadas, 63 deseleccionadas, incluidas las 20 huellas SVG sin créditos. Se verificaron el mapamundi de 25 cm con ambas escalas, Colombia de 15 y 5 cm con Bogotá, los recuadros insulares con departamentos importados, la transparencia de la franja SVG, PNG rápido y del panel a 300/600 DPI, vista previa, PDF con márgenes y dos pruebas de impresión nativa de una página.
- Para Colombia cuadrada con Bogotá, los seis controles informaron el mínimo a 2 cm. La vista previa rechazó 4,19 cm, SVG permitió 4,20 cm y la vista previa abrió a 4,21 cm. Los créditos conservaron 5,5 pt y las cajas de texto quedaron dentro de la franja.
- No se probaron Firefox, WebKit, dispositivos reales ni impresoras físicas.

### Aviso de ancho mínimo fuera de Guardar (#35)

`index.html` SHA-256 `214d64c6…b0b50c` (LF, 25.221.417 B). Chromium 151.0.7922.34, Windows 11. Las dos variantes de la prueba de visibilidad reprodujeron el aviso oculto en `b84a642`. Con la corrección pasaron las dos variantes, la validación compartida del mínimo y la prueba de vista previa/PDF con ajuste de hoja (4 aprobadas, 91 deseleccionadas).
