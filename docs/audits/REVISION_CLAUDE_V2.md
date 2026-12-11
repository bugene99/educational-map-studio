# Revisión técnica cruzada de la auditoría de Codex · Educational Map Studio 2.0 → 3.0

**Revisor:** Claude Code (revisión independiente) · **Fecha:** 11 de diciembre de 2026 · **Para:** Nicolás Rocha, director del proyecto

| Objeto revisado | Identificador |
| --- | --- |
| Pull Request | [#3 · Auditoría independiente de Educational Map Studio v2.0](https://github.com/bugene99/educational-map-studio/pull/3) ([Issue #2](https://github.com/bugene99/educational-map-studio/issues/2)) |
| Commit revisado de la rama `audit/codex-v2` | [`3a76c116ee818a30168a1d8127672be70f6044de`](https://github.com/bugene99/educational-map-studio/commit/3a76c116ee818a30168a1d8127672be70f6044de) |
| Informe de Codex | [AUDITORIA_CODEX_V2.md @ 3a76c11](https://github.com/bugene99/educational-map-studio/blob/3a76c116ee818a30168a1d8127672be70f6044de/docs/audits/AUDITORIA_CODEX_V2.md) |
| Evidencias de Codex | [evidence/codex-v2 @ 3a76c11](https://github.com/bugene99/educational-map-studio/tree/3a76c116ee818a30168a1d8127672be70f6044de/docs/audits/evidence/codex-v2) |
| `main` auditado | `417e1a8a663ba50b129ac26fde991632f4637060` |
| `index.html` | blob `ff903cf5d0a32161b52bd58d0c1fdf76342dcf5b` · SHA-256 `9cbd8546eab649c9e40ffb1dba953bacd9ab687ef43c80eeabca0b58758e3a08` |
| Evidencias de esta revisión | [evidence/claude-v2](evidence/claude-v2/README.md) |

**Convenciones.** **[C]** = comprobado con una prueba ejecutada en esta revisión. **[L]** = comprobado leyendo el código, sin ejecutar. **[H]** = hipótesis que falta comprobar. **[P]** = propuesta técnica. Gravedad: **P0** bloquea la publicación, **P1** tiene impacto alto, **P2** es una mejora importante y **P3** una mejora secundaria. Las prioridades son propuestas; Nicolás decide.

---

## 1. Resumen ejecutivo

1. **Las pruebas de Codex se reproducen.** Ejecuté sus scripts sobre el mismo blob, sin otro cambio que la ruta de Chromium, y obtuve **39 de 39 comparaciones funcionales idénticas**: exportaciones PDF, PNG y SVG, validación de papel, importaciones, búsqueda, axe-core, tamaños de texto en pantalla, encuadres, escala y título. También coinciden byte a byte las discrepancias de proyección frente a PROJ. Los tiempos fueron un 15–27 % más lentos en mi hardware, pero las conclusiones no cambian. Es una auditoría rigurosa y honesta sobre sus límites.
2. **Tiene omisiones importantes en cartografía política.** Con la base actual, **Crimea aparece en Rusia, los Altos del Golán y Jerusalén Oriental en Israel, la mayor parte del Sahara Occidental (El Aaiún y Smara) en Marruecos y las Kuriles del sur en Rusia** **[C]**. Es la vista *de facto* de Natural Earth. DECISIONES.md establece la ONU como referencia principal y prohíbe presentar una vista de facto como reconocimiento jurídico. La auditoría de Codex solo menciona Jerusalén Oriental como pendiente. **P0.**
3. **El fallo de impresión nativa es más grave de lo que informa Codex.** Codex lo reprodujo con papel personalizado y zoom. Yo comprobé que **con la configuración por defecto, Colombia sale en dos páginas y la primera en blanco** **[C]**. La causa es una regla CSS (`@page{size:landscape}` junto con `.mapframe{width:100%!important}`): **cualquier proporción distinta de 2:1 se parte en dos páginas, también el mapamundi en 1:1 o 3:4** **[C]**. **P1.**
4. **Una de las severidades de Codex está mal planteada.** Su P1 de legibilidad mide píxeles CSS de la miniatura en el móvil. Medido en el papel (Carta, ajustar a la hoja), los nombres departamentales quedan en 8,6–8,9 pt y los títulos en 17–18 pt, que son legibles. Lo que sí queda por debajo de 6 pt son los nombres del mapamundi (5,5 pt), la leyenda territorial (5,4 pt) y el rótulo de los recuadros insulares (4,7 pt) **[C]**. Lo reclasifico como **P2**, con un criterio medido en puntos impresos.
5. **El peso inicial se confirma: 12.482.453 bytes con gzip** **[C]**. El 99,6 % son datos y el código solo ocupa 139 KB. Encontré **5,45 MB (1,89 MB con gzip) de trazados CNMH en Robinson que no se muestran en ninguno de los 302 estados probados** **[C]**. Una simulación conservadora (sin duplicados, mundo a 3 decimales y Colombia bajo demanda) deja la carga inicial en **4,23 MB con gzip** **[C]**. **La meta de 3 MB es viable, pero solo con niveles de detalle o cuantización. No se alcanza solo con limpieza** **[H]**.
6. **Los riesgos de publicación siguen siendo P0:** licencias de terceros sin verificar (también en el historial de Git), créditos que faltan en la interfaz y en las exportaciones, criterio territorial sin aplicar y metadatos personales en los commits.
7. **Recomendación sobre el PR #3:** **aprobar su integración como línea base documental, con observaciones no bloqueantes.** Ninguno de sus resultados quedó refutado. Las correcciones (22 enlaces rotos, reclasificaciones y omisiones) se documentan aquí y no invalidan el informe.
8. **Primera tarea de programación propuesta:** que Codex monte un **arnés de pruebas de regresión fuera de `index.html`**, a partir de sus scripts y los míos. Ninguna refactorización ni corrección debería empezar antes.

---

## 2. Alcance y metodología

**Documentación leída en `main` (417e1a8):** AGENTS.md, CLAUDE.md, DECISIONES.md, PLAN.md, LICENSE (AGPL-3.0), README.md, CREDITOS.md, CONTRIBUTING.md, THIRD_PARTY_NOTICES.md, AUTHORS.md, SECURITY.md y CODE_OF_CONDUCT.md. También revisé el PR #3, sus archivos y commits, el Issue #2 y el comentario de coordinación de ChatGPT (11/12/2026, 20:00 UTC). El PR no tiene comentarios de revisión en línea.

**Auditoría anterior de Claude.** Está disponible en esta sesión de trabajo, pero no en el repositorio: fue una respuesta en la conversación, sin archivo ni commit. La comparo con evidencia nueva y **corrijo en la sección 3.3 las afirmaciones que no se sostuvieron**. Ninguna cifra de esa auditoría se repite aquí sin haberla vuelto a medir.

**Entorno de ejecución.** Contenedor Linux x86_64 (kernel 6.18), Intel Xeon a 2,10 GHz, 4 vCPU, 15 GiB de RAM. Chrome for Testing **158.0.8127.88** headless (Codex usó Chromium 156.0.8078.79). Python 3.13.18, Playwright para Python 1.66.0, PyMuPDF, Pillow 13.0.0, pyproj 3.8.0, Shapely 2.2.0 y axe-core 4.10.3. Usé el servidor de Codex (`servidor.py`, gzip nivel 6, `127.0.0.1:3012`).

**Pruebas ejecutadas**

| Prueba | Origen | Resultado |
| --- | --- | --- |
| `auditar.py` (funciones, exportaciones, accesibilidad y 8 anchos de pantalla) | Codex | Todas las fases OK, sin errores de consola |
| `complementar.py`, `tactil.py`, `contraste.py`, `rasterizar.py` | Codex | OK |
| `rendimiento.py` (5 muestras × CPU 1 y 4) y `rendimiento-red.py` (3 muestras) | Codex | OK; ver 3.2 |
| `proyecciones.py` (PROJ) | Codex | Idéntico a Codex |
| Impresión nativa por defecto, texto impreso en pt, nombres y títulos, territorios, SVG por región, píxeles de lienzo, importación de 20 MB | Claude (`claude_v2.py`) | Ver secciones 4–6 |
| Impresión nativa según la proporción del mapa | Claude | Solo 2:1 sale en 1 página |
| Alcance del catálogo CNMH en Robinson (302 estados) | Claude | Nunca visible |
| Bloques de datos, duplicación, simulación de reducción y topología departamental (Shapely/GEOS) | Claude (`datos_v2.py`) | Ver 4 y 10 |

**Pruebas que no pude ejecutar:** `topologia.py` (sin GDAL; la sustituí por una comprobación equivalente con Shapely/GEOS); `firefox.py` (sin Firefox); WebKit/Safari, iOS y Android reales; impresión física; lector de pantalla; zoom del navegador al 200 %. En cumplimiento de la política de privacidad y licencias, **ningún archivo con cartografía salió del directorio temporal**.

---

## 3. Comparación entre ambas auditorías

### 3.1 Coincidencias y diferencias

| Tema | Claude (anterior) | Codex | Esta revisión |
| --- | --- | --- | --- |
| Peso del HTML y gzip | 36,1 MB; 12,49 MB (gzip -9) | 36.099.407 B; 12.482.453 B (gzip -6) | **Confirmado** byte a byte (gzip -6) |
| Carga | 6,6 s (file://, CPU ×6) | 4,20 s (CPU ×4, HTTP local); 12,28 s (red simulada) | Repetido: 5,32 s y 12,52 s. Los perfiles no son comparables con mi cifra anterior |
| Impresión nativa | No probada | Recortada en un escenario no predeterminado | **Fallo general**: cualquier proporción distinta de 2:1; causa identificada |
| PDF y PNG de la aplicación | Correctos (Carta) | Correctos (A4, personalizado, 600 DPI) | Confirmado idéntico |
| Créditos en exportaciones | Faltan en PNG/PDF | Faltan en PNG/PDF | Confirmado. Además faltan DANE y CNMH en «Información cartográfica» |
| Territorios en disputa | Crimea, Golán y Jerusalén Oriental de facto | Solo ficha pendiente para Jerusalén Oriental | **Ampliado**: también Sahara Occidental, Kuriles, Cachemira y Aksai Chin |
| Proyecciones | Revisión de la fórmula | Contraste numérico con PROJ | Confirmado (≤ 0,08 m; ≤ 1,6·10⁻⁵ u) |
| Topología departamental | — | 33 válidas, sin solapes ≥ 0,01 km² | Confirmado con Shapely, **sin huecos** y con cobertura idéntica al contorno nacional |
| Importación | Límite de 100 MB, hilo principal | Rango WGS 84 no validado en Colombia; 33 geometrías iguales aceptadas | Confirmado. **Bloqueo medido**: 20 MB congelan la página 2,45 s |
| Arquitectura | Funciones parcheadas encima de otras, 4 bloques de estilo | No analizada | Confirmado por lectura (3 versiones de `renderLabels`, 5 envolturas de `applyRegionStyles`) |
| Nombres | «Bogotá, D.c.», «San Martín» duplicado | No detectado | Confirmado y ampliado («Norte De Santander», «Valle Del Cauca») |
| Legibilidad | Nombres de la vista mundial con detalle excesivo | En píxeles CSS de pantalla | Medida en pt impresos; ver 5.2 |

### 3.2 Reproducción de métricas de rendimiento

Medianas, con mínimo y máximo entre paréntesis. Los datos completos están en [reproduccion_codex.json](evidence/claude-v2/resultados/reproduccion_codex.json).

| Perfil | Métrica | Codex | Claude |
| --- | --- | ---: | ---: |
| CPU ×1 | DOMContentLoaded | 843 ms (794–864) | 997 ms (938–1.012) |
| CPU ×1 | Primera acción verificada | 1.068 ms | 1.358 ms (1.310–1.427) |
| CPU ×4 | DOMContentLoaded | 3.975 ms | 4.990 ms (4.628–5.314) |
| CPU ×4 | Primera acción verificada | 4.198 ms (3.974–5.065) | 5.323 ms (4.903–6.096) |
| CPU ×4 | Cambio a Colombia | 459 ms | 533 ms |
| 390 px, CPU ×4, 10/5 Mbit/s, 80 ms | Primera acción verificada | 12.281 ms | 12.517 ms (12.383–12.785) |
| Todos | Bytes transferidos | 12.482.753 | 12.482.753 |
| CPU ×1 | Heap JS usado | 41,34 MiB (35,92–41,34) | 27,38 MiB (27,36–41,62) |

**Lectura.** La transferencia es idéntica. Los tiempos dependen del hardware, pero son estables entre ejecuciones (rango de ±10 %). En el perfil con red, la descarga domina (unos 10,4 s de 12,5 s), así que el límite está en el peso y no en la CPU. **El heap no es una métrica fiable tal como se mide**: varía 1,5 veces entre muestras idénticas porque se lee sin forzar la recolección de basura. Además, el contador de nodos de CDP oscila entre 1.451 y 1.906.

### 3.3 Correcciones a mi auditoría anterior

1. **Afirmé que la tierra, las costas y los países eran la misma geometría.** No es exacto. Con redondeo a 0,01 unidades solo coinciden el **37,1 %** de los vértices de la costa con los de la tierra y el **46,5 %** de los de la tierra con los de los países **[C]**. Representan las mismas líneas costeras con distinta generalización y precisión (2 decimales frente a 4). La duplicación es semántica, no de bytes. Por eso no basta con borrar capas: hace falta reconstruir una sola fuente y probar que el resultado visual es equivalente.
2. **Dije que el SVG de Bogotá pesaba 11,6 MB.** Esa cifra correspondía a un estado con ríos y rótulos activados tras visitar Colombia. Con la configuración por defecto, el SVG pesa **7,97 MB (mundo), 7,88 MB (Colombia) y 3,33 MB (Bogotá)** **[C]**. La conclusión se mantiene: el recorte no elimina la geometría que queda fuera.
3. **Los 6,6 s y los 76,6 MB de memoria** se midieron con `file://`, CPU ×6 y `performance.memory` sin forzar la recolección de basura. No son comparables y los sustituye la metodología de la sección 10.4.
4. **Dije que la meta de 3 MB era «realista».** Fue una afirmación sin medición. La simulación (sección 10.3) muestra que hacen falta niveles de detalle o cuantización.
5. **La falta de licencia está resuelta.** `main` ya tiene AGPL-3.0-only y gobernanza. Mis sugerencias de licencia anteriores quedan sustituidas por DECISIONES.md.

---

## 4. Hallazgos confirmados

Todos se reprodujeron en esta revisión. «Origen» indica quién los informó primero.

| ID | Prior. | Hallazgo | Origen | Evidencia |
| --- | --- | --- | --- | --- |
| H-01 | **P0** | **Representación territorial de facto, sin aviso, contraria a DECISIONES.md.** Puntos de control: Simferópol → Rusia; Golán → Israel; Jerusalén Oriental → Israel; El Aaiún y Smara → Marruecos (la entidad «Sahara Occidental» solo cubre la franja oriental); Iturup (Kuriles) → Rusia; Srinagar → India; Gilgit → Pakistán; Aksai Chin → China. Donetsk y Zaporiyia aparecen en Ucrania, así que el criterio ni siquiera es homogéneo. | Claude (ampliado) | `claude_v2.json` → `territorios_en_disputa`; `sahara_limites.json` **[C]** |
| H-02 | **P0** | **Licencias y derechos de terceros sin verificar** (DANE MGN 2025 vía ytolosa/mapas-colombia, CNMH, extracto OSM/WaterwayMap, versión de Natural Earth, referencia de la cita de Freire). Todos están en el commit `b3bded2` del historial. | Ambos | CREDITOS.md; historial **[C]** |
| H-03 | **P0** | **Créditos incompletos.** Los PNG y PDF no tienen ningún crédito visible. El panel «Información cartográfica» solo cita Natural Earth y OSM; no menciona el DANE, el MGN ni el CNMH. El SVG los incluye en `<desc>`. | Ambos (ampliado) | `auditar.py` (`extracted_text` vacío); línea 43 de `index.html` **[C]/[L]** |
| H-04 | **P1** | **La impresión nativa falla con cualquier proporción distinta de 2:1.** Con la configuración por defecto, Colombia sale en 2 páginas en Carta y A4, la primera en blanco (fracción de píxeles oscuros 0,0). El mundo en 1:1 o 3:4 también se parte en 2 páginas. Causa: `@page{size:landscape}` en el primer `<style>` y `.mapframe{width:100%!important}` con `aspect-ratio` en línea. El PDF de la aplicación sí funciona. | Codex (ampliado) | `claude_v2.json` → `impresion_nativa_por_defecto`; `impresion_nativa_proporcion.json` **[C]** |
| H-05 | **P1** | **Descarga inicial de 12,48 MB con gzip** (4,16 veces la meta). La primera acción llega a los 12,5 s con red móvil simulada. | Ambos | 3.2 **[C]** |
| H-06 | **P1** | **Arquitectura por parches:** `renderLabels` definida 3 veces (líneas 49, 285 y 475; solo la última se usa), `applyRegionStyles` envuelta 5 veces, `update`, `syncProtection` y `updateCatalog` reasignadas, 4 bloques `<style>` con `:root` redefinido 3 veces y estado global mutable. Cambiar el orden de los `<script>` cambia el comportamiento. | Claude | Lectura de `index.html` **[L]** |
| H-07 | **P1** | **No hay pruebas de regresión en el repositorio.** Las de Codex y las mías son evidencias, no un arnés mantenido. AGENTS.md exige pruebas antes de eliminar duplicados. | — | Árbol de `main` **[C]** |
| H-08 | **P2** | **La importación no valida el rango en la proyección de Colombia.** Una longitud de −181 se acepta y se anuncia como éxito. El importador departamental acepta 33 geometrías idénticas con nombres distintos. | Codex | `reproduccion_codex.json` **[C]** |
| H-09 | **P2** | **Importaciones grandes en el hilo principal.** Un GeoJSON sintético de 20 MB tardó 6,2 s, bloqueó la interfaz durante 2,45 s seguidos y llevó el heap JS a 220 MB. El límite permitido es de 100 MB. | Codex (hipótesis) → Claude (medido) | `claude_v2.json` → `importacion_20mb` **[C]** |
| H-10 | **P2** | **Textos por debajo de 6 pt en el papel.** Con Carta y «ajustar a la hoja»: nombres del mundo 5,5 pt (A4: 5,9); leyenda territorial 5,4 pt; rótulo «Ampliación · escala propia» de los recuadros 4,7–4,8 pt. Los nombres departamentales (8,6–8,9 pt), los títulos (17–18 pt) y la escala de Colombia (8,6 pt) son legibles. | Codex (reformulado) | `claude_v2.json` → `tamano_texto_impreso_pt` **[C]** |
| H-11 | **P2** | **Nombres mal escritos.** Títulos automáticos: «Mapa de Bogotá, D.c.», «Mapa de Norte De Santander», «Mapa de Valle Del Cauca» y «Archipiélago De San / Andrés, Providencia Y Santa / Catalina». El selector muestra los departamentos en MAYÚSCULAS. «San Martín» aparece 2 veces en Países y territorios. | Claude | `claude_v2.json` → `nombres_y_titulos` **[C]** |
| H-12 | **P2** | **Encuadres desproporcionados:** Estados Unidos mide 2.175 unidades de ancho (más que el mundo); Rusia 1.703; Francia 728 (por la Guayana Francesa). | Codex | `reproduccion_codex.json` **[C]** |
| H-13 | **P2** | **5,45 MB de trazados CNMH proyectados en Robinson (`catalogRows`) que no se muestran en ningún estado seleccionable.** Probé 302 estados (todas las opciones de los 5 ámbitos con ríos activados). Solo se usan sus nombres. La prueba no es exhaustiva en secuencias de importación. | Claude | `alcance_catalogo_robinson.json` **[C]** |
| H-14 | **P2** | **El SVG conserva la geometría recortada:** 7,97 MB el mundo y 3,33 MB Bogotá, un área de unos 1.620 km² según el campo `area_km2` de la fuente. | Claude | `claude_v2.json` → `svg_por_region` **[C]** |
| H-15 | **P2** | **Riesgo de exportación a 600 DPI en iOS/iPadOS.** Todas las combinaciones de 600 DPI superan 16,7 MP (de 18,8 a 31,4 MP). WebKit limita el tamaño del lienzo. No se probó en un dispositivo real. | Claude | `claude_v2.json` → `pixeles_canvas` **[C]** para el cálculo · **[H]** para el fallo |
| H-16 | **P2** | **Búsqueda sin resultados:** el selector queda vacío y el mapa sigue mostrando la región anterior sin avisar. | Codex | `reproduccion_codex.json` **[C]** |
| H-17 | **P2** | **El PDF es solo imagen:** no tiene texto seleccionable ni trazados vectoriales. | Ambos | `vector_paths: 0` **[C]** |
| H-18 | **P3** | **Salto de diseño entre 780 y 781 px:** el mapa pasa de 595 a 406 px de ancho. | Codex | **[C]** |
| H-19 | **P3** | **Título largo:** el caso extremo de Codex (80 «W») desborda la placa (98,99 frente a 61,95 unidades). Un título realista de 63 caracteres cabe (67,96 frente a 80,43). Hay que corregirlo, pero es de baja prioridad. | Codex (reclasificado) | `claude_v2.json` → `titulo_realista` **[C]** |
| H-20 | **P3** | **La etiqueta «Versión 2.0 · Sin conexión» promete un modo sin conexión** que DECISIONES.md deja fuera del alcance de la versión 3.0. | Claude | **[L]** |

**Resultados positivos confirmados:**
- No hay solicitudes de red a terceros ni scripts externos.
- No hay errores de consola en los recorridos.
- Las proyecciones Robinson (meridiano central 10° E) y EPSG:9377 son correctas en las muestras.
- Los 33 departamentos son válidos, sin solapes ni huecos, y su unión coincide con el contorno nacional.
- El PDF de la aplicación tiene las medidas, los márgenes y el centrado correctos.
- El PNG registra los DPI (599,9988).
- axe-core no encontró infracciones automáticas.
- La navegación por pestañas con teclado funciona.

---

## 5. Hallazgos de Codex que requieren corrección

| Punto del informe de Codex | Problema | Corrección propuesta |
| --- | --- | --- |
| Enlaces de evidencia | **22 enlaces relativos están rotos** (por ejemplo `mundo-320.png`, `proyecciones.json`, `auditar.py`). Apuntan a archivos que no existen en `docs/audits/`. El índice de evidencias sí los resuelve y sus 27 enlaces internos funcionan. | Añadir una nota de erratas al principio del informe, o un `docs/audits/README.md` que remita al índice, sin alterar el texto original. No bloquea. |
| P1 · Legibilidad | Mide píxeles CSS de la miniatura en el móvil. Es una métrica de pantalla, inevitable a 390 px, y no sirve para el material impreso. Sobrestima el problema de impresión y no identifica los elementos realmente ilegibles. | Separar dos criterios. **Papel:** puntos impresos por elemento con un mínimo acordado (propuesta: ≥ 6 pt para topónimos y ≥ 7 pt para avisos obligatorios). **Pantalla:** zoom y pellizco con texto alternativo. Reclasificar a P2 (H-10). |
| P1 · Impresión | El escenario reproducido no es el predeterminado (papel 40 × 30, zoom y encuadre manual) y no identifica la causa. Eso subestima el alcance. | Sustituir por H-04: falla con la configuración por defecto y cualquier proporción distinta de 2:1; causa en el CSS de impresión. |
| P1 · Importación | Problema real, pero limitado a datos que aporta el propio usuario en su sesión; no tiene impacto de seguridad. | P2 (H-08), y añadir el bloqueo medido (H-09). |
| P2 · Diagramación del título | Usa un caso extremo (80 «W»). | Mantener la prueba de caso extremo como regresión y reclasificar a P3 (H-19). |
| Accesibilidad · contraste 1,08:1 a los 44 ms | Es un fotograma intermedio de una transición CSS de 150 ms. WCAG evalúa el estado estable (7,76:1). | Aclarar que no es un incumplimiento. Su propio informe no lo clasifica como hallazgo, pero conviene decirlo expresamente. |
| Rendimiento · heap | Se mide sin forzar la recolección de basura y con alta variación. «Fin de descarga» en *loopback* sin limitar la red no representa a un usuario. | Ver la metodología de 10.4. |
| Criterios de aceptación | Son cualitativos («acordar umbrales», «definir con Nicolás»). No se pueden verificar con una prueba automática. | Ver los criterios cuantitativos de la sección 11. |

---

## 6. Problemas omitidos por la auditoría de Codex

1. **Territorios en disputa más allá de Israel y Palestina** (H-01, P0). Es el núcleo de DECISIONES.md y no aparece.
2. **Créditos incompletos en la interfaz:** DANE, MGN y CNMH (H-03).
3. **La causa y el alcance real del fallo de impresión nativa** (H-04).
4. **El análisis de arquitectura y del riesgo de refactorizar** (H-06), y el desglose de los datos y su duplicación (sección 10).
5. **Datos que no se muestran nunca** (H-13) y **SVG con geometría recortada** (H-14).
6. **Nombres y mayúsculas** (H-11).
7. **Límites de lienzo en iOS a 600 DPI** (H-15).
8. **Navegación por teclado del mapa [L]:** no hay manejo de teclado para desplazar el mapa. Un encuadre personalizado solo se puede hacer arrastrando con el puntero; con teclado solo existen + / − / Centrar. Tampoco hay enlace para saltar al contenido. **P2.**
9. **No se puede ampliar el mapa con pellizco en el móvil [L]:** solo se arrastra con un puntero (`e.isPrimary`). Esto agrava la ilegibilidad de la miniatura. **P2.**
10. **Controles redundantes [L]:** hay tres caminos al PDF («Hoja / PDF», «Vista previa de la hoja», «PDF»), dos al PNG, y dos conceptos distintos para el encuadre (bloqueo del mapa y «Encuadre de descarga») que confunden a un usuario sin formación técnica. **P2.**
11. **Infraestructura bilingüe [L]:** todos los textos están fijos en el HTML y en el JS (por ejemplo `'Mapa de '`, los mensajes de estado y los textos exportados). Los nombres de países están solo en español, aunque Natural Earth ofrece campos `NAME_EN` y `NAME_ES` (sin verificar para la versión usada). **P2** dentro del alcance de la versión 3.0.
12. **Datos personales en el historial de Git [C]:** los commits llevan un correo personal como metadato de autor. Al hacer público el repositorio quedaría expuesto. **P0** como decisión de Nicolás antes de publicar; propuesta: dirección *noreply* de GitHub para los commits futuros y evaluar la reescritura del historial o un repositorio limpio. El escaneo de patrones de secretos (claves, tokens, llaves privadas) en todos los commits no encontró coincidencias **[C]**.
13. **Peso del historial [H]:** cada commit que modifique el monolito añade una versión nueva de 36 MB, aunque Git la comprima con deltas. Es otro motivo para separar los datos antes de iterar sobre ellos. **P3.**
14. **La escala gráfica se muestra en el mapamundi Robinson [L]**, que no conserva distancias. Su leyenda «aprox. en el centro» no basta para uso escolar. **P3.**

---

## 7. Evaluación de las pruebas automatizadas de Codex

**Fortalezas:**
- Son deterministas (39/39 idénticas en otro hardware y otra versión de Chromium).
- Cubren el inventario de funciones de AGENTS.md casi por completo.
- Validan los PDF con PyMuPDF (medidas, márgenes, imágenes, texto y trazados).
- Contrastan las proyecciones con PROJ.
- Prueban la topología con GEOS.
- Usan 8 anchos de pantalla y emulan interacción táctil.
- Integran axe-core con versión fijada.
- El servidor reproduce la compresión gzip.
- Documentan las versiones y los datos omitidos.

**Debilidades para convertirlas en arnés de regresión:**
1. **No tienen aserciones de aceptación.** Registran valores en JSON, pero casi no fallan. Por ejemplo, `browser_print` con 2 páginas aparece como «OK». Para una regresión hace falta un resultado esperado y un fallo explícito.
2. **Dependen de rutas e infraestructura local:** `/usr/bin/chromium`, puerto fijo, orden de ejecución y estado compartido entre fases dentro de una misma página. Una fase que falle contamina las siguientes.
3. **No tienen resultado de referencia visual:** no hay comparación de capturas ni del SVG serializado. Sin eso, una refactorización puede cambiar la cartografía sin que ninguna prueba lo detecte.
4. **La impresión nativa se prueba en un escenario no predeterminado.** Falta la matriz de proporción × papel × orientación.
5. **Proyecciones (8 + 6 puntos):** basta como prueba de humo. Faltan los extremos (±89°, el corte en −170°, el borde de la tabla de interpolación) y la inversa `inverseAt` que usa la escala.
6. **El rendimiento no tiene presupuesto** (umbral que haga fallar) ni recolección de basura forzada antes de medir el heap.
7. **Dependencias en Python:** Playwright, PyMuPDF, Pillow, pyproj y GDAL. Son razonables para pruebas, no van al sitio publicado y no contradicen AGENTS.md. Hay que fijar las versiones en un archivo de requisitos.

**Veredicto:** sirven como **base para el arnés de la tarea T1** (sección 7.2), no como arnés terminado.

### 7.2 Pruebas que deben existir antes de refactorizar

1. **Inventario funcional** (todas las funciones de AGENTS.md) con aserciones explícitas.
2. **Resultados de referencia cartográficos:** hash y tamaño del SVG serializado (`svgBlob`) en unos 20 estados representativos (mundo, 2 continentes, 5 países incluidos Estados Unidos, Rusia y Fiyi, Colombia, 3 departamentos incluidos San Andrés y Bogotá, Israel y Palestina × 3 versiones, y cada estilo). Más capturas comparadas con tolerancia de píxeles, guardadas fuera del repositorio mientras las licencias estén pendientes, o reemplazadas por hashes.
3. **Exportaciones:** PDF (páginas, cm, márgenes, DPI, imagen), PNG (píxeles y pHYs) y SVG (`viewBox`, cm), en Carta, Oficio, Legal, A4 y personalizado × vertical y horizontal × 300 y 600 DPI.
4. **Impresión nativa:** proporciones 2:1, 16:9, 4:3, 1:1 y 3:4 × Carta y A4. Debe salir exactamente 1 página. Hoy falla y debe marcarse como fallo conocido.
5. **Tamaño impreso de los textos (pt)** por elemento, con el umbral que apruebe Nicolás.
6. **Importación:** casos válidos, fuera de rango, duplicados, tipos incorrectos y un archivo grande con presupuesto de bloqueo.
7. **Puntos de control territoriales** (los de H-01): la prueba fija el criterio aprobado y detecta cambios.
8. **Topología de departamentos e islas:** validez, solapes, huecos y presencia de San Andrés, Providencia, Malpelo y Gorgona.
9. **Rendimiento:** script de medición con presupuesto (sección 10.4).
10. **Consola sin errores** en todos los recorridos.

---

## 8. Riesgos de la refactorización

| Riesgo | Prob. | Impacto | Mitigación |
| --- | --- | --- | --- |
| **Dependencia del orden de los scripts:** las funciones se reasignan entre bloques y al separar archivos se puede romper la cadena | Alta | Alto | Extraer primero los scripts **sin cambios y en el mismo orden** como scripts clásicos; después sustituir los parches por un único flujo de render con las pruebas en verde |
| **Precisión:** redondear los datos de Colombia en unidades SVG es peligroso (1 unidad ≈ 20 km; el encuadre de Bogotá mide **0,65 unidades**). Con 2 decimales, el error llegaría a unos 3 mm en una hoja de 19 cm | Alta si se aplica sin criterio | Alto | Cuantizar por capa según la escala máxima de uso; aceptar solo si la distancia de Hausdorff impresa es ≤ 0,1 mm (sección 11) |
| **Duplicados que no son idénticos** (3.3.1): eliminar la costa o la tierra puede cambiar islas, lagos y trazos | Media | Alto | Reconstruir desde una sola fuente versionada; comparar el SVG y las capturas antes y después |
| **Carga asíncrona de datos:** el usuario elige Colombia o exporta antes de que lleguen los datos | Media | Medio | Estado «cargando»; `svgBlob` y la exportación deben esperar los datos; prueba con red lenta |
| **Pérdida del uso con `file://`:** hoy el HTML funciona abierto localmente, y `fetch()` de JSON no funciona en `file://` | Alta | Medio | DECISIONES.md excluye el modo sin conexión de la versión 3.0. Documentarlo y, si Nicolás lo pide, añadir un paso opcional que reconstruya un solo archivo |
| **Licencias:** reemplazar fuentes implica nuevos términos | Media | Alto | Ningún dato nuevo sin ficha en CREDITOS.md (ChatGPT) y aprobación |
| **Historial:** las versiones intermedias de datos quedan para siempre | Media | Medio | Generar los datos con scripts y versionar solo los resultados aprobados |
| **Regresiones de interfaz** (colisión de etiquetas, recuadros, escala) | Media | Medio | Resultados de referencia del punto 7.2.2 y revisión cruzada |

---

## 9. Propuesta de prioridades

1. **P0 · decisiones y derechos** (en paralelo y sin código): criterio territorial por caso (H-01), verificación de licencias (H-02), estrategia para el historial y los metadatos (6.12), texto de créditos por formato (H-03).
2. **P1 · base técnica:** arnés de pruebas (H-07) → corrección de la impresión nativa (H-04) → separación sin cambios de comportamiento (H-06) → reducción del peso (H-05).
3. **P2 · calidad del material:** créditos en las exportaciones (cuando H-02 lo permita), legibilidad impresa (H-10), nombres (H-11), importación (H-08 y H-09), encuadres (H-12), datos que no se muestran (H-13), SVG por región (H-14), teclado y pellizco, interfaz bilingüe.
4. **P3:** título largo, salto de diseño, etiqueta «Sin conexión», escala en el mapamundi.

---

## 10. Recomendaciones de arquitectura

### 10.1 Estado actual medido

| Bloque | Bytes | gzip -6 | Uso |
| --- | ---: | ---: | --- |
| `countries` (258 entidades con trazado) | 9,06 MB | 3,43 MB | Selección, recorte y aislamiento |
| `catalogRows` (CNMH en Robinson) | 5,45 MB | 1,89 MB | **No se muestra** (H-13) |
| `localCatalog` (CNMH en EPSG:9377) | 5,45 MB | 1,89 MB | Ríos de Colombia |
| SVG: tierra / costas / ríos / lagos / fronteras | 4,12 / 3,85 / 2,27 / 1,27 / 0,72 MB | 1,30 / 1,22 / 0,77 / 0,40 / 0,23 MB | Vista mundial |
| Departamentos / contorno nacional / contexto / `localContext` | 1,65 / 0,35 / 0,81 / 0,69 MB | 0,49 / 0,10 / 0,33 / 0,28 MB | Colombia |
| Río Bogotá, `riverLines`, `projTable` | 0,27 MB | 0,10 MB | Varios |
| **Código, HTML y CSS** | **0,14 MB** | **0,05 MB** | — |

Los datos departamentales tienen algunas coordenadas con 13–17 decimales (artefactos de la fuente). Los trazados de países usan 4 decimales en unidades SVG, es decir, unos 2 m en el ecuador: más precisión de la que tiene una fuente 1:10.000.000.

### 10.2 Estructura propuesta

Solo HTML, CSS y JavaScript, sin compilador ni framework, compatible con GitHub Pages bajo `/educational-map-studio/`:

```
index.html                 # estructura y textos marcados con data-i18n
css/app.css                # un único archivo; cascada ordenada
js/                        # módulos ES nativos
  estado.js                # estado único (vista, región, estilo, papel)
  proyecciones.js          # Robinson (tabla) y EPSG:9377; funciones puras
  datos.js                 # carga bajo demanda + caché + manifiesto
  render/*.js              # capas, etiquetas, adornos, territorio (un solo flujo)
  exportar/*.js            # SVG, PNG, PDF; diseño de página como función pura
  ui/*.js                  # paneles, diálogos, teclado
  i18n/es.json, en.json    # textos de interfaz y de exportación
data/
  manifiesto.json          # fuente, versión, licencia, SHA-256, transformación, tolerancia
  mundo/…                  # niveles de detalle por escala
  colombia/…               # nacional, departamentos, ríos (bajo demanda)
tools/                     # scripts reproducibles fuente → data/ (no se publican)
tests/                     # arnés de regresión (no se publica)
```

El `manifiesto.json` permite trazar cada geometría hasta su fuente, como exigen AGENTS.md y CREDITOS.md.

### 10.3 Viabilidad de la meta de 3 MB **[C]** para la simulación, **[H]** para la conclusión

| Escenario simulado sobre el texto del HTML | gzip -6 |
| --- | ---: |
| Actual | 12,48 MB |
| A · sin costas ni tierra duplicadas y sin `localCatalog` (se proyectaría en el navegador) | 8,07 MB |
| B · A + capas mundiales a 3 decimales (≈ 20 m en el ecuador) | 6,64 MB |
| C · B + Colombia bajo demanda (carga inicial solo con el mundo) | **4,23 MB** (paquete de Colombia: 2,40 MB) |

**Conclusión.** Eliminar duplicados, redondear y cargar por región no alcanza los 3 MB. **Es necesario además:**
- **Nivel de detalle por escala:** una versión generalizada (por ejemplo, de Natural Earth 1:50m) para la vista mundial, y la de 1:10m al seleccionar un país o continente. Esto no sacrifica precisión, porque la de 1:10m sigue disponible donde importa.
- **Una codificación compacta:** coordenadas enteras cuantizadas y codificación delta (al estilo TopoJSON, implementable sin dependencias), con fronteras compartidas una sola vez.
- **Quitar `catalogRows`** (1,89 MB con gzip).

Estimo que la meta es **alcanzable**, pero solo podrá afirmarse tras construir los datos y medirlos. Nadie debería comprometerla antes de la tarea T3.

### 10.4 Metodología de medición propuesta

- **Descarga inicial:** suma de `transferSize` de todas las respuestas desde la navegación hasta que la vista por defecto (mundo) es interactiva. Caché desactivada; gzip tal como lo sirve el alojamiento (en local, gzip -6 con `servidor.py`; tras desplegar, se verifica en GitHub Pages).
- **Datos bajo demanda:** la misma suma, separada por paquete (Colombia, departamento) y en total tras recorrer todos los ámbitos.
- **Perfil de referencia:** 390 × 844, CPU ×4, 10/5 Mbit/s y 80 ms de RTT por CDP (el de Codex). Además, escritorio con CPU ×1. Versión de Chromium fija y registrada.
- **Muestras:** 5 por perfil, proceso nuevo cada vez; se informa la mediana, el mínimo y el máximo.
- **Tiempos:** DOMContentLoaded, primera acción verificada (zoom), cambio a Colombia, generación de PNG y PDF a 300 DPI.
- **Memoria:** forzar la recolección de basura (`HeapProfiler.collectGarbage`) antes de `Performance.getMetrics`, y registrar además la memoria residente del proceso renderizador y el pico durante una exportación a 600 DPI.
- **Presupuesto en la prueba:** debe fallar si la descarga inicial supera 3.000.000 bytes o si el tiempo de interacción con red supera el objetivo aprobado.
- **Equivalencia cartográfica, condición para aceptar cualquier reducción:** distancia de Hausdorff entre la geometría original y la nueva, expresada en milímetros impresos a la escala máxima de uso, ≤ 0,1 mm; mismo número de polígonos por encima de un área mínima (islas); validez GEOS; sin huecos ni solapes nuevos; puntos de control territoriales sin cambios.

### 10.5 Cartografía: cuatro planos distintos

| Plano | Estado | Evidencia |
| --- | --- | --- |
| **Precisión matemática de las proyecciones** | Correcta en las muestras: EPSG:9377 ≤ 0,08 m frente a PROJ; Robinson ≤ 1,6·10⁻⁵ unidades | [C] Codex y Claude |
| **Validez geométrica** | Departamentos válidos, sin huecos ni solapes, unión igual al contorno nacional. Mundo sin auditar (topología de `countries` pendiente). Ríos sin verificar en continuidad y confluencias | [C] parcial |
| **Exactitud de las fuentes** | Desconocida: faltan la versión, la fecha y la cadena de generalización de cada fuente | Pendiente (ChatGPT y Claude) |
| **Representación política** | Vista de facto de Natural Earth, contraria a DECISIONES.md (H-01) | [C] |

**Islas y archipiélagos:**
- San Andrés y Providencia tienen recuadros, cuyo rótulo es ilegible impreso (H-10).
- Bajo Nuevo no aparece en ninguna geometría; es comprensible por la escala, pero debe documentarse.
- Malpelo y Gorgona: comprobar su presencia en la prueba 7.2.8.

**Encuadres y escalas:**
- Ver H-12.
- La escala numérica es correcta en el centro del encuadre de Colombia (1:13.542.160 en Carta, la configuración por defecto). En Robinson no tiene sentido mostrarla en un mapamundi.

**GeoJSON importado:** ver H-08 y H-09. Propuesta: validar coordenadas finitas y rango en ambas proyecciones, tipos y anillos cerrados; limitar el número de vértices además de los bytes; procesar en un `Worker` y conservar la última capa válida.

**Referencia territorial:** la ONU no publica una geometría oficial única. Para cada caso habría que definir: estatus jurídico según los documentos de la ONU, cómo se dibuja (línea discontinua, zona rayada, «territorio no autónomo»), un aviso fechado y las versiones alternativas. Documentos de partida para que ChatGPT los verifique (falta confirmar el texto y la vigencia de cada uno):

| Caso | Documento |
| --- | --- |
| Crimea | A/RES/68/262 (2014) |
| Regiones de Ucrania anexionadas en 2022 | A/RES/ES-11/4 (2022) |
| Altos del Golán | S/RES/497 (1981) |
| Jerusalén Oriental | S/RES/478 (1980) y S/RES/2334 (2016) |
| Sahara Occidental | Lista de territorios no autónomos de la ONU |
| Chipre del Norte | S/RES/541 (1983) |
| Kosovo | S/RES/1244 (1999) |
| Malvinas | A/RES/2065 (XX) (1965) |
| Cachemira | S/RES/47 (1948) |
| Taiwán | A/RES/2758 (XXVI) (1971) |

### 10.6 Diseño y experiencia de usuario

- **Organización:** las 5 pestañas (Lugar, Diseño, Capas, Ríos, Guardar) son adecuadas. Propuesta: mover a un apartado «Avanzado» la importación departamental, la representación de ríos, los grosores numéricos y el encuadre de descarga.
- **Redundancia:** dejar una acción principal «Descargar» (PDF por defecto, con PNG y SVG como opciones) y una sola vista previa.
- **Encuadre:** fusionar el bloqueo del mapa y el encuadre de descarga en una sola idea: «Descargar lo que veo / el territorio completo».
- **Tipografía:** la interfaz baja a 10–11 px en el pie y las notas en el móvil (capturas de Codex). Propuesta: mínimo de 12 px en la interfaz y 16 px en los campos (ya cumplido en los campos).
- **Móvil:** zoom con pellizco, botones de la barra sin texto recortado y revisión del salto entre 780 y 781 px.
- **Teclado:** desplazar el mapa con las flechas cuando tenga el foco, enlace para saltar al contenido y foco visible (ya existe en las pestañas).
- **Bilingüe:** viable sin framework, con diccionarios JSON, atributos `data-i18n`, `lang` dinámico y textos exportados traducidos. Los nombres de lugares necesitan campos por idioma en los datos.

### 10.7 Impresión y exportación

- **Impresión nativa:** corregir el CSS de impresión, ajustando la hoja a la orientación y el mapa a la página, para que el resultado sea siempre de 1 página. Si Nicolás prefiere admitir solo el PDF de la aplicación, interceptar `beforeprint` y dirigir a la vista previa.
- **PDF vectorial [P]:** viable sin dependencias. Los 698 trazados cartográficos largos que comprobé usan solo los comandos `M/L/Z` **[C]**, que se convierten directamente en operadores de PDF. Los textos pueden usar Helvetica (fuente estándar del PDF), cuya codificación WinAnsi cubre las tildes y la ñ. Hay que resolver el recorte (`clipPath`) y la transparencia. Primero se haría un prototipo con pruebas de igualdad visual frente al PDF actual; hasta entonces no se debe prometer (AGENTS.md).
- **SVG por región:** recortar geométricamente, o como mínimo eliminar las entidades fuera del encuadre.
- **Créditos:** una franja o línea de créditos configurable e incluida en el SVG, el PNG y el PDF, con un texto mínimo por fuente aprobado tras H-02.

### 10.8 Seguridad y licencias

- **Importación:** archivos de hasta 100 MB analizados con `JSON.parse` en el hilo principal (H-09). Proponer un límite de 20 MB y de N vértices, procesamiento en un `Worker` y mensajes claros. No encontré inyección de HTML: los nombres y títulos se insertan con `textContent`, lo que confirma la prueba de Codex.
- **Dependencias:** ninguna en ejecución. axe-core (MPL-2.0) solo se usa en pruebas y no debe incluirse en el sitio.
- **AGPL-3.0 con datos de terceros:**
  - La AGPL cubre el código propio; los datos conservan sus licencias (DECISIONES.md).
  - Natural Earth: dominio público según su sitio. Falta registrar la versión y la evidencia.
  - OSM (ODbL): una base de datos derivada debe ofrecerse bajo ODbL, y un trabajo producido (el mapa) requiere atribución. Hay que decidir si los 4 trazados del río Bogotá son un extracto «no sustancial»: es una valoración jurídica que no puedo certificar.
  - DANE, ytolosa y CNMH: sin evidencia. Ninguna de estas licencias se considera verificada.
- **Historial:** si algún dato no puede redistribuirse, el historial no puede publicarse tal cual. Se aplica el procedimiento de DECISIONES.md (repositorio limpio).

---

## 11. Criterios de aceptación para las primeras tareas

**T1 · Arnés de regresión (Codex).** Sin modificar `index.html`.
- `tests/` con un `requirements.txt` de versiones fijas y un solo comando de ejecución documentado.
- Cubre los 10 grupos de la sección 7.2.
- Cada prueba tiene aserción. Los fallos conocidos (H-04, H-08, H-10, H-11, H-16) se marcan como `xfail` con su ID.
- Ejecutado dos veces seguidas sobre el blob `ff903cf…`: resultado idéntico y 0 errores de consola.
- No guarda en el repositorio salidas con cartografía; los resultados de referencia son hashes o JSON sin geometrías.
- Claude lo revisa.

**T2 · Inventario y manifiesto de datos (Claude).** Sin modificar `index.html`.
- Script en `tools/` que extrae los bloques de datos del HTML.
- Reconstruirlos debe dar un SVG serializado idéntico, comprobado por hash en los estados de T1.
- `data/manifiesto.json` con un campo por fuente; lo que falte se marca como «pendiente», nunca se inventa.
- Informe de los 3 datos que no se muestran nunca o están duplicados, con su prueba.
- Codex lo revisa.

**T3 · Separación sin cambio de comportamiento (Claude).**
- CSS y JS en archivos externos, en el mismo orden.
- Datos cargados desde `data/`.
- T1 en verde, incluidos los hashes de SVG y exportaciones.
- Descarga inicial medida con 10.4, sin exigir todavía la meta.
- Funciona bajo `/educational-map-studio/` con un servidor estático.

**T4 · Impresión nativa (Codex, puede ir antes que T3 si Nicolás lo prioriza).**
- Exactamente 1 página en Carta y A4 para las proporciones 2:1, 16:9, 4:3, 1:1 y 3:4, en vertical y horizontal.
- Mapa completo, centrado y con márgenes ≥ 0,5 cm.
- El PDF de la aplicación no cambia (hash del resultado de T1).
- Capturas de antes y después revisadas en privado.

**T5 · Créditos en las exportaciones (Codex, después de la aprobación de textos por fuente).**
- Texto ≥ 6 pt en el papel, presente en el SVG (texto), el PNG y el PDF.
- No tapa la geometría: no se solapa con otras cajas de texto, comprobado como en `dimensions()`.
- Versión ES/EN preparada.

**T6 · Reducción del peso (Claude).**
- Descarga inicial ≤ 3.000.000 bytes con gzip en el perfil de 10.4, o un informe que muestre la mínima alcanzable y por qué.
- Equivalencia cartográfica ≤ 0,1 mm impresos.
- Puntos territoriales sin cambios.
- T1 en verde.

**Criterios antes de publicar** (además de la «Puerta de publicación» de PLAN.md):
- Todos los P0 cerrados.
- Fichas de licencia con evidencia.
- Créditos visibles en la interfaz y las exportaciones.
- Criterio territorial aprobado y aplicado, con avisos.
- Historial auditado y decisión sobre los metadatos de autor.
- H-04 resuelto o dirigido al PDF de la aplicación.
- Carga inicial dentro del presupuesto aprobado.
- Pruebas en Chromium, Firefox y WebKit, y al menos un iPhone/iPad y un Android de gama media reales.
- Impresión física de prueba en Carta y A4.
- Lector de pantalla probado en el recorrido principal.
- Interfaz ES/EN completa.
- Canal privado de seguridad activo (SECURITY.md).
- Aprobación expresa de Nicolás.

---

## 12. Limitaciones y asuntos pendientes

- No se ejecutaron Firefox, WebKit/Safari, dispositivos físicos, impresora, lector de pantalla ni zoom al 200 %. Tampoco GDAL; la usé reemplazada por Shapely/GEOS.
- Los tiempos dependen del hardware: mi entorno fue un 15–27 % más lento que el de Codex.
- La comprobación territorial usa puntos de control, no polígonos completos. Confirma la asignación de esos puntos y nada más.
- La simulación de reducción es de orden de magnitud: no produce datos ni demuestra equivalencia visual.
- H-13 (datos que no se muestran) se probó en 302 estados seleccionables, no en todas las secuencias posibles (por ejemplo, importaciones seguidas de cambios de proyección).
- No verifiqué ninguna licencia: mi acceso a GitHub está limitado a este repositorio y no consulté fuentes primarias externas. Los documentos de la ONU citados son puntos de partida que debe verificar ChatGPT.
- El tamaño impreso en pt se calcula con la geometría del encuadre automático y la vista actual. No es una medición sobre papel.
- Los PDF y capturas con cartografía generados durante la revisión no se incorporaron al repositorio.

---

## 13. Recomendación final sobre el PR #3

**Aprobar su integración en `main` como línea base documental, con observaciones no bloqueantes.** La decisión corresponde a Nicolás Rocha.

- **Motivo:** el informe es veraz y reproducible (39/39 resultados idénticos, proyecciones idénticas, métricas de tamaño exactas). Distingue los hallazgos de las hipótesis y trata las evidencias con cuidado por la privacidad y las licencias. El PR solo añade documentación y no toca `index.html`.
- **Observaciones que conviene atender antes o después del merge, sin bloquearlo:**
  1. Nota de erratas para los 22 enlaces rotos del informe.
  2. Referencia a esta revisión para las reclasificaciones (legibilidad P1 → P2, importación P1 → P2, título P2 → P3) y la ampliación de la impresión nativa.
  3. Registrar como omisiones los P0 territoriales y de créditos de la interfaz.
- **No bloquea** porque ninguna de las correcciones invalida un resultado medido.

**Siguiente paso propuesto:**
1. Nicolás aprueba (o no) los PR #3 y este.
2. Nicolás abre la tarea **T1 (arnés de regresión, Codex)**.
3. En paralelo, ChatGPT empieza la investigación de licencias (H-02) y de los documentos de la ONU por territorio (H-01).
4. Ninguna refactorización empieza hasta que T1 esté integrada.

### Reparto propuesto

| Responsable | Tareas |
| --- | --- |
| **Codex** | T1 arnés de regresión → T4 impresión nativa → T5 créditos (cuando haya textos aprobados) → correcciones P2 de interfaz (nombres H-11, búsqueda H-16, importación H-08/H-09, teclado y pellizco) |
| **Claude** | Revisión de T1 → T2 inventario y manifiesto de datos → T3 separación → T6 reducción con equivalencia cartográfica → prototipo de PDF vectorial y SVG por región |
| **ChatGPT** | Fichas de licencia con evidencia (Natural Earth, DANE MGN 2025, ytolosa/mapas-colombia, CNMH, OSM/WaterwayMap, cita de Freire); documentos de la ONU por territorio; textos de avisos y créditos ES/EN; umbrales de legibilidad para el aula |
| **Nicolás** | Aprobación de los PR; criterio territorial por caso y vista por defecto; mínimo de puntos impresos; impresión nativa corregida o solo PDF; perfil de dispositivo de referencia; estrategia de historial y metadatos de autor; sustitución de fuentes si alguna licencia falla; aceptar la pérdida del uso con `file://` en la versión 3.0; autorización de publicación |

*La firma de Nicolás Rocha y la frase de Paulo Freire («La lectura del mundo precede a la lectura de la palabra») se mantienen intactas en `index.html`, que esta revisión no modificó.*
