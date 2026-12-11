# Auditoría de licencias y fuentes cartográficas — 11 de diciembre de 2026

**Proyecto:** Educational Map Studio · Autor: Nicolás Rocha · Código propio: AGPL-3.0-only.  
**Resultado:** **No aprobar publicación todavía.** La licencia del código puede coexistir con licencias de datos, pero faltan derechos acreditados de CNMH, trazabilidad exacta de extractos y créditos de exportación. Informe documental; no certifica contenido íntegro de cada versión histórica de `index.html`.

## Matriz

| Recurso | Fuente / titular | Versión y fecha | Licencia | Modificar | Redistribuir | Relación con AGPL | Crédito | PDF/PNG/SVG | Estado |
|---|---|---|---|---|---|---|---|---|---|
| Natural Earth | Proyecto Natural Earth; Patterson, Kelso y contribuyentes | Dataset citado 1:10m; edición y fecha exactas integradas pendientes | Dominio público según términos del proyecto | Sí | Sí | Puede acompañar código AGPL; no convertirlo en AGPL | No obligatorio, recomendable | Sí | **AUTORIZADO como fuente**, pendiente trazabilidad del extracto |
| OpenStreetMap | Contribuyentes OSM / OpenStreetMap Foundation | ODbL 1.0; fecha de extracto pendiente | ODbL 1.0 | Sí | Sí, con condiciones de base derivada | Datos ODbL separados de AGPL | © OpenStreetMap contributors + openstreetmap.org/copyright | Sí como *Produced Work* usual; SVG recuperable como datos necesita valoración | **CONDICIONADO** |
| WaterwayMap | Amanda McCann, colaboradores; datos OSM | Versión de río Bogotá pendiente | Código MIT o Apache-2.0; datos ODbL | Sí bajo cada licencia | Sí bajo cada licencia | MIT/Apache compatibles para código; base ODbL independiente | OSM obligatorio, WaterwayMap recomendable; aviso de código si se reutiliza | Condicionado por ODbL | **CONDICIONADO** |
| DANE MGN 2025 | DANE | MGN2025; zip/corte/fecha exactos pendientes | Geoportal declara Creative Commons y referencia CC BY 4.0; verificar términos del fichero específico | Admitido según licencia correspondiente | Admitido bajo condiciones de atribución | CC BY 4.0 separado de AGPL | Departamento Administrativo Nacional de Estadística - DANE: www.dane.gov.co | Con atribución y modificaciones documentadas | **CONDICIONADO** |
| ytolosa/mapas-colombia, código | Yachay Julián Tolosa Bello | Repositorio 2026; commit usado pendiente | MIT | Sí | Sí, con aviso MIT | Compatible | Copyright y texto MIT si se copia código | No determina los derechos de datos | **AUTORIZADO como licencia** |
| ytolosa/mapas-colombia, output | Autor de la transformación, base DANE | MGN 2025; commit, variante real/inset y simplificación pendientes | CC BY 4.0 | Sí | Sí | Mantener licencia de datos y AGPL del código separadas | DANE + ytolosa + CC BY 4.0 + indicación de cambios | Sí, con créditos adecuados | **CONDICIONADO** |
| CNMH, ríos | CNMH, Dirección de Construcción de Memoria Histórica | FeatureServer/2; fecha y origen derivado pendientes | No se localizó autorización expresa para redistribución | No acreditado | No acreditado | No verificable | Atribución no reemplaza licencia | No aprobar incorporación sin permiso | **PENDIENTE: bloqueo** |
| Paulo Freire, frase | Paulo Freire | Conferencia 1981, libro 1982 | Obra literaria sin licencia libre encontrada; evaluar cita breve | No relicenciar texto | Cita breve sujeta a reglas de cita | No implica licencia AGPL del texto | Autor, obra y carácter traducido | Cita breve documentada si se inserta | **CONDICIONADO** |

## Hallazgos documentados sobre la implementación

Se revisaron `DECISIONES.md`, `CREDITOS.md`, `THIRD_PARTY_NOTICES.md`, `AGENTS.md`, la auditoría de Codex y la revisión de Claude. El archivo `index.html` de la revisión contiene 36.099.407 bytes y el blob identificado por ambas auditorías es `ff903cf5d0a32161b52bd58d0c1fdf76342dcf5b`. La auditoría jurídica no cotejó byte a byte cada geometría con la fuente original. Ambas auditorías documentan las fuentes indicadas y créditos ausentes de PNG/PDF; el SVG utiliza `<desc>`, insuficiente por sí mismo para garantizar lectura visible. Claude informa materiales cartográficos en el historial y metadatos de autor que deberían revisarse antes de publicar. El repositorio sigue privado.

## Condiciones específicas

