# Arquitectura de datos v3.0 · Propuesta (T2)

**Autor:** Claude Code. **Fecha:** 11 de diciembre de 2026. **Estado:** propuesta técnica para revisión de Codex y decisión de Nicolás. **No es una decisión del proyecto** (DECISIONES.md).

Se apoya en [INVENTARIO_DATOS.md](INVENTARIO_DATOS.md), [data/manifiesto.json](../../data/manifiesto.json), [tools/](../../tools/README.md) y las evidencias [compresion.json](evidencias/compresion.json) y [relaciones_bloques.json](evidencias/relaciones_bloques.json).

**Convenciones:** **[C]** medido · **[L]** leído en el código · **[H]** hipótesis · **[P]** propuesta.

---

## 1. Objetivos y restricciones

1. Separar los datos del código **sin cambiar el comportamiento** (T3). Las mismas huellas SVG y los mismos resultados de T1.
2. Reducir la descarga inicial hacia la meta propuesta en PLAN.md (≤ 3.000.000 B comprimidos), **sin perder precisión** donde se usa (T6).
3. Mantener HTML, CSS y JS estáticos, sin framework, sin compilador obligatorio y sin backend. Rutas relativas válidas bajo `/educational-map-studio/` en GitHub Pages.
4. Trazar cada archivo de datos hasta su fuente y licencia. Poder **retirar o sustituir una fuente** sin tocar las demás (como ya ocurrió con el CNMH en el PR #22).
5. No incorporar geometrías nuevas sin autorización. Los archivos de `data/` que contengan geometría de terceros solo se crearán en T3, con la aprobación de Nicolás y el estado de licencia registrado.

---

## 2. Situación de partida medida [C]

| Elemento | Bytes | gzip -6 | Brotli 11 |
| --- | ---: | ---: | ---: |
| `index.html` completo (`main` tras el PR #22) | 25.206.166 | 8.702.171 | 5.029.589 |
| Código, HTML y CSS (sin los 16 bloques) | 121.819 | 38.026 | 32.895 |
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
  datos.js                  registro y carga de paquetes (EMS.datos)
data/
  manifiesto.json           fuentes, licencias, SHA-256, transformaciones, estado (ya creado en T2)
  mundo/                    paquete inicial (Natural Earth + tablas propias)
    capas-ne.js             svg.landLayer, coastLayer, borderLayer, riverLayer, lakeLayer
    paises-ne.js            countries, projTable, labels
    rios-indice.js          (opcional) nombres del catálogo de 10 ríos; hoy se calculan en el arranque
  colombia/                 paquete bajo demanda
    dane-ytolosa.js         embeddedDepartments, embeddedNational, islandCards
    ne-contexto.js          localContext, COLOMBIA_CONTEXT_PATH, riverLines
    osm-bogota.js           bogotaGeometry                     (ODbL: archivo propio, aviso propio)
tools/                      no se despliega
tests/                      no se despliega
docs/                       no se despliega
```

**Un archivo por fuente y licencia.** Así cada archivo lleva su aviso, se puede sustituir o retirar sin tocar las demás y la publicación puede excluir lo que no esté autorizado.

### 3.1 Formato de los paquetes en T3: scripts clásicos que registran literales idénticos

Propuesta para T3. Cada archivo de datos es un script clásico con este formato:

```js
/* Fuente: Natural Earth 1:10m · dominio público · ver data/manifiesto.json */
EMS.datos.registrar("js.countries", [{"id":"0", … }]);   // literal idéntico al de index.html
```

**Por qué un script clásico y no JSON con `fetch`** **[L]/[H]**:

- **Sincronía.** Los `<script src>` clásicos se ejecutan en orden y de forma síncrona. Es la misma semántica que el monolito: no obliga a convertir en asíncronas las 30+ funciones que leen datos al cargar. Es el cambio de menor riesgo para T3.
- **Uso con `file://`.** `<script src>` funciona al abrir el archivo localmente; `fetch()` de JSON no. Así T3 no fuerza la decisión pendiente de Nicolás sobre perder `file://` (REVISION_CLAUDE_V2 §8).
- **Ámbito.** Las constantes declaradas con `const` en el nivel superior de scripts clásicos comparten el ámbito global. Aun así se propone un registro explícito (`EMS.datos`) para no crear 16 globales nuevas. Los bloques que hoy están dentro de funciones autoejecutables (`COLOMBIA_CONTEXT_PATH`, `islandCards`, `riverLines`) pasan a leerse del registro con una línea cada uno.
- **Identidad de los valores.** `extraer_datos.py` ya produce el texto exacto de cada literal. Envolverlo no cambia el valor que ve el código, de modo que el DOM, y con él el SVG serializado, no cambia.
- **Coste.** El JSON con `fetch` no ejecuta código y es más fácil de consumir por otras herramientas. Se puede adoptar en T6, junto con la carga asíncrona, si Nicolás acepta perder `file://`. La herramienta de extracción ya separa el literal del envoltorio.

**Capas SVG estáticas.** Hoy el atributo `d` va dentro del marcado de la línea 44. En T3 el marcado conserva `<g id="landLayer" …><path/></g>`, y `capas-ne.js` asigna `d` antes del primer script de la aplicación, que es donde la línea 116 guarda `originals`. La serialización del SVG da el mismo resultado: el mismo elemento con el mismo atributo.

### 3.2 Orden de carga en T3

```
<link rel="stylesheet" href="css/app.css">
… marcado sin datos …
<script src="js/datos.js"></script>
<script src="data/mundo/capas-ne.js"></script>     ← asigna d de las 5 capas
<script src="data/mundo/paises-ne.js"></script>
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
| L5 | Unificar tierra, costa, fronteras y países en una topología de arcos compartidos | Modo con tolerancia, topología de países (§8, E4), puntos territoriales y capturas | por medir |

L1–L2 no alteran la cartografía. L3–L5 sí pueden alterarla y requieren aprobación expresa.

---

## 6. Compresión y niveles de detalle [C] (estimación de laboratorio)

Tamaños de [compresion.json](evidencias/compresion.json). Cada archivo se comprime por separado, como lo serviría un alojamiento estático. «Inicial» = código + paquete mundial.

| Escenario | Inicial gzip -6 | Colombia gzip -6 | Inicial Brotli 11 | Colombia Brotli 11 |
| --- | ---: | ---: | ---: | ---: |
| Monolito actual (`main` tras el PR #22) | 8.702.171 | 0 | 5.029.589 | 0 |
| T3: separación sin cambios | 7.410.028 | 1.279.443 | 4.413.850 | 700.701 |
| A: + L1 (sin `SAN_ANDRES_PATH`) | 7.410.028 | 1.278.358 | 4.413.850 | 699.999 |
| B: A + recodificación entera **sin pérdida** | **3.930.881** | **689.045** | 3.494.811 | 593.370 |
| B + nivel de detalle mundial (ε = 0,77 u) para la vista inicial | **≈ 487.000** | 689.045 | ≈ 399.000 | 593.370 |

### 6.1 Recodificación sin pérdida

Las coordenadas se guardan como enteros escalados a la precisión que ya tienen (10², 10⁴, 10⁵ o 10⁶ según el bloque) y como diferencias entre vértices consecutivos.

**Verificación** **[C]:** decodificar reproduce **exactamente** el texto de las coordenadas de los trazados SVG (0 diferencias) y el valor exacto de las coordenadas GeoJSON. Así el SVG exportado puede conservar sus huellas, siempre que el decodificador JS formatee con la misma regla:
- `toFixed(N)` en los bloques de escritura «fijo-N»;
- sin ceros finales en los bloques «mínimo-hasta-N».

**Por medir en T6:** el decodificador (estimado en menos de 2 KB) y su tiempo en el navegador.

**Conclusión:** sin perder precisión, el inicial baja de 8,70 MB a unos 3,93 MB con gzip. **No alcanza los 3 MB solo con eso.**

### 6.2 Niveles de detalle (LOD)

El inventario mide 0,13 mm por unidad en el mapamundi en Carta. A esa escala, 0,1 mm impresos son 0,77 unidades, y los datos se guardan con 10⁻⁴ unidades: 7.700 veces más fino de lo que puede verse.

**Propuesta:**
- **Nivel 0 (vista mundial):** simplificación con ε = 0,1 mm a la escala máxima en que se use, por ejemplo el mapamundi a 60 cm (ε = 0,33 u). Inicial estimado: 0,49–0,69 MB con gzip.
- **Nivel 1 (completo):** se carga al seleccionar continente o país, o al ampliar por encima del umbral. Nunca se sirve menos detalle del que la escala de uso puede mostrar; con la escala máxima de uso, el nivel completo es el original.

**Advertencia medida** **[C]:** se validó el nivel ε = 0,77 u de `countries`, hecho con Douglas-Peucker por anillo, con el validador en modo con tolerancia (0,1 mm, área mínima 0,01 mm²). **El validador lo rechaza:**
- 72 problemas de partes significativas: islas que colapsan, por ejemplo la Antártida pasa de 101 a 51 partes.
- 21 entidades con Hausdorff > 0,1 mm (máximo 0,33 mm), sobre todo por anillos que colapsan.

La simplificación de producción debe:
1. trabajar sobre **arcos compartidos**, para no abrir huecos entre vecinos;
2. **conservar toda parte con área impresa ≥ el umbral**, con al menos 4 vértices o con una caja mínima;
3. cuantizar a un paso ≤ ε/10;
4. pasar el validador antes de integrarse.

Esto confirma la conclusión de REVISION_CLAUDE_V2 §10.3: la meta exige niveles de detalle, y ahora existe una prueba que impide aceptar uno defectuoso.

### 6.3 Compresión del alojamiento

- El monolito es 42 % menor con Brotli 11 que con gzip -6. Los paquetes recodificados ganan menos (11 %).
- **Pendiente verificar** qué codificación sirve GitHub Pages en cada tipo MIME. No se debe planificar el presupuesto con Brotli hasta medirlo en el despliegue (PLAN.md, fase 6).
- Pages no permite servir archivos `.br`/`.gz` precomprimidos con su `Content-Encoding`. Todo cálculo de la meta debe hacerse con **gzip**.

---

## 7. Estrategia de carga por región [P]

| Selección | Paquetes necesarios | Momento |
| --- | --- | --- |
| Mundo, continente, país distinto de Colombia | `mundo/*` (nivel 0; nivel 1 al seleccionar continente o país, o al ampliar) | Al iniciar |
| Colombia, departamento, «Colombia» en el selector de países, territorio Israel/Palestina | `colombia/*` (el último solo usa `mundo`) | Bajo demanda, al cambiar de ámbito. Precarga opcional en reposo tras la primera interacción (medir antes de activarla) |
| Representación «Escolar» de ríos | `riverLines` (dentro de `colombia/ne-contexto.js`) | Con el paquete de Colombia: en Robinson no es visible (H-13) |

**Comportamiento propuesto (T3b):**
- `EMS.datos.cargar("colombia")` devuelve una promesa. Inserta los `<script>` del paquete (funciona en `file://`), verifica el SHA-256 de cada bloque registrado frente al manifiesto si el navegador ofrece `crypto.subtle` (en `file://` no está disponible, y entonces solo se avisa) y resuelve tras registrarlos.
- `changeScope` y `chooseRegion` esperan la promesa. Mientras tanto: mensaje «Cargando datos de Colombia…» con `role="status"`, exportación deshabilitada y mapa en su estado anterior.
- Un fallo de red muestra un error con opción de reintentar, conserva la región anterior y no deja la interfaz a medias.
- `document.documentElement.dataset.emsDatos = "listo"` permite que las pruebas esperen la carga sin tiempos fijos.

**Impacto en T1:** las pruebas de Colombia hoy esperan el estado síncrono. Con T3b pueden necesitar una espera explícita, `data-ems-datos`. **Ese ajuste de las pruebas corresponde a quien implemente T3b y debe revisarlo el otro agente;** T2 no modifica `tests/`.

---

## 8. Pruebas de equivalencia cartográfica

Niveles, de más estricto a más tolerante. Cada cambio de datos declara qué nivel debe superar.

| Nivel | Qué garantiza | Herramienta | Estado |
| --- | --- | --- | --- |
| **E0 · bytes** | La reconstrucción del monolito es idéntica | `reconstruir_html.py` (SHA-256) | **Implementado y superado** **[C]** |
| **E1 · huellas geométricas** | Mismos vértices, partes, orden y atributos en los 16 bloques y en cada entidad (258 países, 33 departamentos, 9 ríos de `riverLines`, 5 capas…), aunque cambie la escritura | `validar_equivalencia.py` (modo exacto), `tools/referencia/huellas_actuales.json` | **Implementado y superado** con HTML y bloques extraídos **[C]** |
| **E2 · SVG exportado** | Mismo SVG serializado en 20 estados (mundo, continentes, países, Colombia, departamentos, variantes territoriales y estilos) | T1 `test_serialized_svg_reference` | **Superado con el HTML reconstruido** **[C]** |
| **E3 · funciones** | Inventario funcional, exportaciones, importación, accesibilidad y rendimiento | Suite T1 completa | Línea base reproducida: 84 aprobadas, 21 XFAIL **[C]** |
| **E4 · tolerancia en papel** | Para LOD y cuantización: Hausdorff ≤ 0,1 mm a la escala máxima de uso, mismas partes con área ≥ 0,01 mm² y tramos ≥ 0,5 mm, mismos atributos y extensión desplazada ≤ 0,1 mm | `validar_equivalencia.py --tolerancia-mm` | **Implementado** y probado con casos sintéticos (acepta 0,001°, rechaza 0,05°, rechaza una isla eliminada y un nombre cambiado) **[C]** |
| **E5 · topología** | Departamentos: válidos, sin huecos ni solapes y con unión igual al contorno. **Países: falta** (partición sin huecos ni solapes > tolerancia tras simplificar) | T1 `test_colombia_department_topology`. Prueba de países: **pendiente**, a crear con Shapely en T6 | Parcial |
| **E6 · territorio e islas** | Puntos de control territoriales de v2.0 y puntos insulares (San Andrés y Providencia cubiertos; Malpelo y Gorgona, XFAIL) | T1 `test_v2_de_facto_control_points`, `test_island_control_points` | Superado **[C]** |
| **E7 · visual** | Diferencia de píxeles a 300 DPI en Carta para los 20 estados, con capturas **fuera del repositorio** | Script por crear en T6 | Pendiente |

**Umbrales propuestos** (0,1 mm, 0,01 mm² y 0,5 mm): son propuestas técnicas. Los aprueba Nicolás, como el mínimo de puntos impresos.

**Escala máxima de uso por bloque:** obligatoria en el modo con tolerancia (`--mm-por-unidad`). Para un nivel de detalle se toma la mayor escala en la que la aplicación lo mostrará. Referencias medidas: mundo 0,13 (Carta) o 0,30 (60 cm); Colombia 1,48 mm/u; departamentos hasta 58 mm/u.

---

## 9. Riesgos

| Riesgo | Prob. | Impacto | Mitigación |
| --- | --- | --- | --- |
| Romper la cadena de reasignaciones al separar scripts | Alta | Alto | T3a sin editar el interior de los scripts; E2 y E3 en verde |
| Carga asíncrona con carreras (exportar o elegir región antes de los datos) | Media | Alto | T3b separado, estados de carga explícitos, pruebas con red lenta |
| Precisión: LOD o cuantización mal calibrados | Media | Alto | E4 obligatorio; el nivel completo es siempre el original |
| Islas pequeñas eliminadas por simplificación | **Medida** (72 casos con DP ingenuo) | Alto | Conservar partes ≥ umbral y E4 |
| Huecos entre países al simplificar | Alta con DP por anillo | Alto | Topología de arcos y E5 de países |
| Datos con licencia pendiente en nuevos archivos | Alta | Alto | Un archivo por fuente, aviso en cabecera y fuente retirable; ningún dato sin permiso acreditado (el CNMH ya se retiró, PR #22); publicación bloqueada hasta resolver (DECISIONES.md) |
| El historial de Git y las referencias de PR conservan los datos del CNMH retirados | Cierta | Alto | Actuación separada y autorizada (procedimiento en el PR #22: `git-filter-repo` no alcanza `refs/pull/*`; requiere GitHub Support y rehacer los PR abiertos). Mover archivos no limpia el historial |
| Brotli supuesto y no disponible | Media | Medio | Presupuesto con gzip |
| Pérdida de `file://` | Baja con scripts clásicos | Medio | Formato §3.1; JSON y `fetch` solo con aprobación |
| Manifiesto desactualizado | Media | Medio | `inventario_datos.py --comprobar` en cada PR de datos |

---

## 10. Criterios de aceptación

### 10.1 Para **iniciar** T3

1. PR de T2 revisado por Codex y aprobado por Nicolás.
2. `python3 tools/inventario_datos.py --comprobar` y `pytest tools/tests` en verde sobre `main`.
3. Suite T1 en verde (84 aprobadas y 21 XFAIL) sobre el `index.html` de partida.
4. **Decisiones de Nicolás**, todas registradas en DECISIONES.md:
   - Aceptar la estructura de §3, con un archivo por fuente y un formato de script clásico.
   - T3 no crea ni reintroduce archivos con datos sin permiso acreditado. Los datos del CNMH están retirados (PR #22) y no pueden recuperarse desde las herramientas.
   - Si T3b (carga bajo demanda) puede alterar la espera de las pruebas de T1.
   - Si se acepta la pérdida de `file://`, o se mantiene, como propone §3.1.

### 10.2 Para **cerrar** T3 (salida)

1. **T3a (separación pura):**
   - Los 16 bloques salen de `index.html` a `data/` (envoltorio de §3.1) y el CSS y el JS a `css/` y `js/`, en el mismo orden.
   - `validar_equivalencia.py` en modo exacto devuelve EQUIVALENTE sobre los literales de `data/`, extraídos con un adaptador incluido en el PR.
   - T1 completo con los mismos resultados (84 + 21 XFAIL) y las 20 huellas SVG intactas, sin cambiar `tests/svg-baseline.json`.
   - La aplicación funciona bajo `/educational-map-studio/` con el servidor de T1 y abierta con `file://`. Probado en Chromium; Firefox y WebKit como mínimo en humo.
   - `data/manifiesto.json` registra el archivo y el SHA-256 de cada paquete.
   - Firma, cita y créditos sin cambios.
2. **T3b (carga bajo demanda, PR separado):**
   - Inicial: solo el código y `mundo/`.
   - Bytes iniciales y de Colombia medidos con la metodología de T1 (5 muestras frías, 3 perfiles).
   - Prueba de red lenta: elegir Colombia y exportar durante la carga no produce errores de consola ni un SVG incompleto.
   - Las 20 huellas SVG, intactas.
3. **Reversión:** cada PR se revierte con `git revert` porque no mezcla pasos. El monolito puede regenerarse con `reconstruir_html.py` desde la extracción del `index.html` vigente (E0).

### 10.3 Fuera de T3

L3–L5, la recodificación (§6.1), los niveles de detalle (§6.2), la topología de países (E5) y la comparación visual (E7) pertenecen a T6. Exigen E4 y la aprobación de los umbrales.

---

## 11. Limitaciones de esta propuesta

- Los tamaños de §6 son de laboratorio: Python, zlib y Brotli por archivo. No se midieron en GitHub Pages, ni el tiempo de análisis o decodificación en el navegador, ni la memoria.
- La estimación de LOD usa Douglas-Peucker por anillo, que el propio validador rechaza. Indica el orden de magnitud del ahorro, no un resultado aceptable.
- El validador compara entidad por entidad y no detecta huecos **entre** vecinos (E5). El muestreo de Hausdorff tiene un error ≤ tolerancia/4.
- No se probaron Firefox, WebKit ni dispositivos físicos. T1 se ejecutó en Chrome for Testing 158 (la línea base usó Chromium 156) y dio los mismos resultados.
- La viabilidad de los scripts clásicos con `file://` y del orden de `originals` se dedujo leyendo el código **[L]/[H]**. Se demostrará en T3a.
