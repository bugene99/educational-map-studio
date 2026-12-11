# Alternativas hidrográficas para Colombia

**Educational Map Studio 3.0 · Investigación del 11 de diciembre de 2026 · [Tarea #13](https://github.com/bugene99/educational-map-studio/issues/13)**

Base de análisis de v2.0 en `main`, commit `d53d477`. Propuesta para revisión de Nicolás. Solo documentación.

## Recomendación

**Probar OpenStreetMap (OSM) como fuente principal de los ríos de Colombia.** Permite distribuir una base adaptada bajo ODbL 1.0 y representar por separado el eje, la superficie de agua y los nombres. Su ventaja para la escuela es poder destacar un río por nombre y seguirlo al cambiar de escala. **Falta demostrarlo con un corte nacional**. Empezaría con el sistema Magdalena–Cauca–Bogotá, que permite probar dos confluencias y los dos modos de dibujo.

- **Mundo y contexto continental.** Usar Natural Earth por su generalización y dominio público. En la capa a 1:10 millones se localizaron cinco de los seis nombres prioritarios. Falta Bogotá. No confiarle por sí sola el catálogo colombiano.
- **Contraste y detalle.** Usar WaterwayMap para buscar errores de OSM. Evaluar IGAC para superficies y drenajes, IDECA para el Bogotá, IDEAM para cuencas y SWORD para grandes cauces y brazos. Reservar HydroRIVERS para estudiar conectividad si sus términos lo permiten. No importar correcciones de fuentes con derechos pendientes.
- **Si OSM no supera la prueba**, evaluar con prioridad la base 1:100.000 del IGAC tras acreditar sus permisos y resolver los ejes en drenajes dobles. Si persisten dudas de licencia o de continuidad, mantener pendiente la sustitución.

**La publicación sigue bloqueada.** La [auditoría de licencias](AUDITORIA_LICENCIAS_2026.md) identifica la [capa 2 del Centro Nacional de Memoria Histórica (CNMH)](https://serviciosgiscnmh.centrodememoriahistorica.gov.co/agccnmh/rest/services/DCMH/Desplazamientoforzado/FeatureServer/2) como poligonal, WKID 4686. La consulta GeoJSON no acredita derechos para adaptar, almacenar, redistribuir o exportar. Tampoco se ha reconstruido toda la cadena desde ese servicio hasta v2.0. Un reemplazo futuro dejaría intactas las copias históricas de Git.

## Qué hay que conservar

**Medido** indica una lectura o un cálculo de esta investigación, limitado al archivo citado. **Documentado** identifica lo que declara un productor o una auditoría previa. **Indirecto** indica una fuente secundaria, incluso si pudimos medir su copia. **Pendiente** expresa una incógnita. Las recomendaciones, la facilidad de integración y la calidad esperada en papel son valoraciones técnicas.

| Evidencia | Consecuencia para la sustitución |
|---|---|
| **Medido** en [index.html](../../index.html), líneas 107–126 y 347–361. Tanto `catalogRows` como `localCatalog` contienen 40 entradas y 47 trazados atribuidos al CNMH. Bogotá se añade aparte, con cuatro líneas de WaterwayMap/OSM. | Mantener las 41 opciones identificables, la búsqueda, la selección individual, el resaltado y la vista conjunta. Distinguir río, tramo y brazo. Verificar también la entrada separada del brazo de Murindó. |
| **Medido**. `riverLines` sustituye nueve entradas en «Escolar». Las otras **31 entradas y 33 trazados** conservan su geometría de origen. En «Detallada» vuelven las 40 entradas originales, además del Bogotá. | Cambiar solo el modo detallado dejaría datos del CNMH en el escolar. Rehacer el catálogo desde fuentes autorizadas, comprobar ambos modos y retirar las dependencias de los dos juegos de coordenadas en una tarea posterior. |
| **Documentado** en la [auditoría de Codex](AUDITORIA_CODEX_V2.md) y la [revisión de Claude](REVISION_CLAUDE_V2.md), H-02, H-03, H-08, H-13 y H-14. HTML de 36.099.407 B, 12.482.453 B con gzip. Cada catálogo ocupa unos 5,45 MB sin comprimir. Faltan créditos visibles en las exportaciones y el SVG puede incluir datos fuera del encuadre. | Validar coordenadas al importar. Medir por separado carga inicial, selección de Colombia y exportación. Recortar efectivamente la salida y revisar su contenido, incluidos elementos ocultos. |

El [plan](../../PLAN.md) propone hasta 3.000.000 B comprimidos **para toda la descarga inicial**. Las [decisiones aprobadas](../../DECISIONES.md), la [licencia](../../LICENSE), los [créditos](../../CREDITOS.md) y los [avisos de terceros](../../THIRD_PARTY_NOTICES.md) separan el código propio AGPL-3.0-only de los datos. En línea con la [auditoría territorial](AUDITORIA_TERRITORIAL.md), mantener separadas la representación física y la política. Un cauce móvil por sí solo no fija una frontera.

## Derechos de uso y redistribución

| Fuente y producto | Evidencia de licencia | Tratamiento propuesto para la base y sus salidas |
|---|---|---|
| [OSM][osm] y [extracto HOT/HDX de Colombia][hot] | **Documentado**. Open Data Commons Open Database License **ODbL 1.0**. El registro de HOT identifica la misma licencia. | Se permite copiar, transformar y redistribuir, también con fines comerciales, bajo las condiciones indicadas abajo. Condicionado a identificar corte, derechos y avisos del paquete real. |
| [WaterwayMap][wwm] | **Documentado**. Datos OSM bajo [ODbL 1.0][odbl]. MIT o Apache-2.0 corresponden al código según la auditoría. | Mismas obligaciones para los datos. Citar también WaterwayMap si se usa. Falta fechar el extracto del Bogotá en v2.0. Comparte el origen OSM. |
| [Natural Earth Vector][ne] | **Documentado**. Dominio público declarado por el proyecto. La auditoría revisó sus [términos](https://www.naturalearthdata.com/about/terms-of-use/). | Admite modificación, distribución de datos, impresión y exportación sin crédito obligatorio. Recomiendo «Made with Natural Earth» y registrar versión. Pendiente identificar la edición integrada en v2.0. |
| HydroRIVERS v1.0 | **Indirecto**. Una [ficha técnica secundaria][hr] y un [análisis de cláusulas][wwf] remiten al acuerdo WWF HydroSHEDS v1, apéndice A de la documentación v1.4. | Describen uso comercial y no comercial con aviso del anexo B, prohibición de distribuir la base por separado y un acuerdo al menos igual de protector para los usuarios finales de derivados (apartados 1.2 y 2.1.2). **Bloqueado** para empaquetar, servir o exportar hasta cotejar el texto original y su aplicabilidad. |
| IGAC, base vectorial nacional 1:100.000 | **Pendiente**. [Referencia de la edición 2022][igac]. Sin licencia exacta acreditada para las capas de agua. | No redistribuir ni derivar datos para el sitio. Comprobar términos de la geodatabase, cada capa y sus terceros. Una licencia de otro producto del IGAC no resuelve este caso. |
| IDEAM, zonificación hidrográfica | **Medido en una [copia de terceros][co]**. El XML marca `copyright` en acceso y uso. El archivo se denomina 2013 y el título interno dice 2010. | No consta licencia abierta exacta en esa evidencia. Resolver edición y permisos antes de cualquier reutilización. Una red lineal del IDEAM requeriría una ficha propia. |
| [IDECA, Corriente de Agua y Cuerpo de Agua de Bogotá][ideca] | **Indirecto**. La ficha secundaria indica **CC BY 4.0** para ambas. | Si lo confirman los originales, permite adaptación y redistribución con atribución, enlace de licencia, indicación de cambios y conservación de avisos pertinentes. Bloqueado hasta confirmar titular y versión. |
| [SWOT River Database, SWORD v17c][sword] | **Documentado**. El [script de depósito][zen] especifica `cc-by-4.0`. Falta contrastar el [registro publicado](https://doi.org/10.5281/zenodo.23870877) y las excepciones de los insumos. | Condicionado a esa verificación. Si se confirma [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.es), aplicar los requisitos anteriores y citar a Gearon y colaboradores, versión y DOI. |

### Cómo distribuir mapas con OSM

Según la [ODbL, apartados 4.2–4.7][odbl], el [texto de OSM][osm] y la auditoría jurídica del proyecto, el piloto debería tratar el extracto nacional transformado como base derivada. Mantener sus avisos, enlazar la [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) y ofrecer bajo ella la base derivada legible por máquina o todas las alteraciones o el método completo para reproducirlas, incluidos los contenidos adicionales. El acceso en línea debe ser gratuito. La obligación puede activarse al usar públicamente un mapa producido desde esa base.

Un PNG o PDF cartográfico suele ser una obra producida (*Produced Work*). Incluir un pie legible en interfaz, papel y archivos autónomos, por ejemplo **© OpenStreetMap contributors · ODbL 1.0 · https://www.openstreetmap.org/copyright**. En SVG añadir texto visible además de metadatos. Evaluar si permite recuperar datos sustanciales y aplicar entonces las obligaciones de base correspondientes. No presumir que cuatro trazados quedan exentos.

Mantener capas independientes, con origen y licencia por capa. Copiar nombres, ajustar vértices o fusionar redes puede crear una base derivada aunque se guarde en otro archivo. Revisar compatibilidad antes de hacerlo y evitar imponer condiciones adicionales a los datos abiertos.

## Comparación técnica

### Cobertura, precisión, nombres y continuidad

Una escala nominal, el espaciado de los nodos y el número de decimales describen propiedades distintas. **No se midió la exactitud posicional absoluta** contra un levantamiento de referencia. Las distancias entre capas miden discrepancias, sin identificar cuál es correcta.

| Producto | Cobertura de Colombia y detalle | Nombres, cauces y afluentes |
|---|---|---|
| OSM / HOT | [Ficha nacional][hot] de ríos, quebradas, canales y cuerpos de agua. Sin escala uniforme. La propia ficha advierte posibles vacíos en áreas remotas. | Investigar `waterway=river` y `waterway=stream`, polígonos `natural=water` con `water=river`, `name`, `name:es`, `name:en`, `alt_name` y relaciones. Comprobar qué retiene el extracto. Un nombre repetido no identifica el curso ni asegura un nodo compartido. |
| WaterwayMap | Procesa OSM mundial. Hereda su detalle. En v2.0 solo se comprobó la aportación específica del Bogotá. | El [proyecto][wwm] detecta bucles y terminales. Revisar falsos positivos en bifurcaciones, humedales y embalses. |
| Natural Earth | Ejes generalizados a 1:110, 1:50 y 1:10 millones. Ventana de Colombia y países vecinos medida abajo. | `name`, variantes y campos de jerarquía según capa. Faltan cauces menores y hay discontinuidades. Un eje de lago tampoco representa las orillas de un río ancho. |
| HydroRIVERS | [Descripción indirecta][hr] de la red mundial y [paquete sudamericano][qgis]. Malla de origen de 15″, unos 460 m en el ecuador. Umbral de 10 km² aguas arriba **o** caudal medio modelado de 0,1 m³/s. | El esquema descrito carece de nombres de ríos. `HYRIV_ID`, `NEXT_DOWN`, `MAIN_RIV` y `ORD_STRA` permiten seguir y jerarquizar afluentes. Una sola salida por tramo limita la representación de deltas y brazos. |
| IGAC | [Base nacional][igac] 1:100.000. En un [recorte regional][co] en MAGNA-SIRGAS / Origen-Nacional, se midieron 15.342 líneas de drenaje sencillo y 61 polígonos de drenaje doble. | `NOMBRE_GEO` no vacío en 2.142 líneas (14 %) y 57 polígonos (93 %). Son proporciones de la muestra. Para seguir una corriente ancha hay que localizar o construir su eje y validar la unión de los tributarios. |
| IDEAM | [Zonificación][co] 1:500.000 en MAGNA-SIRGAS. Se midieron 316 polígonos, cinco áreas y campos de zona y subzona. | Los seis nombres aparecen en `NOM_AH`, `NOM_ZH` o `NOM_SZH`, solos o en denominaciones compuestas. Permite contrastar cuencas. Los polígonos no muestran el recorrido, el orden ni las conexiones de los cauces. Red lineal nacional pendiente de identificar. |
| IDECA | [Muestras locales][ideca] de la cuenca del Bogotá y alrededores en EPSG:4686. Escala sin confirmar. Se contaron 13.280 líneas y 692 superficies. | Hay un registro `NOMBRE = Río Bogotá` en cada capa. También 401 líneas `Drenaje R. Bogotá`. Buscar por subcadena confundiría drenajes con el cauce principal. Verificar continuidad en embalses y pasos viales. |
| SWORD | [Producto mundial][sword] con región sudamericana. Orientado a ríos de anchura ≥30 m, nodos cada 200 m y tramos de 10 km aproximadamente. Sin prueba específica en Colombia. | [Campos][swvar] de nombre local e inglés, conectividad y brazo principal. Las [notas de v17c][swnotes] indican 51,2 % de tramos sin nombre a nivel mundial. Los afluentes estrechos pueden faltar. |

### Peso, actualización, integración y papel

Los tamaños corresponden a distintas extensiones y contenidos. Para comparar el coste de descarga se necesitaría un mismo recorte, formato y selección de atributos. La calidad de impresión es una hipótesis para probar a tamaño real.

| Fuente | Formatos y peso | Actualización observada o declarada | Dificultad de integración y utilidad escolar previstas |
|---|---|---|---|
| OSM / HOT | PBF para procesar OSM. [Metadatos HOT][hot] del 02-12-2026, ZIP de Colombia con agua de todo tipo, GeoJSON 80.371.034 B, SHP 108.562.134 B, GeoPackage 112.155.279 B. También KML, GeoParquet y PMTiles. | OSM admite edición continua. La ficha de HOT declara 30 días entre cortes. Confirmar la fecha del archivo recibido. | Media-alta. Filtrar, reconstruir relaciones e indexar por cuenca. Buen potencial para seleccionar y rotular. La red completa saturaría una hoja nacional. |
| WaterwayMap | Diagnósticos GeoJSON y CSV [documentados][wwm]. `bogotaGeometry` en v2.0 es un MultiLineString de 125.610 B, 38.472 B con gzip sobre el literal original. | Depende de regeneraciones de OSM. Cadencia y fecha del río integrado pendientes. | Media como control de calidad. Un solo río puede requerir simplificación. No sustituye superficies. |
| Natural Earth | SHP y [GeoJSON][nefiles]. El GeoJSON mundial de ejes a 1:10 millones ocupa 7.307.743 B. Con gzip se midieron 2.271.678 B a 1:10 M, 267.486 B a 1:50 M y 15.434 B a 1:110 M. | Versiones numeradas, sin periodicidad garantizada. Paquete v5.1.2, capa 5.0.0. | Baja. Buena legibilidad general. Perdería cursos y formas si se ampliara a nivel local. |
| HydroRIVERS | [SHP y geodatabase][qgis]. [Referencia secundaria][hr] de 618.394.759 B para el ZIP de la geodatabase **mundial**. Peso nacional pendiente. | v1.0, documentación de 2019. Sin ciclo regular confirmado. | Alta. Jerarquía útil para elegir afluentes. Exige rotulación externa y revisión de las desembocaduras. |
| IGAC | Geodatabase nacional completa de unos 665 MB comprimidos [según el tutorial][igac]. ZIP de SHP medidos del recorte, 16.033.348 B de líneas y 1.312.935 B de polígonos. | Edición de referencia 2022. Vigencia por zona y frecuencia pendientes. | Alta. Prometedora para departamentos, islas y orillas. Reducir la densidad al imprimir Colombia. |
| IDEAM | SHP de zonificación y documentos en un ZIP medido de 11.450.581 B. | XML con `asNeeded`, según necesidad. Discrepancia 2010/2013 pendiente. | Baja para cuencas temáticas. Inadecuada como eje o superficie fluvial. |
| IDECA | SHP en RAR medidos, drenajes 13.280.295 B y cuerpos de agua 3.394.735 B. | La [ficha secundaria][ideca] indica 30-06-2021. El sufijo 20240601 del archivo no prueba actualización. Frecuencia pendiente. | Media. Ofrece una comparación local de eje y orilla. Seleccionar quebradas relevantes y distinguir canales artificiales. |
| SWORD | NetCDF, GeoPackage, SHP, GeoParquet y DuckDB. [Volumen mundial][swnotes] de 248.673 tramos y 11.112.454 nodos. Bytes del paquete sudamericano pendientes. | Versiones 17, 17b y 17c. Compilación 0.0.15 de noviembre de 2026. Sin intervalo fijo verificado. | Alta. Útil para cotejar brazos y anchura de grandes ríos. Para un mapa escolar hacen falta selección y nombres revisados. |

## Prueba de los seis ríos

Se cruzaron los nombres con la capa mundial `rivers_lake_centerlines` de Natural Earth en una ventana regional que incluye países vecinos. Los valores son **partes lineales tras el recorte**. La raya indica que no se encontró ese nombre en el campo principal. La coincidencia no acredita cobertura de nacimiento a desembocadura. En la última columna, las acciones en infinitivo son pruebas propuestas para el próximo extracto.

| Río | 1:110 M | 1:50 M | 1:10 M | Hallazgo medido y control pendiente |
|---|---:|---:|---:|---|
| Magdalena | — | 2 | 2 | A 1:10 M hay **144 m** entre sus dos partes. El recorte atribuido al IGAC contiene «Río Magdalena» y «Río Magdalena (Brazo de Mompós)». Seguir el curso hasta Bocas de Ceniza y comprobar brazos y uniones con Cauca y Bogotá. |
| Cauca | — | — | 1 | Queda a **154 m** del Magdalena a 1:10 M. En una [muestra local con identificadores OSM][cali], siete registros «Río Cauca» forman una línea al unirlos en Cali. Verificar Nechí y la conexión por el brazo de Loba, sin unir al punto más cercano por defecto. |
| Bogotá | — | — | — | Los cuatro trazados de v2.0 suman 5.767 vértices. La separación mínima al Magdalena 1:10 M es **1.502 m**. Con la línea de la copia de IDECA es **1.619 m**. Validar desde Villapinzón hasta la zona de Girardot, incluido el afluente Tunjuelo. |
| Amazonas | 1 | 1 | 1 | La línea 1:10 M pasa por el entorno de Leticia. Conservar ambas márgenes, islas y el sistema de brazos en el tramo fronterizo. Ampliar el contexto hacia Perú y Brasil y comprobar los nombres Amazonas y Solimões por tramo. |
| Orinoco | — | 1 | 1 | A 1:10 M el Meta intersecta el Orinoco sin un vértice idéntico compartido. El nombre Guaviare no apareció en esa ventana. Verificar ambas confluencias y la continuidad binacional con Venezuela. |
| Atrato | — | — | 1 | Un solo eje a 1:10 M no permite identificar por separado el brazo de Murindó. Revisar la unión del río Quito, las bifurcaciones y las bocas en el golfo de Urabá. |

**Consecuencia para la impresión.** La diferencia de 1.502 m equivale aproximadamente a 0,19 mm a 1:8.000.000 y a 1,50 mm a 1:1.000.000. En las propias líneas de v2.0 (`riverLines` y `bogotaGeometry`) se midieron 1.501 m. Cambiar únicamente el Bogotá no garantiza que se vea su unión con el Magdalena. Hay que comprobar ambos en una misma red antes de generalizar.

## Niveles de detalle y prueba de impresión

**Propuesta.** Elegir el detalle por la escala efectiva del encuadre en el papel, también en recuadros y al ampliar. El tamaño de pantalla por sí solo no decide la resolución de salida. Conservar los selectores «Escolar» y «Detallada». Los siguientes ejemplos no son límites aprobados.

| Ejemplo de escala de salida | Contenido que probaría | Riesgo que revisaría |
|---|---|---|
| Mundo, 1:110.000.000 y 1:50.000.000 | Natural Earth de escala próxima, pocos ejes jerarquizados y rótulos espaciados. | En la prueba solo permanece uno de los seis nombres a 1:110 M. Si se pide otro río, ofrecer un encuadre de mayor detalle. |
| Sudamérica, 1:20.000.000 | Natural Earth 1:10 M por región para contexto. Para una cuenca seleccionada, usar la red validada en todo el recorrido visible. | Evitar el doble trazo donde coincidan fondo y selección. |
| Colombia, 1:8.000.000 | Una versión simplificada de la misma red OSM nacional. Conservar los seis prioritarios y permitir destacar cualquier entrada. | Generalizar por tramos entre nodos fijos. No empalmar sin comprobación afluentes locales con ejes continentales. |
| Departamento, 1:1.000.000 y detalle local, 1:200.000 | Cargar por cuenca, preservar meandros, islas y brazos. Activar superficies reales en «Detallada» donde sean legibles. | A 1:1.000.000 un río de 100 m ocupa 0,1 mm. Si se usa un símbolo más ancho, indicarlo en la leyenda. Evitar inventar orillas con un ancho fijo. |

### Ensayo reproducible de simplificación del Bogotá

**Medido fuera de la aplicación.** Se ensayó la tolerancia de 0,1 mm en papel sugerida por la revisión técnica. Para escala 1:N equivale a `N × 0,1 / 1.000` metros. Se conservó el original. Este ensayo mide el cambio introducido por simplificar, sin certificar la exactitud del trazado de entrada.

| Escala de referencia | Tolerancia | Vértices | Bytes gzip del JSON normalizado | Hausdorff discreta frente al original |
|---|---:|---:|---:|---:|
| Original normalizado | 0 m | 5.767 | 38.473 | 0 m |
| 1:200.000 | 20 m | 2.144 | 15.343 | 19,98 m |
| 1:1.000.000 | 100 m | 715 | 5.409 | 99,80 m |
| 1:8.000.000 | 800 m | 121 | 962 | 769,31 m |

**Qué se pierde al simplificar.** Las dos primeras líneas del Bogotá comparten unos 1.609 m en el original. Tras simplificar con 20 m, su solape lineal exacto baja a unos 137 m. Una distancia gráfica pequeña puede ocultar separaciones o dobles trazos. Antes de simplificar hay que resolver duplicados, distinguir bifurcaciones y construir arcos compartidos. Simplificar cada arco una vez, fijar confluencias y volver a medir la red.

### Criterios propuestos para aceptar un futuro piloto

1. **Derechos y trazabilidad.** Conservar los originales y excluir de la distribución cualquier archivo sin autorización. Registrar productor, URL, fecha, versión, hash, aviso, permiso, responsable, sistema de referencia y transformaciones por capa. Revalidar en cada actualización. Sin permiso suficiente, detener esa incorporación.
2. **Cobertura.** Tomar un corte OSM fechado que conserve identificadores, nodos y relaciones. Si el extracto HOT elimina atributos necesarios, procesar PBF regional con margen transfronterizo. Reconstruir por cuenca antes de recortar. Revisar los seis ríos y las 41 opciones con nombres, tildes y variantes ES/EN, con un catálogo reconstruido de forma independiente. Evaluar cada ausencia y documentar homónimos o cambios de nombre.
3. **Continuidad y precisión.** Verificar sentido de flujo, nodos compartidos, componentes, extremos sin salida, confluencias, ciclos y deltas. Exigir cero cortes inexplicados en los seis recorridos y uniones evaluados, antes y después del recorte. Comparar puntos de control contra cartografía independiente fechada. Documentar desplazamiento, percentil 95 y máximo por escala. Separar discrepancias de origen del error de simplificación.
4. **Integración.** Procesar fuera del navegador, validar geometrías y rangos. Probar GeoJSON WGS 84 en orden longitud–latitud, proyección Robinson para el mundo y EPSG:9377 para Colombia. Conservar una fuente maestra y generar paquetes estáticos por región y detalle bajo demanda. Medir bytes gzip, memoria, tiempos en frío y selección. Esperar la carga antes de exportar.
5. **Aula.** Probar Carta y A4 en ambas orientaciones, a color y en grises, a 300/600 DPI. Comparar papel, vista previa, PNG, PDF y SVG. Verificar que se pueda seguir el río resaltado, distinguir afluentes de límites y leer nombres y créditos sin recortes ni solapes. Ensayar como mínimos 6 pt en nombres y 7 pt en créditos. Medir a tamaño final y revisar con docentes.

## Reproducción y límites de la evidencia

- **Base.** Blob de `index.html` `ff903cf5d0a32161b52bd58d0c1fdf76342dcf5b`. Leer los literales después de `const catalogRows=`, `const localCatalog=`, `const riverLines=` y `const bogotaGeometry=` con `json.JSONDecoder().raw_decode`, sin ejecutar el HTML. Comparar claves y sumar las longitudes de `paths`. La [línea base de T1](../../tests/BASELINE.md) identifica el mismo archivo.
- **Natural Earth.** Usar [estos GeoJSON][nefiles] con patrón `ne_{110,50,10}m_rivers_lake_centerlines.geojson`. El paquete es [v5.1.2][ne] y los tres `.VERSION.txt` en los directorios `{110,50,10}m_physical` indican 5.0.0. SHA-256 del GeoJSON 1:10 M, `bb854a900ecbd3b408df46d5e16e3e0f974ba55993f9d8b5c26e855273c0905a`. Recortar al rectángulo de longitudes −80 a −66 y latitudes −5 a 13, en grados. Seleccionar por `name` o `NAME`, ignorar tildes y diferencias entre mayúsculas y minúsculas. Contar partes de longitud positiva. Es una ventana de diagnóstico, sin pretensión de delimitar Colombia. Una ausencia por nombre puede ocultar una geometría sin rotular.
- **Medición.** GDAL/OGR 3.10.3 y comprobación con Shapely 2.1.2 y pyproj 3.7.2. Proyectar las líneas a EPSG:9377 con orden XY. Medir distancia mínima entre geometrías completas en la ventana, sin ajuste de extremos. Comprobar intersección y vértices idénticos por separado. Para Cali se leyeron los siete WKB como datos, sin ejecutar SQL, y se aplicó `line_merge(unary_union(...))`.
- **Ensayo.** En Shapely, aplicar `simplify(t, preserve_topology=True)` al MultiLineString proyectado. Volver a WGS 84, redondear a seis decimales y serializar `type` seguido de `coordinates` sin espacios. Comprimir con `gzip.compress`, nivel 9, `mtime=0`, Python 3.12.14 y zlib 1.3.2. Reproyectar para `hausdorff_distance` y longitud de intersección entre las partes 0 y 1. La versión normalizada invierte el orden de claves del literal original y difiere en un byte comprimido.
- **Muestras.** Leer con OGR los SHP de [R.LTWB][co] (`DrenajeSencilloIGAC100kZE.zip`, `DrenajeDobleIGAC100kZE.zip`, `Zonificacion_Hidrografica_2013.zip`) y [R.HydroBogota][ideca] (`Drenaje_20240601.rar`, `CuerpoAgua_20240601.rar`). Contar los registros con nombre tras quitar espacios y excluir valores vacíos o nulos. Son copias de terceros. Ni sus licencias de código ni sus fechas de archivo acreditan los derechos o la actualidad de las fuentes originales.
- **Regresión en Chromium.** Con `EMS_CHROMIUM=/usr/bin/chromium` se ejecutó `./tests/run.sh --baseline-v2 -q -k 'river_catalog_and_representations or import_line_lake_and_keep_last_valid_layer or import_wide_river_polygon or hydro_import_rejects_out_of_range_longitude'`. Tres pruebas pasaron y se reprodujo el fallo esperado H-08 de longitud inválida. Estas pruebas evalúan la versión 2.0. No se integraron capas ni se hicieron impresiones físicas con las alternativas.

### Acceso y fuentes primarias pendientes

El proxy de este entorno rechazó con **HTTP 403 al establecer el túnel** las consultas a varios portales, incluso al reintentar. Se pudieron leer repositorios de GitHub, sus ficheros y la documentación interna. Se conservan abajo rutas de verificación, sin presentarlas como páginas consultadas con éxito.

- Contrastar la [ficha HOT/HDX](https://data.humdata.org/dataset/hotosm_col_waterways), el [extracto de Geofabrik](https://download.geofabrik.de/south-america/colombia.html) y las [directrices OSMF](https://osmfoundation.org/wiki/Licence/Attribution_Guidelines). No se descargó una red OSM nacional actual ni se comprobó su cobertura río por río.
- Obtener [HydroRIVERS](https://www.hydrosheds.org/products/hydrorivers), su [documentación v1.0](https://data.hydrosheds.org/file/technical-documentation/HydroRIVERS_TechDoc_v10.pdf) y el [acuerdo HydroSHEDS](https://data.hydrosheds.org/file/technical-documentation/HydroSHEDS_TechDoc_v1_4.pdf). Falta verificar la licencia primaria y evaluar los tramos de Colombia. Tampoco se pudo validar el depósito de SWORD en Zenodo.
- Solicitar o localizar las fichas originales de [Colombia en Mapas](https://www.colombiaenmapas.gov.co/), [IGAC](https://geoportal.igac.gov.co/), [IDEAM](https://www.ideam.gov.co/en/capas-geo), [Datos Abiertos Colombia](https://www.datos.gov.co/) e IDECA ([corrientes](https://www.ideca.gov.co/recursos/mapas/corriente-de-agua-bogota-dc) y [superficies](https://www.ideca.gov.co/recursos/mapas/cuerpo-de-agua-bogota-dc)). Conservar las condiciones de cada producto antes de decidir su uso.

La incorporación, la revisión del historial, la aprobación de créditos y la autorización de publicación siguen siendo pasos separados.

[osm]: https://github.com/openstreetmap/openstreetmap-website/blob/19aa5b4f83df10a7495d209adbf131e5a154fbb5/config/locales/en.yml#L2489-L2540
[hot]: https://github.com/OpenGeoMetadata/org.humdata/blob/77a820193f4df6d2bf6fbc2532c6c16851e9ee43/metadata-hdx/hot/col/f18c57e9-84ab-4702-bf17-cf23194cdaf0.json
[wwm]: https://github.com/amandasaurus/waterwaymap.org/blob/f0f91acc5413d4a8ea19612aa03ecc9149e77132/README.md
[odbl]: https://github.com/amandasaurus/waterwaymap.org/blob/f0f91acc5413d4a8ea19612aa03ecc9149e77132/DATA_LICENCE
[ne]: https://github.com/nvkelso/natural-earth-vector/blob/v5.1.2/README.md
[nefiles]: https://github.com/nvkelso/natural-earth-vector/tree/v5.1.2/geojson
[hr]: https://github.com/rec3141/watershed-voting/blob/8a9d3396085f25450ea600f497d1a42fcc5d78e8/docs/research/hydrorivers.md
[wwf]: https://github.com/recastsystems/woof/blob/3ae708d258f74b93729b6ffe513e9c9ed388d5c6/docs/public/HYDRO-WORLD-LICENCES.md#L209-L234
[qgis]: https://github.com/spatialthoughts/qgis-tutorials/blob/b5dfe33113f41206a6078f2f125b880041bb1673/source/docs/3/river_styling_expressions.rst
[igac]: https://github.com/rcfdtools/R.LTWB/blob/a38119a92cdc018d7d3b696acb5b4655cb395bad/activity/GDB100k/Readme.md
[co]: https://github.com/rcfdtools/R.LTWB/blob/a38119a92cdc018d7d3b696acb5b4655cb395bad/file/shp/Readme.md
[ideca]: https://github.com/rcfdtools/R.HydroBogota/blob/ec5ab86a9fb2e40392f6214dfeac7d236cf228cd/file/data/Readme.md
[cali]: https://github.com/Gros26/Cali-Routing/blob/cdc25095bfbc14cc81b6074c8862bc3906c9e1c0/initdb/waterways.sql#L345-L351
[sword]: https://github.com/SWORD-Global/SWORD/blob/3d4c552803b2cf842b6c43053d7ec8c2b0d516f8/README.md
[swnotes]: https://github.com/SWORD-Global/SWORD/blob/3d4c552803b2cf842b6c43053d7ec8c2b0d516f8/docs/v17c_release_notes.md
[swvar]: https://github.com/SWORD-Global/SWORD/blob/3d4c552803b2cf842b6c43053d7ec8c2b0d516f8/docs/v17c_variable_reference.md
[zen]: https://github.com/SWORD-Global/SWORD/blob/3d4c552803b2cf842b6c43053d7ec8c2b0d516f8/scripts/export/upload_zenodo_v17c.py#L94-L106
