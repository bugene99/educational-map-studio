# Plan de desarrollo · versión 3.0
Plan técnico basado en [las decisiones aprobadas](DECISIONES.md) y la auditoría de Claude. La versión de la aplicación en `main` es la referencia funcional hasta que Nicolás apruebe cambios. Los 36,1 MB, 12,5 MB con gzip y 6,6 s de carga con CPU ralentizada son mediciones reportadas en la auditoría histórica de Claude y quedan pendientes de reproducción en las mismas condiciones. La [CI integrada en #30](https://github.com/bugene99/educational-map-studio/pull/30) aporta evidencia de regresión funcional en Chromium para el commit de cada ejecución. El informe distingue las pruebas aprobadas de los XFAIL estrictos. Las comprobaciones de rendimiento, mutación y pruebas manuales se gestionan aparte.

| Fase | Responsable principal | Entrega y criterio de salida |
| --- | --- | --- |
| 0. Gobernanza | ChatGPT | Reglas, decisiones y plan revisados y aprobados en PR; conservar referencia al original. |
| 1. Línea base y fuentes | Codex (pruebas), ChatGPT (fuentes), Claude (revisión) | Inventario de todas las funciones y capturas de referencia; pruebas reproducibles de carga, selección y exportación. Registro de licencias, fuentes, compatibilidad con AGPL y casos territoriales. No editar index.html en esta fase. |
| 2. Arquitectura y datos | Claude | T2 se integró por el PR #16 el 16 de diciembre de 2026 (`93e0df7`), con autorización de Nicolás. T3 espera el cierre de sus dependencias y la autorización expresa. T3a separa HTML, CSS, JS y datos de forma exacta y síncrona. T3b incorpora carga por capas y regiones bajo demanda. Conservar los 16 bloques y sus huellas en T3a, la precisión, la atribución y los contratos de exportación. Validar con herramientas reproducibles y regresión funcional. Analizar los duplicados y el detalle adaptado a escala y región. La eliminación de duplicados y los cambios de nivel de detalle quedan fuera de la separación exacta de T3a y requieren verificación y autorización antes de aplicarse. Codex revisa. Formatos, umbrales y pilotos quedan pendientes. |
| 3. Interfaz bilingüe | Codex | Priorizar el uso en escritorio. Conservar el comportamiento adaptable, las funciones verificadas, las traducciones ES/EN, el teclado, el foco, el contraste y los títulos y nombres correctos. Aplazar la optimización móvil avanzada. Claude revisa. |
| 4. Cartografía y exportación | Claude y Codex en tareas separadas | Priorizar PNG de alta resolución, con pruebas a 300/600 DPI y controles de dimensiones, orientación, márgenes, legibilidad y créditos. Preservar impresión, SVG y PDF. Mantener el criterio ONU y las alternativas con fuentes aprobadas, así como la escala contextual. SVG de región y PDF vectorial siguen como propuestas. La impresión física avanzada se aplaza y no bloquea EMS 3.0 mientras el PNG satisfaga el propósito docente. |
| 5. Prepublicación | ChatGPT coordina, ambos agentes verifican | Licencias y créditos completos; auditoría del historial, secretos y derechos de redistribución; revisión de seguridad, accesibilidad, rendimiento y contenido. Código fuente correspondiente accesible y avisos AGPL; sitio sin documentación sensible. |
| 6. Lanzamiento | Nicolás aprueba y el agente designado ejecuta | GitHub conserva el repositorio público y el registro de trabajo. Cloudflare Workers Static Assets es el alojamiento previsto para cuando Nicolás autorice la publicación. Verificar HTTPS, rutas relativas, recursos distribuibles y reversión. Conservar compatibilidad de rutas con el alojamiento anterior previsto, GitHub Pages. Cualquier despliegue, vista previa, conexión automática, costo o cambio de visibilidad requiere autorización expresa. |

## Metas técnicas propuestas, no garantías
- Descarga inicial comprimida menor o igual a 3 MB (medir por separado carga de datos bajo demanda y total).
- Carga interactiva objetivo de 2 s en un perfil de móvil medio, como meta de medición a futuro. Registrar hardware, navegador, red, caché y método. La optimización móvil avanzada queda aplazada y la validación de EMS 3.0 prioriza escritorio.
- Cero regresiones críticas en inventario, cero errores de consola inesperados en recorridos principales.
- WCAG 2.2 AA como objetivo, revisión automatizada y manual; no declarar conformidad sin evidencia.
- Sin publicidad, rastreadores ni datos personales; preferir procesamiento local en navegador.
- No exigir modo offline ni PWA para v3.0.

## Primera tarea Codex (solo línea base, no refactor)
1. Leer reglas y auditar independientemente index.html en la revisión base. No modificar HTML ni datos.
2. Inventariar controles, funciones y formatos de exportación. Reproducir pruebas de Claude cuando el entorno lo permita.
3. Crear propuesta de pruebas reproducibles y, en rama propia tras aprobación de tarea, añadir pruebas de regresión fuera de index.html.
4. Registrar métricas, errores, capturas, entorno y aspectos no probados. Verificar SHA del HTML de referencia y reportar hallazgos por gravedad.
5. Entregar PR con pruebas y diagnóstico; Claude revisa antes de que Nicolás autorice merge.

## Primera tarea Claude (después de la línea base)
Proponer separación incremental de datos y código, con dependencias, estimación de reducción, fuentes y comprobación de geometrías. No empezar refactor hasta tener pruebas y autorización. Codex revisa.

## Puerta de publicación
Auditar los recursos y el historial del repositorio público. Verificar permisos de redistribución, acceso al código fuente correspondiente, avisos AGPL, atribución visible en los formatos pertinentes, política territorial documentada y conservación de las funciones originales. Registrar las pruebas y obtener aprobación expresa de Nicolás antes de publicar. Verificar la preparación de Cloudflare Workers Static Assets y que el despliegue incluya únicamente los recursos autorizados. La modalidad de despliegue y la URL pública del sitio quedan pendientes.
