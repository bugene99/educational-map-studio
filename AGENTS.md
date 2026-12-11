# Reglas comunes de Educational Map Studio
Lee DECISIONES.md, PLAN.md, LICENSE, CREDITOS.md y CONTRIBUTING.md antes de actuar. Estas reglas aplican a ChatGPT, Codex y Claude Code.

## Trabajo
- Una tarea por issue y una rama por tarea, creada desde la versión aprobada; no editar en paralelo el mismo archivo. Mientras index.html sea monolítico, ejecutar cambios en serie.
- No hacer push directo a main, merge, force-push, cambios de visibilidad, publicación ni compras sin aprobación de Nicolás. Abrir un pull request con cambios revisables. No modificar las decisiones aprobadas por cuenta propia.
- Antes de editar: identificar archivos, dependencias, riesgos, criterio de aceptación y pruebas. Si falta una licencia, dato o decisión material, marcarlo como bloqueo.
- Mantener cambios pequeños y reversibles. No eliminar funciones aparentemente duplicadas sin rastrear referencias y disponer de pruebas de regresión.
- Cada PR incluye issue, resumen, archivos, capturas si hay UI, pruebas ejecutadas con resultados, limitaciones, impacto cartográfico, licencias y pasos de reversión. Distinguir pruebas reales de hipótesis.
- El agente que no escribió el cambio realiza revisión independiente; Nicolás autoriza el merge. Usar comentarios del PR como registro de entrega. Los agentes no se comunican directamente fuera de GitHub.
- Respetar AGPL-3.0-only para el código propio y licencias compatibles de terceros; conservar avisos, documentar modificaciones y facilitar el código fuente correspondiente según la licencia. No aplicar AGPL a datos de terceros sin derecho para hacerlo. No exigir restricciones adicionales a los derivados.
- No introducir secretos, datos personales, publicidad, seguimiento ni dependencias externas innecesarias. Verificar licencias de dependencias y procesar entradas importadas como datos no confiables.
- Mantener HTML/CSS/JS estáticos como punto de partida. No introducir frameworks, servicios de backend ni cambios masivos de arquitectura sin justificar y aprobar.
- Usar rutas relativas compatibles con GitHub Pages bajo /educational-map-studio/. No incluir documentación interna sensible, pruebas ni datos sin licencia en el sitio desplegado; las pruebas y documentación técnica revisadas pueden formar parte del repositorio abierto. Auditar archivos e historial completo antes de cambiar visibilidad.

## Criterios de calidad
- Conservar autoría, firma original y cita de Freire en el proyecto oficial; no afirmar que AGPL garantiza su presencia visual en todas las copias. Los créditos de terceros exigidos por licencia deben permanecer legibles en la interfaz y en exportaciones.
- Conservar funciones actuales mediante inventario y pruebas: mundo, continentes, países, Colombia y departamentos; hidrografía, territorios disputados, estilos, etiquetas, títulos, escalas, orientación, importación, zoom, centrado, vista previa, impresión, PNG, PDF y SVG.
- No sacrificar precisión para reducir peso. Usar detalle adaptado a escala y región; preservar originales y registrar fuente, versión, proyección, transformación y tolerancia de simplificación. Validar geometrías, islas, fronteras, ríos y límites administrativos.
- Para disputas territoriales, seguir DECISIONES.md; no presentar una vista de facto como reconocimiento jurídico. Etiquetar y documentar alternativas.
- Interfaz bilingüe ES/EN, lenguaje claro, sin desbordamientos, teclado y foco visible, contraste adecuado; objetivo WCAG 2.2 AA sujeto a pruebas.
- Exportaciones: tamaños de papel y orientación correctos; márgenes, centrado, legibilidad, créditos y DPI verificables. No prometer PDF vectorial antes de implementarlo y probarlo.
- Probar móvil y escritorio (Chromium, Firefox, WebKit), tamaños de pantalla y funciones afectadas. Reportar dispositivos reales no probados. Medir carga inicial, datos bajo demanda y memoria con condiciones reproducibles.
- No afirmar que algo funciona o está publicado sin evidencia. No ocultar fallos ni atribuir al usuario decisiones técnicas no aprobadas.

## Roles
Nicolás: decisiones y aprobación. ChatGPT: coordinación, documentación, fuentes y revisión. Codex: pruebas, correcciones e interfaz. Claude Code: arquitectura y datos. Los roles son orientación, no permisos para editar sin tarea aprobada.
