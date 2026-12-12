# Educational Map Studio 3.0 · Auditoría funcional y de experiencia de uso

**Informe independiente para Nicolás Rocha, autor y director**  
**Corte documental y de ejecución** · 11 y 12 de diciembre de 2026. Última verificación de GitHub a las 03:06 UTC del día 12.  
**Objeto** · Aplicación 2.0 en desarrollo privado y propuestas para 3.0  
**Destino futuro sugerido** · `docs/audits/AUDITORIA_CODEX_FUNCIONAL_V3.md`

Investigación previa al desarrollo. Este archivo es local. Las propuestas, prioridades, estimaciones y umbrales nuevos quedan a consideración del director.

**Ir a** · [14 mejoras](#4-evaluación-individual-de-las-14-mejoras) · [Recorridos](#5-arquitectura-de-navegación-propuesta) · [Exportación](#6-exportación-unificada-y-fidelidad-de-la-hoja) · [Accesibilidad](#7-auditoría-de-usabilidad-y-accesibilidad) · [Pruebas](#8-resultados-de-pruebas) · [Prioridades](#10-matriz-de-prioridades) · [Decisiones](#13-decisiones-pendientes-de-nicolás-rocha) · [Evidencias](#14-evidencias-archivos-y-líneas-consultadas)

## 1. Resumen ejecutivo

**Recomiendo centrar la versión 3.0 en preparar un mapa mudo fiable, leerlo y obtener exactamente la hoja prevista.** El mundo ya abre sin nombres. Para Colombia, incluso con «Nombres de lugares» desactivado, los recuadros revelan San Andrés, Providencia y Santa Catalina. Esos nombres llegaron al SVG, al PNG y a la imagen del PDF de prueba. Quitar los recuadros para solucionar el problema sacrificaría información geográfica.

| Orden | Hallazgo comprobado | Recomendación |
|---|---|---|
| 1 | En la muestra colombiana faltan créditos visibles. La auditoría de derechos mantiene pendiente el permiso de CNMH. La representación territorial tiene incidencias documentadas. | Resolver derechos y criterios por capa y caso antes de distribuir. Reservar espacio real para créditos, fuentes y fecha desde el primer diseño. |
| 2 | La matriz de 20 exportaciones de T1 pasa. La impresión nativa produce dos páginas en 7 de 11 casos. Una hoja personalizada que «cabe» puede exceder el límite de píxeles. | Unificar la configuración de salida, distinguir mapa y hoja, validar antes de renderizar y mantener una prueba independiente de impresión nativa. |
| 3 | En los cuatro anchos, axe encontró cuatro deslizadores sin nombre al abrir los detalles. No hay desplazamiento libre del mapa por teclado. | Cubrir los estados desplegados y ofrecer controles de desplazamiento sin arrastre. |
| 4 | En 390 px los nombres departamentales miden unos 4,33 px en la vista inicial. En Carta, tres grupos de texto incumplen el umbral experimental de 6 pt. | Separar legibilidad de pantalla y de papel. Ofrecer ampliación, lista equivalente y revisión de nombres omitidos. |
| 5 | Dos rutas a Colombia producen configuraciones diferentes. El selector vacío deja a la vista el último lugar sin aviso. | Unificar la selección y separar búsqueda, selección y configuración rápida. |

**Balance de las 14 mejoras** · 10 parciales, 4 ausentes y 0 completas según el alcance definido en §4. Varias operaciones subyacentes están completas y deben conservarse. Un selector de ocho proyecciones, un editor gráfico y dos sistemas paralelos de exportación añadirían coste y más decisiones en el aula.

**Pruebas** · 84 contratos funcionales y 4 pruebas de rendimiento aprobados, 21 fallos conocidos estrictos y ningún fallo inesperado. En el perfil móvil simulado, la primera acción tardó 12,18 s de mediana y se transfirieron 12,48 MB al abrir. La ampliación de la auditoría detectó problemas fuera de esos contratos. Se verificaron cuatro anchos en tres motores. No se acredita conformidad WCAG ni aptitud para publicación.

## 2. Estado actual del repositorio

| Comprobación | Resultado |
|---|---|
| [Repositorio](https://github.com/bugene99/educational-map-studio) | Privado. Rama predeterminada `main`. README identifica 2.0. No se comprobó un sitio público. |
| [Commit de main analizado](https://github.com/bugene99/educational-map-studio/commit/02676c2596a93e81fac27aeedc7a8e5f7b721766) | `02676c2596a93e81fac27aeedc7a8e5f7b721766`, integración de #14. |
| Copia de ejecución | Rama local `work`, sin cambios, en `d53d477f3b02debae2f6a055603e9f0a270f11c4`, integración de #9. |
| [Comparación en GitHub](https://github.com/bugene99/educational-map-studio/compare/d53d477f3b02debae2f6a055603e9f0a270f11c4...02676c2596a93e81fac27aeedc7a8e5f7b721766) | 7 commits por delante, 0 por detrás y 12 rutas bajo `docs/audits/`. HTML, pruebas y gobernanza idénticos. Se leyó la documentación actualizada en el SHA remoto. |
| Identidad de `index.html` | 36.099.407 bytes. Blob `ff903cf5d0a32161b52bd58d0c1fdf76342dcf5b`. SHA-256 `9cbd8546eab649c9e40ffb1dba953bacd9ab687ef43c80eeabca0b58758e3a08`, comprobado también por T1. |
| Sistema de diseño | No existe `DESIGN_SYSTEM.md` en el árbol versionado revisado ni aparece en el diferencial. Se utiliza la identidad indicada en el encargo. |

### Integraciones y propuestas abiertas

- [#1](https://github.com/bugene99/educational-map-studio/pull/1) fijó la gobernanza. [#3](https://github.com/bugene99/educational-map-studio/pull/3) y [#4](https://github.com/bugene99/educational-map-studio/pull/4) aportaron la auditoría de Codex y su revisión por Claude Code. [#6](https://github.com/bugene99/educational-map-studio/pull/6) documentó licencias. [#8](https://github.com/bugene99/educational-map-studio/pull/8), [#10](https://github.com/bugene99/educational-map-studio/pull/10) y [#12](https://github.com/bugene99/educational-map-studio/pull/12) abordan territorio, posiciones colombianas y revisión independiente.
- [#9](https://github.com/bugene99/educational-map-studio/pull/9) integró T1. **H-07 quedó desactualizado** al existir ya una suite mantenida. También se acota H-04 de Claude. En Chromium 156, 16∶9 y 2∶1 sí producen una página en Carta y A4. [#14](https://github.com/bugene99/educational-map-studio/pull/14) investiga alternativas hidrográficas. Su piloto OSM sigue siendo una propuesta. CNMH continúa en el HTML.
- **Abierto [#15](https://github.com/bugene99/educational-map-studio/pull/15)**, cabeza consultada `9e6d19c`. La revisión de T1 detectó 2 de 5 mutaciones ensayadas. Escaparon la rueda, el PNG rápido y una alteración de escala del 1,3 %. La pasada de esta auditoría sí ejercitó rueda y PNG rápido sobre el original. La sensibilidad a mutaciones sigue pendiente. T1 usa siete símbolos internos y su servidor comprime solo el HTML.
- **Abierto [#16](https://github.com/bugene99/educational-map-studio/pull/16)**, cabeza consultada `48c5e46`. T2 inventaría 18 bloques geográficos y propone separar primero los datos con equivalencia exacta y después cargarlos por región. Es pertinente para carga, cancelación, historial y proyecciones. Sus herramientas y resultados pertenecen al PR. No se ejecutaron ni se incorporaron a la base.

El código propio es AGPL-3.0-only. La apertura del repositorio, el historial, los datos de terceros y la publicación requieren las verificaciones y autorizaciones de `DECISIONES.md`. Se mantienen firma, autoría y cita de Freire, sujeta a verificación bibliográfica. Ninguna sugerencia de este informe cambia esas decisiones.

## 3. Inventario de funciones existentes

En adelante **L** indica líneas de `index.html` en el blob identificado. La numeración sigue el archivo original, que contiene varias líneas de gran longitud. **T1** identifica la suite existente. **D** identifica comprobaciones dirigidas de esta auditoría (§8).

| Área actual | Funciones que proteger | Evidencia y matiz |
|---|---|---|
| Lugar | Mundo, 8 encuadres continentales y subregionales, 259 opciones de países, territorios y región compuesta, Colombia y 33 unidades departamentales, incluida Bogotá D.C. Buscar sin tildes, aislar, resaltar, mostrar divisiones, vecinos e islas. | L31, 65–82, 92–98, 234–280. D1. Las 259 entradas no equivalen a 259 Estados. |
| Cartografía | Robinson con meridiano 10° E, MAGNA-SIRGAS / Origen Nacional para Colombia, marcos geográficos, proporción automática y cinco proporciones fijas. | L43, 69–72, 80–83, 118, 126. T1 contrasta fórmulas con PROJ. |
| Diseño | Monocromático, Atlas, Político, Hidrografía y estado Personalizado. Cuatro colores, título automático o escrito de hasta 80 caracteres, escala gráfica y numérica, rosa y puntos cardinales. | L31, 47–52, 365–385. Escala aproximada al centro. |
| Capas | Superficie, costas, fronteras, nombres en tres tamaños. Grosores mediante número y deslizador, consejos y diálogo de muestras. Divisiones departamentales contextuales. | L31–32, 50–54, 161–174, 473–483. El número facilita precisión y el deslizador exploración. |
| Ríos y lagos | Catálogo de 41 nombres más opción vacía. Todos, uno o resaltado. Trazado escolar o detallado. GeoJSON local, polígonos de ríos anchos, quitar importaciones y actualizar base departamental opcionalmente. | L31–32, 83–111, 119–126, 153–157, 347–361. T1 verifica Bogotá, Magdalena y cargas sintéticas. |
| Representación territorial | Opciones estándar, referencia ONU y aproximación histórica para Israel y Palestina, aviso, fuentes, superposición y leyenda contextual. | L31, 449–467. T1 comprueba 0, 1 y 2 trazados. La correspondencia jurídica requiere revisión por caso. |
| Navegación | Cinco pestañas, panel desplazable, vista ampliada, bloqueo inicial, zoom por botones o rueda, arrastre primario, centrado y acceso al autor. | L16–29, 44, 54–56, 340–343, 469, 484–490. |
| Salida | Vista previa de hoja, PDF de aplicación, PNG rápido o desde Guardar, SVG editable, impresión nativa, encuadre automático y manual, orientación, ancho, ajuste, margen y calidad. | L33–44, 57–63, 127–152, 393–447. D3 y T1. |

### Qué demuestra el documento de Map Canvas

Se consultó exclusivamente `MAPCANVAS_BENCHMARK.md`, facilitado por el director. **B** remite a sus líneas, no a los JSON originales. **Observado** significa que el documento describe un control o estado. **Ensayado** significa una acción registrada allí, con el resultado limitado que se indica. **Propuesta** es el diseño sugerido aquí. Las recomendaciones MC-01 a MC-11 del documento tampoco constituyen resultados de pruebas.

El benchmark registra 20 capturas de DOM en la última serie, 16 cambios y 2 casos sin cambio. Hubo un control de Colombia no localizado y una solicitud SVG sin archivo confirmado. La carga de Sudamérica persistía. No consta validación móvil, PDF, descarga PNG ni exactitud de proyecciones. Las tres series se solapan. No se usaron código, imágenes, geometrías ni recursos de ese sitio. No se infieren rendimiento, plataforma técnica ni licencias del número de recursos.

## 4. Evaluación individual de las 14 mejoras

**Criterio de lectura.** Parcial indica que existe una parte operativa relevante. Ausente indica que falta la capacidad pedida, aunque haya controles parecidos. La complejidad es relativa al monolito actual. Baja afecta a una interacción aislada, media comparte estado entre vistas, alta implica composición o reversibilidad, muy alta afecta a datos, proyección o varios formatos. P0 protege el resultado antes de publicar, P1 es candidata al núcleo de 3.0 y P2 se aplaza o se limita a investigación. La tabla de §10 separa las correcciones de las ampliaciones.

**Conteo propuesto.** Se cuenta una activación por botón, opción visible, gesto completo o campo rellenado. Abrir una lista y elegir son dos acciones. Se excluyen desplazamientos, pulsaciones individuales de escritura y el diálogo del sistema. En las fichas se parte del panel indicado abierto y del objeto seleccionado cuando así se dice. Son estimaciones de diseño, sujetas a prueba con personas.

### F01 · Selección visual de territorios — Parcial · P1 · Media

- **EMS y referencia.** Listas y búsqueda funcionales, sin selección geográfica visual directa (L31, 66–82). B33–34 muestra botones. Se ensayó solicitar Sudamérica, sin confirmar el término de la carga ni las divisiones colombianas.
- **Problema y valor.** Una búsqueda incompleta cambia de lugar y una vacía conserva el anterior. El docente necesita saber qué va a imprimir y el estudiante distinguir homónimos.
- **Propuesta en Territorio.** Una pulsación en Mundo o Colombia, dos para Continentes y destino, o dos para escribir y elegir un resultado. Miniaturas propias opcionales, nombre y contexto visibles. Mantener lista completa. En escritorio, búsqueda y vista juntas. En tableta, rejilla compacta. En celular, lista en panel inferior que se repliega al elegir.
- **Acceso, dependencias y riesgo.** Combobox operable con flechas, Intro y Escape, conteo anunciado y lista equivalente a cualquier mapa interactivo. Identificadores estables, nombres por idioma y F10. Evitar confundir un clic de selección con arrastre y cambiar opciones de agua por la ruta usada.
- **Aceptación.** «bogota» encuentra Bogotá D.C. Dos San Martín son distinguibles. Cero coincidencias anuncia el resultado y conserva identificada la selección confirmada. Ambas rutas a Colombia producen el mismo estado desde un inicio limpio.

### F02 · Proyecciones alternativas — Parcial · P2 · Muy alta

- **EMS y referencia.** Dos proyecciones automáticas, ninguna elección libre para el mundo (L43, 83, 118, 126). B35 enumera Web Mercator, Equal Earth, Robinson, Mollweide, Gall-Peters, Sinusoidal, Winkel Tripel y Albers. Solo se observaron opciones.
- **Problema y valor.** Comparar áreas en el aula exige explicar la distorsión. Equal Earth es la primera candidata para áreas, Robinson conserva la referencia visual vigente. Mercator exagera altas latitudes. No recomiendo ocho opciones ni sustituir Origen Nacional.
- **Propuesta en Territorio → Proyección.** Dos acciones para abrir y elegir en mundo. Escritorio con descripción junto a la lista, tableta con ejemplo ampliable, celular con una opción y explicación por fila. Lectura textual del propósito y de la distorsión, cambio anunciado y reversible.
- **Acceso, dependencias y riesgo.** Conservar foco al cambiar la proyección y anunciar el nombre nuevo. Requiere coordenadas maestras autorizadas, inversa, corte, recálculo de hidrografía, anclas, norte, escala y F03/F04. Deformar rutas SVG ya proyectadas produciría errores. Una escala local no describe todo el mundo.
- **Aceptación.** Mantener los resultados PROJ vigentes. Comparar puntos independientes en ecuador, polos, ±179° y a ambos lados del corte propio de cada proyección. Inspeccionar islas y ríos sin saltos espurios. Verificar área relativa en la equivalente y ocultar con explicación una escala que no pueda justificarse.

### F03 · Prevención de superposición de nombres — Parcial · P0 · Alta

- **EMS y referencia.** L475–481 mide texto, reserva cajas de adornos, leyenda y recuadros, prioriza y omite. Sustituye a L49 y L285. T1 verifica un caso departamental sin cruces. B40 muestra gestión de nombres. El algoritmo anticolisión de Map Canvas no está demostrado.
- **Problema y valor.** Un mapa aparentemente limpio puede omitir lugares necesarios. El docente debe poder revisar las ausencias y el alumno asociar nombre y territorio.
- **Propuesta en Capas → Nombres.** Cero acciones adicionales al activar nombres. Una para ver «Omitidos por espacio» con motivos y otra para priorizar un nombre. Escritorio con lista vinculada, tableta con selección y ampliación, celular con lista legible independiente de la miniatura.
- **Acceso, dependencias y riesgo.** Anunciar el total sin repetirlo en cada píxel de zoom. Lista navegable, fuente final cargada, idioma, encuadre de salida, F07 y F09. La sustitución de Arial por Inter cambia métricas. Evitar que un zoom de edición decida las omisiones de la hoja completa.
- **Aceptación.** En mundo, Europa, Colombia, Bogotá y archipiélago, registrar candidatos, excluidos por política, dibujados y omitidos. Verificar cajas finales, halos, placas y créditos sin intersecciones indeseadas ni recortes en ES/EN y tres tamaños. Toda omisión se explica y el archivo coincide con su vista previa.

### F04 · Exportación unificada — Parcial · P0 · Alta

- **EMS y referencia.** Hay formatos y cálculo de hoja compartido, con accesos y mensajes separados (L33–44, 127–152, 393–446). B45 muestra PNG, JPEG y SVG. Se solicitó SVG y apareció un aviso. No se recibió archivo. No consta PDF.
- **Problema y valor.** Confundir mapa, papel y vista actual causa recortes y desperdicio. El docente obtiene una hoja reproducible y el estudiante una imagen con atribución.
- **Propuesta en Exportar persistente.** Abrir y descargar en dos acciones con ajustes vigentes. Una adicional para cambiar formato mediante botones visibles. Mantener PNG rápido en una acción cuando quepa. Escritorio con resumen y previa juntos, tableta con panel adaptable, celular con diálogo de altura disponible y acción fija sin cubrir el foco.
- **Acceso, dependencias y riesgo.** Nombre del formato y dimensiones en texto, foco restaurado, error asociado al campo y acción de reparación. Depende de F03, F08, F10 y créditos por fuente. Riesgos de memoria, escala alterada y doble descarga.
- **Aceptación.** Cumplir la matriz de §6 con salida legible, dimensiones verificadas, cancelación segura, equivalencia de accesos y una hoja en impresión. Detectar antes de empezar el caso de 60 × 60 cm a 600 DPI.

### F05 · Deshacer y rehacer — Ausente · P1 · Alta

- **EMS y referencia.** Centrar llama a `fitRegion` y vuelve al encuadre automático (L56, 80). No hay historial del editor. B46 registra que se habilitó Undo tras solicitar Sudamérica. Restauración y rehacer sin probar.
- **Problema y valor.** Un ajuste rápido puede sustituir varias capas. Recuperar el estado permite al docente experimentar y al alumno comparar dos lecturas del mapa.
- **Propuesta en la barra del editor.** Una acción por paso. Historial temporal acotado, por ejemplo 30 operaciones sujeto a memoria. Un gesto o preset equivale a un paso. Escritorio con botones y atajos, tableta con dos botones, celular con deshacer visible y rehacer en la barra compacta o en dos acciones si falta espacio.
- **Acceso, dependencias y riesgo.** Anunciar «Se deshizo el cambio de grosor de costas», exponer disponibilidad y no interceptar edición de texto. Guardar cambios de estado y referencias, sin duplicar geometrías ni archivos. F09–F11. Separar navegación incidental de cambios del encuadre exportable.
- **Aceptación.** Revertir y rehacer preset, capa, excepción regional y movimiento. Comparar estado y salida. Una edición nueva vacía rehacer. Ninguna respuesta de carga tardía restaura datos anteriores. Determinar explícitamente el límite ante una importación reemplazada.

### F06 · Personalización individual y global de regiones — Parcial · P1 · Alta

- **EMS y referencia.** Colores y grosores globales, aislamiento y contorno de la selección (L31–32, 47–52, 81). Falta conservar estilos diferentes por entidad. B36–37 observa controles individuales y globales, relleno, opacidad y borde, sin validar persistencia.
- **Problema y valor.** El docente puede destacar una región de estudio conservando contexto. El estudiante distingue el área destacada de una frontera de significado jurídico.
- **Propuesta en Diseño → Todas / Selección.** Dos acciones para ámbito y muestra visible, una más si se elige región. Escritorio con lista y clic opcional, tableta con toque y panel lateral, celular con buscador y muestra antes de aplicar. Valores globales con excepciones explícitas y opción de volver a heredar.
- **Acceso, dependencias y riesgo.** Nombre de región, patrón y valor escritos, opción por teclado y sin depender del color. Requiere identificadores, geometría por entidad y F05. Evitar bordes compartidos dobles, cambios de soberanía visual y sobrescritura silenciosa.
- **Aceptación.** Resaltar dos departamentos, cambiar el estilo global y conservar excepciones. Restablecer una sola y deshacer. Verificar geometrías, límites protegidos, leyenda, impresión monocroma y tres formatos.

### F07 · Líneas de conexión para nombres — Parcial · P1 · Alta

- **EMS y referencia.** Hay líneas entre recuadros y anclas insulares (L252–279). No son conectores editables de rótulos. B40 muestra rectos, angulares y curvos con variantes de trazo. No se validó su anclaje.
- **Problema y valor.** Las regiones pequeñas quedan sin identificar. Un conector permite al docente conservar el tamaño de letra y al estudiante seguir el nombre hasta la región correcta.
- **Propuesta en Capas → Nombres.** Dos acciones desde un nombre seleccionado, «Mover» y destino. Conector recto automático al salir del área. Escritorio admite arrastre opcional, tableta dos toques, celular posición sugerida o pasos direccionales con ampliación local.
- **Acceso, dependencias y riesgo.** Asociación textual explícita, teclas de movimiento y alternativa de botones. F03, F05 y F09. Validar ancla interior al componente correcto de cada multipolígono. Un centroide puede caer en agua. Diferenciar el trazo de ríos y límites.
- **Aceptación.** Probar Bogotá, Quindío e islas. El extremo pertenece a la entidad elegida, sin cruces con otros textos, incluso tras zoom y exportación. Si no hay ruta clara, ofrecer llamada numerada y lista. No desplazar anclas geográficas reales.

### F08 · Títulos y convenciones desplazables — Parcial · P1 · Alta

- **EMS y referencia.** Título y adornos generados en posiciones prefijadas, leyenda territorial contextual sin movimiento libre (L365–385, 456–461). B39 y B42 describen seis anclajes de título y composición de leyenda. No acreditan arrastre libre de ambos. B41 trata una escala de colores, distinta de la escala de distancias.
- **Problema y valor.** Un título largo rebasa la placa y las convenciones ocupan espacio útil. El docente puede reservar el espacio adecuado y el alumno leer sin confundir símbolos.
- **Propuesta en Diseño → Composición.** Seleccionar elemento y anclaje en dos acciones. Escritorio con guías y arrastre opcional, tableta con puntos de anclaje, celular con cuadrícula de posiciones nombradas y vista ampliable. Usar primero anclajes seguros.
- **Acceso, dependencias y riesgo.** Botones equivalentes, nombre de posición y aviso de conflicto. F03, F04, F05 y F09. Medir la fuente final y proteger créditos, norte, recuadros y leyendas exigibles. Evitar que un título automático revele la respuesta en modo mudo.
- **Aceptación.** Con 80 letras W, nombres compuestos, tildes y texto en inglés, ajustar dentro del área imprimible o advertir antes de exportar. Mantener ubicación relativa entre resoluciones sin tapar contenido ni alterar anclas del mapa.

### F09 · Restablecimiento de posiciones — Parcial · P1 · Media

- **EMS y referencia.** Centrar y «Usar ancho máximo que cabe» restauran vista y tamaño respectivamente (L56, 80, 406). No existe restauración por elemento. B47 documenta zoom. El restablecimiento editorial se propone en B59–60, sin evidencia de prueba.
- **Problema y valor.** El docente necesita corregir un movimiento sin reconstruir la hoja. El alumno puede explorar y volver al encuadre original.
- **Propuesta en cada elemento y Diseño → Composición.** Una acción «Volver a automático» para la selección o dos para «Restablecer posiciones» y confirmar el conjunto. Escritorio con inspector, tableta con acción contextual, celular con botón visible en la ficha. Centrar permanece en la barra.
- **Acceso, dependencias y riesgo.** Nombrar objeto y alcance, anunciar resultado y mantener foco. Depende de valores automáticos reproducibles y F05, F07–08. Separar centrado, encuadre de descarga y posiciones para evitar pérdidas.
- **Aceptación.** Restablecer un título deja intactos nombre, estilo, capas, otros desplazamientos y papel. El restablecimiento colectivo es reversible en un paso. Al centrar, el cambio de encuadre de salida debe ser explícito.

### F10 · Indicadores de carga y cancelación — Parcial · P0 · Alta

- **EMS y referencia.** Estados de importación, PNG y PDF, bloqueo parcial de botones y avisos (L42, 63, 87, 105, 445, 485). No hay cancelación de trabajo en curso. B48 muestra aviso y botón. La carga persistente de Sudamérica impide dar por probada la cancelación.
- **Problema y valor.** Un procesamiento prolongado parece un bloqueo, arriesga un segundo envío y consume tiempo de clase. Docente y estudiante deben poder recuperar la última vista válida.
- **Propuesta junto a la operación.** Cero acciones para conocer el estado y una para cancelar. Escritorio con estado en la zona afectada, tableta con franja junto al mapa, celular con franja sobre la acción principal. Sin modal adicional para operaciones breves.
- **Acceso, dependencias y riesgo.** Estado anunciado con moderación, progreso determinado solo si es medible y movimiento reducido. Separar lectura, cálculo y aplicación. Invalidar resultados antiguos, liberar memoria e impedir descargas tardías. Un hilo ocupado no atenderá un botón. Tras entregar el archivo al navegador ya no procede prometer cancelación.
- **Aceptación.** Simular A lenta, B rápida, fallo de red, archivo inválido y cancelación durante exportación. Solo B se aplica. Cancelar conserva datos y foco, no deja descarga ni botón bloqueado. Reintentar funciona y no duplica capas.

### F11 · Atajos de teclado — Parcial · P1 · Media

- **EMS y referencia.** Flechas, Inicio y Fin en pestañas, Intro en grosores y Escape en diálogos o vista ampliada (L170, 340–343, 484). No hay teclado de panorámica ni atajos editoriales generales. B46 muestra Ctrl+Z, sin comprobar su efecto.
- **Problema y valor.** Preparar una hoja con teclado evita movimientos repetitivos al docente y permite trabajar a estudiantes que no pueden arrastrar.
- **Propuesta en barra y ayuda «Teclado».** Una combinación por operación. Ctrl/Cmd+Z y Ctrl/Cmd+Mayús+Z para historia. Flechas para desplazar solo con foco en el mapa y modo apropiado. Escritorio con ayuda contextual, tableta con teclado externo o botones, celular con los mismos comandos táctiles.
- **Acceso, dependencias y riesgo.** Foco visible, atajos documentados y alternativa en pantalla. F05 y F09. Respetar campos editables, selectores, composición de texto, tecnologías de apoyo, zoom e impresión del navegador. Evitar atajos globales de una sola letra.
- **Aceptación.** Tabular hasta el mapa, desplazar, ajustar, salir y exportar sin puntero. El atajo de deshacer dentro del título edita el texto. Escape cierra primero el diálogo superior y devuelve el foco al origen.

### F12 · Texturas monocromáticas — Ausente · P2 · Media

- **EMS y referencia.** Tintas planas, contornos y trazos de significado cartográfico (L31–32, 47–52, 460–461). No hay repertorio de rellenos tramados. B36 observa textura entre opciones de relleno individual. No se ensayó fotocopia.
- **Problema y valor.** Los grises próximos se confunden al fotocopiar. El docente puede destacar una región con poca tinta y el alumno identificarla sin color.
- **Propuesta en Diseño → Relleno.** Dos acciones para abrir y elegir una trama propia. Escritorio con muestra a tamaño de salida, tableta con muestras grandes, celular con lista rotulada. Limitar el piloto a dos patrones que no coincidan con los territoriales.
- **Acceso, dependencias y riesgo.** Nombre y muestra en leyenda, selección por teclado. F06 y F04. Fijar separación física de líneas, evitar muaré, inversión en tema oscuro y ocultación de hidrografía.
- **Aceptación.** Comparar SVG a escala, PDF y PNG a 300 y 600 DPI. En dos fotocopias sucesivas distinguir ambos patrones de límites y ríos sin guía oral. Retirar las opciones que no sobrevivan a papel.

### F13 · Flechas y líneas personalizadas — Ausente · P2 · Alta

- **EMS y referencia.** La rosa y las líneas insulares son elementos generados (L269–270, 383). B43 observa organización de capas adicionales sin decoraciones activas. La creación y edición no quedaron probadas.
- **Problema y valor.** Una flecha puede orientar la atención a un estrecho sin añadir un nombre. La utilidad es menor si F07 ya cubre la llamada.
- **Propuesta en Diseño → Anotación simple.** Tres acciones para elegir herramienta, origen y destino. Escritorio admite arrastre opcional, tableta dos toques tras elegir y celular selección de extremos con lupa. Posponer si exige un editor por capas.
- **Acceso, dependencias y riesgo.** Posición por teclado, alternativa de toque, descripción del propósito y borrado reversible. F04, F05 y F09. Mantener en la composición y avisar al cambiar de territorio. Evitar que parezca una frontera o cambie de referente.
- **Aceptación.** Crear, recolocar, borrar y deshacer sin ratón. No modificar rutas geográficas ni créditos. Verificar extremos dentro del área útil y concordancia de los tres archivos. Si el territorio cambia, impedir la reutilización silenciosa de la anotación.

### F14 · Fondos transparentes — Ausente · P2 · Media

- **EMS y referencia.** Fondo y océano comparten color. Hay un rectángulo de fondo opaco en SVG y el lienzo se crea con `alpha:false` y fondo blanco (L31, 44, 50, 397). B38 describe fondo de color, imagen y ajustes. No acredita transparencia.
- **Problema y valor.** Un docente puede insertar el mapa en una diapositiva y el estudiante superponerlo a una hoja propia sin un rectángulo blanco. En impresión habitual basta el fondo blanco.
- **Propuesta en Exportar → Fondo.** Una acción «Fondo transparente» en PNG y SVG. Proponer que se omita el relleno conjunto de océano y fondo, conservando tierra y agua interior. Escritorio con damero y prueba de fondo, tableta con conmutador, celular con descripción y muestra ampliable. PDF e impresión en blanco.
- **Acceso, dependencias y riesgo.** Estado textual, fondo de contraste detrás de créditos y opción de volver a blanco. F04 y F06. Separar océano, tierra, lagos y fondo de interfaz. Evitar halos blancos y pérdidas de contraste sobre fondos desconocidos.
- **Aceptación.** Verificar alfa cero en puntos exteriores conocidos, tierra y créditos opacos, ausencia de rectángulo de fondo en el SVG transparente y equivalencia sobre blanco y oscuro. La apariencia de la aplicación nunca modifica el archivo.

## 5. Arquitectura de navegación propuesta

### 5.1 Un editor y cuatro destinos

Aplicar la identidad seleccionada de estudio cartográfico digital con mapa plegado original, Inter con licencia y procedencia verificadas, acento azul `#2457A7`, superficies claras, oscuras y según el sistema. El papel conserva su color propio. Español inicial y selector ES/EN visible. Mantener firma, acceso a información cartográfica, cita y atribuciones, incluso en pantallas estrechas.

| Destino ES / EN | Contenido de primer nivel | Solo cuando corresponda |
|---|---|---|
| Territorio / Territory | Buscar, Mundo, Continentes, Países y territorios, Colombia, Departamentos | Proyección y su explicación, aislamiento, contexto, islas, referencia territorial con fecha y fuentes, actualización GeoJSON departamental |
| Capas / Layers | Superficie, costas, fronteras, divisiones, nombres, ríos y lagos | Tamaño y omisiones de nombres, detalle fluvial, buscar y resaltar un río, calidad de fuente, importación y retirada de capas |
| Diseño / Design | Configuración rápida editable, colores, grosor, título, escala, orientación del norte y convenciones | Ajustes de la entidad seleccionada, guías, restauración y composición. Cada grosor tiene un único valor compartido por sus dos controles. |
| Hoja / Page | Papel, orientación, margen, proporción, encuadre, ajuste o ancho exacto | Medidas propias, validación, tamaño físico, píxeles y miniatura de hoja. Reutilizar esos mismos valores al exportar. |
| **Exportar / Export** | Acción persistente independiente de las cuatro pestañas | PDF, PNG o SVG, resultado previsto, resolución cuando proceda y descarga. También accesible en vista ampliada. |

La pestaña Ríos actual pasa a un grupo con nombre explícito en Capas. Debe seguir siendo fácil de encontrar en Colombia. Guardar pasa a Hoja y Exportar. La proyección y la fuente pertenecen al lugar. El grosor cambia la apariencia y la visibilidad se decide en Capas. Un acceso contextual puede enfocar el ajuste único sin reproducirlo en otro panel.

**Evitar dos fusiones engañosas.** Bloquear protege de gestos accidentales. El encuadre decide qué se descarga. Un mapa bloqueado puede tener una vista manual válida. Mostrar juntos «Mover mapa» y «Salida completa / vista actual» conservando su independencia. Asimismo, el tamaño físico del mapa y la resolución son magnitudes distintas. Cambiar DPI no cambia centímetros.

**Comportamiento adaptable.** En 1280 px, panel lateral y mapa simultáneos. En 768 px, panel replegable o lateral según el espacio realmente disponible, con el mapa visible durante el ajuste. En 390 y 320 px, panel inferior con botón de abrir/cerrar y altura ajustable sin depender de arrastrar. Mantener Exportar, idioma y estado de selección al alcance. Trasladar acciones secundarias a un menú breve antes de comprimir texto. Permitir desplazamiento del panel sin capturar el de la página. En modo ampliado, salida visible con «Volver» y Escape.

### 5.2 Interacción y recorridos

Distinguir «Mudo» de «Monocromático». El primero controla la exposición de respuestas. El segundo describe color y trazo. Proponer una configuración inicial editable **Mudo · contornos** y accesos a **Político** e **Hidrografía**. Conservar Atlas y todos los ajustes actuales. Tras editar, señalar «Personalizado» y permitir deshacer el conjunto. Ningún asistente obligatorio ni pantalla de bienvenida.

| Resultado desde una sesión limpia | Flujo actual de selección, con listas cerradas | Propuesta hasta ver el mapa | Hasta descargar PDF con valores vigentes |
|---|---|---|---|
| Mundo mudo | 0. Ya está visible con costas, sin fronteras internas por defecto. | 0. Añadir fronteras solo si se desean. | 2 |
| Europa muda | 4. Abrir Lugar, elegir Continentes, abrir Territorio, elegir Europa. | 2. Continentes → Europa. | 4 |
| Colombia con divisiones | 2. Abrir Lugar y elegir Colombia. Los recuadros aún dan nombres. | 1. Colombia con recuadros sin topónimos. | 3 |
| Antioquia aislada | 4. Lugar → Departamentos → Territorio → Antioquia. | 2. Departamentos → Antioquia, o escribir «Antioquia» y elegir. | 4 |

Los recuentos excluyen buscar desplazándose y suponen visibles las acciones iniciales. Si se activa «Mudo» desde un mapa rotulado, añadir una acción. Si la última salida era PNG, elegir PDF añade otra. En v2, seleccionar Guardar y pulsar PDF lleva dos activaciones una vez visible el botón. La unificación debe preservar ese coste. Conservar la ruta corta PNG cuando el espacio lo permita.

**Contrato propuesto de mapa mudo.** Quitar nombres geográficos del mapa, de sus recuadros y del título automático que delate el lugar. Conservar siluetas, conectores insulares, indicación de escala propia, atribuciones y avisos exigibles. Si un título escrito por el usuario o una nota obligatoria revela el lugar, advertirlo y ofrecer revisar. Conservar texto equivalente accesible al contenido visible y distinguir el nombre del territorio en el editor de lo impreso. Un SVG editable y sus metadatos pueden identificar la región. La función no garantiza ocultación de respuestas dentro del archivo.

**Mensajes propuestos.** «Sin resultados. Sigue seleccionado Bogotá, D.C.» / “No results. Bogotá, D.C. is still selected.” Para una salida imposible, identificar dimensiones, límite y una reparación concreta. Ante una importación fallida, indicar la capa conservada. Mostrar junto a cada acción deshabilitada su motivo y cómo recuperarla, también para quien navega con teclado.

## 6. Exportación unificada y fidelidad de la hoja

**Modelo de interacción propuesto.** Hoja mantiene los ajustes vivos y editables. Exportar muestra la misma composición resuelta, el formato y una descarga directa. No imponer una segunda confirmación. Permitir ampliar la vista previa y regresar al campo conflictivo sin perder cambios. En la generación se congela una sola versión de territorio, capas, proyección, idioma, encuadre, créditos, dimensiones y nombre del archivo. Un cambio posterior no debe mezclar dos versiones.

| Formato | Qué entrega hoy | Propuesta y comprobación |
|---|---|---|
| PDF de la aplicación | Una página de tamaño físico con imagen ráster centrada. El cuerpo usa un XObject de imagen. | Mostrar «PDF para imprimir · imagen a 300 DPI» con el valor real. Papel blanco, márgenes y centro comprobados. Instrucción de impresión al 100 %. Antes de ofrecer una variante vectorial comprobar rutas del mapa, fuentes, texto, transparencias y recortes en el PDF. |
| PNG | Imagen del mapa a tamaño físico calculado, sin el papel sobrante. Metadato pHYs. | Mantener el mapa como salida predeterminada. Mostrar píxeles, cm, DPI y fondo. Si se aprobara exportar la hoja completa como imagen, distinguirla de la ruta existente. |
| SVG | Rutas y textos con ancho y alto en cm, `viewBox`, fondo y metadatos. El recorte visual puede dejar datos fuera del marco. | Sin elección de DPI. Validar XML, textos, medidas, fuentes, recorte, referencias internas y atribución visible. Revisar contenido recuperable y licencia antes de ofrecer un SVG por región. |
| Impresión nativa | Usa estilos de impresión, con paginación defectuosa en casos confirmados. | Conservar Ctrl/Cmd+P. Ajustar en una sola hoja cuando el papel coincida y comprobar que los límites, pies e islas son visibles. Explicar diferencias de escala, márgenes no imprimibles y opciones del controlador. |

### 6.1 Medidas y validación

| Papel | Ancho × alto verticales en cm | Observación |
|---|---|---|
| Carta | 21,59 × 27,94 | 8,5 × 11 pulgadas |
| A4 | 21 × 29,7 | Formato ISO |
| Oficio | 21,59 × 33,02 | 8,5 × **13** pulgadas. Valor interno actual `legal`. |
| Legal estadounidense | 21,59 × 35,56 | 8,5 × **14** pulgadas. Valor `uslegal`. Conservar ambos. |
| Personalizado | 3 a 60 por lado | T1 usa 23 × 32. Validar ambos ejes y el área útil. |

1. Mantener automática, vertical y horizontal. La automática actual elige horizontal si la proporción del mapa supera 1. Cambiar orientación intercambia los lados del papel. No rotar la geografía.
2. Conservar margen uniforme de 0 a 20 cm por lado y comprobar que quede espacio en ambos ejes. Los rótulos redondeados de la interfaz no deben alterar las medidas. Mostrar el margen mínimo solicitado y el espacio real tras centrar.
3. Si la relación ancho/alto es `r`, hoy cabe como máximo `min(ancho útil, alto útil × r)`. En la propuesta, descontar primero el pie de créditos y cualquier reserva externa. Con ancho exacto de 0,1 a 60 cm, no reducir a escondidas. Mostrar «Ajustar» y el nuevo tamaño. Recalcular escala numérica según el ancho realmente impreso.
4. Mantener «Territorio completo», independiente de la ampliación del editor, y «Mi encuadre», con aviso si corta territorio o recuadros. La miniatura debe representar la salida elegida. En vistas regionales conservar la opción de encuadre íntegro para islas alejadas.
5. Para PNG y PDF actual mantener 150, 300 y 600 DPI. Calcular cada eje con `redondear(cm × DPI / 2,54)`. Validar al menos un píxel, máximo 16.384 por eje y 40 millones de píxeles según L395. Son límites del código, sin garantía de memoria en cada móvil. Estimar memoria y ofrecer menor resolución con consentimiento.
6. Separar validaciones. Si un ancho exacto válido rebasa el papel, bloquear PDF y previa de hoja y conservar PNG y SVG si son viables. Un límite de rasterización no debe bloquear un SVG válido. No anunciar éxito antes de disponer del archivo.

**Caso reproducido.** Colombia cuadrada, papel 60 × 60 cm, ajuste, margen 1 cm y 600 DPI. El panel afirmó que cabía y habilitó PDF. Los 13.701 × 13.701 px superan 187 millones de píxeles. Tras pulsar, falló la generación. La comprobación física es correcta y falta anticipar la de imagen. Para ese ejemplo, 300 DPI todavía supera 40 millones. A 150 DPI resultan 3.425 × 3.425 px. Ofrecer ese valor o reducir medidas.

### 6.2 Créditos y contenido del archivo

- Derivar los créditos de las fuentes efectivamente presentes y de sus condiciones. Reservar banda legible en el mapa descargable y espacio equivalente en la hoja. Integrar el texto visible en el SVG además de los metadatos. Mantenerlo incluso en blanco y negro, modo mudo y fondo transparente.
- Para OSM, conservar «© OpenStreetMap contributors» y `openstreetmap.org/copyright` en salida impresa cuando proceda. Evaluar por separado la extracción sustancial de datos en SVG y obligaciones ODbL. Confirmar el producto DANE, la variante de ytolosa, autoría, licencia de datos y transformaciones. Natural Earth requiere trazabilidad del extracto. La atribución por sí sola no resuelve el permiso de CNMH.
- Incluir criterio, fecha y convenciones territoriales pertinentes sin confundir control, reclamación y reconocimiento. No sustituir los créditos cartográficos por la firma del proyecto. Si falta un derecho exigible, bloquear la distribución de la capa afectada hasta resolverlo. Cualquier sustitución exige equivalencia y aprobación.

## 7. Auditoría de usabilidad y accesibilidad

Objetivo de evaluación [WCAG 2.2 AA](https://www.w3.org/TR/WCAG22/). Se distinguen incumplimientos observados, riesgos que necesitan revisión manual y recomendaciones propias. No se atribuye a WCAG un tamaño mínimo general de fuente en píxeles o puntos.

### 7.1 Pantallas, espacio y controles

Medición dirigida con zoom cartográfico inicial, nombres medianos activados para medir y luego desactivados. Ancho y alto de mapa en CSS px. Para el texto se multiplicó el tamaño CSS de la fuente SVG por la escala de su matriz de pantalla. Es tamaño nominal transformado, no altura de tinta. La tabla usa Chromium.

| Pantalla | Mapa mundial | Mapa de Colombia | Nombres mundo / departamentos | Texto insular mínimo |
|---|---|---|---|---|
| 320 × 568 | 266,44 × 132,22 | 132,22 × 132,22 | 1,98 / 2,12 px | 1,15 px |
| 390 × 844 | 364 × 181 | 270,55 × 270,55 | 2,72 / 4,33 px | 2,34 px |
| 768 × 1024 | 646,63 × 322,31 | 322,31 × 322,31 | 4,83 / 5,16 px | 2,79 px |
| 1280 × 900 | 870 × 434 | 651,42 × 651,42 | 6,51 / 10,42 px | 5,64 px |

- En 320 px el panel mide aproximadamente 190 px de alto contando las pestañas. La captura deja visible poco más que el título de Lugar y su lista. El pie usa 10 px en los tres anchos pequeños y 11 px en escritorio. El acceso rápido PNG desaparece a 350 px o menos. Guardar lo conserva. El acceso «PDF» abre la previa. Su etiqueta debe anunciar el paso real.
- En 390 px, el ancho de contenido de «Hoja / PDF» y «Centrar» superó el disponible en 3 y 2 px en Chromium, 3 y 1 en Firefox, 5 y 3 en WebKitGTK. Hay texto al borde. Esta medición no demuestra pérdida de letras en todos los motores. En 320 px la previa requiere desplazamiento vertical interno adicional de 182 px en Chromium y 139 en los otros dos.
- No hubo desbordamiento horizontal de la raíz en las 12 vistas iniciales. La interfaz pasa a columna hasta 780 px. Probar 780 y 781 px con el mismo alto y con texto ampliado. Priorizar el área útil del mapa sin tapar el elemento que se edita. Proponer 16 px para campos, 14–16 para texto de uso frecuente y 12 como punto inicial para ayudas secundarias. Verificar con lectores reales.
- Hay accesos redundantes útiles. Mantener número y deslizador sincronizados, y PNG rápido con el mismo estado que Exportar. En cambio, tres vías relacionadas con PDF, etiquetas diferentes y ajustes duplicados de papel pueden inducir errores. Unificar acción y explicación. Mostrar qué sigue activo al cambiar de panel.

### 7.2 Hallazgos por criterio

| Criterio y gravedad sugerida | Evidencia | Corrección y verificación propuestas |
|---|---|---|
| 1.3.1 y 4.1.2 · alta | En Colombia, abrir Capas → Ajustar grosor muestra tres controles de rango sin nombre. Ríos → Ajustar grosor añade otro. La etiqueta actual apunta al campo numérico. | Asociar cada rango con su etiqueta visible y consejo. Distinguir entrada exacta y deslizador. Comprobar nombre, valor, unidad y límites con lector de pantalla. |
| 2.1.1 y 2.5.7 · alta | El mapa carece de foco propio y la panorámica arbitraria depende de arrastrar. Centrar y los botones de zoom no permiten trasladar una distancia elegida. | Añadir desplazamiento direccional por botones y teclado. Aceptar mover etiquetas mediante selección y destino. Ofrecer alternativa a gestos complejos, según 2.5.1. |
| 2.4.3, 2.4.7, 2.4.11 y 2.1.2 · favorable en la muestra | Flechas, Inicio, Fin, Escape y retorno de foco funcionaron en T1. En Guardar personalizado se comprobó por Tab que el centro de los elementos enfocados no quedaba tapado en los cuatro anchos. | Mantener orden lógico, restaurar foco al cerrar y probar recorrido inverso, teclado virtual, nuevos paneles y diálogos anidados. Comprobar el contorno completo, además del centro. |
| 2.5.8 y 2.5.3 · revisión | Barra móvil con botones de al menos 44 × 44 en las muestras visibles. En escritorio hay controles de 40 × 42. El resumen «Información cartográfica» midió 18 px de alto en 320. | Objetivo del producto de 44 × 44. AA exige 24 × 24 CSS px salvo excepciones, incluido espaciado. Medir el área pulsable completa y comprobar que el nombre incluya el rótulo visible. |
| 1.4.3, 1.4.11 y 1.4.1 · revisión | Texto de pestañas y pie supera 4,5∶1 en muestras. El borde del selector sobre blanco da 1,65∶1. Si es imprescindible para identificarlo, no alcanza 3∶1. | Asegurar contraste de componentes y foco. Verificar texto normal 4,5∶1, grande 3∶1, y gráficos necesarios 3∶1. Mostrar estado con texto, forma y selección semántica. |
| 1.4.4, 1.4.10 y 1.4.12 · riesgo | El mapa a tamaño completo de territorio es ilegible en celular. La ausencia de scroll horizontal no resuelve la lectura. | Texto al 200 %, reflujo de controles a 320 px equivalentes, espaciado ampliado y lista de nombres. Una excepción por contenido bidimensional del mapa no se extiende a todo el panel. |
| 1.1.1 y 1.3.2 · alta | En Colombia, `aria-label` cambia a «Mapa de Colombia», pero el título interno SVG sigue diciendo «Mapa educativo Robinson». También se exporta así. | Sincronizar título, descripción, territorio, proyección y capas. Ofrecer resumen no visual con nombres según el modo elegido. Verificar el anuncio real por tecnología de apoyo. |
| 3.3.1–3.3.3 y 4.1.3 · alta | Hay mensajes de papel y estado vivo. Búsqueda vacía sin aviso, importaciones indebidamente aceptadas y fallo de píxeles tardío. | Asociar el campo con la explicación, sugerir reparación válida, conservar el último mapa e informar de cambios sin desplazar foco innecesariamente. |
| 3.1.1 y 3.1.2 · brecha de producto | `lang="es"` concuerda con la interfaz actual. No hay selector inglés. | Traducir controles, errores, títulos automáticos, topónimos revisados, puntos cardinales, leyendas y descargas. Actualizar idioma y formatos numéricos sin traducir arbitrariamente nombres propios del usuario. |

**Contraste medido.** Colores calculados desde estilos de Chromium en reposo y luminancia relativa sRGB. Blanco sobre `#205B68` da 7,61∶1, texto `#425B69` sobre `#F2F6F7` 6,58∶1, pie `#536876` sobre blanco 5,82∶1 y foco sólido de 2 px `#237C89` sobre blanco 4,87∶1. Para la propuesta, blanco sobre `#2457A7` da 7,01∶1. El mismo azul sobre un fondo ilustrativo `#121212` da 2,67∶1. Elegir un tono más claro para indicadores sobre oscuro y validar estado activo, deshabilitado, error y foco por separado.

**Apariencia e idioma.** En Chromium, con navegador `en-US`, preferencia oscura, clara y sin forzar, el documento siguió en español y el panel blanco. Se contrastó con una sesión `es-CO`. No existen todavía tres modos seleccionables ni interfaz EN. Probar cada futuro modo, incluido cambio del sistema en vivo, sin modificar el papel. Con movimiento reducido las transiciones de pestaña pasaron de 0,15 s a 0 s. Es una mejora observada, no una certificación. Mantener estados de carga comprensibles sin animación.

## 8. Resultados de pruebas

### 8.1 Ejecución de la suite existente

Linux x86_64, kernel 6.18.64, AMD EPYC 9V74, cuota de 2 CPU y 8 GiB. Python 3.12.14, pytest 9.0.2, Playwright 1.62.0, Chromium del sistema 156.0.8078.79, axe-core 4.10.3, PyMuPDF 1.26.6, Pillow 13.0.0, pyproj 3.7.2 y Shapely 2.1.2. Entorno virtual existente fuera del proyecto, servidor HTTP temporal solo en loopback y ruta `/educational-map-studio/`. Sin editar pruebas, marcas, umbrales, huellas ni aplicación.

Comandos reproducibles desde la raíz con las dependencias de T1 disponibles en un entorno externo activo y axe en su ubicación documentada.

```sh
export EMS_CHROMIUM=/usr/bin/chromium
./tests/run.sh --baseline-v2 -q --junitxml=/workspace/work/t1.xml
./tests/run.sh --baseline-v2 -m performance -q -s --junitxml=/workspace/work/perf.xml
```

| Pasada | Aprobadas | XFAIL estrictos | Fallos / errores / XPASS | Deseleccionadas | Duración |
|---|---:|---:|---:|---:|---:|
| Funcional | 84 | 21 | 0 / 0 / 0 | 4 | 327,19 s |
| Rendimiento | 4 | 0 | 0 / 0 / 0 | 105 | 187,66 s |

Cada pasada excluye los casos de la otra. Se ejecutaron los **109 casos distintos**. La suite funcional se solapó parcialmente con verificaciones dirigidas, por lo que su duración no sirve como métrica de producto. Rendimiento se ejecutó aparte. T1 comprueba errores de página, consola y solicitudes externas en sus recorridos. No hubo fallos por esos motivos.

| Síntoma reproducido por T1 | XFAIL | Alcance real |
|---|---:|---|
| H-04, dos páginas nativas | 7 | Carta y A4 para 4∶3, 1∶1 y 3∶4, más Colombia inicial en A4. |
| H-08, importaciones aceptadas | 2 | Longitud fuera de rango y 33 geometrías idénticas con nombres distintos. |
| H-10, lectura en Carta | 3 | Nombres mundiales, texto de ampliaciones insulares y leyenda territorial por debajo del umbral provisional de 6 pt. |
| H-11, nombres | 5 | Capitalización de Bogotá D.C., Norte de Santander, Valle del Cauca y archipiélago. Dos opciones indistinguibles de San Martín. |
| H-16 y H-19 | 2 | Búsqueda sin coincidencias y placa insuficiente para 80 caracteres anchos. |
| Cobertura insular | 2 | Los puntos ensayados de Malpelo y Gorgona quedan fuera del contorno nacional embebido. No se deduce ausencia en toda capa ni condición jurídica. |

Los XFAIL identifican defectos conocidos, con excepción específica y marca estricta. No cuentan como aprobaciones. Los problemas nuevos de esta auditoría permanecen fuera de esas marcas. Ante una corrección, mantener la aserción positiva y retirar la marca correspondiente tras verificarla.

**Cobertura positiva.** T1 comprobó los cinco ámbitos, capas, representación fluvial, importaciones sintéticas, zoom, arrastre táctil emulado y con ratón, encuadre, proyecciones de referencia, topología departamental, diálogos, 20 huellas SVG y 20 combinaciones de exportación mundial. Las huellas de Mundo y Monocromático son equivalentes según #15. Las pruebas de salida combinan cinco papeles, dos orientaciones y dos resoluciones a proporción 2∶1. Colombia y encuadre manual se prueban por separado.

### 8.2 Rendimiento medido en esta ejecución

Cinco cargas frías por perfil, Chromium nuevo y caché deshabilitada. Medianas en ms. Primera acción desde la navegación hasta comprobar el zoom al 133 %. Escritorio de 1440 × 900, móvil de 390 × 844, CPU ×4 indica ralentización simulada. Móvil usa 10/5 Mbit/s y 80 ms de latencia por CDP.

| Perfil | DOM listo | Primera acción (mín.–máx.) | Cambio a Colombia | PNG 300 | PDF 300 | Heap JS tras GC, MiB |
|---|---:|---:|---:|---:|---:|---:|
| Escritorio | 1.181 | 1.753 (1.502–2.989) | 327 | 690 | 632 | 22,32 |
| Escritorio, CPU ×4 | 3.746 | 4.657 (3.947–5.016) | 629 | 2.419 | 2.801 | 22,40 |
| Móvil, CPU ×4 y red simulada | 11.961 | 12.180 (12.125–12.531) | 516 | 2.476 | 2.425 | 22,38 |

Las 15 muestras registraron **12.482.753 bytes** de transferencia inicial en Resource Timing y **0 adicionales** al pasar a Colombia. Es coherente con el monolito. No equivale al tamaño del cuerpo gzip por sí solo. T1 admite 13.000.000 de bytes. El resultado es 4,16 veces la meta orientativa de 3 MB. En el perfil móvil la primera acción queda lejos de los 2 s propuestos. Definir el dispositivo de referencia antes de exigir ese tiempo.

La importación sintética de 19.998.261 bytes tardó 9.110 ms, con intervalo máximo entre fotogramas de 3.300 ms. Pasa el límite de alarma de T1 de 10 s entre fotogramas, pero una pausa de 3,3 s impide confiar en la respuesta inmediata de «Cancelar». Las diferencias respecto a ejecuciones anteriores con más recursos no demuestran por sí solas una regresión del código.

### 8.3 Pruebas dirigidas adicionales

**D1 · Motores y tamaños.** En cada motor se ajustó la ventana, se abrió mundo con nombres medianos, se seleccionó Colombia, se desactivaron nombres, se amplió con +, se restableció con Centrar y se abrió la vista previa. Se verificaron anchura de la raíz, geometría del SVG, textos, retorno del `viewBox` e imagen cargada. En Firefox y WebKitGTK se accionaron controles por DOM. Las mediciones no equivalen a interacción táctil física.

| Motor y método | 320 × 568 | 390 × 844 | 768 × 1024 | 1280 × 900 |
|---|---|---|---|---|
| Chromium 156.0.8078.79 · Playwright | Completado | Completado | Completado | Completado |
| Firefox ESR 153.9.0 · WebDriver BiDi | Completado | Completado | Completado | Completado |
| WebKitGTK 2.54.3 · GTK en pantalla virtual | Completado | Completado | Completado | Completado |

«Completado» indica recorrido ejecutado, con las incidencias de §7. Las 12 vistas dieron 64 nombres mundiales y 20 departamentales en las condiciones medidas. La previa de Colombia mostró una imagen de 2.314 × 2.314 px. En Firefox una lectura inicial a 600 ms devolvió ancho cero en las cuatro vistas. Al repetir esperando `decode()`, se verificó la imagen completa. Recomiendo esperar la condición real de carga, con error y límite de tiempo explícitos.

**D2 · Accesibilidad extendida.** En Chromium se ejecutó axe-core sobre Colombia con Capas y grosores abiertos, Ríos y grosor abierto, y Guardar con papel personalizado y ancho exacto. Doce evaluaciones, cuatro anchos por tres estados. Las etiquetas de reglas fueron `wcag2a`, `wcag2aa`, `wcag21a`, `wcag21aa` y `wcag22aa`.

- Los ocho análisis con grosores abiertos detectaron la regla `label`. En cada ancho se repitieron los mismos cuatro selectores distintos, `#coastWidth`, `#borderWidth`, `#deptWidth` y `#riverWidth`. En Guardar no se detectaron infracciones automáticas en los cuatro anchos.
- Quedaron comprobaciones incompletas de contraste y atributos ARIA y, en Capas a 320, de tamaño de objetivo. T1 pasa porque su inspección de pestañas no despliega estos detalles. Añadir esta secuencia antes de considerar cubierta la accesibilidad.
- Se inspeccionaron capturas de 320, 390 y 1280, el recorrido de foco descrito en §7 y preferencias de movimiento y apariencia. La prueba táctil de T1 simula pulsación y arrastre en 390 × 844, con el mapa bloqueado y libre.

**D3 · Archivo real e incoherencia de metadatos.** En Chromium, seleccionar Colombia desde inicio limpio, dejar recuadros, divisiones y ríos activos y nombres generales apagados. Tras probar rueda y centrar, elegir Oficio vertical, ajuste, margen de 1 cm y 150 DPI. Descargar mediante PNG rápido, PDF directo y SVG. Inspeccionar con Pillow, PyMuPDF y un lector XML.

| Comprobación | Resultado |
|---|---|
| Papel y encuadre | PDF de una página, 21,59 × 33,02 cm, mapa de 19,59 × 19,59 cm. Márgenes laterales de 1 cm y verticales de 6,715 cm. |
| Contenido PDF | Una imagen RGB de 1.157 × 1.157 px. Cero dibujos vectoriales detectados y texto extraíble vacío. Píxeles RGB idénticos al PNG de la muestra. **PDF ráster confirmado.** |
| PNG | RGB opaco, 1.157 × 1.157 px, aproximadamente 150,0124 DPI por redondeo de pHYs. Se inspeccionó su contenido visual. |
| SVG | Dimensiones de 19,59 cm por eje. El título interno conserva «Mapa educativo Robinson» pese a que la descripción indica EPSG:9377. La atribución aparece en `desc`. Los únicos textos dibujados corresponden a nombres insulares y dos avisos de escala propia. |
| Resultado en el aula | El PNG y la imagen del PDF muestran los mismos topónimos insulares y carecen de pie visible de datos. La prueba cubre esta configuración. No acredita todas las capas ni todos los tamaños. |

**D4 · Consistencia y errores.** En dos cargas independientes, Lugar → Colombia produjo ríos y lagos activos y estilo Personalizado. Lugar → Países y territorios → Colombia dejó lagos desactivados y estilo Monocromático con ríos activos. L78–79 explica la diferencia. Con la rueda, el bloqueo conservó el encuadre y al desbloquear cambió el ancho de 132,79 a 112,87 unidades. Se reprodujo también el fallo de capacidad de §6.1. En el recorrido adicional de Chromium no se registraron errores JS de página o consola. Un mensaje de validación en pantalla puede coexistir con consola limpia.

## 9. Riesgos y dependencias

| Riesgo | Dependencia y contención propuestas |
|---|---|
| Publicar recursos sin autorización | Resolver H-02 y H-03 por fuente, versión, licencia, transformación, hash y evidencia. Revisar el historial completo en privado y los avisos de software, fuentes, iconos y cita. El piloto OSM de #14 requiere verificar 41 nombres y continuidad de Magdalena, Cauca, Bogotá, Amazonas, Orinoco y Atrato. |
| Presentar una geometría como reconocimiento | H-01 y T-01 describen una mezcla de criterios. Mantener diferenciados referencia jurídica, control fechado y reclamaciones. La revisión territorial integrada registra tres modos y notas colombianas como decisión del director. La interfaz 2.0 aún muestra variantes para un caso. No deducir de esa decisión qué polígonos, nombres o fechas quedan aprobados. |
| Congelar errores de origen en las pruebas | T-02 documenta nombres intercambiados y atribución problemática de Serranilla y Bajo Nuevo. T-12 cuestiona el uso de (−78,64, 15,88) como control de Bajo Nuevo. Comprobar SER y BJN con identificadores, nombre, puntos interiores independientes y referencia autorizada. Registrar aparte Malpelo y Gorgona. El modo histórico también requiere revisión por Golán y Shebaa. |
| Perder capacidades durante la separación | L49, 285 y 475 redefinen etiquetas. L282–283, 385, 463 y 482 envuelven los estilos regionales. Registrar el orden efectivo antes de mover funciones. Aislar primero los contratos de prueba. No retirar datos aparentemente duplicados sin equivalencia por entidad, proyección y salida. |
| Resultados distintos entre pantalla y hoja | Mantener un estado común para territorio, capas y estilo. Distinguir vista de trabajo y marco exportado. Resolver en ese marco tipografía, anclas, escala, rosa, recuadros, leyenda y créditos. F03 precede a F07, F04 comparte composición con F08 y F09. |
| Importación inconsistente o bloqueo | Validar tipo, longitud, latitud, anillos, nombres y geometrías repetidas antes de reemplazar el estado. Comprobar tamaño y coste geométrico. Preservar la última capa válida y tratar archivos como datos no confiables. Mantener el procesamiento local. |
| Pérdida de memoria o de contexto | F10 debe preceder a las cargas regionales. Separar historial de datos pesados y de resultados temporales. Medir picos reales durante 600 DPI y cambios rápidos. Aislar la operación cancelada para impedir resultados obsoletos. |

## 10. Matriz de prioridades

La prioridad corresponde al siguiente incremento útil. Una corrección básica de accesibilidad o integridad puede ser P0 aunque la opción avanzada de esa misma familia sea P1 o P2.

| ID | Estado | Prioridad | Complejidad | Primer resultado verificable | Depende de |
|---|---|---|---|---|---|
| F01 | Parcial | P1 | Media | Dos rutas iguales y cero resultados anunciado | Identidad de regiones, F10 |
| F02 | Parcial | P2 | Muy alta | Estudio de Equal Earth contrastado con Robinson | Fuente maestra y referencia externa |
| F03 | Parcial | P0 | Alta | Nombres omitidos explicables y mapa realmente mudo | Fuente, idioma y marco |
| F04 | Parcial | P0 | Alta | Hoja reproducible con créditos y validación previa | F03, F10, derechos |
| F05 | Ausente | P1 | Alta | Un cambio agrupado, reversible, sin duplicar datos | Estado estable |
| F06 | Parcial | P1 | Alta | Excepciones sin cambiar límites | F01, F05, criterio territorial |
| F07 | Parcial | P1 | Alta | Una llamada recta verificable por nombre | F03, F05, restauración |
| F08 | Parcial | P1 | Alta | Título y convenciones en anclajes seguros | Composición de F04, F05 |
| F09 | Parcial | P1 | Media | Volver a automático por objeto | Valores de F03 y F08, F05 |
| F10 | Parcial | P0 | Alta | Trabajo cancelable y última solicitud válida | Identidad de operación y tareas interrumpibles |
| F11 | Parcial | P1 | Media | Comandos sin conflicto con edición | F05 para historial y foco del mapa |
| F12 | Ausente | P2 | Media | Dos patrones distinguibles en papel | F04, F06, simbología territorial |
| F13 | Ausente | P2 | Alta | Una anotación reversible, si sigue siendo necesaria | F04, F05, F09 |
| F14 | Ausente | P2 | Media | Alfa comprobado y créditos legibles | F04 y separación de fondos |

**Correcciones transversales P0.** Derechos, política territorial, teclado sin arrastre obligatorio, nombres accesibles, traducción completa de los recorridos principales, validación de datos y conservación de capacidades. Resolver estas condiciones antes de publicar. No convertir la lista de 14 mejoras en 14 requisitos de lanzamiento.

## 11. Fases de implementación propuestas

| Secuencia futura | Alcance acotado | Criterio para avanzar |
|---|---|---|
| A · Consolidar la base | Revisar #15 y #16. Añadir en una tarea independiente los casos de §12 que faltan. Registrar estado, créditos y puntos territoriales antes de separar. | T1 reproducible, defectos nuevos visibles, revisión cruzada y contrato por capa. Sin alterar el HTML para que pase una prueba. |
| B · Separar con equivalencia | Si se autoriza T2, separar datos de forma mecánica, luego evaluar carga regional y F10. Mantener HTML/CSS/JS estáticos y rutas relativas. | Comparación exacta en el paso mecánico. En cambios aprobados de detalle, comprobar distancia impresa, topología, ríos e islas. Medir frío, caliente y memoria. |
| C · Editor accesible | Navegación de cuatro destinos, configuración muda, F01, teclado esencial, panel adaptable, ES/EN, tres apariencias y estados de carga. | Cuatro recorridos sin barreras, prueba de lector de pantalla, acceso a exportar y paridad de todas las capas. |
| D · Composición y salida | F03 y F04 con créditos y correcciones de impresión. Estabilizar estado, luego F05 y F11. Incorporar F08 y F09 juntos, F06 y F07 por incrementos. | Archivo y previa equivalentes, cambios reversibles, legibilidad física y validación de fuentes. Si falta tiempo, aplazar movimiento libre antes que comprometer la impresión. |
| E · Pilotos y prepublicación | F02, F12 y F14 según evidencia. F13 solo si F07 no resuelve la necesidad. Revisión final de derechos, privacidad, historial, código fuente correspondiente y avisos AGPL. | Dictamen independiente, resultados registrados y autorización expresa de Nicolás para cada integración y para publicar. |

Conservar la aplicación de referencia y sus pruebas para poder revertir cada incremento por separado. El diseño de pantallas debe poder evaluarse aun si un piloto cartográfico se aplaza.

## 12. Criterios de aceptación y pruebas nuevas

Cada fila complementa la aceptación por función de §4. Las siguientes pruebas son **propuestas**. Los resultados ejecutados son exclusivamente los registrados en §8.

| ID y tipo | Escenario y veredicto verificable |
|---|---|
| A01 · Funcional | Repetir mundo, Europa, Colombia y Antioquia desde inicio limpio, con teclado y toque. Comprobar número de acciones de §5, selección confirmada, proyección y disponibilidad de Exportar. Alternar rutas a Colombia desde el mismo estado y comparar capas y preset. |
| A02 · Mapa mudo | Activar título, nombres, recuadros y una leyenda. Pasar a Mudo. Inspeccionar textos SVG visibles y renderizar PDF y PNG. No deben filtrarse topónimos opcionales. Deben persistir recuadros, avisos de escala, notas obligatorias y créditos. Revertir y recuperar el estado. |
| A03 · Visual | Capturas privadas reproducibles a 320, 390, 768 y 1280 px, más 350/351 y 780/781. Cruzar ES/EN, claro/oscuro/sistema y tres motores. Revisar mapas densos, 80 W, tildes, panel abierto, mensajes y foco. Ninguna acción inaccesible ni choque entre etiquetas, placas, rosa y créditos. Revisar diferencias por motor con fuente y DPR fijados. |
| A04 · Accesibilidad | Ejecutar axe con detalles, errores y diálogos abiertos. Exigir cero infracciones nuevas y clasificar resultados incompletos. Con NVDA/Firefox, VoiceOver/Safari y TalkBack/Chrome, verificar nombres, estado, orden, retorno de foco, teclado, contraste, zoom y alternativa al arrastre. |
| A05 · Exportación | Conservar las 20 combinaciones T1. Añadir 150 DPI, 4∶3, 3∶4, ancho exacto válido, ajuste, márgenes extremos y los dos encuadres. PDF de una página, dimensiones y centrado con tolerancia T1 de 0,002 cm. PNG con píxeles redondeados y pHYs dentro de 0,013 DPI. SVG en cm dentro de 0,001 y geometría visible coincidente. |
| A06 · Impresión y escala | Para las cinco proporciones en Carta y A4 y Colombia inicial, exigir una página con contenido completo y márgenes medidos. Medir con regla a escala 100 %. Proponer como piloto error máximo de 1 mm en una referencia de 100 mm, mínimo provisional de 6 pt en texto auxiliar y objetivo de 8 pt o más en leyendas. Validar mediante fotocopia y lectura humana. |
| A07 · Regresión técnica | Comprobar rueda bloqueada/libre, equivalencia de PNG rápido y normal, escala de Robinson frente a distancia independiente, márgenes, SER/BJN, norte, símbolos y créditos dibujados. Un cambio de huella exige localizar capa y explicar diferencia antes de aceptar otra referencia. |
| A08 · Errores y rendimiento | Probar 60 × 60 cm a 600 DPI, fallo de memoria, datos duplicados, fuera de rango, operación cancelada y carga tardía. Ningún falso éxito, descarga parcial o sustitución del último estado válido. Medir cinco cargas frías y cinco calientes por perfil, transferencia inicial y bajo demanda, latencia, bloqueo y memoria máxima. |
| A09 · Estado | Aplicar estilo global, dos excepciones, mover nombre y título, deshacer y rehacer. Verificar que Ctrl/Cmd+Z dentro del título respete su historial local. Alternar idioma y tema sin alterar códigos territoriales, contenido cartográfico ni colores de impresión. |
| A10 · Validación docente | Observar a docentes y estudiantes preparar los cuatro mapas sin ayuda. Registrar acciones, tiempo, abandonos y selección o descarga errónea. Comparar con v2 mediante las mismas tareas. No aceptar una reducción de clics si aumenta el número de mapas equivocados. |

Para estados visuales equivalentes, los cuatro anchos principales por dos idiomas, tres apariencias y tres motores producen **72 combinaciones** de interfaz. Dentro de «Sistema», comprobar el cambio claro ↔ oscuro en vivo. Reservar pruebas físicas y lector de pantalla para completar el análisis automatizado. Evitar subir capturas o archivos con datos cuya redistribución esté pendiente.

## 13. Decisiones pendientes de Nicolás Rocha

| Decisión | Recomendación para evaluar | Consecuencia |
|---|---|---|
| Alcance de Mudo y configuración inicial | Conservar el inicio rápido de mundo. Separar Mudo, Monocromático y Político. Acordar si mostrar fronteras internas al inicio, qué hacer con títulos escritos y cómo tratar nombres obligatorios. | Determina las cuatro rutas y la prueba A02. |
| Territorio y topónimos | Trasladar al registro de decisiones la elección de tres modos y notas colombianas consignada en la revisión territorial. Precisar modo inicial, alcance por caso, fuentes fechadas, nombres ES/EN y tratamiento de Serranilla, Bajo Nuevo y la opción histórica. | Evita interpretar una anotación documental como aprobación de geometrías específicas. |
| Fuentes y distribución | Resolver permiso o sustitución de CNMH, trazabilidad DANE/ytolosa y OSM, texto de atribución por formato, cita, avisos y exposición del historial. | Condiciona qué datos y archivos podrán distribuirse y si hará falta una historia limpia. |
| Navegación y controles | Validar con usuarios la ubicación de Ríos en Capas, el acceso rápido a PNG y la separación entre bloqueo y encuadre. | Permite medir si el rediseño reduce errores sin ocultar herramientas utilizadas. |
| Legibilidad y papel | Aprobar umbrales tras impresión, comportamiento ante nombres omitidos, banda de créditos y tratamiento del ancho exacto. | Afecta la escala, el área útil y la comparación con v2. |
| Historial y alcance de 3.0 | Acordar límite de historial, tratamiento de importaciones, orden de P1 y qué pilotos P2 justifican tiempo. Mantener Robinson y Origen Nacional hasta decidir un estudio alternativo. | Evita condicionar el núcleo a una nueva proyección, un editor de anotaciones o un PDF vectorial experimental. |
| Validación final | Definir perfil móvil de referencia, presupuesto de carga y pruebas físicas exigibles. Evaluar por separado cada integración y la publicación. | Los resultados de laboratorio no autorizan el lanzamiento. |

## 14. Evidencias, archivos y líneas consultadas

Todas las rutas sin referencia de PR son relativas al [árbol de main analizado](https://github.com/bugene99/educational-map-studio/tree/02676c2596a93e81fac27aeedc7a8e5f7b721766). Los enlaces remotos requieren acceso al repositorio privado. El informe incluye los resultados necesarios para su lectura local.

### 14.1 Documentación y fuentes de contraste

| Ruta | Líneas consultadas de especial interés |
|---|---|
| `AGENTS.md`, `DECISIONES.md`, `PLAN.md`, `README.md` | 1–27, 1–21, 1–33 y 1–21 respectivamente. Conservación funcional, autoría, gobierno, fases y metas. |
| `LICENSE`, `CREDITOS.md`, `THIRD_PARTY_NOTICES.md`, `CONTRIBUTING.md` | 1–2 y 186–188, 1–14, 1–12 y 1–12. Licencia, interacción remota, inventario pendiente y cambios revisables. |
| `docs/audits/AUDITORIA_CODEX_V2.md` | 7–30, 34–69 y 71–87. Línea base histórica, mediciones y archivos de exportación. |
| `docs/audits/REVISION_CLAUDE_V2.md` | 103–174, 200–215 y 342–359. Hallazgos, crítica y sugerencias que se contrastaron con T1. |
| `docs/audits/AUDITORIA_LICENCIAS_2026.md` | 4–21 y 25–49. Fuentes, atribución y distribución. |
| `docs/audits/AUDITORIA_TERRITORIAL.md` | 7–43, 190–210, 248–258 y 267–362, especialmente 335–361. Criterios y ampliación colombiana de #10. |
| `docs/audits/REVISION_CLAUDE_TERRITORIAL.md` | 14–56, 160–221, 305–318, 351–385, 428–462 y 625–636. Casos, discrepancias y decisión recogida en L435 y L628. |
| `docs/audits/ALTERNATIVAS_HIDROGRAFICAS.md` | 7–29, 82–97 y 121–129. Piloto, continuidad, cartografía y pruebas de papel. |
| [Revisión de T1 del PR #15](https://github.com/bugene99/educational-map-studio/blob/9e6d19c57695896fc134391e56d989305f040fff/docs/audits/REVISION_T1_CLAUDE.md) | 16–34, 131–155 y 297–307. Sensibilidad, cobertura y mejoras propuestas. |
| [Arquitectura del PR #16](https://github.com/bugene99/educational-map-studio/blob/48c5e46e87d158ddea9a54f4528036fd12c00914/docs/architecture/ARQUITECTURA_V3.md) e [inventario](https://github.com/bugene99/educational-map-studio/blob/48c5e46e87d158ddea9a54f4528036fd12c00914/docs/architecture/INVENTARIO_DATOS.md) | Descripción del PR, estructura y referencias a L88–96, 178–196, 234–269 de arquitectura y L43, 102, 124 y 151 del inventario. Consulta de alcance, sin dictamen técnico de integración. |
| `MAPCANVAS_BENCHMARK.md`, adjunto local | 15–25 método y límites, 27–48 inventario, 50–78 propuestas, 80–96 restricciones de inferencia y pendientes. Los números B de §4 remiten a la tabla del adjunto. |

### 14.2 Código y pruebas

| Archivo | Líneas y uso |
|---|---|
| [index.html](https://github.com/bugene99/educational-map-studio/blob/02676c2596a93e81fac27aeedc7a8e5f7b721766/index.html) | L1–29 estilos, puntos de ruptura y movimiento. L30–44 controles, diálogos, mapa SVG y fuentes. L46–63 estado, zoom, impresión de imagen, serialización y PNG. |
| `index.html` | L64–87 selección, proyección y validación. L90–126 datos embebidos, cambios de proyección y catálogo. L127–157 papel, búsqueda e importaciones. L161–174 grosores. L234–280 contexto y recuadros. |
| `index.html` | L285–343 etiquetas anteriores y pestañas. L347–391 ríos, escala, título y atajo PNG. L393–416 captura y previa. L417–446 escritor PDF. L449–469 variantes y autor. L470–491 etiquetas efectivas, panel contextual y accesos. |
| `tests/README.md`, `tests/BASELINE.md` | 3–37 y 39–77, 3–48 respectivamente. Instalación, referencia, alcance y comparación con la ejecución de §8. |
| `tests/run.sh`, `tests/pytest.ini`, `tests/requirements.txt`, `tests/support.py` | 1–5, 1–5, 1–16 y 10–45. Selección de pruebas, entorno, XFAIL estrictos y descargas. |
| `tests/conftest.py` | 18–66, 75–104, 107–182. Servidor, identidad de HTML, Chromium, aislamiento, errores y axe. |
| `tests/test_interface.py` | 11–118, 121–168, 171–232 y 235–272. Recorridos, búsqueda, variantes, tacto, anchos, teclado y axe. |
| `tests/test_cartography.py` y `tests/svg-baseline.json` | 18–110, 111–140 y prueba de 183–203. PROJ, topología, puntos y huellas del JSON usados por T1. |
| `tests/test_exports.py` | 16–54, 57–110, 113–151 y 157–191. Formatos, unidades, márgenes, previa y paginación. |
| `tests/test_labels.py`, `tests/test_imports.py`, `tests/test_performance.py` | 31–149, 30–97, 27–133 respectivamente. Nombres, importación y perfiles. |
| `docs/audits/evidence/codex-v2/scripts/firefox.py` | 1–62. Inicio de sesión BiDi, viewport, evaluación y previa como referencia del método dirigido de D1. |

Las mediciones D1–D4 son de esta investigación. Los scripts auxiliares, JSON, registros JUnit, capturas y muestras cartográficas quedaron separados del entregable y del repositorio. Se informan pasos, condiciones y resultados en §§6–8 para evitar redistribuir geometrías o datos internos.

## 15. Limitaciones de la investigación

1. El informe representa los SHA y PR consultados al corte. No se ejecutó código de las ramas abiertas. No hubo cambios en el HTML, cartografía, licencia ni pruebas existentes, instalaciones dentro del proyecto, commits, publicaciones, fusiones ni nuevos PR.
2. La suite oficial se ejecutó en Chromium. Firefox y WebKitGTK cubren las pruebas dirigidas, sin una ejecución completa de descargas, impresión ni axe en esos motores. La descarga del WebKit de Playwright devolvió HTTP 403. Se utilizó el motor WebKitGTK de Debian con recursos temporales externos. No acredita Safari en iOS. En Firefox se repitió el arranque tras un fallo inicial de aislamiento del proceso.
3. No se usaron teléfono o tableta físicos, lector de pantalla, teclado virtual, impresora ni fotocopiadora. Las pruebas automatizadas de papel miden archivos y paginación. No se realizó un estudio con docentes o estudiantes. Los recuentos de interacción son propuestas que deben validarse.
4. La interfaz en inglés y los tres modos de apariencia no existen en esta revisión. Solo se pudieron contrastar preferencias del navegador y la interfaz española disponible. No se completaron las 72 combinaciones futuras, pruebas exhaustivas de espaciado, contraste de todas las tintas ni ampliación de texto al 200 %.
5. Las mediciones de rendimiento son frías y en un equipo compartido. La memoria JS tras recolección no representa memoria total, GPU ni máximos durante exportación. No se ejecutaron medidas calientes específicas ni se validó el límite de cada dispositivo.
6. No se certifican derechos, historial completo, soberanía, posición diplomática vigente, fidelidad exhaustiva de las geometrías ni autorización de publicación. Las auditorías documentales mantienen alcance propio. Los puntos de prueba solo describen el comportamiento observado.
7. Para Map Canvas se dispuso del informe del director. No se recibieron los JSON originales ni archivos descargados, ni se hicieron pruebas independientes de ese servicio. Las opciones observadas se utilizaron como referencia funcional con las reservas de §3.

**Conclusión.** El primer criterio de éxito para 3.0 es que un docente pueda elegir el territorio, ocultar las respuestas sin perder islas ni avisos y obtener una hoja legible con el encuadre previsto. Las herramientas adicionales tienen valor cuando preservan ese recorrido.
