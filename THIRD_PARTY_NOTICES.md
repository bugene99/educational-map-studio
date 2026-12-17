# Avisos de terceros / Third-party notices

Estado: inventario preliminar, no aprobación de redistribución. AGPL-3.0-only se aplica al código propio autorizado; no concede derechos sobre materiales de terceros. Ver CREDITOS.md para fuentes pendientes.

## Cartografía de Colombia / Colombia cartography

- Contorno nacional, departamentos y ampliaciones de San Andrés y Providencia. DANE, Marco Geoestadístico Nacional 2025, tomado de [ytolosa/mapas-colombia](https://github.com/ytolosa/mapas-colombia) (variante «real departamental»). Datos bajo [CC BY 4.0](https://github.com/ytolosa/mapas-colombia/blob/b54e57b441fbe1d553441c75af6184e58b5304d2/LICENSE-DATA.md) en el commit comprobado `b54e57b441fbe1d553441c75af6184e58b5304d2`; el código del repositorio es MIT y no cubre los datos. [Condiciones del Geoportal DANE](https://geoportal.dane.gov.co/acerca-del-geoportal/licencia-y-condiciones-de-uso/).
- **Cambios / Changes:** EMS proyecta las geometrías a MAGNA-SIRGAS / Origen Nacional, añade la propiedad `label_point` (puntos de rótulo), deriva el contorno nacional y las ampliaciones insulares a partir de los mismos vértices y redondea las coordenadas proyectadas. Los atributos y las geometrías de origen de los 33 departamentos se conservan.
- **Alcance de la evidencia:** el original aportado coincide con el archivo público de ese commit. No se afirma que ese commit sea el de la descarga original ni que se haya identificado la edición exacta del producto DANE. El contorno nacional y las ampliaciones se respaldan como derivados de los mismos vértices, sin afirmar equivalencia topológica de la unión.
- **En la aplicación:** el crédito, la licencia y el aviso de cambios figuran en «Información cartográfica» y en SVG, PNG, PDF e impresión nativa cuando se dibujan esos datos. El texto de atribución definitivo queda pendiente de aprobación.

## Mapa base / Base map

- Natural Earth 1:10m (tierra, costas, fronteras, lagos, ríos y países). Dominio público; la atribución no es obligatoria y la aplicación la muestra. Edición y capas exactas pendientes de identificar. [Términos de uso](https://www.naturalearthdata.com/about/terms-of-use/).
- Tabla de proyección Robinson, posiciones de rótulos y recuadros: trabajo de EMS (AGPL-3.0-only) o derivado de constantes públicas. El método de cálculo y el origen de los rótulos siguen sin documentar.

## Hidrografía integrada / Bundled hydrography

- Natural Earth 1:10m. Datos de dominio público. [Términos de uso](https://www.naturalearthdata.com/about/terms-of-use/).
- Río Bogotá. Trazado de WaterwayMap con datos © OpenStreetMap contributors, ODbL 1.0. El proyecto proyecta los trazados a Robinson y MAGNA-SIRGAS / Origen Nacional. El original aportado coincide con el literal vigente (SHA-256 `40eea7c23922e103c125ec5ac97bc0a424eae66f03b92934e9d0eb8261b92248`). La fecha y las condiciones del extracto concreto siguen en revisión; no se declara redistribución certificada. La aplicación muestra el crédito solo cuando el trazado se dibuja. [Trazado de origen](https://waterwaymap.org/river/R%C3%ADo%20Bogot%C3%A1%20000277319497/geometry.geojson) · [Atribución](https://www.openstreetmap.org/copyright) · [Licencia de datos de WaterwayMap](https://github.com/amandasaurus/waterwaymap.org/blob/main/DATA_LICENCE).
- Los cauces del CNMH se retiraron de la aplicación por falta de permisos acreditados. Las copias históricas de Git y los archivos exportados requieren un retiro separado. [Decisión oficial](DECISIONES.md) · [Issue #21](https://github.com/bugene99/educational-map-studio/issues/21).

Antes de publicar:
- Identificar conjuntos de datos y versiones exactas, bibliotecas, recursos gráficos, textos y citas.
- Registrar titular, URL, licencia, texto de avisos, permisos de redistribución y compatibilidad con la forma de integración.
- Incorporar los avisos exigidos en interfaz y exportaciones según corresponda; conservar licencias completas cuando se requieran.
- Revisar las copias históricas y documentar su retirada para aprobación.
- No declarar un conjunto de datos verificado hasta contar con evidencia.

Third-party materials retain their own terms. This provisional inventory is not authorization to distribute.
