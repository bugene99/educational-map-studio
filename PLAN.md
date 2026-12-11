# Plan de desarrollo · versión 3.0
Estado: propuesta técnica derivada de las decisiones aprobadas y la auditoría de Claude. Versión 2.0 permanece en main hasta que Nicolás apruebe cambios. Las cifras de la auditoría (36,1 MB, gzip 12,5 MB, carga 6,6 s con CPU ralentizada) son reportadas por Claude y aún deben reproducirse.

| Fase | Responsable principal | Entrega y criterio de salida |
| --- | --- | --- |
| 0. Gobernanza | ChatGPT | Reglas, decisiones y plan revisados y aprobados en PR; conservar referencia al original. |
| 1. Línea base y fuentes | Codex (pruebas), ChatGPT (fuentes), Claude (revisión) | Inventario de todas las funciones y capturas de referencia; pruebas reproducibles de carga, selección y exportación. Registro de licencias, fuentes, compatibilidad con AGPL y casos territoriales. No editar index.html en esta fase. |
| 2. Arquitectura y datos | Claude | Separación incremental de HTML, CSS, JS y datos; scripts reproducibles; carga por región, eliminación de duplicados verificada y niveles de detalle según escala. Todas las pruebas de regresión pasan; Codex revisa. |
| 3. Interfaz bilingüe | Codex | Rediseño responsive, traducciones completas ES/EN, teclado, foco, contraste, títulos y nombres correctos; no pérdida funcional. Claude revisa. |
| 4. Cartografía y exportación | Claude y Codex en tareas separadas | Criterio ONU y alternativas con fuentes aprobadas; escala contextual; créditos obligatorios, SVG de región y PDF vectorial si resulta viable; pruebas de papel, 300/600 DPI, móvil y escritorio. |
| 5. Prepublicación | ChatGPT coordina, ambos agentes verifican | Licencias y créditos completos; auditoría del historial, secretos y derechos de redistribución; revisión de seguridad, accesibilidad, rendimiento y contenido. Código fuente correspondiente accesible y avisos AGPL; sitio sin documentación sensible. |
| 6. Lanzamiento | Nicolás aprueba; agente designado ejecuta | Tras aprobación expresa, convertir el repositorio en público (o proponer otro repositorio limpio si el historial no es publicable) y configurar GitHub Pages gratuito; HTTPS, rutas correctas, prueba pública, registro de versión y reversión. No cambiar visibilidad ni desplegar sin aprobación. |

## Metas técnicas propuestas, no garantías
- Descarga inicial comprimida menor o igual a 3 MB (medir por separado carga de datos bajo demanda y total).
- Carga interactiva objetivo de 2 s en perfil de móvil medio definido y medido; registrar hardware, navegador, red, caché y método.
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
Todos los recursos e historial autorizados para exposición pública; código fuente correspondiente y avisos AGPL disponibles; atribución visible en formatos pertinentes; política territorial documentada; funciones originales preservadas; aprobaciones y pruebas registradas; publicación pública autorizada y modalidad Pages confirmada. La URL prevista, no activa, es https://bugene99.github.io/educational-map-studio/.
