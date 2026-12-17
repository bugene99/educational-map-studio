# Arquitectura de datos v3.0 · Propuesta (T2)

**Autor de la propuesta inicial:** Claude Code. **Fecha:** 11 de diciembre de 2026. **Actualización:** 12 de diciembre de 2026, tras la revisión independiente de T2.

**Autoridad vigente.** Hasta que se integre el PR de gobernanza que actualizará [DECISIONES.md](../../DECISIONES.md), la referencia de las decisiones de arquitectura es el [registro de Nicolás en el issue #27](https://github.com/bugene99/educational-map-studio/issues/27#issuecomment-7782252115) (16/12/2026): carga por capas y regiones como objetivo, separación exacta primero (T3a) y carga bajo demanda después (T3b), y Cloudflare Workers Static Assets como alojamiento previsto (#28), sin autorizar despliegues, vistas previas públicas, conexión automática ni costos. Este documento no modifica `DECISIONES.md`.

Se priorizan la web de escritorio y el PNG de alta resolución, y la precisión cartográfica frente a la velocidad. El detalle debe adaptarse a región, escala y exportación, con redes de calidad variable. La versión offline independiente queda fuera del alcance actual. Las pruebas físicas avanzadas (por ejemplo, con impresoras) no bloquean EMS 3.0 mientras el PNG de alta resolución satisfaga el propósito docente. Esto no crea una exención más amplia: las comprobaciones automatizadas de tamaño, orientación, márgenes y créditos siguen vigentes. Los formatos, umbrales, pilotos y pasos de esta propuesta son decisiones pendientes y requieren las aprobaciones indicadas en §10; ninguna cifra de compresión o rendimiento es una promesa hasta medirla en el entorno real.

Se apoya en [INVENTARIO_DATOS.md](INVENTARIO_DATOS.md), [data/manifiesto.json](../../data/manifiesto.json), [tools/](../../tools/README.md) y las evidencias [compresion.json](evidencias/compresion.json) y [relaciones_bloques.json](evidencias/relaciones_bloques.json).

**Convenciones:** **[C]** medido · **[L]** leído en el código · **[H]** hipótesis · **[P]** propuesta.

---

## 1. Objetivos y restricciones

1. Separar los datos del código **sin cambiar el comportamiento** (T3). Las mismas huellas SVG y los mismos resultados de T1.
2. Reducir la descarga inicial hacia la meta propuesta en PLAN.md (≤ 3.000.000 B comprimidos), **sin perder precisión** donde se usa (T6).
3. Mantener HTML, CSS y JS estáticos, sin framework, sin compilador obligatorio y sin backend. Rutas relativas y recursos servidos por HTTP, válidos bajo `/educational-map-studio/` y en la raíz de un servidor estático. Esto mantiene la compatibilidad con GitHub Pages (entorno previo) y con el alojamiento previsto, Cloudflare Workers Static Assets (futuro, sin desplegar).
4. Trazar cada archivo de datos hasta su fuente y licencia. Poder **retirar o sustituir una fuente** sin tocar las demás (como ya ocurrió con el CNMH en el PR #22).
5. No incorporar geometrías nuevas sin autorización. Los archivos de `data/` que contengan geometría de terceros solo se crearán en T3, con la aprobación de Nicolás y el estado de licencia registrado.

---

## 2. Situación de partida medida [C]

| Elemento | Bytes | gzip -6 | Brotli 11 |
| --- | ---: | ---: | ---: |
| `index.html` completo (rama de #34 sobre `main` `2a322af`) | 25.221.417 | 8.706.628 | 5.021.489 |
| Código, HTML y CSS (sin los 16 bloques) | 137.070 | 42.666 | 36.791 |
| Datos | 25.084.347 | — | — |

- **Todo se descarga al cargar.** Cambiar a Colombia transfiere 0 B adicionales (BASELINE.md). La primera acción con red móvil simulada tarda unos 12 s, y la descarga domina.
- **Además, al cargar** `makeRiverCatalog` proyecta 10 ríos (9 de `riverLines` y el Bogotá) y `populateRiverPaths` inserta sus trazados en el DOM **[L]**.

---

## 3. Estructura propuesta [P]

```
index.html                  estructura y textos; sin datos
css/app.css                 los 4 bloques <style> en su orden actual (T3) → cascada única (fase posterior)
js/                         los 7 <script> actuales como scripts clásicos, en el mismo orden (T3)
  01-base.js … 07-autor.js
    datos.js                registro y carga de paquetes (EMS.datos)
data/
  manifiesto.json           fuentes, licencias, SHA-256, transformaciones, estado (ya creado en T2)
  mundo/                    paquete inicial (Natural Earth + tablas propias)
    capas-ne.js             svg.landLayer, coastLayer, borderLayer, riverLayer, lakeLayer
    paises-ne.js            countries, projTable, labels
    rios-indice.js          (opcional) nombres del catálogo de 10 ríos; hoy se calculan en el arranque
  colombia/                 paquete bajo demanda
    dane-ytolosa.js         embeddedDepartments (permiso y trazabilidad pendientes)
    national-e-islas.js    origen de embeddedNational e islandCards por confirmar
    ne-contexto.js          localContext, COLOMBIA_CONTEXT_PATH, riverLines
    osm-bogota.js           bogotaGeometry                     (ODbL: archivo propio, aviso propio)
tools/                      no se despliega
tests/                      no se despliega
docs/                       no se despliega
```

**Archivos agrupados por fuente y licencia acreditadas.** Así cada archivo lleva su aviso, se puede sustituir o retirar sin tocar las demás y la publicación puede excluir lo que no esté autorizado. La agrupación definitiva de contorno nacional, recuadros, rótulos y parámetros depende de verificar su procedencia. Si algún bloque actual carece de permiso acreditado, T3a queda pendiente de una decisión de Nicolás sobre ese bloque antes de exigir equivalencia completa y publicarlo.

### 3.1 Formato de los paquetes en T3: scripts clásicos que registran literales idénticos

Propuesta para T3. Cada archivo de datos es un script clásico con este formato:

```js
/* Fuente: Natural Earth 1:10m · dominio público · ver data/manifiesto.json */
EMS.datos.registrar("js.countries", [{"id":"0", … }]);   // literal idéntico al de index.html
```

**Motivos para conservar scripts clásicos durante T3a** **[L]/[H]**

- **Sincronía.** Los `<script src>` clásicos se ejecutan en orden y de forma síncrona. Es la misma semántica que el monolito: no obliga a convertir en asíncronas las 30+ funciones que leen datos al cargar. Es el cambio de menor riesgo para T3.
- **Ámbito.** Las constantes declaradas con `const` en el nivel superior de scripts clásicos comparten el ámbito global. Aun así se propone un registro explícito (`EMS.datos`) para no crear 16 globales nuevas. Los bloques que hoy están dentro de funciones autoejecutables (`COLOMBIA_CONTEXT_PATH`, `islandCards`, `riverLines`) pasan a leerse del registro con una línea cada uno.
- **Identidad de los valores.** `extraer_datos.py` ya produce el texto exacto de cada literal. Envolverlo no cambia el valor que ve el código, de modo que el DOM, y con él el SVG serializado, no cambia.
- **Entorno objetivo.** La verificación de T3a se realiza por HTTP bajo la subruta `/educational-map-studio/` (compatibilidad con GitHub Pages) y también desde la raíz de un servidor estático (portabilidad hacia el alojamiento previsto). Una apertura local con `file://` puede comprobarse como compatibilidad adicional. JSON por HTTP sigue siendo una opción posterior si se aprueba por separado.

**Capas SVG estáticas.** Hoy el atributo `d` va dentro del marcado de la línea 44. En T3 el marcado conserva `<g id="landLayer" …><path/></g>`, y `capas-ne.js` asigna `d` antes del primer script de la aplicación, que es donde la línea 116 guarda `originals`. La serialización del SVG da el mismo resultado: el mismo elemento con el mismo atributo.

### 3.2 Orden de carga en T3

```
<link rel="stylesheet" href="css/app.css">
… marcado sin datos …
<script src="js/datos.js"></script>
<script src="data/mundo/capas-ne.js"></script>     ← asigna d de las 5 capas
<script src="data/mundo/paises-ne.js"></script>
<script src="data/mundo/parametros.js"></script>
<script src="data/mundo/rios-indice.js"></script>   ← solo en el paso T3b (ver §7)
<script src="data/colombia/….js"></script>          ← T3a: síncrono; T3b: bajo demanda
<script src="js/01-base.js"></script> … <script src="js/07-autor.js"></script>
```

En T3a todos los paquetes se cargan de forma síncrona, antes del código. Es la separación pura, comprobable con las huellas de T1. La carga bajo demanda es un paso aparte, T3b, porque sí cambia el comportamiento temporal.

---

## 4. Dependencias y riesgos de la separación [L]

| Dependencia | Riesgo | Mitigación |
| --- | --- | --- |
| `countries` y `projTable` se usan al cargar (continentes, `col`) | Un paquete ausente rompe el arranque | Paquete mundial síncrono. `EMS.datos.requerir(id)` falla con un mensaje claro |
| `catalogRows` y `localCatalog` son variables calculadas por `makeRiverCatalog` a partir de `riverLines` y `bogotaGeometry` | Si estos bloques se cargan después, el catálogo queda vacío | `ne-contexto.js` y `osm-bogota.js` se ejecutan antes del script que llama a `makeRiverCatalog`. La opción «Detallada» está desactivada; su código se conserva para reactivarla con una fuente autorizada |
| `originals` (línea 116) toma los nodos de las capas SVG | Si `d` se asigna después, el cambio de proyección restaura capas vacías | `capas-ne.js` se ejecuta antes del primer script de la aplicación. Lo comprueba T1 (Colombia → Mundo) |
| Cadena de reasignaciones (`renderLabels` ×3, `applyRegionStyles` ×5, `update`, `updateCatalog`, `syncProtection`) | Cambiar el orden de los scripts cambia el resultado | T3 mueve los 7 `<script>` a 7 archivos, **en el mismo orden y sin editar su interior** salvo las lecturas de datos. La unificación del flujo de render es otra tarea |
| `initializeDepartments()` se ejecuta al cargar en Robinson | Con carga diferida, Colombia aún no está | En T3b, inicializar al recibir el paquete. `changeScope` espera la promesa (§7) |
| Exportación (`svgBlob`, PNG, PDF) | Exportar antes de que lleguen los datos | Deshabilitar o esperar mientras el paquete de la región activa carga |
| Integridad del autor (línea 469: hash de los créditos) | Separar el script de créditos no debe alterar ese texto | Mover ese bloque sin cambios. T1 comprueba la firma y la cita |

---

## 5. Limpieza de datos propuesta [P]

Cada eliminación exige rastrear referencias y tener una prueba que falle si se rompe algo (AGENTS.md). **Ninguna se aplica en T2.**

| Paso | Cambio | Prueba de aceptación | Ahorro gzip -6 inicial |
| --- | --- | --- | ---: |
| L1 | Retirar `SAN_ANDRES_PATH` y `SAN_ANDRES_BOUNDS` (0 referencias) | T1 completo, huellas SVG incluidas | 1.085 |
| L2 | *(Completada por el PR #22: la retirada del CNMH eliminó `catalogRows` y `localCatalog` como datos.)* | `tests/test_interface.py` y `tests/svg-after-cnmh.json` | ≈ 1.890.000 (ya obtenido) |
| L3 | Recortar `COLOMBIA_CONTEXT_PATH` a la extensión útil | Modo con tolerancia: Hausdorff = 0 dentro del encuadre nacional ampliado y huella SVG de Colombia **con vecinos** igual | ≈ 160.000 (Colombia) |
| L4 | Derivar `coastLayer` de `landLayer` (98,6 % de vértices idénticos) | Huella SVG idéntica o, si cambia, aprobación de Nicolás con capturas privadas y tolerancia 0 fuera de los cierres artificiales | hasta ≈ 1.220.000 |
| L5 | Unificar tierra, costa, fronteras y países en una topología de arcos compartidos | Modo con tolerancia, topología de países (§8, E5), puntos territoriales y capturas | por medir |

L1–L2 no alteran la cartografía. L3–L5 sí pueden alterarla y requieren aprobación expresa.

---

## 6. Compresión y niveles de detalle [C] (estimación de laboratorio)

Tamaños de [compresion.json](evidencias/compresion.json). Se comprime cada bloque por separado y se suman sus tamaños sin envoltorios ni cabeceras. «Inicial» = código + paquete mundial en T3b. T3a carga ambos paquetes al inicio (≈8,69 MB gzip en este modelo).

| Escenario | Inicial gzip -6 | Colombia gzip -6 | Inicial Brotli 11 | Colombia Brotli 11 |
| --- | ---: | ---: | ---: | ---: |
| Monolito actual (rama de #34 sobre `main` `2a322af`) | 8.706.628 | 0 | 5.021.489 | 0 |
| T3b: separación y Colombia bajo demanda | 7.414.668 | 1.279.443 | 4.417.746 | 700.701 |
| A: + L1 (sin `SAN_ANDRES_PATH`) | 7.414.668 | 1.278.358 | 4.417.746 | 699.999 |
| B: A + recodificación entera **sin pérdida** | **3.935.521** | **689.045** | 3.498.707 | 593.370 |
| B + nivel de detalle mundial (ε = 0,77 u) para la vista inicial | **≈ 491.000** | 689.045 | ≈ 403.000 | 593.370 |

### 6.1 Recodificación sin pérdida

Las coordenadas se guardan como enteros escalados a la precisión que ya tienen (10², 10⁴, 10⁵ o 10⁶ según el bloque) y como diferencias entre vértices consecutivos.

**Verificación de laboratorio [C].** El prototipo verifica el texto de coordenadas de SVG y el valor de coordenadas GeoJSON en la ida y vuelta. La serialización del prototipo convierte atributos numéricos ajenos a las coordenadas en cadenas, por ejemplo `area_km2` y `divipola_dep_n`. Antes de aprobar un formato se exige preservar sus tipos y valores, pasar E1 sobre bloques decodificados y verificar en el navegador el SVG exportado (E2), tiempo de decodificación y memoria.

La proyección de **3,93 MB** gzip iniciales corresponde al escenario de recodificación de laboratorio y supera la meta de 3 MB. Se considera un escenario para T6, sujeto a comprobar precisión y coste reales.

### 6.2 Niveles de detalle (LOD)

El inventario mide 0,13 mm por unidad en el mapamundi en Carta. A esa escala, 0,1 mm impresos son 0,77 unidades, y los datos se guardan con 10⁻⁴ unidades: 7.700 veces más fino de lo que puede verse.

**Propuesta.** En T6 se elegirá automáticamente el nivel más ligero certificado para el encuadre, la escala efectiva y la salida solicitada (§8.1). Si un zoom, cambio de región o exportación supera la escala certificada del nivel activo, se solicita el siguiente nivel válido o los originales. Cada exportación calcula el nivel a partir de su propia extensión y tamaño. Los 0,49–0,69 MB corresponden a experimentos en Carta y 60 cm con 0,10 mm de tolerancia de laboratorio. El umbral propuesto para gran formato figura en §8.1.

**Advertencia medida** **[C]:** se validó el nivel ε = 0,77 u de `countries`, hecho con Douglas-Peucker por anillo, con el validador en modo con tolerancia (0,1 mm, área mínima 0,01 mm²). **El validador lo rechaza con 94 incidencias** (72 por partes significativas, 21 por Hausdorff por encima del umbral y una por extensión). Las cifras corresponden a la evaluación de `countries`, aunque la estimación de tamaño incluye otras capas mundiales. Un fallo en cualquier capa de producción impide asignarle un nivel certificado.

La simplificación de producción debe:
1. trabajar sobre **arcos compartidos**, para no abrir huecos entre vecinos;
2. **preservar la identidad, anillos válidos y conectividad de cada parte protegida** y las demás partes dentro de los umbrales de §8.1.
3. cuantizar a un paso ≤ ε/10;
4. superar los controles E4 a E7 antes de integrarse.

La recodificación sola supera el presupuesto propuesto en el escenario medido. Los niveles de detalle son una vía de ahorro sujeta a los criterios E4–E7.

### 6.3 Compresión del alojamiento

- El monolito es 42 % menor con Brotli 11 que con gzip -6. Los paquetes recodificados ganan menos (11 %).
- **Pendiente verificar** qué codificación sirve cada alojamiento en cada tipo MIME: Cloudflare Workers Static Assets (previsto, sin desplegar) y GitHub Pages (entorno previo). No se debe planificar el presupuesto con Brotli hasta medirlo en el entorno real autorizado (PLAN.md, fase 6).
- Usar **gzip** como referencia de presupuesto de laboratorio. Confirmar la codificación real con las cabeceras de respuesta del alojamiento antes de trasladar los tamaños al presupuesto web.

---

## 7. Carga web por región [P]

| Selección | Dependencias de datos | Momento |
| --- | --- | --- |
| Mundo y regiones fuera de Colombia, incluida la variante Israel/Palestina | Datos mundiales completos vigentes en T3b y sus tablas. Los formatos regionales adicionales se evaluarán por demanda y licencias. | Al iniciar, o al elegir una región si ya existe un paquete separado |
| Colombia, entrada «Colombia» en País y departamentos | Datos nacionales, departamentales e hidrográficos requeridos por el alcance elegido, además del contexto mundial compartido | Al cambiar a un alcance que los necesita |
| Representación «Escolar» de ríos | Ejes de río del paquete de Colombia | Con Colombia. El arranque mundial solo usa un índice de nombres si la interfaz lo requiere |

- Mantener una promesa por paquete y versión para deduplicar peticiones simultáneas. Reutilizar paquetes íntegros cargados y URLs versionadas aptas para caché HTTP. No precargar Colombia por defecto. Cualquier precarga se evalúa con evidencia de coste y beneficio en conexiones lentas y con ahorro de datos.
- En HTTPS, definir la integridad sobre bytes del recurso, con un manifiesto de la misma versión. Si se usan scripts clásicos, fijar `integrity` (SRI, Base64 del SHA-256) antes de insertarlos. Los identificadores esperados se comprueban antes de publicar el estado registrado. El hash de E1 se aplica al literal original durante las pruebas.
- Cargar con indicador accesible `role="status"`. Conservar el mapa anterior completamente renderizado mientras se espera. Bloquear o esperar exportaciones del alcance solicitado hasta disponer de su paquete completo. Un error deja el estado anterior disponible, da una opción de reintentar y descarta el registro incompleto. Una respuesta tardía no debe reemplazar la selección más reciente.
- Las pruebas deben esperar una señal de datos y capa listos para la región y versión solicitadas. Evitar esperas fijas. Probar cambios rápidos de región, descargas fallidas, reintentos y exportación mientras carga.
- Ante red lenta o intermitente, usar el paquete íntegro disponible o conservar la última vista válida y ofrecer reintento. En T6 puede elegirse un nivel más ligero únicamente si pasa el umbral requerido para esa vista o salida. La calidad de conexión no rebaja la precisión aprobada.

## 8. Pruebas de equivalencia cartográfica

Niveles, de más estricto a más tolerante. Cada cambio de datos declara qué nivel debe superar.

| Nivel | Qué garantiza | Herramienta | Estado |
| --- | --- | --- | --- |
| **E0 · bytes** | La reconstrucción del monolito es idéntica | `reconstruir_html.py` (SHA-256) | **Implementado y superado** **[C]** |
| **E1 · huellas geométricas** | Mismos vértices, partes, orden y atributos en los 16 bloques y en cada entidad (258 países, 33 departamentos, 9 ríos de `riverLines`, 5 capas…), aunque cambie la escritura | `validar_equivalencia.py` (modo exacto), `tools/referencia/huellas_actuales.json` | **Implementado y superado** con HTML y bloques extraídos **[C]** |
| **E2 · SVG exportado** | Mismo SVG serializado en los 20 estados vigentes | T1 `test_serialized_svg_reference` con el juego de huellas posterior al retiro del CNMH | Puerta obligatoria de T3a y T3b |
| **E3 · funciones** | Selección, exportaciones, importación y accesibilidad sin regresiones nuevas | Suite T1 vigente, con perfil de rendimiento separado | Puerta obligatoria de T3a y T3b |
| **E4 · tolerancia** | Hausdorff dentro del umbral por salida, extensión, partes significativas y atributos invariantes | Validador T2 con cotas adaptativas. T6 usa la geometría proyectada de salida | Implementado en T2. Perfiles y conversiones de T6 pendientes |
| **E5 · topología** | Geometrías válidas, cobertura y fronteras compartidas | T1 para departamentos y control de cobertura por jurisdicción y arcos en T6 | Parcial |
| **E6 · territorio e islas** | Identidad, puntos de control y variantes territoriales por política aprobada | T1 para controles existentes y catálogo de partes protegidas en T6 | Parcial |
| **E7 · visual** | Comparación en las salidas y escalas certificadas, con límites, islas, rótulos y créditos legibles | Comparación automatizada de exportaciones, con imágenes fuera del repositorio | Pendiente |

### 8.1 Umbrales propuestos para aprobación

La tolerancia es la desviación máxima de contornos en la geometría proyectada de salida, no una tolerancia angular uniforme. Medir en el encuadre y a la escala más exigentes que puede satisfacer el nivel. Aplicar los umbrales por capa y en ambos sentidos. Combinar los límites aplicables usando siempre el menor.

| Perfil propuesto | Desviación máxima |
| --- | ---: |
| Vista web para cualquier región, al mayor zoom habilitado para ese nivel | 0,50 píxeles CSS |
| Carta o A4, para cualquier región | 0,10 mm |
| Mayor que A4/Carta y hasta A3 | 0,075 mm |
| Gran formato, mayor que A3 y hasta 60 cm de lado mayor | 0,05 mm |
| Exportación ráster | Además, 1 píxel de salida (0,0847 mm a 300 DPI y 0,0423 mm a 600 DPI) |

Recalcular la escala con el encuadre, márgenes, orientación y tamaño reales de exportación. En EPSG:9377, Robinson y variantes, medir después de la proyección que aplica el render y con densificación suficiente para abarcar el error entre vértices. Para formatos mayores o escalas sin certificar, usar originales. Para las partes ordinarias se propone conservar anillos ≥ 0,01 mm² y tramos abiertos ≥ 0,5 mm a la escala máxima de uso. La extensión se sujeta al mismo máximo del perfil. Las partes protegidas se conservan cualquiera que sea su superficie.

### 8.2 Criterios de topología y territorios

- **Validez, partes y cobertura.** Verificar anillos cerrados y válidos, huecos contenidos y geometrías sin autointersecciones. Comparar la cobertura de países o departamentos con la referencia, dentro del mismo encuadre y variante. Medir diferencias de unión y exigir cero huecos o solapes internos nuevos. Registrar por identificador y área las excepciones preexistentes aprobadas, sin convertirlas en tolerancia general.
- **Fronteras compartidas.** Verificar que cada frontera común se referencia mediante la misma secuencia de arcos y vértices, invertida cuando cambia la orientación. Exigir continuidad en uniones triples y validar costa, límite y relleno contra el mismo arco cuando compartan origen y significado. Distinguir las líneas en disputa y comprobar cada variante por separado.
- **Islas y territorios pequeños.** Definir un catálogo protegido por identificador, referencia y puntos interiores. Conservar identidad, ubicación, anillos y presencia de cada isla o territorio protegido, aunque su área quede por debajo del umbral. Comprobar islas, enclaves, exclaves, microestados y territorios en disputa en región, recuadros y exportaciones. Las carencias de la referencia vigente, como los XFAIL insulares de T1, se registran como tales y requieren decisión cartográfica aparte.
- **Salida.** Ejecutar E4–E7 en las escalas y tamaños certificados, incluidos Carta/A4, A3 y formatos grandes cuando correspondan, con PNG a 300/600 DPI, PDF y SVG. Las pruebas automatizadas verifican dimensiones, geometría y referencias visuales. Las pruebas físicas avanzadas no bloquean EMS 3.0 mientras el PNG de alta resolución satisfaga el propósito docente (sin exención más amplia).

## 9. Riesgos

| Riesgo | Prob. | Impacto | Mitigación |
| --- | --- | --- | --- |
| Romper la cadena de reasignaciones al separar scripts | Alta | Alto | T3a sin editar el interior de los scripts; E2 y E3 en verde |
| Carga asíncrona con carreras (exportar o elegir región antes de los datos) | Media | Alto | T3b separado, estados de carga explícitos, pruebas con red lenta |
| Precisión: LOD o cuantización mal calibrados | Media | Alto | E4 obligatorio; el nivel completo es siempre el original |
| Islas pequeñas eliminadas por simplificación | **Medida** (72 casos con DP ingenuo) | Alto | Conservar partes ≥ umbral y E4 |
| Huecos entre países al simplificar | Alta con DP por anillo | Alto | Topología de arcos y E5 de países |
| Datos con licencia pendiente en nuevos archivos | Alta | Alto | Un archivo por fuente, aviso en cabecera y fuente retirable; ningún dato sin permiso acreditado (el CNMH ya se retiró, PR #22); publicación bloqueada hasta resolver (DECISIONES.md) |
| El historial de Git y las referencias de PR conservan los datos del CNMH retirados | Cierta | Alto | Actuación separada y autorizada. La verificación de T2 usa solo el HTML vigente. |
| Brotli supuesto y no disponible | Media | Medio | Presupuesto con gzip |
| Subruta, MIME o caché inadecuados en el alojamiento | Media | Alto | Validar el artefacto localmente y, con autorización expresa, en el alojamiento previsto según §10.3 |
| Manifiesto desactualizado | Media | Medio | `inventario_datos.py --comprobar` en cada PR de datos |

---

## 10. Criterios de aceptación

### 10.1 Para iniciar T3

1. Revisión independiente de T2 y aprobación de Nicolás.
2. `python3 tools/inventario_datos.py --comprobar`, pruebas de herramientas y T1 sobre el HTML vigente en verde. Registrar cualquier XFAIL preexistente.
3. Acreditar procedencia y permisos, conservar avisos y resolver con Nicolás los bloques que todavía no pueden redistribuirse. Aprobar estructura de archivos, formato de paquetes y contrato de espera de T1 para T3b.

### 10.2 Para cerrar T3a y T3b

**T3a, separación pura.** Conservar el orden síncrono y preparar las capas SVG antes de `originals`. Extraer los literales autorizados mediante un adaptador E1, comprobar E2 con las 20 huellas vigentes y repetir T1 bajo la subruta `/educational-map-studio/` y desde la raíz del servidor, según §10.3. Mantener créditos, autoría, firma y cita. Registrar SHA-256 y procedencia por archivo. Probar Chromium, Firefox y WebKit, con tamaños representativos de móvil y escritorio.

**T3b, carga por capas y regiones.** Abrir un PR separado, después de cerrar T3a. La carga bajo demanda por capas y regiones es el objetivo aprobado; el formato de paquetes, el orden de las capas, los umbrales y cualquier piloto son decisiones pendientes. El arranque mundial pide código y paquetes mundiales. Verificar en el registro de red que Colombia viaja al necesitarse y que volver a la región reutiliza paquetes válidos. Probar en red lenta e intermitente según §7, incluidas exportaciones completas y las 20 huellas SVG vigentes. Medir al menos cinco muestras frías y cinco calientes en condiciones reproducibles de red rápida, móvil limitada e intermitente. Registrar perfiles de red y CPU, navegador, solicitudes, bytes transferidos, tiempo hasta primera interacción, latencia de cambio regional y memoria. Los presupuestos de velocidad y transferencia son objetivos sujetos a resultados y a preservar la precisión.

Cada paso puede revertirse por separado. La herramienta de reconstrucción regenera el monolito vigente a partir de su extracción verificada.

### 10.3 Validación futura del alojamiento

Antes de publicar, reproducir localmente, por HTTP, la subruta `/educational-map-studio/` y la raíz con el artefacto que se desplegaría. Tras la autorización expresa de Nicolás, confirmar los mismos recorridos en la URL HTTPS del alojamiento autorizado. Verificar rutas relativas y recarga directa, estado HTTP, tipos MIME, SRI, compresión real por recurso, caché fría y caliente, y ausencia de dependencias a la raíz del dominio. Comprobar que se sirven solo los recursos autorizados, incluidos avisos y acceso al código fuente correspondiente. Excluir pruebas, herramientas y documentación interna del artefacto.

El alojamiento previsto es Cloudflare Workers Static Assets ([#28](https://github.com/bugene99/educational-map-studio/issues/28)). Está **sin desplegar** y no se autorizan despliegues, vistas previas públicas, conexión automática ni costos. GitHub Pages queda como entorno previo y de compatibilidad, y GitHub sigue siendo el repositorio y el centro de trabajo. Las métricas del alojamiento quedan como requisito futuro. `file://` es una comprobación opcional de compatibilidad local. Una PWA o versión offline independiente queda fuera del alcance actual.

### 10.4 Fuera de T3

L3–L5, la recodificación, los niveles de detalle, la topología completa de países y la comparación visual de LOD pertenecen a T6. Los umbrales de §8.1 requieren aprobación expresa antes de certificar un nivel.

---

## 11. Límites de la evidencia

- Los tamaños de §6 son de laboratorio. Falta medir el decodificador, el análisis del navegador, la memoria y las respuestas reales del alojamiento.
- El LOD de laboratorio usa Douglas-Peucker por anillo y el validador lo rechaza. Estos tamaños ilustran el ahorro posible.
- El validador T2 acota la distancia por entidad. La cobertura compartida y la salida visual son comprobaciones separadas.
- La receta T1 del HTML vigente se documenta en [tools/README.md](../../tools/README.md). Las comprobaciones multi-navegador y en dispositivos reales de la arquitectura se harán en T3.
