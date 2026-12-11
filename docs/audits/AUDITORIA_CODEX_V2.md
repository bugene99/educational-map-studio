# Auditoría independiente de Educational Map Studio 2.0

**Issue #2 · 11 de diciembre de 2026 · Informe para Nicolás Rocha**

La aplicación permite preparar y exportar mapas en la revisión auditada. La línea base confirma tres problemas de mayor impacto para uso en el aula: la impresión directa del navegador recorta el mapa, varias leyendas quedan ilegibles en móvil y la carga inicial supera ampliamente el objetivo del proyecto. La validación de GeoJSON y la trazabilidad cartográfica requieren trabajo antes de incorporar nuevas capas o aprobar una distribución pública.

## Alcance y revisión

Consulté el Issue #2 mediante la API de GitHub y leí AGENTS.md, CLAUDE.md, DECISIONES.md, PLAN.md, LICENSE, CREDITOS.md, CONTRIBUTING.md y THIRD_PARTY_NOTICES.md. Comparé el checkout con `origin/main` y con el blob pedido en el issue.

| Identificador | Valor verificado |
| --- | --- |
| Commit de `main` | `417e1a8a663ba50b129ac26fde991632f4637060` |
| Blob de `index.html` | `ff903cf5d0a32161b52bd58d0c1fdf76342dcf5b` |
| SHA-256 de `index.html` | `9cbd8546eab649c9e40ffb1dba953bacd9ab687ef43c80eeabca0b58758e3a08` |

