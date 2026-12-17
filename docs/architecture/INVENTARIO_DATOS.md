# Inventario de datos cartográficos · Educational Map Studio v3.0 (T2)

**Autor:** Claude Code (arquitectura y datos). **Fecha:** 11 de diciembre de 2026; actualizado el 12 de diciembre de 2026 tras la retirada de los datos del CNMH (PR #22). **Revisión independiente prevista:** Codex. **Aprobación:** Nicolás Rocha.

| Objeto | Identificador |
| --- | --- |
| `index.html` inventariado | rama de #34 sobre `main` `2a322af` · SHA-256 `c5eebf8a…f96bc3` · 25.221.397 B |
| Base de la rama | `main` en `ffd44de` (integrado sin reescribir el historial) |
| Manifiesto | [data/manifiesto.json](../../data/manifiesto.json) |
| Herramientas | [tools/](../../tools/README.md) |
| Evidencias (sin geometrías) | [evidencias/](evidencias/) |
| Arquitectura propuesta | [ARQUITECTURA_V3.md](ARQUITECTURA_V3.md) |

**Convenciones.** **[C]** = comprobado con un script o una prueba ejecutados en esta tarea. **[L]** = leído en el código. **[D]** = documentado por una auditoría anterior del repositorio. **[H]** = hipótesis. «Pendiente» significa no verificado: nunca se ha rellenado por suposición.

**Esta tarea no modifica `index.html`, ni los datos, ni las pruebas existentes, ni la interfaz.**

> **Actualización del 12 de diciembre de 2026.** El PR #22 retiró de `index.html` los dos bloques derivados del CNMH (`catalogRows` y `localCatalog`, 47 trazados cada uno) y desactivó la opción «Detallada». Este inventario describe ahora el HTML vigente: **16 bloques**. Las medidas, las huellas y las herramientas se recalcularon sobre ese HTML. Las cifras de la versión 2.0 (18 bloques, 36.099.407 B) se citan solo como contexto histórico en los documentos de auditoría, que se conservan sin cambios (`docs/audits/`). Las herramientas ya no leen ni reconstruyen ninguna copia anterior con esos datos.

---

## 1. Resumen

1. **Hay 16 bloques de datos geográficos** **[C]**. Suman 25.084.347 B, el 99,46 % del archivo. El código, el HTML y el CSS restantes ocupan 137.050 B (42.667 B con gzip -6). Cada bloque se localiza por un ancla de texto única, sin depender del número de línea.
2. **La extracción es reproducible y sin pérdida** **[C]**. Al extraer los 16 bloques y reensamblarlos sale un archivo idéntico byte a byte (mismo SHA-256 `c5eebf8a…`), desde el checkout y con `tools/tests`. La revisión inicial usó los resultados de `main` (84 aprobadas y 21 XFAIL preexistentes). Consulta la receta T1 para verificar en navegador el HTML vigente y sus 20 referencias.
3. **Bloques sin uso o duplicados** **[C]**:
   - `SAN_ANDRES_PATH` y `SAN_ANDRES_BOUNDS` no tienen referencias. Repiten la geometría de `islandCards`, con una diferencia ≤ 9·10⁻⁶ unidades.
   - `coastLayer` comparte el 98,6 % de sus vértices, como texto idéntico, con `landLayer`.
   - `riverLines` es la versión sin simplificar de 9 ríos de `riverLayer` (≤ 0,022 unidades).
4. **Corrijo un dato de mi revisión v2.** Afirmé que solo el 37,1 % de los vértices de costa estaba en la tierra (REVISION_CLAUDE_V2 §3.3.1). Era un error del script `datos_v2.py`: su expresión regular ignoraba las coordenadas enteras y desalineaba los pares. Con el emparejamiento correcto, la coincidencia es del **98,6 %** **[C]**. La duplicación no es solo semántica, sino casi literal. El dictamen de la revisión v2 no cambia: hacen falta pruebas de equivalencia antes de eliminar capas.
5. **Ninguna fuente tiene versión, fecha de extracto ni SHA-256 de origen registrados.** Natural Earth está identificado para `countries` (258/258 códigos y nombres) **[D]**. El resto de capas y ediciones está pendiente. El CNMH está **retirado** (PR #22); DANE/ytolosa y OSM siguen **condicionados**.

---

## 2. Método y entorno

- **Lectura estática.** `index.html` se lee como texto UTF-8, sin ejecutarlo. Los literales JSON se decodifican con `json.JSONDecoder.raw_decode`. Los atributos `d` y las plantillas JavaScript se delimitan por sus comillas.
- **Medidas** **[C]:** bytes, gzip -6 y -9 (zlib, `mtime=0`), SHA-256 del texto, vértices y partes, extensión, decimales y una huella de la forma normal geométrica ([tools/README.md](../../tools/README.md#forma-normal-y-huellas)).
- **Entorno.** Linux x86_64, Python 3.13.18 para las herramientas y 3.12.3 para T1, con los paquetes de `tests/requirements.txt` y `brotli` 1.1.0. Chrome for Testing **158.0.8127.88**, el que trae Playwright en este entorno. La línea base de T1 se verificó con Chromium 156.
- **Línea base T1 histórica (v2.0, 11 de diciembre).** El registro previo al retiro documentó 84 aprobadas y 21 XFAIL estrictos. Para volver a comprobar el HTML vigente, usa [la receta T1 actual](../../tools/README.md#pruebas-t1-sobre-el-html-reconstruido), que aplica las referencias SVG posteriores al retiro.

---

## 3. Inventario de bloques

Vértices = posiciones de coordenadas en trazados y anillos, sin contar extensiones ni rótulos. Partes = anillos cerrados / tramos abiertos. Escritura = cómo se escriben las coordenadas:
- **fijo-N:** siempre N decimales.
- **mínimo-hasta-N:** sin ceros finales, hasta N decimales.
- **mixto:** combina ambas.

Los valores completos y los SHA-256 están en `data/manifiesto.json` (`medidas`).

| Bloque | Línea | Bytes | gzip -6 | Vértices | Partes | Entidades | Sistema | Escritura |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |
| `js.countries` | 87 | 9.057.402 | 3.429.484 | 490.393 | 4.302 / 0 | 258 | Robinson | fijo-4 |
| `svg.landLayer` | 57 | 4.119.810 | 1.302.252 | 292.541 | 6.829 / 0 | — | Robinson | mínimo-hasta-2 |
| `svg.coastLayer` | 57 | 3.854.209 | 1.219.756 | 274.724 | 0 / 4.148 | — | Robinson | mínimo-hasta-2 |
| `svg.riverLayer` | 57 | 2.269.593 | 765.096 | 158.451 | 0 / 2.269 | — | Robinson | mínimo-hasta-2 |
| `js.embeddedDepartments` | 113 | 1.652.410 | 489.831 | 91.779 | 59 / 0 | 33 | WGS 84 (grados) | mínimo-hasta-4 |
| `svg.lakeLayer` | 57 | 1.273.852 | 397.070 | 89.764 | 1.592 / 0 | — | Robinson | mínimo-hasta-2 |
| `js.COLOMBIA_CONTEXT_PATH` | 335 | 806.746 | 330.143 | 40.520 | 258 / 0 | — | EPSG:9377 | fijo-5 |
| `svg.borderLayer` | 57 | 723.930 | 232.437 | 50.126 | 0 / 7.934 | — | Robinson | mínimo-hasta-2 |
| `js.localContext` | 134 | 687.958 | 279.950 | 34.350 | 295 / 616 | 5 capas | EPSG:9377 | fijo-5 |
| `js.embeddedNational` | 114 | 348.152 | 101.598 | 19.204 | 28 / 0 | — | WGS 84 (grados) | mixto (≤ 4) |
| `js.bogotaGeometry` | 140 | 125.610 | 38.518 | 5.767 | 0 / 4 | — | WGS 84 (grados) | mínimo-hasta-6 |
| `js.riverLines` | 144 | 98.745 | 36.806 | 4.083 | 0 / 15 | 9 | WGS 84 (grados) | mínimo-hasta-7 |
| `js.projTable` | 87 | 49.625 | 21.660 | — | — | 1.801 filas | Robinson | tabla |
| `js.labels` | 59 | 9.351 | 4.247 | — | — | 258 rótulos | Robinson | mixto |
| `js.islandCards` | 385 | 3.831 | 1.512 | 156 | 3 / 0 | 2 | EPSG:9377 | fijo-6 |
| `js.SAN_ANDRES_PATH` | 336 | 3.123 | 1.085 | 156 | 3 / 0 | — | EPSG:9377 | fijo-5 |
| **Datos (16 bloques)** | | **25.084.347** | | | | | | |
| **Resto (HTML, CSS, JS)** | | **137.050** | **42.667** | | | | | |
| **`index.html`** | | **25.221.397** | **8.706.630** | | | | | |

**Formatos** **[C]:**
- Los cinco `svg.*` son el atributo `d` de un único `<path>` dentro de su `<g>`, en la línea 44.
- `COLOMBIA_CONTEXT_PATH` y `SAN_ANDRES_PATH` son plantillas JavaScript.
- Los demás son literales JSON válidos, asignados a `const`.
- Todos los trazados usan solo comandos absolutos `M`, `L` y `Z`.

**Sistemas de referencia** **[C]:** se definen en `data/manifiesto.json` → `sistemas_de_referencia`.
- **Robinson** con meridiano central 10° E, calculado por tabla, en el viewBox 2000 × 1000.
- **EPSG:9377** con una transformación afín propia: 1 unidad = 20 km, y el origen 4° N 73° O se lleva a (550, 480).
- **Grados WGS 84.**

Las dos proyecciones se validan frente a PROJ en T1.

**Escala de uso.** Medida en mm impresos por unidad de coordenada, con el encuadre automático y Carta, margen 1 cm **[C]**:

| Vista | mm por unidad |
| --- | --- |
| Mundo | 0,13 |
| Colombia | 1,48 |
| Departamentos | 7,0 (Amazonas) – 58 (Quindío) |
| Países | mediana 6,2; Vaticano ≈ 16.700 |

Sirve para fijar las tolerancias en mm de [ARQUITECTURA_V3.md §6](ARQUITECTURA_V3.md).

---

## 4. Procedencia, versión y licencia

Resumen de `data/manifiesto.json` → `fuentes`. **Ninguna fila está verificada por completo**: faltan la edición, la fecha de extracto y el SHA-256 de origen de todas las fuentes.

| Fuente | Bloques | Versión | Licencia y estado | Evidencia |
| --- | --- | --- | --- | --- |
| Natural Earth 1:10m Admin 0 (cultural) | `countries`, `labels` (nombres), `borderLayer` **[H]**, `COLOMBIA_CONTEXT_PATH` **[H]**, `localContext` (fronteras) | **Pendiente.** 258/258 códigos y `NAME_ES` coinciden con la rama master (5.2.0-pre), sin identificar la edición usada | Dominio público. **Autorizada como fuente**; trazabilidad pendiente. Criterio *de facto* (H-01) pendiente de decisión | [D] REVISION_CLAUDE_TERRITORIAL T-04 |
| Natural Earth 1:10m físico | `landLayer`, `coastLayer`, `lakeLayer`, `riverLayer`, `riverLines`, `localContext` | **Pendiente**; capas exactas **[H]** | Dominio público; trazabilidad pendiente | [L] panel «Información cartográfica»; [C] `riverLines` ≈ `riverLayer` |
| DANE MGN 2025 vía ytolosa/mapas-colombia | `embeddedDepartments`, `embeddedNational` **[H]**, `islandCards`, `SAN_ANDRES_PATH` | MGN 2025 declarado [L]; **commit y variante pendientes** | CC BY 4.0 por confirmar en el producto concreto: **condicionada** | [L] `deptFilename`; [D] auditoría de licencias |
| CNMH, ríos | *(ninguno: retirado)* | — | **RETIRADA** (PR #22, 12-12-2026): sin permisos acreditados de redistribución. Ver `fuentes_retiradas` en el manifiesto | [D] auditoría de licencias (histórica); DECISIONES.md |
| OSM vía WaterwayMap | `bogotaGeometry` | **Pendiente** | ODbL 1.0: **condicionada** | [L] comentario en el código; [D] |
| Elaboración propia | `projTable`, posiciones y rangos de `labels` **[H]**, cajas de `islandCards` | Método de cálculo pendiente | Código AGPL. Falta decidir qué es obra propia y qué es derivado | [L] |

**Transformaciones documentadas** **[L]:**
- **Natural Earth:** tolerancia de simplificación de 0,003° antes de proyectar, según el panel de la interfaz. No constan el algoritmo ni la herramienta.
- **Departamentos:** sin información de simplificación.

**Indicio medido** **[C]:** proyectar `riverLines` y compararlo con `riverLayer` da un p95 de 0,014 unidades y un máximo de 0,022. El orden de magnitud cuadra con 0,003° (≈ 0,017 unidades en el ecuador), más el redondeo a 0,01. Es coherente con la simplificación declarada, no una prueba de ella.

---

## 5. Duplicados, datos sin uso y datos derivables

Resultados en [evidencias/relaciones_bloques.json](evidencias/relaciones_bloques.json), generados con `tools/relaciones_bloques.py` **[C]**:

| Caso | Evidencia | Clasificación | Ahorro potencial (gzip -6) |
| --- | --- | --- | ---: |
| `SAN_ANDRES_PATH`, `SAN_ANDRES_BOUNDS` | 0 referencias fuera de su declaración. Los mismos 156 vértices que `islandCards`, con diferencia ≤ 9·10⁻⁶ | **Sin uso** y duplicado | 1.085 |
| `coastLayer` frente a `landLayer` | 98,6 % de los vértices de costa están en la tierra con texto idéntico | **Duplicado casi literal**. Derivarlo exige probar el trazo: la tierra tiene cierres artificiales en el antimeridiano y en la Antártida | hasta ≈ 1.220.000 |
| `landLayer` frente a `countries` | 93,3 % de los vértices de tierra están en países (redondeo a 0,01) | **Duplicado semántico**, con otra precisión (2 frente a 4 decimales) | requiere reconstrucción |
| `borderLayer` frente a `countries` | 97,3 % de los vértices de fronteras están en países | **Duplicado semántico** | requiere reconstrucción |
| `riverLines` frente a `riverLayer` | Distancia ≤ 0,022 unidades en los 9 ríos | **Misma fuente**, distinto nivel de detalle. Ambos son necesarios hoy | — |
| `embeddedNational` frente a departamentos | La unión de los 33 coincide con el contorno nacional (T1, `test_colombia_department_topology`) | **Derivable** en teoría. El recorte y el contorno nacional usan este trazado; derivarlo cambiaría el SVG | ≈ 100.000 |
| `COLOMBIA_CONTEXT_PATH` | 111 de 258 anillos, y el 50,2 % de los vértices, fuera de una ventana amplia alrededor de Colombia | **Datos fuera del encuadre de uso** | ≈ 160.000 (estimado) |
| `localContext` frente a capas `svg.*` | Mismas capas en EPSG:9377, recortadas entre 86° O–61° O y 9° S–18° N | Duplicado por proyección. **Necesario** mientras no se proyecte en el navegador | — |

**Atributos que el código no lee** **[C]/[L]:**
- `countries[].label`: los rótulos mundiales vienen de `labels`, cuyas posiciones difieren ≤ 0,24 unidades.
- `embeddedDepartments[].properties.area_km2` y `divipola_dep_n`.
- `deptLabelOffsets` y `labelShortNames` solo los usa la segunda `renderLabels`, sustituida por la versión final.

Son pequeños. Se señalan para no copiarlos a ciegas en v3.

**Nada se elimina en esta tarea.** AGENTS.md exige rastrear las referencias y tener pruebas de regresión antes de eliminar. La propuesta de eliminación y sus pruebas están en ARQUITECTURA_V3.md §5.

---

## 6. Dependencias entre datos y funciones

Análisis por lectura **[L]**, contrastado con la búsqueda de referencias de `relaciones_bloques.py` **[C]**.

| Bloque | Lo leen | Momento | Efecto observable |
| --- | --- | --- | --- |
| `svg.*` (5 capas) | `update`, `applyRegionStyles`, `applyHydroStyles`, `originals` (línea 116), `switchProjection`, `serializeMap` | Estático en el HTML. `originals` guarda sus nodos al cargar | Vista mundial y exportación. `switchProjection` los **sustituye** por `localContext` en EPSG:9377 y los restaura al volver |
| `labels` | `renderLabels` (3 definiciones; solo la de la línea 475 queda activa) | Cada `update` | Rótulos mundiales |
| `countries` | `continents`, `countryItems`, `col`, `applyRegionStyles` (recorte, contorno, `adminFill`), `fitRegion` (`bounds`), panel Israel/Palestina, superposición territorial | Al cargar el script y en cada cambio de región | Selector, aislamiento, encuadre, puntos territoriales |
| `projTable` | `project` (Robinson), `inverseAt` | Al cargar (`geographicFrame`, `bogotaRow`, `makeLines`, `initializeDepartments` en Robinson) y en cada `drawDecorations` | Continentes, escala gráfica, rosa de los vientos |
| `embeddedDepartments` | `initializeDepartments`, `deptSource`, `switchProjection` | Al cargar (en Robinson) y en cada cambio de proyección (en EPSG:9377) | Departamentos, selector y rótulos |
| `embeddedNational` | `initializeDepartments` → `nationalRegion` | Igual | Recorte, contorno y encuadre de Colombia |
| `bogotaGeometry` | `bogotaRow` → `makeRiverCatalog` | Al cargar | Río Bogotá |
| `riverLines` | `makeRiverCatalog` construye `catalogRows` (Robinson) y `localCatalog` (EPSG:9377), ahora variables calculadas, no datos | Al cargar y al cambiar de proyección | Selector de ríos (10 nombres), trazados y resaltado. «Detallada» está desactivada; el código se conserva |
| `localContext` | `switchProjection` | Al entrar en Colombia | Capas base en EPSG:9377 |
| `COLOMBIA_CONTEXT_PATH` | `colombiaContextFill` y `colombiaContextStroke` | Al cargar el segundo `<script>` | Países vecinos en la vista nacional |
| `islandCards` | `updateSanAndresInset` | Cada `update` en la vista nacional | Recuadros insulares |

**Restricciones de orden** **[L]** (detalle en ARQUITECTURA_V3.md §3):
- `countries` y `projTable` deben existir antes de las líneas 72–74, que calculan continentes y países al cargar.
- `riverLines` y `bogotaGeometry` deben existir antes de `makeRiverCatalog`, que construye `catalogRows` y `localCatalog` al cargar.
- Las capas `svg.*` deben estar en el DOM antes de la línea 116 (`originals`).
- `COLOMBIA_CONTEXT_PATH`, `islandCards` y `riverLines` viven dentro de funciones autoejecutables (IIFE). Moverlos cambia su ámbito.
- `renderLabels`, `applyRegionStyles`, `update`, `updateCatalog` y `syncProtection` se reasignan en cadena desde 5 bloques `<script>` (H-06). Separar archivos sin respetar ese orden cambia el comportamiento.

---

## 7. Parámetros cartográficos embebidos

No son geometría, pero afectan al resultado y deben viajar con los datos. Ver `data/manifiesto.json` → `parametros_cartograficos`:

- **Encuadres continentales:** `frames`, rectángulos en grados.
- **Recuadros insulares:** posiciones (`islandCards[].box`) y ampliación del encuadre nacional (`477, 412`).
- **Constantes de `projectCol`:** origen, factor de escala y afinidad.
- **Rótulo nacional:** `[550, 480, 'Colombia']`.
- **Validación de importación departamental:** rango −83…−65 / −6…15.
- **Textos de créditos:** panel «Información cartográfica», `<desc>` del SVG y `deptFilename`. Son la única constancia de procedencia en el producto.

---

## 8. Pendientes que no pude verificar

1. **Natural Earth:** edición, fecha, archivos y SHA-256 de cada capa. Capa exacta de `borderLayer` y de las capas físicas. Herramienta y algoritmo de la simplificación de 0,003°.
2. **DANE/ytolosa:** commit, variante («real» o «inset») y términos del archivo concreto. Procedencia de `embeddedNational`, `area_km2` y `label_point`. Alcance del departamento 88 (cayos septentrionales, T-02) y ausencia de Malpelo y Gorgona en el contorno (XFAIL de T1).
3. **CNMH:** retirado; no queda nada que trazar en el código vigente. La retirada de las copias históricas está pendiente de actuación separada (DECISIONES.md).
4. **OSM/WaterwayMap:** fecha del extracto, identificadores OSM y valoración de base derivada.
5. **Elaboración propia:** método de cálculo de `projTable`, procedencia de las posiciones y rangos de `labels` (**[H]** `LABEL_X`/`LABEL_Y`/`LABELRANK` de Natural Earth) y decisión sobre qué es obra propia.
6. **Historial:** los datos retirados siguen en el historial de Git y en las referencias de PR. Mover los bloques a archivos no los retira del historial (DECISIONES.md; procedimiento en el PR #22).
7. **Atribución ODbL** del río Bogotá en PNG y PDF: pendiente (DECISIONES.md).

No consulté fuentes externas en esta tarea. Mi acceso a GitHub se limita a este repositorio, y las auditorías previas ya documentan lo que podía obtenerse. Los pendientes se registran tal cual en el manifiesto.

---

## 9. Reproducción

```sh
python3 tools/inventario_datos.py --comprobar
```

```sh
python3 tools/relaciones_bloques.py --json docs/architecture/evidencias/relaciones_bloques.json
```

```sh
python3 tools/extraer_datos.py /tmp/ems-extraccion
```

```sh
python3 tools/reconstruir_html.py /tmp/ems-extraccion /tmp/ems-rebuild/index.html
```

```sh
python3 -m pytest -q -p no:cacheprovider tools/tests
```

Cuando cambie `index.html`, se sigue [ACTUALIZACION_REFERENCIA.md](ACTUALIZACION_REFERENCIA.md); el SHA-256 de referencia no se flexibiliza. El primer comando falla si `data/manifiesto.json` o `tools/referencia/huellas_actuales.json` dejan de corresponder al HTML. En cada PR que modifique datos, el autor debe ejecutar `--actualizar` y revisar el diff.
