# Regresión de Educational Map Studio · T1

El arnés ejecuta la aplicación real en Chromium headless. Pytest aísla y clasifica los casos. Playwright acciona los controles, comprueba el DOM y descarga las exportaciones. La aplicación se sirve en un puerto efímero de loopback bajo `/educational-map-studio/`. El servidor, los navegadores y sus contextos se cierran al finalizar. Las salidas que pueden contener cartografía se crean en un directorio temporal externo al checkout y se eliminan al terminar.

El punto de partida es el [Issue #5](https://github.com/bugene99/educational-map-studio/issues/5), la [auditoría de Codex](../docs/audits/AUDITORIA_CODEX_V2.md) y la [revisión de Claude](../docs/audits/REVISION_CLAUDE_V2.md). Las funciones del servidor, la navegación, las exportaciones y los perfiles CDP se adaptaron de las [evidencias de Codex](../docs/audits/evidence/codex-v2/README.md). La matriz de impresión, los puntos territoriales, los tamaños en pt y la topología se adaptaron de las [evidencias de Claude](../docs/audits/evidence/claude-v2/README.md). Los scripts y archivos originales de esas auditorías se conservan.

## Instalar

Desde la raíz del repositorio, con Python 3.12, npm y las bibliotecas del sistema que requiere Chromium:

```sh
python3.12 -m venv /tmp/ems-test-venv
. /tmp/ems-test-venv/bin/activate
python -m pip install -r tests/requirements.txt
npm install --prefix "$VIRTUAL_ENV" --no-audit --no-fund --save-exact axe-core@4.10.3
python -m playwright install chromium
```

Playwright fija la revisión del Chromium distribuido con su paquete. También se puede usar un ejecutable ya instalado con `export EMS_CHROMIUM=/ruta/a/chromium`. La línea base se verificó con **Chromium 156.0.8078.79** en `/usr/bin/chromium`. Usa esa versión para reproducir las huellas exactas. Si axe-core se instaló en otra ruta, define `EMS_AXE_PATH` con la ubicación de `axe.min.js`. Un paquete axe ausente o de otra versión falla cuando se prueba accesibilidad.

Las versiones de Python y de sus paquetes de prueba se documentan en [resultados de línea base](BASELINE.md) y [requirements.txt](requirements.txt). Las herramientas se instalan localmente para el arnés. Playwright y pyproj se distribuyen bajo Apache-2.0 y MIT, respectivamente. PyMuPDF se usa bajo AGPL y axe-core bajo MPL-2.0. No se añaden paquetes a la aplicación ni se copian sus distribuciones al repo.

## Ejecutar

```sh
./tests/run.sh
```

Para verificar que se está ejecutando el **HTML original** de v2.0, añade `--baseline-v2`. Esa opción comprueba el SHA-256 antes de abrir el navegador. En revisiones de desarrollo se omite la opción para probar el checkout actual contra los mismos contratos. Puedes pasar opciones de pytest como `-k svg_reference` o `--junitxml=/tmp/ems.xml`.

Ejecuta rendimiento por separado, sin otras cargas concurrentes:

```sh
./tests/run.sh --baseline-v2 -m performance -s
```

El perfil usa cinco cargas frías por escenario con Chromium nuevo y caché desactivada. Registra mínimo, mediana y máximo de los bytes iniciales y los del cambio a Colombia, DCL, primera acción comprobada, cambio de región, heap JS tras GC y tiempos de descarga de PNG/PDF de 300 DPI. Incluye CPU ×1, CPU ×4 y viewport de 390 × 844 con CPU ×4, 10/5 Mbit/s y 80 ms por CDP. El límite de transferencia de **13.000.000 bytes** protege la referencia de v2.0 con margen. Para la importación sintética de unos 20 MB se usa un límite amplio de **10 s** entre fotogramas como detector de deterioro grave. Son presupuestos de prueba de esta línea base. El objetivo futuro de 3 MB y los tiempos objetivo de producto no se usan como condición de paso de T1.

## Cobertura y resultados esperados

| Grupo de la revisión | Aserción o evidencia mantenida |
| --- | --- |
| Inventario funcional y consola | Estado inicial y firma, cinco ámbitos geográficos, búsqueda, estilos, capas, catálogo y variantes de ríos, zoom mediante botones, arrastre con ratón y toque, centrado, vista ampliada y diálogos. Se registran errores JS, errores de consola e intentos de red a terceros en los recorridos. |
| Referencia cartográfica | Tamaño y SHA-256 de la salida de `svgBlob` en 20 estados, incluidos continentes, países, Colombia, departamentos, variantes territoriales y estilos. Hash del SVG en lugar de capturas con datos sin permiso confirmado. |
| Proyecciones | PROJ como referencia de Robinson con meridiano 10° E y EPSG:9377. Se incluyen polos, corte e interpolación. El ángulo de la rosa y la escala visible ejercitan la inversa y sus consumidores. |
| Exportaciones | 20 casos de Carta, Oficio, Legal, A4 y personalizado, en ambas orientaciones a 300/600 DPI. Se activan los tres botones de exportación y se verifican página, medidas, imagen, centrado, márgenes, dimensiones en píxeles, pHYs, `viewBox` y rutas SVG. La vista previa y los encuadres íntegro y manual tienen casos independientes. |
| Impresión nativa | Carta y A4 con cinco proporciones, más configuración predeterminada de Colombia. Se comprueban página única, papel y contenido visible de la salida de Chromium. |
| Texto impreso y superposiciones | Conversión de SVG a puntos, medida de placas, ausencia de solape entre las cajas de rótulos departamentales y control de título largo. El mínimo de 6 pt es provisional y se usa para documentar H-10. |
| Importación | GeoJSON sintético, líneas, polígonos de agua y ríos anchos, capa departamental válida, valores fuera de rango, datos duplicados, tipo incorrecto y conservación de la última capa válida. La prueba de rendimiento mide el archivo grande. |
| Puntos territoriales | Controles de pertenencia de la vista de facto observada en el blob de v2.0. Son una referencia de regresión geométrica. El tratamiento jurídico y la versión por defecto requieren aprobación separada. |
| Topología e islas | 33 geometrías válidas, unión sin huecos internos, diferencia de área y umbral de solape de 0,01 km², y cuatro puntos de control insulares. |
| Accesibilidad y adaptación | Ocho anchuras, navegación por teclado, foco al cerrar el diálogo, acceso a PNG en el ancho mínimo y reglas A/AA de axe en pestañas y vista previa móvil. La prueba automática cubre una parte de WCAG. |

### Cómo interpretar los fallos

- **PASS** indica que se verificó un contrato de la referencia.
- **XFAIL** identifica un síntoma comprobado de v2.0. Cada marca es estricta y se limita a la excepción `KnownBaselineFailure`, que la prueba solo emite al reconocer ese síntoma. Un timeout, un error de consola o un resultado inesperado siguen siendo fallos.
- **XPASS** falla la ejecución. Al corregir un defecto, elimina su marca y conserva la aserción del resultado esperado.

Casos marcados: H-04 (paginación nativa), H-08 (rango y duplicación), H-10 (legibilidad impresa), H-11 (capitalización y etiquetas ambiguas), H-16 (búsqueda sin resultados), H-19 (título extremo) y los dos puntos insulares ausentes del contorno de v2.0 (revisión §7.2.8). El resto de hallazgos de arquitectura, fuentes y licencia siguen en las auditorías.

### Revisar un cambio de huellas

Un cambio de huella señala una diferencia en el SVG exportado. Investiga el estado afectado y contrasta las salidas en privado. Para un cambio deliberado y aprobado, genera las huellas candidatas fuera del repo y revisa su diff antes de sustituir el JSON:

```sh
./tests/run.sh -k test_serialized_svg_reference --record-svg /tmp/ems-svg-candidate.json
diff -u tests/svg-baseline.json /tmp/ems-svg-candidate.json
```

El registro contiene únicamente bytes y SHA-256 por estado. No uses la regeneración para convertir una diferencia inexplicada en una referencia aprobada. Para PNG y PDF se comparan propiedades semánticas, ya que fecha, codificación u otros metadatos pueden variar.

## Limitaciones

El arnés actual usa Chromium. Firefox, WebKit, dispositivos físicos, impresión en papel y lector de pantalla requieren pruebas separadas. La topología comprueba el conjunto embebido y los puntos insulares comprueban cobertura en coordenadas concretas. Los resultados no certifican la fecha, procedencia, licencia ni exactitud limítrofe de la fuente. La equivalencia de Hausdorff a escala impresa será necesaria al cambiar o simplificar geometrías. El heap de JS no representa memoria residente total, memoria GPU ni picos de 600 DPI. La simulación de red no reproduce un dispositivo físico.

Consulta las dos ejecuciones de referencia en [BASELINE.md](BASELINE.md).