1. **Natural Earth:** todos los datos vectoriales y ráster ofrecidos por el sitio se declaran de dominio público, con permiso para modificar, usar y publicar electrónicamente e imprimir. No exige crédito. Registrar nombre de capa, URL de descarga, edición/fecha y hash. Los términos reproducen autorizaciones específicas de ciertas fuentes subyacentes, por lo que una capa externa distinta no debe asumirse incluida. [Términos](https://www.naturalearthdata.com/about/terms-of-use/).
2. **OSM:** datos ODbL 1.0 y obligación de crédito. Base derivada distribuida debe conservar ODbL; en mapas producidos OSMF distingue la obra gráfica de la base de datos. Los resultados PDF, PNG y SVG suelen ser *Produced Works*, pero una exportación diseñada para extraer una parte sustancial puede constituir base derivada. Asegurar acceso a los datos subyacentes o método de reproducción según ODbL. [Copyright](https://www.openstreetmap.org/copyright), [atribución](https://osmfoundation.org/wiki/Licence/Attribution_Guidelines), [Produced Work](https://osmfoundation.org/wiki/Licence/Community_Guidelines/Produced_Work_-_Guideline).
3. **WaterwayMap:** su sitio acredita datos OSM; el repositorio contiene `DATA_LICENCE` ODbL y `CODE_LICENCE-MIT` / `CODE_LICENCE-APACHE`. Estas licencias son de objetos diferentes. Registrar versión y trazado usado para río Bogotá, origen OSM y modificaciones. [Proyecto](https://github.com/amandasaurus/waterwaymap.org), [licencia de datos](https://github.com/amandasaurus/waterwaymap.org/blob/main/DATA_LICENCE), [acerca de](https://waterwaymap.org/about/).
4. **DANE:** el Geoportal declara datos georreferenciados bajo Creative Commons, cita expresamente la atribución de CC BY 4.0 y la fórmula institucional. La confirmación debe hacerse sobre el producto concreto descargado. [Condiciones oficiales](https://geoportal.dane.gov.co/acerca-del-geoportal/licencia-y-condiciones-de-uso/), [MGN2025](https://geoportal.dane.gov.co/mparcgis/rest/services/MGN2025).
5. **ytolosa:** `LICENSE` MIT cubre el pipeline, no los archivos `output/`, que `LICENSE-DATA.md` licencia CC BY 4.0. La variante `inset` desplaza y amplía San Andrés: no usar para cálculos espaciales reales. Documentar cambios del propio proyecto, conservar enlace CC BY y autores. [LICENSE](https://github.com/ytolosa/mapas-colombia/blob/main/LICENSE), [LICENSE-DATA.md](https://github.com/ytolosa/mapas-colombia/blob/main/LICENSE-DATA.md).
6. **CNMH:** servicio ArcGIS [Principales ríos de Colombia](https://serviciosgiscnmh.centrodememoriahistorica.gov.co/agccnmh/rest/services/DCMH/Desplazamientoforzado/FeatureServer/2), capa con copyright CNMH, geometría poligonal WKID 4686 y consulta GeoJSON. **Descarga técnica no equivale a autorización jurídica.** Obtener permiso escrito de adaptación, almacenamiento y redistribución o reemplazar por fuente abierta verificable, como OSM con ODbL o Natural Earth en la escala adecuada. Una geometría poligonal no es la misma que un eje fluvial.
7. **Freire:** fuente original `A leitura do mundo precede a leitura da palavra` presente en [A importância do ato de ler](https://www.gepec.ufscar.br/publicacoes/livros-e-colecoes/paulo-freire/a-importancia-do-ato-de-ler.pdf/@@download/file/A%20importancia%20do%20ato%20de%20ler.pdf), conferencia en Campinas, noviembre 1981; libro de São Paulo, Cortez / Autores Associados, 1982. La frase de interfaz es traducción al español. No tratar la obra como dominio público ni como AGPL. Conservar atribución bibliográfica y evaluar cita breve según jurisdicción.

## Exportación: controles obligatorios antes de lanzamiento

- **PDF:** atribución legible junto al mapa, pie, página de agradecimientos apropiada o referencia equivalente. OSMF exige imprimir `openstreetmap.org/copyright` en medios sin enlace. Indicar también DANE, autor derivado, licencia y modificaciones cuando corresponda.
- **PNG:** incorporar el crédito legible a la imagen o acompañarla de atribución visible en el contexto de uso, según las directrices del titular. Para descargas que circulan por separado, preferir pie visible.
- **SVG:** no depender únicamente de `<desc>`; incluir texto visible de atribución, metadatos y enlaces. Verificar si permite recuperar datos sustanciales OSM y por ello debe tratarse como base derivada.
- No exportar datos CNMH incorporados a una publicación sin acreditar licencia o excepción aplicable. La disponibilidad de consulta no prueba permiso.

## Acciones pendientes para levantar bloqueos

- Identificar capa, fecha, URL, commit, hash, proyección, simplificación y cambios de **cada** extracto incorporado.
- Confirmar licencia específica MGN 2025 y derivación de ytolosa, con aviso de atribución preciso.
- Para CNMH, obtener permisos de la entidad y establecer si el titular original es otra institución, o sustituir por datos de licencia comprobada.
- Probar salidas PDF, PNG y SVG con créditos visibles y el tratamiento de datos OSM.
- Auditar todos los commits históricos y metadatos personales antes de abrir el repositorio.
- Revisar por separado la corrección cartográfica de territorios disputados respecto a `DECISIONES.md`.
- Hacer una auditoría completa de bibliotecas, fuentes tipográficas, iconos y archivos del historial, no cubierta en este informe focalizado.
- **No modificar `index.html`, ni cambiar visibilidad, ni fusionar esta documentación sin autorización de Nicolás.**

## Fuentes internas de comparación

- [Auditoría Codex](https://github.com/bugene99/educational-map-studio/blob/main/docs/audits/AUDITORIA_CODEX_V2.md).
- [Revisión Claude](https://github.com/bugene99/educational-map-studio/blob/main/docs/audits/REVISION_CLAUDE_V2.md).
- [Decisiones](https://github.com/bugene99/educational-map-studio/blob/main/DECISIONES.md).
- [Créditos](https://github.com/bugene99/educational-map-studio/blob/main/CREDITOS.md).
- [Avisos de terceros](https://github.com/bugene99/educational-map-studio/blob/main/THIRD_PARTY_NOTICES.md).

**Dictamen:** compatibilidad conceptual favorable a AGPL-3.0-only **con licencias de datos separadas**; la aprobación de distribución pública queda **retenida** hasta resolver CNMH, trazabilidad completa, atribuciones exportadas e historial.
