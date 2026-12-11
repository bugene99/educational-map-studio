# Revisión independiente de T1 · Arnés de regresión · Claude Code

- **Fecha de corte:** 11-12-2026.
- **Revisor:** Claude Code (arquitectura, datos y revisión independiente).
- **Objeto:** carpeta `tests/` incorporada por el [PR #9](https://github.com/bugene99/educational-map-studio/pull/9) (head `928c18c`, merge `d53d477`, fusionado el 11-12-2026 a las 21:15 UTC sin revisiones registradas en GitHub), elaborada por Codex para el [Issue #5](https://github.com/bugene99/educational-map-studio/issues/5).
- **Versión revisada:** `main` en `d53d477f3b02debae2f6a055603e9f0a270f11c4`.
- **Base técnica:** `index.html`, blob `ff903cf5d0a32161b52bd58d0c1fdf76342dcf5b` (SHA-256 `9cbd8546…e3a08`), sin cambios desde v2.0.
- **Evidencias:** [evidence/claude-t1](evidence/claude-t1/README.md).

> Documento de revisión. No es una decisión aprobada. No modifica las pruebas, la aplicación, los datos ni DECISIONES.md. Las correcciones se proponen para que Codex las implemente en una tarea aparte. Todas las decisiones corresponden a Nicolás Rocha.

**Convenciones.** **[C]** = comprobado con una prueba ejecutada en esta revisión. **[L]** = comprobado leyendo el código, sin ejecutar. **[H]** = hipótesis. **[P]** = propuesta. Gravedad: **P0** bloquea la publicación, **P1** impacto alto, **P2** mejora importante, **P3** mejora secundaria.

---

## 1. Resumen ejecutivo

**Dictamen.** T1 cumple el Issue #5 en lo esencial y es una buena base para refactorizar. Los resultados de Codex se reproducen exactamente. Sin embargo, el arnés tiene puntos ciegos medibles y un acoplamiento a detalles internos que conviene resolver **antes de T3**.

1. **Reproducción exacta [C].** Dos ejecuciones funcionales seguidas dieron **84 aprobadas, 21 XFAIL estrictos, 0 fallos y 0 errores de consola**. Los 105 identificadores coinciden en ambas pasadas y con los recuentos de Codex. Usé otra versión del navegador (Chrome for Testing 158 frente a Chromium 156), otro hardware y Python 3.12.3. Las **20 huellas SVG** coincidieron sin cambios. Las 4 pruebas de rendimiento pasaron. La transferencia inicial fue la misma, **12.482.753 bytes**.
2. **Diseño de fallos conocidos sólido [C][L].** Cada `xfail` es estricto y solo se acepta con la excepción `KnownBaselineFailure`, que la prueba lanza al reconocer el síntoma exacto. Un timeout, otro valor o un error de consola fallan. La comprobación de consola se ejecuta también tras un XFAIL. Es el punto más fuerte del arnés.
3. **Sensibilidad limitada fuera de los contratos explícitos [C].** Probé cinco copias de `index.html` con un solo cambio cada una, fuera del repositorio. El arnés **solo detectó 2 de 5**. No detectó estos tres cambios:
   - un error del 1,3 % en la escala gráfica de los países (inversa de Robinson);
   - el zoom con rueda desactivado;
   - el botón PNG rápido de la barra sin efecto.

   Un cambio de margen de impresión de 8 a 25 mm solo se detectó de forma indirecta, en 1 de 10 casos.
4. **Acoplamiento a símbolos internos (P1) [C].** Las pruebas leen siete símbolos globales del HTML: `project`, `svgBlob`, `printLayout`, `exportView`, `countries`, `embeddedDepartments` y `embeddedNational`. Si T3 los encapsula en módulos o carga los datos de forma asíncrona, muchas pruebas fallarán **sin que cambie el comportamiento**.
5. **El servidor de pruebas solo comprime `index.html` (P1) [L].** Cuando T3 mueva datos a `data/*.json`, la transferencia medida dejará de ser comparable con GitHub Pages, que comprime JSON, JS y CSS. El presupuesto de 13 MB y la meta de 3 MB de T6 medirían mal.
6. **Huellas SVG con poco poder de diagnóstico (P2) [C].** Cada huella de una vista mundial o de país cubre un SVG de unos 8 MB con geometría fuera del encuadre. `mundo` y `estilo-mono` tienen la misma huella, así que hay 19 estados distintos, no 20. T6 cambiará todas las huellas por diseño, y no hay comparador semántico ni de Hausdorff.
7. **Reproducibilidad documentada con una inexactitud (P2) [C].** El README dice que Playwright fija la revisión de Chromium y pide Chromium 156 para reproducir las huellas. Playwright 1.62.0 instala Chrome for Testing 151, y la línea base usó un Chromium del sistema. Las huellas resultaron estables entre 156 y 158, así que la dependencia de versión parece menor de lo que se afirma.
8. **Un punto territorial mal etiquetado (P2).** Ya se documentó como T-12 en el PR #12. El punto (−78,64; 15,88), con resultado `None`, procede de un punto «Bajo Nuevo» que en realidad queda junto al polígono llamado «Isla Serranilla».

**Recomendación:** mantener T1 en `main` como línea base. Abrir una tarea de Codex, **T1.1**, con las correcciones del §8 antes de empezar T3. Ninguna exige modificar `index.html`.

---

## 2. Alcance y metodología

- **Lectura completa [L]** de los 14 archivos del PR #9:
  - `conftest.py`, `support.py`, `pytest.ini`, `run.sh` y `requirements.txt`;
  - los seis módulos `test_*.py`;
  - `README.md`, `BASELINE.md` y `svg-baseline.json`.
- **Contraste [L]** con el Issue #5, la sección 7.2 y el §11 de [REVISION_CLAUDE_V2.md](REVISION_CLAUDE_V2.md), AGENTS.md y la descripción del PR #9.
- **Ejecución [C]** de la suite con las instrucciones del README. Hice dos pasadas funcionales y una de rendimiento sobre el blob `ff903cf5…`, con `--baseline-v2`.
- **Comparación por identificador [C]** de los JUnit de ambas pasadas y con los recuentos y la lista de XFAIL de `tests/BASELINE.md`. Codex no versionó sus JUnit, así que con Codex comparé recuentos, casos marcados y métricas.
- **Prueba de sensibilidad (mutaciones) [C].** Hice cinco copias del checkout en `/tmp` con un cambio único en `index.html` cada una. Ejecuté la suite funcional completa sobre cada copia.
- **Comprobaciones adicionales [C]** con `extra_checks.py`, que mide lo que la suite no cubre.
- **Restricciones respetadas:**
  - No modifiqué `tests/`, `index.html`, datos ni decisiones.
  - Las copias mutadas, los JUnit y los artefactos quedaron fuera del repositorio.
  - Tras cada ejecución, `git status` quedó limpio y no persistieron directorios `ems-regression-*` en `/tmp`.

---

## 3. Criterios de aceptación del Issue #5

| Criterio | Estado | Observaciones |
| --- | --- | --- |
| Reutilizar y adaptar los scripts de auditoría | **Cumple [L]** | Servidor, navegación, perfiles CDP, matriz de impresión, puntos y medida en pt proceden de ambas evidencias. Los originales siguen intactos: el diff del PR #9 solo toca `tests/`. |
| Un comando documentado, dependencias fijadas, instalación | **Cumple con reservas [C]** | `requirements.txt` coincide exactamente con `pip freeze` (15 paquetes). El navegador no queda fijado por el procedimiento documentado (RT1-05). `run.sh` exige el venv activado (RT1-09). |
| Servidor temporal bajo `/educational-map-studio/` y limpieza | **Cumple [C]** | Puerto efímero en loopback. Bloquea `tests/`, `docs/` y archivos ocultos. Se cierra al terminar. Solo comprime `index.html` (RT1-02). |
| pytest/Playwright justificados, sin dependencias en la web | **Cumple [L]** | Ninguna dependencia entra en el sitio. Licencias de herramientas (Apache-2.0, MIT, AGPL, MPL-2.0) compatibles con su uso local. |
| Cobertura de los grupos de §7.2 | **Cumple parcialmente [C]** | Los diez grupos tienen pruebas. Hay huecos dentro de los grupos 1, 3 y 4 que las mutaciones confirman (RT1-03, RT1-07). |
| Dimensiones, DPI, encuadre, márgenes, página única, estado y geometría | **Cumple para las exportaciones propias; parcial en impresión nativa [C]** | PDF, PNG y SVG se validan a fondo. La impresión nativa solo cuenta páginas, papel y tinta, no márgenes ni encuadre (mutación M4). |
| Hashes deterministas o comparaciones semánticas | **Cumple [C]** | 20 huellas SVG estables en dos versiones de Chromium. PNG y PDF se comparan por propiedades. Poder de diagnóstico limitado (RT1-04). |
| `xfail` estricto con ID y justificación; sin ocultar fallos | **Cumple [C]** | 21 casos de H-04, H-08, H-10, H-11, H-16, H-19 y §7.2.8. Las mutaciones M4 y M5 produjeron FAIL, no XFAIL ni XPASS. |
| Rendimiento separado y sin exigir 3 MB | **Cumple [C]** | Marcador `performance`. Presupuesto de 13.000.000 bytes y 10 s para el bloqueo de importación. |
| Dos ejecuciones sobre el blob documentadas | **Cumple [C]** | Reproducido: 105/105 resultados idénticos en mis dos pasadas. |
| No afirmar cobertura no probada | **Cumple [L]** | README, BASELINE y PR limitan la cobertura a Chromium headless. |
| Salidas temporales fuera del repo; sin geometrías ni capturas | **Cumple [C]** | Artefactos en `/tmp/ems-regression-*`, eliminados al terminar. `svg-baseline.json` solo contiene bytes y SHA-256. |
| README y resultados resumidos | **Cumple con una inexactitud [C]** | La afirmación sobre la revisión de Chromium que fija Playwright no es exacta (RT1-05). |
| Revisión de Claude antes del merge | **No se cumplió el orden** | El PR #9 se fusionó a las 21:15 UTC sin revisión registrada. Esta revisión es posterior. No propongo revertir: el cambio solo toca `tests/` y no altera la aplicación. |

---

## 4. Reproducción y contraste con Codex

### 4.1 Entornos

| | Codex (BASELINE.md) | Esta revisión |
| --- | --- | --- |
| Sistema | Linux x86_64 6.18.64, AMD EPYC 9V74, 4 CPU, 32 GiB | Linux x86_64, 4 CPU, 15 GiB |
| Python | 3.12.14 | 3.12.3 |
| Paquetes | `requirements.txt` | Los mismos; `pip freeze` idéntico |
| Navegador | Chromium 156.0.8078.79 (`/usr/bin/chromium`) | Chrome for Testing 158.0.8127.88 (`/opt/pw-browsers/chromium`) |
| axe-core | 4.10.3 | 4.10.3 |

### 4.2 Resultados funcionales [C]

| Ejecución | Aprobadas | XFAIL estrictos | Fallos o XPASS | Errores de consola | Duración |
| --- | ---: | ---: | ---: | ---: | ---: |
| Codex 1 y 2 | 84 | 21 | 0 | 0 | — |
| Claude 1 | 84 | 21 | 0 | 0 | 220 s |
| Claude 2 | 84 | 21 | 0 | 0 | 222 s |

- **Por módulo:**
  - `test_cartography`: 29 casos.
  - `test_exports`: 33.
  - `test_interface`: 27.
  - `test_labels`: 11.
  - `test_imports`: 5.
- **Los mismos 21 XFAIL** que lista BASELINE.md:
  - Malpelo y Gorgona.
  - 4:3, 1:1 y 3:4 en Carta y A4, más Colombia por defecto (H-04).
  - Dos casos de H-08.
  - H-16 y H-19.
  - Cuatro títulos y San Martín (H-11).
  - Tres grupos de H-10.
- **El matiz de Codex sobre H-04 se confirma en Chromium 158:** 2:1 y 16:9 salen en una hoja en Carta y A4. Es una medición con `page.pdf()`, sin márgenes elegidos por el usuario en el diálogo de impresión.

### 4.3 Rendimiento [C]

Mediana (mín.–máx.) de cinco muestras frías por perfil, una ejecución. Tiempos en ms y heap en MiB. Entre paréntesis, las medianas de las dos ejecuciones de Codex.

| Perfil | DCL | Primera acción | Cambio a Colombia | PNG 300 DPI | PDF 300 DPI | Heap JS |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| escritorio | 879 (827 / 829) | 1.099 (1.129 / 1.091) | 246 (137 / 152) | 633 (590 / 583) | 591 (558 / 513) | 22,35 (22,32 / 22,32) |
| cpu-x4 | 4.374 (3.905 / 3.974) | 4.650 (4.114 / 4.245) | 1.001 (577 / 582) | 2.474 (2.275 / 2.382) | 2.493 (2.412 / 2.229) | 22,61 (22,4 / 22,38) |
| movil-10mbps | 12.192 (11.705 / 11.821) | 12.460 (11.932 / 12.046) | 573 (450 / 501) | 2.430 (2.237 / 2.435) | 2.491 (2.295 / 2.434) | 22,63 (22,4 / 22,55) |

- **Transferencia inicial:** 12.482.753 bytes en las 15 muestras, idéntica a Codex. 0 bytes adicionales al cambiar a Colombia.
- **Importación sintética de 19.998.261 bytes:** máximo intervalo entre fotogramas de 2.117 ms (Codex: 2.233 y 2.617) y 6.965 ms en total (Codex: 7.439 y 7.115).
- **Lectura:**
  - Los tiempos son similares o hasta un 12 % más lentos en mi entorno, salvo el cambio a Colombia, con mucha dispersión (519–1.067 ms en cpu-x4).
  - Ningún presupuesto depende de esos tiempos, así que la dispersión no compromete el arnés.
  - La cifra de 12.482.753 bytes difiere en 300 bytes de los 12.482.453 de mi revisión v2. `transferSize` incluye las cabeceras HTTP, así que no es una discrepancia de datos (RT1-11).

---

## 5. Sensibilidad del arnés: mutaciones [C]

Cada copia cambia una sola cadena de `index.html` (script `mutate.py`). La suite funcional se ejecutó completa sobre cada una.

| ID | Cambio | ¿Detectado? | Resultado |
| --- | --- | --- | --- |
| M1 | Inversa de Robinson: divisor de latitud 20 → 21 en `inverseAt` | **No** | 84 / 21 / 0. La escala de Japón pasa de 1 : 13.998.387 a 1 : 14.182.334 (+1,3 %), así que el mutante no es equivalente. |
| M2 | Zoom con rueda desactivado | **No** | 84 / 21 / 0 |
| M3 | Botón PNG rápido de la barra sin efecto | **No** | 84 / 21 / 0 |
| M4 | `@page` con margen de 25 mm en lugar de 8 mm | **Solo indirectamente** | Un FAIL: 3:4 en A4 pasa a 3 páginas (`assert 3 == 1`). Los otros 9 casos siguen igual: 2:1 y 16:9 siguen en una hoja con márgenes triples. |
| M5 | Cita de Freire alterada | **Sí** | FAIL en `test_load_and_signature` (control positivo) |

**Lectura.**
- Los contratos explícitos se defienden bien. M5 falla con claridad, y M4 produce FAIL y no un falso XPASS.
- Las funciones que no tienen aserción propia pueden romperse en silencio:
  - la escala gráfica fuera de Colombia;
  - la rueda;
  - los accesos rápidos;
  - los márgenes de la impresión nativa.

  Son justamente las que una refactorización que toque eventos, parches encadenados (`previousApply`) o CSS de impresión puede alterar.

---

## 6. Hallazgos

### RT1-01 · P1 · Las pruebas dependen de siete símbolos internos del HTML

- **Evidencia [C][L].**
  - `page.evaluate` usa `project`, `svgBlob`, `printLayout`, `exportView`, `countries`, `embeddedDepartments` y `embeddedNational`.
  - Son accesibles hoy porque viven en el ámbito global de un script clásico (`function` o `const` de nivel superior).
  - `inverseAt` y `kmPerUnit` no son accesibles. Por eso la inversa solo se prueba a través de la rosa de los vientos y la escala de Colombia.
- **Riesgo para T3.**
  - Si los scripts pasan a módulos ES, a una IIFE o a carga asíncrona de `data/`, las pruebas de proyección, topología, puntos territoriales, huellas SVG y tamaño impreso fallarán por `ReferenceError`. El comportamiento no habrá cambiado.
  - La tentación será «arreglar» las pruebas a la vez que el código. Eso anula su valor como oráculo de no regresión.
- **Corrección propuesta [P].**
  1. **Codex (T1.1, solo `tests/`):** concentrar todo acceso interno en un adaptador único de `support.py` (por ejemplo `app_internals(page)`). Una prueba documenta la lista exacta de símbolos requeridos.
  2. **Criterio para T3 (Claude):** conservar esos siete símbolos como globales de script clásico, o exponer una interfaz de pruebas mínima y documentada. La firma y la semántica deben ser las mismas, y el adaptador debe cambiar en el mismo PR. Cualquier otra edición de `tests/` en T3 requiere revisión aparte.
- **Criterio de aceptación.** `grep` de `page.evaluate` en los `test_*.py` no muestra nombres internos fuera del adaptador. La suite sigue en 84/21/0.

### RT1-02 · P1 · El servidor de pruebas solo comprime `index.html`

- **Evidencia [L].**
  - En `conftest.py`, `compressed = asset == ROOT / "index.html" and …`.
  - Cualquier otro archivo se sirve sin gzip.
  - `mimetypes` no reconoce `.geojson` ni `.topojson`, que se sirven como `application/octet-stream`.
- **Riesgo para T3 y T6.**
  - Con los datos en `data/*.json`, `transferSize` contará bytes sin comprimir.
  - El presupuesto de 13.000.000 bytes podría fallar sin regresión real, y la meta de 3 MB de T6 se mediría contra un servidor distinto de GitHub Pages.
- **Corrección propuesta [P].**
  - Comprimir con gzip todos los tipos de texto: HTML, CSS, JS, JSON, GeoJSON y SVG.
  - Añadir `Vary: Accept-Encoding` y registrar los tipos `.geojson` y `.topojson`.
  - Una prueba del servidor comprueba que un JSON de ejemplo en un directorio temporal se sirve comprimido.
- **Criterio.** La transferencia de v2.0 sigue siendo 12.482.753 bytes, porque solo existe `index.html`. Un JSON servido por el arnés lleva `Content-Encoding: gzip`.

### RT1-03 · P1 · Funciones sin aserción que pueden romperse en silencio

- **Evidencia [C].** Mutaciones M1–M4 (§5).
- **Corrección propuesta [P]:**
  - **Escala fuera de Colombia:** fijar el texto de la escala gráfica y numérica en mundo, en un país en Robinson (Japón: «500 km» y «1 : 13.998.387» con 1440 × 900) y en un departamento. Con eso se cubre la rama Robinson de `inverseAt`.
  - **Zoom con rueda:** con el mapa desbloqueado, un `mouse.wheel(0, −100)` reduce el ancho del `viewBox` por 0,85. Con el mapa bloqueado no lo cambia. Ambas cosas se comprobaron en `comprobaciones_adicionales.json`.
  - **Accesos rápidos:** `#quickPNG` descarga un PNG válido con las mismas dimensiones que `#png`. `#quickPreview` ya está cubierto.
  - **Impresión nativa:** además de contar páginas, medir con PyMuPDF el recuadro del contenido. Comprobar margen ≥ 7 mm por lado y mapa completo dentro de la hoja. Eso habría detectado M4 en los 10 casos.
- **Criterio.** Las mutaciones M1–M4 de `mutate.py` producen al menos un FAIL cada una. M5 sigue fallando.

### RT1-04 · P2 · Las huellas SVG detectan cambios pero no ayudan a localizarlos

- **Evidencia [C].**
  - El SVG exportado de Japón pesa ~7,98 MB con solo 3 elementos `path`, de varios MB cada uno. Incluye geometría fuera del encuadre.
  - Las 15 vistas en Robinson pesan casi lo mismo que el mundo con su estilo: 7,97–8,71 MB con el estilo inicial, y 9,97 y 11,52 MB con los estilos azul y físico. Por eso un cambio en los datos mundiales alteraría previsiblemente las 15 huellas a la vez **[H]**.
  - `mundo` y `estilo-mono` tienen la misma huella (`mono` es el estilo inicial), así que solo hay 19 estados distintos.
  - `colombia` y `colombia-fisico` tienen los mismos bytes pero distinta huella. Es correcto.
- **Riesgo.**
  - En T3 son un oráculo excelente: el resultado debe ser idéntico.
  - En T6, la cuantización cambiará todas las huellas por diseño. Sin una comparación semántica, la regeneración con `--record-svg` se convertirá en un acto de fe.
- **Corrección propuesta [P].**
  1. Sustituir `estilo-mono` por un estado distinto, por ejemplo un tercer continente o Colombia en estilo azul.
  2. Añadir, junto a la huella total, un resumen semántico por capa sin geometrías: id del grupo, número de `path`, número de vértices, bbox redondeado, textos y atributos de estilo. Así un cambio de huella señala la capa afectada.
  3. Para T6 (Claude): comparador de Hausdorff a escala impresa (≤ 0,1 mm, §11 de la revisión v2), ejecutado fuera del sitio y con resultados resumidos.
- **Criterio.** Un cambio inducido en una sola capa se localiza en el informe del fallo por el nombre de esa capa.

### RT1-05 · P2 · El navegador de referencia no queda fijado por el procedimiento documentado

- **Evidencia [C].**
  - El README indica que Playwright fija la revisión de Chromium y pide Chromium 156 para reproducir las huellas.
  - `python -m playwright install chromium` con Playwright 1.62.0 intenta instalar **Chrome for Testing 151.0.7922.34**, según el mensaje de error del instalador.
  - La línea base usó un Chromium 156 del sistema que no se obtiene con los pasos documentados.
  - En este entorno, `cdn.playwright.dev` está bloqueado. Usé Chrome for Testing 158 mediante `EMS_CHROMIUM`.
  - Las 20 huellas y los 105 resultados coincidieron, así que la dependencia de versión es menor de lo que sugiere el README.
- **Corrección propuesta [P].**
  - Corregir el README: decir qué navegador instala Playwright 1.62.0 y que la línea base se verificó en 156 (Codex) y en 158 (Claude).
  - Añadir un `pytest_report_header` que imprima la versión del navegador, de Python y el SHA-256 del HTML en cada ejecución.
- **Criterio.** Cada salida de pytest identifica el navegador usado. El README no atribuye a Playwright una versión que no instala.

### RT1-06 · P2 · El arnés solo funciona con Chromium

- **Evidencia [L].**
  - `engine` devuelve siempre `playwright.chromium`.
  - Hay varias pruebas exclusivas de Chromium: `page.pdf()`, `new_cdp_session`, `Input.dispatchTouchEvent`, `Emulation.setCPUThrottlingRate` y `Performance.getMetrics`.
  - AGENTS.md exige Chromium, Firefox y WebKit.
- **Corrección propuesta [P].**
  - Opción `--browser chromium|firefox|webkit`.
  - Marcador `chromium_only` para las pruebas CDP y de impresión.
  - En Firefox y WebKit, ejecutar el resto y registrar las diferencias.
  - Las ventanas de reconocimiento de H-10, medidas en pt, pueden variar por la tipografía. Si fallan, se documentan por motor y no se ensanchan sin justificación.
- **Criterio.** `./tests/run.sh --browser firefox` se ejecuta sin errores de infraestructura. Los resultados se documentan como nueva línea base por motor.

### RT1-07 · P2 · Otros huecos de cobertura

- **Evidencia [L].**
  - **Matriz de exportación:** usa solo la proporción 2:1. Las demás proporciones solo aparecen en la vista previa (1:1) y en la impresión nativa.
  - **Modo `exact`:** solo se prueba el caso inválido (60 cm). No hay un caso válido con medida exacta.
  - **Créditos:** solo se comprueban en el SVG, con «Natural Earth» en `<desc>`. Nada fija su presencia o ausencia en PNG ni PDF. AGENTS.md exige créditos legibles en las exportaciones (T5).
  - **Solape de rótulos:** solo se mide en Colombia; no en el mundo ni en los departamentos.
  - **Perfil `movil-10mbps`:** usa viewport 390 × 844 sin `is_mobile` ni táctil. Es un escritorio estrecho con red lenta, no una emulación móvil.
- **Corrección propuesta [P].**
  - Añadir 4:3 y 3:4 a la matriz de exportación, al menos en A4 a 300 DPI.
  - Añadir un caso `exact` válido.
  - Fijar el estado actual de los créditos en PNG y PDF, con un `xfail` estricto ligado a T5 si hoy faltan.
  - Renombrar el perfil o activar `is_mobile` y `has_touch`.

### RT1-08 · P2 · Puntos territoriales: un punto mal etiquetado y decisiones pendientes

- **Evidencia.**
  - **Punto mal etiquetado:** `(-78.64, 15.88, None)` en `test_v2_de_facto_control_points` procede de un punto «Bajo Nuevo» de mi revisión v2. Queda a ~1,6 km del polígono llamado «Isla Serranilla» (T-02 y T-12 del PR #12).
  - **Malpelo y Gorgona** se marcan como defecto conocido (§7.2.8). Eso presupone que el contorno nacional debe cubrirlas, una decisión cartográfica aún no aprobada.
- **Corrección propuesta [P].**
  - Renombrar el caso y añadir pruebas sobre los puntos representativos de `SER` y `BJN` y sobre sus nombres, que fallen si cambian.
  - Redactar las razones de Malpelo y Gorgona como «pendiente de decisión» hasta que Nicolás apruebe el criterio. El `xfail` estricto se mantiene como detector.
- **Criterio.** Ninguna razón de `xfail` afirma un criterio territorial no aprobado.

### RT1-09 · P3 · `run.sh` y selección de rendimiento frágiles

- **Evidencia [C][L].**
  - `run.sh` llama a `python` sin comprobar que sea el del venv.
  - Fija `-m 'not performance'`. La invocación de rendimiento funciona porque pytest usa el último `-m` (comprobado: 4 seleccionadas), pero no está documentado y es fácil de romper.
- **Corrección propuesta [P].**
  - Comprobar al inicio que `playwright` y `fitz` se importan, con un mensaje claro.
  - Usar `EMS_SUITE=performance` o un `run-performance.sh` explícito.

### RT1-10 · P3 · Ejecución en paralelo no soportada

- **Evidencia [L].** Todas las pruebas escriben en el mismo directorio de sesión con nombres fijos (`map.svg`, `map.png`, `map.pdf`).
- **Riesgo.** Con `pytest-xdist` habría colisiones. Hoy no se usa.
- **Corrección propuesta [P].** Usar `tmp_path` por prueba dentro de la raíz externa, y documentar que no se admite `-n` hasta entonces.

### RT1-11 · P3 · Definición de la transferencia

- **Evidencia [C].** El arnés mide 12.482.753 bytes y mi revisión v2 midió 12.482.453. La diferencia de 300 bytes son cabeceras HTTP, que `transferSize` incluye.
- **Corrección propuesta [P].** Documentar en el README que el presupuesto incluye cabeceras, y registrar también `encodedBodySize` para comparar con T6.

---

## 7. Riesgos para la refactorización

| Riesgo | Prob. | Impacto | Mitigación |
| --- | --- | --- | --- |
| Pruebas rotas por encapsular símbolos (RT1-01) | Alta en T3 | Alto | Adaptador único en `support.py` y criterio explícito en T3 |
| Datos asíncronos: las pruebas actúan antes de que lleguen los datos | Media en T3 | Alto | Señal de disponibilidad en la app (p. ej. `data-ready` en `<html>`). El fixture `visit` la espera. Requiere aprobar el cambio en la app dentro de T3. |
| Transferencia medida sin gzip (RT1-02) | Alta en T3 | Medio | Servidor con gzip para todo texto |
| Regenerar huellas sin entender el cambio (RT1-04) | Media en T6 | Alto | Resumen por capa y comparador de Hausdorff antes de T6 |
| Regresión silenciosa en eventos y parches encadenados (`previousApply`) (RT1-03) | Media | Medio | Pruebas de rueda, accesos rápidos, escala y márgenes |
| Diferencias entre motores no vistas (RT1-06) | Media | Medio | `--browser` y línea base por motor antes de publicar |

---

## 8. Correcciones propuestas para Codex (T1.1)

Todas se limitan a `tests/`. Ninguna toca `index.html` ni datos. Orden sugerido:

1. **Adaptador de símbolos internos** (RT1-01). Criterio: un solo punto de acceso y suite en 84/21/0.
2. **Servidor con gzip para todos los tipos de texto** (RT1-02). Criterio: prueba del servidor y transferencia de v2.0 sin cambios.
3. **Pruebas nuevas de escala, rueda, PNG rápido y márgenes de impresión nativa** (RT1-03). Criterio: M1–M4 de `docs/audits/evidence/claude-t1/mutate.py` fallan y M5 sigue fallando.
4. **Resumen semántico por capa y sustitución de `estilo-mono`** (RT1-04). Criterio: 20 estados distintos y fallo localizado por capa.
5. **Cabecera de informe con navegador, Python y SHA-256, y README corregido** (RT1-05).
6. **Puntos SER/BJN y redacción de Malpelo/Gorgona** (RT1-08), coordinados con el PR #12.
7. **Matriz de exportación con 4:3 y 3:4, caso `exact` válido, créditos en PNG/PDF y perfil móvil** (RT1-07).
8. **`run.sh` robusto, aislamiento por prueba y definición de transferencia** (RT1-09 a RT1-11).
9. **Opción `--browser`** (RT1-06). Puede ir en una tarea separada, porque requiere instalar Firefox y WebKit.

Cada punto debe ejecutarse dos veces sobre el blob `ff903cf5…` y documentar los nuevos recuentos. Un XPASS o una huella cambiada en v2.0 indicaría un error de la prueba nueva, no de la app.

---

## 9. Pruebas ejecutadas

| # | Prueba | Resultado | Evidencia |
| --- | --- | --- | --- |
| P-1 | Integridad de `index.html` | Blob `ff903cf5…`, SHA-256 `9cbd8546…e3a08` | `git hash-object`, `sha256sum` |
| P-2 | Dependencias | `pip freeze` = `requirements.txt` (15 paquetes); axe-core 4.10.3 | — |
| P-3 | Suite funcional, pasada 1 | 84 aprobadas, 21 XFAIL, 0 fallos, 220 s | `resultados/ejecuciones.json` |
| P-4 | Suite funcional, pasada 2 | Idéntica por identificador (105/105), 222 s | `resultados/ejecuciones.json` |
| P-5 | Rendimiento | 4/4 aprobadas; transferencia 12.482.753 bytes | `resultados/rendimiento.json` |
| P-6 | Cinco mutaciones | Detectadas M4 (indirecta) y M5 | `resultados/ejecuciones.json` |
| P-7 | Comprobaciones adicionales | Símbolos accesibles, escala mundial y de Japón, rueda ×0,85, SVG de país de 7,98 MB | `resultados/comprobaciones_adicionales.json` |
| P-8 | Limpieza | `git status` limpio; sin `ems-regression-*` residuales | — |

**Sin ejecutar:**
- Firefox y WebKit.
- Dispositivos reales.
- Impresión física y diálogo de impresión con márgenes elegidos por el usuario.
- Lector de pantalla.
- Chromium 156 exacto y Chrome for Testing 151 de Playwright, que no se pudo descargar.

---

## 10. Limitaciones

- No pude comparar JUnit por identificador con Codex, porque no se versionaron. El contraste con Codex se basa en recuentos, en la lista de XFAIL y en las métricas de BASELINE.md.
- El rendimiento se midió en una sola ejecución de cinco muestras por perfil, en un entorno compartido. Las diferencias de tiempo no son concluyentes.
- Cinco mutaciones son una muestra dirigida, no una medida de cobertura. Elegí funciones que el análisis estático señalaba como no cubiertas, más un control positivo.
- No evalué la exactitud cartográfica de los datos. Eso corresponde a las auditorías territorial y de licencias.

---

## 11. Decisiones que requieren aprobación de Nicolás

1. Abrir la tarea **T1.1** para Codex con el §8, antes de T3.
2. Si T3 debe conservar los siete símbolos globales o exponer una interfaz de pruebas documentada (RT1-01).
3. El criterio sobre Malpelo, Gorgona, Serranilla y Bajo Nuevo, para que las pruebas dejen de presuponerlo (RT1-08).
4. Si la cobertura de Firefox y WebKit forma parte de T1.1 o de una tarea separada (RT1-06).
5. El umbral definitivo de texto impreso, hoy provisional en 6 pt (H-10).

---

## 12. Recomendación sobre el PR #9

**Aceptar T1 como línea base con correcciones no bloqueantes.** Los resultados de Codex son reproducibles y honestos sobre sus límites. El diseño de fallos conocidos es estricto y no oculta errores. No propongo revertir el merge. Antes de iniciar T3 conviene completar los puntos 1–3 del §8, para que la separación del HTML se pueda verificar sin tocar las pruebas a la vez que el código.