Serví el HTML original en loopback bajo `/educational-map-studio/`. Usé Chromium 156.0.8078.79 con Playwright, Firefox ESR 153.9 con WebDriver BiDi en recorridos acotados, axe-core 4.10.3, PyMuPDF, Pillow, PROJ y GDAL 3.10.3. Revisé el código de las rutas de importación, renderizado e impresión y contrasté los resultados con las capturas y los archivos generados. Las pruebas usaron datos sintéticos pequeños cuando se necesitó importar archivos. El checkout quedó limpio. El informe, los scripts y las muestras están en un directorio separado para revisión privada. [Issue #2](https://github.com/bugene99/educational-map-studio/issues/2)

## Hallazgos comprobados

| Prioridad propuesta | Hallazgo y evidencia | Criterio de aceptación |
| --- | --- | --- |
| P1 · Impresión | En Chromium, la impresión nativa de una vista de Colombia ampliada, con papel personalizado 40 × 30 cm en el editor y A4 en el navegador, produjo dos páginas. La primera contiene un marco casi vacío. En la segunda aparece solo la parte superior del mapa. El PDF generado por el botón de la aplicación sí produjo una hoja completa con el tamaño y los márgenes previstos. | Probar por separado la impresión nativa y el PDF del editor. El recorrido admitido debe entregar una hoja con mapa completo, tamaño y orientación correctos. Si se decide admitir únicamente la vía del PDF, explicitar esa vía en la interfaz y documentación. |
| P1 · Legibilidad | A 390 × 844 CSS px, las etiquetas del mundo miden **2,71 CSS px**, los nombres departamentales **4,33 px**, el aviso de escala propia de los recuadros insulares **2,34 px** y la leyenda territorial **2,02 px**. A 320 × 568, esta última baja a **0,99 px**. En el mundo a 1440 px, los rótulos miden **7,71 px**. Las capturas muestran que la dificultad persiste con los controles activados. | Acordar umbrales de lectura en pantalla y papel. Probar a 320 y 390 px, con una alternativa textual visible para avisos, escala y topónimos esenciales cuando el mapa compacto no pueda alojarlos. |
| P1 · Carga inicial | El HTML contiene **36.099.407 bytes**. Comprimido con gzip nivel 6 transfiere **12.482.453 bytes** de cuerpo, **4,16×** la meta propuesta de 3 MB. La mediana hasta confirmar la primera acción fue **4,20 s** con CPU ×4 y red local, y **12,28 s** con la red móvil simulada descrita más abajo. Cambiar a Colombia no descargó datos adicionales en las sesiones medidas. | Medir transferencia inicial y cargas por región por separado. Validar las metas del PLAN en un perfil acordado, con comprobaciones geométricas antes y después de cualquier simplificación. |
| P1 · Importación | En Colombia, la importación hidrográfica aceptó un GeoJSON con longitud fuera del rango WGS 84 y anunció éxito. El importador departamental rechazó 32 unidades y aceptó 33 entidades sintéticas con nombres distintos y el mismo polígono. Estas validaciones pueden admitir datos inadecuados para una actividad educativa. | Verificar coordenadas finitas y rango en ambas proyecciones. Comprobar identidad, unicidad y coherencia espacial según el contrato de la capa. Ante un rechazo, conservar la última capa válida y mostrar el motivo. |
| P2 · Diagramación | El título largo de 80 caracteres anchos midió **98,99 unidades SVG** sobre una placa de **61,95**, en una ventana cartográfica de **99,59**. El texto desborda el respaldo y queda prácticamente al ras del mapa. Las cajas de texto de las dos líneas de Providencia se solapan verticalmente en las ocho anchuras medidas. En la escala mundial a 390 px, las cajas de los números y el subtítulo se solapan alrededor de 1 CSS px. Las intersecciones de cajas cuantifican la separación vertical disponible. El desborde de la placa del título también se aprecia en captura. | Dimensionar y partir el título con métricas reales de glifos. Reservar espacio entre líneas, recuadros, escala, título y leyenda en cada relación de aspecto. Revisar capturas con títulos largos, saltos de línea y todos los adornos activos. |
| P2 · Encuadre | «Estados Unidos» genera un encuadre de **2.175 unidades SVG** de ancho, mayor que las **2.000** del mapa mundial. Rusia usa **1.703**. El encuadre incluye partes alejadas y deja mucho espacio vacío para una ficha escolar. | Definir con Nicolás cómo encuadrar geometrías separadas o cercanas al corte de la proyección. Probar cada configuración con Alaska y Aleutianas, Rusia, Fiyi, Nueva Zelanda, Francia y Colombia. |
| P2 · Etiquetas y búsqueda | A 390 px se dibujaron **20 nombres departamentales** con ajustes medianos y adornos activos. Al ampliar el tamaño, el algoritmo reduce el número de nombres visibles. Tras buscar «bogota» y luego un término sin coincidencias, el selector queda vacío y el mapa y la descripción siguen mostrando Bogotá, sin un aviso de «sin resultados» en el panel de región. | Definir qué nombres deben mantenerse en cada escala y ofrecer un resultado textual cuando se omitan. Anunciar que la búsqueda no produjo coincidencias y qué mapa sigue visible. |
| P2 · Idioma y atribución | La versión cargada declara español y carece de selector ES/EN. La firma y la cita están en la interfaz. El SVG de Colombia incluye fuentes en `<desc>`. El PDF y PNG de la muestra no presentan los créditos de datos como texto visible en el mapa. La procedencia exacta y las obligaciones por formato siguen pendientes de verificación. | Añadir cobertura ES/EN para controles, avisos y salida cuando se apruebe la fase correspondiente. Definir la atribución visible por capa y formato después de confirmar sus términos. |

Evidencia de diagramación e impresión: [mundo 320 px](mundo-320.png) · [Colombia 390 px](colombia-390.png) · [título largo](titulo-desborde.png) · [leyenda territorial 390 px](territorio-390.png) · [primera página de impresión](impresion-navegador-p1.png) · [segunda página de impresión](impresion-navegador-p2.png) · [PDF A4 generado por la aplicación](a4-vertical-300.pdf).

## Inventario y resultados de ejecución

| Área | Resultado observado |
| --- | --- |
| Lugar | Mundo, Europa, Japón, Colombia y Antioquia renderizaron con nombre y encuadre coherentes con la selección. El selector ofrece 8 encuadres de continentes y subregiones, 259 entradas de países, territorios y región compuesta, y 33 de Colombia. La búsqueda sin tilde encontró Bogotá D.C. El zoom alteró el `viewBox`, el centrado lo restauró y el arrastre con mapa desbloqueado desplazó la vista. |
| Diseño | Los cuatro estilos cambiaron los atributos de la representación. Se probaron título con caracteres literales, escala gráfica, escala numérica, rosa de los vientos, tres tamaños de etiqueta y el diálogo de grosor. En Colombia, la barra cambió de 500 km a 200 km al ampliar una vez. La escala numérica pasó de 1:13.542.160 a 1:10.156.620 en el mismo papel. |
| Capas y ríos | Se activaron rótulos, capas departamentales, contexto y recuadros. Desactivar ampliaciones retiró sus textos y cambió el encuadre. El catálogo dibujó cuatro trazados del río Bogotá con atribución WaterwayMap/OSM. En el Magdalena se comprobaron dos trazados en cada modo, con geometrías y mensajes distintos entre «Escolar» y «Detallada». Una línea sintética se importó y pudo retirarse. Un tipo de GeoJSON incorrecto produjo un mensaje y conservó la capa previa. |
| Territorio | Para Israel y Palestina se verificaron las tres opciones con **0, 1 y 2** trazados de superposición, respectivamente. La interfaz describe la variante ONU como aproximación basada en Natural Earth y la histórica como aproximación que puede incluir áreas en disputa. El cuadro de fuentes abrió y cerró con Escape. Se observaron un enlace general de historia de UNISPAL y tres de contexto. Queda pendiente una ficha fechada por geometría y resolución aplicable, incluida Jerusalén Oriental. |
| Responsive | Chromium en 320 × 568, 360 × 800, 390 × 844, 768 × 1024, 780 × 900, 781 × 900, 1024 × 768 y 1440 × 900. El ancho desplazable de la raíz coincidió con el viewport en los estados medidos. Entre 780 y 781 px de ancho, a igual altura, el mapa mundial pasó de **595 a 406 px** por la transición de layout. En 320 px el acceso directo PNG se oculta y se conserva en Guardar. La vista ampliada se pudo cerrar con Escape. En emulación táctil a 390 px, el arrastre desplazó el mapa desbloqueado y respetó el bloqueo cuando estaba activo. |
| Accesibilidad | Navegación de pestañas con Flecha derecha, Inicio y Fin, y restauración de foco del diálogo de impresión tras Escape. Axe-core en las cinco pestañas de escritorio reportó **cero infracciones automáticas** para las reglas seleccionadas WCAG 2.x A/AA y dejó contraste en revisión manual. Algunos controles de casilla miden 20 × 20 CSS px. Deben evaluarse con su etiqueta activable y la separación efectiva antes de atribuir un incumplimiento. El diálogo de vista previa a 390 px registró 17 reglas aprobadas en axe. En Guardar a 320 px, tras estabilizar la interfaz, no se registraron infracciones automáticas y quedó contraste en revisión manual. La transición de color de Guardar al tocar la pestaña registró **1,08:1** a los 44 ms y **7,76:1** ya estabilizada. La legibilidad cartográfica se evaluó por separado. |
| Compatibilidad y consola | Los recorridos Chromium registrados terminaron sin errores de JavaScript. Firefox ESR a 1440 × 900 y 390 × 844 mostró el mapa, cambió a Colombia, ejecutó zoom y centrado y cargó la imagen de la vista previa sin errores de página registrados. En Firefox la automatización disparó controles por el DOM. |
| Dependencias y seguridad | El HTML lleva scripts y datos integrados. No se encontraron scripts, hojas de estilo ni iframes externos cargados automáticamente ni solicitudes a terceros en los recorridos observados. Los siete enlaces externos que abren pestaña declaran `rel=noopener`. El título de prueba con `&` y signos angulares se mostró como texto. Se revisaron las rutas de importación y salida de datos. Los resultados se limitan a revisión defensiva y validación de entrada. |

### Cartografía frente a referencias independientes

- **Colombia.** Contrasté seis puntos con PROJ EPSG:9377. Descontando falso este/norte y la transformación de coordenadas SVG, la discrepancia máxima fue **0,080 m** cerca de San Andrés y aproximadamente **0,012 m** en el punto del oriente continental. La prueba valida la fórmula proyectiva en esos puntos. La precisión de las geometrías depende además de la fuente, su generalización y su fecha.
- **Mundo.** Ocho muestras, incluidas longitudes ±179°, coincidieron con Robinson de PROJ, meridiano central 10° E, con discrepancia máxima inferior a **0,000016 unidades SVG** tras normalizar la escala con el ecuador. Eso comprueba la proyección en las muestras, incluida la continuidad a ambos lados de ±180° para ese meridiano central.
- **Departamentos.** GDAL/GEOS consideró válidas las **33 geometrías originales**. No se detectaron intersecciones de área de **0,01 km² o más** entre pares en EPSG:9377. Los 33 puntos de anclaje evaluados caen en el relleno de su propio polígono. Las pruebas no midieron huecos, completitud costera ni concordancia limítrofe con un corte oficial.
- **Fuentes.** El material identifica Natural Earth 1:10m, DANE MGN 2025 mediante `ytolosa/mapas-colombia`, CNMH y WaterwayMap/OSM. Distinguí citas presentes de derechos confirmados. Siguen pendientes la versión y fecha exactas, la cadena de transformación y simplificación, las licencias de los extractos y los permisos de redistribución, también para historial, textos y citas.

[Proyecciones](proyecciones.json) · [Validez y solapes](topologia.json) · [Encuadres y etiquetas](complementario.json)

### Exportación e impresión

| Artefacto inspeccionado | Resultado |
| --- | --- |
| PDF A4 vertical, 300 DPI | 1 página, **21 × 29,7 cm**. Imagen **2244 × 2244 px** en **19 × 19 cm**. Márgenes izq./der. **1 cm**, sup./inf. **5,35 cm**. |
| PDF A4 horizontal, 600 DPI | 1 página, **29,7 × 21 cm**. Imagen **4488 × 4488 px** en **19 × 19 cm**. Márgenes izq./der. **5,35 cm**, sup./inf. **1 cm**. |
| PDF personalizado | 1 página, **40 × 30 cm**, mapa centrado de **19 × 19 cm**, márgenes **10,5 cm** laterales y **5,5 cm** verticales, superiores al mínimo de 2 cm seleccionado. |
| PNG a 600 DPI | **4488 × 4488 px**, resolución registrada de **599,9988 DPI** por cuantización del metadato. Imagen decodificada con contenido distinto de blanco. |
| SVG de Colombia | XML válido y dimensiones **19 × 19 cm**. El modo automático conservó el encuadre íntegro tras hacer zoom y el personalizado conservó el `viewBox` de la vista ampliada. Se preservaron rutas y textos vectoriales. |
| Validación de papel | Un ancho de 60 cm en A4 impidió generar PDF y abrir la vista previa. El botón de ajuste devolvió el estado válido. PNG y SVG siguieron disponibles como exportaciones independientes del papel. |

Los tres PDF del editor contenían una imagen rasterizada por página, sin textos seleccionables ni geometrías vectoriales en el contenido de página. Esta es la línea base para una futura validación de PDF vectorial. La vista previa se comprobó con el mapa cargado, y el PDF se examinó por dimensiones internas y rasterización de sus páginas. La impresión nativa del navegador se comprobó mediante el motor de impresión de Chromium a PDF.

[Vista previa](vista-previa.png) · [PNG 600 DPI](a4-horizontal-600.png) · [PDF 600 DPI](a4-horizontal-600.pdf) · [SVG, encuadre completo](colombia-auto.svg) · [SVG, encuadre manual](colombia-manual.svg)

### Rendimiento y memoria

Linux en Codex Cloud, AMD EPYC 9V74, cuota de 4 CPU, Chromium headless, viewport 1440 × 900, proceso nuevo y caché desactivada por muestra. Servidor HTTP local con gzip, cinco muestras por perfil. El tiempo hasta la acción incluye automatizar el primer clic de zoom y confirmar que cambió el estado; DCL usa Navigation Timing. El heap se muestreó vía CDP tras esa acción.

| Mediana (mín–máx) | CPU normal | CPU ×4 |
| --- | ---: | ---: |
| Fin de descarga | 385 ms (356–420) | 1.798 ms (1.527–2.401) |
| Fin de DOMContentLoaded | 843 ms (794–864) | 3.975 ms (3.729–4.792) |
| Primer clic de zoom verificado | 1.068 ms (982–1.099) | 4.198 ms (3.974–5.065) |
| Cambio a Colombia | 145 ms (121–171) | 459 ms (438–477) |
| Heap JS usado | 41,34 MiB (35,92–41,34) | 35,94 MiB (27,37–37,02) |

En un segundo perfil de **390 × 844**, CPU ×4, **10 Mbit/s de bajada, 5 Mbit/s de subida y 80 ms de latencia** configurados por CDP, el fin de descarga tuvo una mediana de **10,23 s** y la primera acción verificada **12,28 s** (12,26–12,49 s, tres muestras). [Muestras con red simulada](rendimiento-red.json)

El HTML y su tamaño gzip reproducen las cifras redondeadas de 36,1 MB y 12,5 MB citadas en PLAN.md. La prueba usa su propio perfil y no reproduce los 6,6 s de la medición previa. El primer contenido visible llegó antes de que se pudiera confirmar una interacción. El heap JS no incluye memoria nativa de SVG, GPU ni picos de exportación; las diferencias entre perfiles no demuestran una reducción de memoria. [Muestras de rendimiento](rendimiento.json)

## Hipótesis y aspectos pendientes

- **Importaciones de gran tamaño.** El límite por archivo es de 100 MiB y el análisis y la proyección se realizan en el hilo principal. La lectura del código sugiere riesgo de bloqueos con cargas grandes o combinadas. Las pruebas pequeñas no midieron el umbral de saturación, el consumo total de memoria ni la recuperación en un móvil de gama media. La revisión no constituye una certificación de seguridad.
- **Integridad cartográfica.** Queda por contrastar con las fuentes exactas la continuidad de ríos, el orden de cauces y confluencias, los contornos costeros e insulares, los huecos en uniones administrativas y las diferencias temporales o de generalización. La revisión geométrica tampoco determina estatus jurídico. La decisión sobre cada territorio corresponde a Nicolás con fuentes documentadas.
- **Accesibilidad completa.** Pendientes evaluación manual de contraste en estados personalizados, uso con lector de pantalla, zoom de navegador al 200 %, preferencia de texto ampliado, orientación en dispositivos físicos y cobertura de otros recorridos por teclado. Las comprobaciones automáticas son parciales.
- **Compatibilidad e impresión.** WebKit de Playwright no pudo descargarse porque la política de red rechazó sus CDN con HTTP 403. No hubo Safari/iOS reales, impresora física ni pruebas exhaustivas de exportación en Firefox. Carta, Oficio y Legal se inventariaron; los archivos medidos cubren A4 y papel personalizado. Tampoco se realizó una revisión exhaustiva de todos los países, ríos o combinaciones de controles.
- **Distribución.** La revisión de licencias de terceros, historia del repositorio, titularidad y avisos exigibles sigue abierta. La auditoría no cambia las decisiones de autoría, licencia, privacidad o publicación.

## Orden de trabajo propuesto

1. **Fijar las pruebas de regresión antes del refactor.** Guardar como casos independientes impresión nativa frente a PDF, encuadres completos y manuales, datos de importación inválidos y medidas de rótulos. Referenciar el blob auditado. La implementación de pruebas en el repositorio queda para una tarea aprobada por Nicolás.
2. **Corregir los fallos que afectan el material de clase.** Resolver la impresión recortada, una escala y leyenda legibles en móvil y papel, y el tratamiento explícito de entradas inválidas. Usar capturas comparables y verificar DPI, márgenes y página única con muestras generadas.
3. **Reducir el peso inicial con pruebas de precisión.** Separar datos por región, medir transferencia y memoria y validar límites, islas, ríos y capas originales antes de aceptar una reducción. Mantener equivalencia funcional en las exportaciones.
4. **Completar legibilidad, accesibilidad e idioma.** Acordar tamaños mínimos con ejemplos de aula, retocar títulos y recuadros, probar reflujo y navegación con tecnologías de asistencia, y cubrir interfaz, avisos y exportación ES/EN.
5. **Cerrar la puerta de publicación por separado.** Completar la matriz de fuentes, resoluciones, permisos y atribución por formato. Verificar los navegadores y dispositivos que faltan antes de solicitar una decisión de publicación.

## Reproducción

Ejecutar `python3 servidor.py /ruta/al/checkout/index.html` desde esta carpeta. Desde otra sesión, ejecutar `python3 auditar.py`, `python3 complementar.py`, `python3 tactil.py` y `python3 rendimiento.py` o `python3 rendimiento-red.py` según el perfil. Las pruebas requieren Chromium y Playwright, Pillow y PyMuPDF. Si `/tmp/ems-axe.min.js` contiene axe-core 4.10.3, la fase de accesibilidad ejecuta también sus reglas. `proyecciones.py` y `topologia.py` usan Python del sistema con pyproj y GDAL. Firefox usa el servidor WebDriver BiDi nativo mediante `firefox.py`, con el navegador escuchando en loopback.

[Resultados completos de Chromium](resultados.json) · [Pruebas complementarias](complementario.json) · [Interacción táctil y axe móvil](tactil.json) · [Muestreo de contraste](contraste.json) · [Firefox](firefox.json) · [Guion de la batería](auditar.py)
