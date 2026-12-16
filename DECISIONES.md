# Decisiones del proyecto
Aprobadas por Nicolás Rocha el 11 de diciembre de 2026. La decisión posterior de adoptar código abierto sustituye la reserva exclusiva de derechos y la visibilidad privada permanente.

- Propósito: herramienta web educativa, gratuita, sin publicidad, para crear, personalizar, imprimir y exportar mapas.
- Autor y director: Nicolás Rocha. El código propio se licencia bajo GNU Affero General Public License, versión 3 (AGPL-3.0-only). Se conservan los derechos de autor y se conceden los permisos de dicha licencia. Los datos, textos, citas y componentes de terceros no quedan automáticamente relicenciados; se respetan sus condiciones y se verifica la compatibilidad y autorización antes de distribuir.
- El repositorio público conserva su visibilidad por decisión de Nicolás Rocha del 12 de diciembre de 2026. La publicación del sitio requiere verificar las licencias de terceros y obtener autorización expresa de Nicolás.
- Criterio territorial: referencia principal a resoluciones y documentos pertinentes de la ONU, con fecha y fuente; versiones alternativas documentadas y seleccionables cuando proceda. La ONU no ofrece una única geometría oficial para todas las disputas. Distinguir estatus jurídico, reconocimiento, reclamación y control efectivo. No inferir soberanía de una geometría.
- Rediseño profesional manteniendo todas las funciones de la versión 2.0, salvo cambios aprobados.
- Idiomas: español e inglés; español inicial, selector visible y traducción completa de interfaz, avisos y textos exportados.
- Priorizar la versión web; PWA y modo sin conexión fuera del alcance de la primera publicación.
- Autoría y frase protegidas por procedimiento: conservar la firma original y “La lectura del mundo precede a la lectura de la palabra.” — Paulo Freire. No modificar sin aprobación escrita del director. Verificar fuente de la cita antes del lanzamiento; no corregirla unilateralmente.
- Nicolás aprueba cada incorporación a main y la publicación. Ningún agente se atribuye autoría del proyecto.

## Retiro de datos del CNMH · 12 de diciembre de 2026

Nicolás Rocha aprueba retirar toda geometría derivada del CNMH por falta de permisos acreditados de redistribución. La decisión abarca originales, duplicados, simplificaciones y reproyecciones. Se ejecuta sin esperar una fuente de reemplazo definitiva. La retirada de copias históricas será objeto de una revisión y autorización separadas. [Issue #21](https://github.com/bugene99/educational-map-studio/issues/21).

Tras la retirada, la hidrografía integrada cubre 10 ríos (9 de Natural Earth y el Bogotá de WaterwayMap / OpenStreetMap). La opción Detallada del selector queda desactivada temporalmente, con su código conservado, hasta contar con una fuente con permisos. La interfaz avisa en ES/EN de la cobertura parcial.

## Actualización aprobada · 16 de diciembre de 2026

- El alojamiento previsto es Cloudflare Workers Static Assets, que sustituye la elección anterior de GitHub Pages. GitHub sigue siendo el repositorio y el centro de trabajo. Nicolás conserva la autorización exclusiva para desplegar, publicar vistas previas, conectar servicios automáticamente, asumir costos o cambiar la visibilidad. [Decisión de coordinación](https://github.com/bugene99/educational-map-studio/issues/27#issuecomment-7782252115) · [Evaluación de alojamiento](https://github.com/bugene99/educational-map-studio/issues/28).
- El objetivo es cargar datos por capas y regiones. T3a separa primero el código y los datos de forma exacta y síncrona. T3b incorpora después la carga bajo demanda. Conservar los 16 bloques y sus huellas en la separación, la precisión cartográfica, la atribución y los contratos de exportación. Los formatos, umbrales, pilotos y cambios de tecnología requieren aprobación aparte. El [PR #16](https://github.com/bugene99/educational-map-studio/pull/16) cerró T2 al integrarse en `main` el 16 de diciembre de 2026 en `93e0df7`, con autorización de Nicolás. T3 sigue pendiente de cerrar sus dependencias y de recibir autorización expresa.
- La CI de regresión de las pruebas existentes está integrada mediante el [PR #30](https://github.com/bugene99/educational-map-studio/pull/30). El workflow ejecuta la suite funcional en Chromium para PR hacia `main` y contempla la ejecución manual de esa misma suite mediante `workflow_dispatch`, pendiente de validación a la fecha de este registro. Un XFAIL estricto es un fallo esperado y se contabiliza aparte de las pruebas aprobadas. Rendimiento, mutaciones y pruebas manuales quedan fuera de la automatización aprobada. Las mejoras menores de CI se aplazan y hacer obligatorio el check requiere una decisión separada. [Autorización y seguimiento](https://github.com/bugene99/educational-map-studio/issues/27#issuecomment-7784127243).
- Para EMS 3.0 se priorizan el uso en escritorio y la exportación PNG de alta resolución. La impresión física avanzada se aplaza y no bloquea la versión mientras el PNG satisfaga el propósito docente. La optimización móvil avanzada también se aplaza. Se conservan las funciones verificadas y los criterios de precisión, exportación, créditos y accesibilidad. [Alcance autorizado](https://github.com/bugene99/educational-map-studio/issues/31).

## Pendientes antes de publicar
- Revisar el historial y las demás copias accesibles, documentar los datos con permisos pendientes y someter su retirada a aprobación.
- Verificar derechos de cada fuente cartográfica, atribución y permisos de redistribución; registrar evidencia.
- Aprobar tratamiento específico de cada territorio en disputa.
- Aprobar versión final, créditos y disponibilidad del código fuente correspondiente, avisos AGPL y licencias de terceros. La firma y cita se conservan en el proyecto oficial; no imponer restricciones adicionales a las libertades de AGPL en derivados.

Las propuestas técnicas de PLAN.md son revisables; no son decisiones adicionales de Nicolás. Registrar cambios de criterio aquí con fecha y aprobación.
- Atribución ODbL visible del río Bogotá (WaterwayMap / OpenStreetMap) en las exportaciones PNG y PDF: hoy figura en la interfaz y en los metadatos SVG; falta incorporarla de forma legible y verificarla.
