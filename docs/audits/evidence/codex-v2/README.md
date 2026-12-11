# Evidencias de la auditoría independiente de v2.0

Material complementario del [informe original](../../AUDITORIA_CODEX_V2.md) para el [Issue #2](https://github.com/bugene99/educational-map-studio/issues/2) y el [PR #3](https://github.com/bugene99/educational-map-studio/pull/3). Los resultados corresponden al commit `417e1a8a663ba50b129ac26fde991632f4637060` y al blob de `index.html` `ff903cf5d0a32161b52bd58d0c1fdf76342dcf5b`. El informe conserva su SHA-256 original `510b3a335f93348555aefeba759f05e6141fce92d1f88034de0c27420e4409b6`.

## Resultados y scripts

Los JSON registran la ejecución de la auditoría del 11 de diciembre de 2026. En los resultados de Chromium sustituí los catálogos completos de continentes, países y departamentos por su número de entradas. Conservé los conteos y mensajes de las representaciones hidrográficas y omití los fragmentos de trazado SVG del Magdalena en los dos JSON donde aparecían. También retiré el identificador efímero de navegación de Firefox. Las mediciones, los estados de prueba y las observaciones se conservan. Las URL de loopback, los identificadores DOM y los enlaces públicos de referencia forman parte de la evidencia.

| Cobertura | Evidencia registrada | Script |
| --- | --- | --- |
| Chromium, funciones, accesibilidad, tamaños de pantalla y exportaciones | [Resultados](resultados/resultados.json) · [Registro de ejecución](resultados/ejecucion.log) | [auditar.py](scripts/auditar.py) |
| Encuadres, ríos, etiquetas, escala y título largo | [Resultados complementarios](resultados/complementario.json) | [complementar.py](scripts/complementar.py) |
| Tacto y diálogo de exportación a 390 px, acceso a PNG a 320 px | [Interacción y axe](resultados/tactil.json) | [tactil.py](scripts/tactil.py) |
| Transición de contraste de Guardar a 320 px | [Muestras por fotograma](resultados/contraste.json) | [contraste.py](scripts/contraste.py) |
| Firefox ESR, mundo, Colombia, zoom, centrado y vista previa | [Resultados](resultados/firefox.json) | [firefox.py](scripts/firefox.py) |
| Rendimiento y heap de JavaScript, cinco cargas por perfil | [CPU normal y ×4](resultados/rendimiento.json) | [rendimiento.py](scripts/rendimiento.py) |
| Rendimiento a 390 px, CPU ×4 y red simulada | [Tres cargas](resultados/rendimiento-red.json) | [rendimiento-red.py](scripts/rendimiento-red.py) |
| Concordancia de puntos muestreados con PROJ | [Discrepancias](resultados/proyecciones.json) | [proyecciones.py](scripts/proyecciones.py) |
| Validez y solape de departamentos con GDAL/GEOS | [Recuentos](resultados/topologia.json) | [topologia.py](scripts/topologia.py) |

## Capturas disponibles

- [Controles de Capas a 320 px](capturas/capas-320-recorte.png) y [panel Guardar a 320 px](capturas/guardar-320-recorte.png). Son recortes de las capturas de la auditoría. Excluyen el mapa, el pie de autoría y el resto de la pantalla. El estado final de Guardar aparece en el recorte. Los colores durante la transición se pueden consultar en las muestras JSON.
- [Primera página de la impresión nativa](capturas/impresion-navegador-p1.png). La página muestra el marco casi vacío, sin cartografía visible. El JSON de exportación registra que el documento tenía dos páginas.

Las tres imágenes se guardaron sin los metadatos de origen. Se revisaron los scripts, los datos de salida y el contenido visible de los PNG. Las capturas completas con cartografía, los PDF, los SVG, los PNG de exportación y los datos geográficos quedan fuera del PR mientras se verifica la autorización de redistribución descrita en [CRÉDITOS](../../../../CREDITOS.md) y [avisos de terceros](../../../../THIRD_PARTY_NOTICES.md). Algunos enlaces relativos del informe original apuntan a los nombres de los archivos generados en la auditoría. Este índice enlaza las copias disponibles y documenta cómo producir las demás.

## Regeneración en local

Desde la raíz de un checkout autorizado, copia los scripts a un directorio temporal y extrae el HTML de la revisión comprobada. Los resultados nuevos se escriben junto a las copias de los scripts y pueden contener cartografía. Mantén ese directorio fuera del repositorio.

```sh
audit_dir="$(mktemp -d)"
cp docs/audits/evidence/codex-v2/scripts/*.py "$audit_dir/"
git show 417e1a8a663ba50b129ac26fde991632f4637060:index.html > "$audit_dir/index.html"
git hash-object "$audit_dir/index.html"
```

La salida debe coincidir con el blob indicado arriba. El entorno de referencia usó Python 3.12.14, Chromium 156.0.8078.79 en `/usr/bin/chromium`, Playwright 1.62.0, Pillow 13.0.0 y PyMuPDF 1.26.6. Para Firefox se usaron ESR 153.9 y websockets 16.0. Para proyecciones y topología se usaron las dependencias de Python del sistema con pyproj 3.7.1 y GDAL 3.10.3. Los scripts de rendimiento usan Chromium con CDP y un servidor local con gzip nivel 6. Ejecuta esas mediciones sin otras pruebas simultáneas.

Para incluir axe, obtén `axe-core@4.10.3` del registro oficial de npm y extrae `package/axe.min.js` al directorio temporal. Los scripts usan `EMS_AXE_PATH` cuando está definida. `auditar.py` omite axe si el archivo no está disponible. `tactil.py` lo necesita para sus comprobaciones de accesibilidad.

```sh
npm --cache "$audit_dir/npm-cache" pack axe-core@4.10.3 --pack-destination "$audit_dir"
tar -xOf "$audit_dir/axe-core-4.10.3.tgz" package/axe.min.js > "$audit_dir/axe.min.js"
export EMS_AXE_PATH="$audit_dir/axe.min.js"
```

Arranca el [servidor de solo lectura](scripts/servidor.py) en una sesión local. Escucha en `127.0.0.1:3012`.

```sh
python3 "$audit_dir/servidor.py" "$audit_dir/index.html"
```

En otra sesión, usa el mismo valor de `audit_dir` y vuelve a exportar `EMS_AXE_PATH`. Ejecuta las pruebas por separado en el siguiente orden.

```sh
cd "$audit_dir"
export EMS_AXE_PATH="$PWD/axe.min.js"
python3 auditar.py
python3 complementar.py
python3 tactil.py
python3 contraste.py
python3 rendimiento.py
python3 rendimiento-red.py
/usr/bin/python3 proyecciones.py
/usr/bin/python3 topologia.py index.html
python3 rasterizar.py
```

Los scripts de proyecciones y topología requieren que el Python elegido pueda importar `pyproj` y `osgeo`, respectivamente. El script de proyecciones usa los JSON generados por `auditar.py` y `complementar.py`. Para Firefox, inicia una sesión headless en otra terminal, con un perfil nuevo y el servidor WebDriver BiDi local en el puerto 9224.

```sh
firefox-esr --headless --no-remote --profile "$(mktemp -d)" --remote-debugging-port=9224 about:blank
```

Cuando anuncie el listener de BiDi en `127.0.0.1:9224`, ejecuta `python3 firefox.py` desde el directorio temporal de pruebas. Cierra esa instancia de Firefox y el servidor HTTP al terminar.

| Archivos que se regeneran localmente | Cómo producirlos |
| --- | --- |
| `mundo-*.png`, `colombia-*.png`, `territorio-*.png`, `vista-previa.png` | `auditar.py` ejecuta las capturas en Chromium. |
| `colombia-auto.svg`, `colombia-manual.svg`, `a4-horizontal-600.png`, `a4-vertical-300.pdf`, `a4-horizontal-600.pdf`, `personalizado.pdf` | `auditar.py` activa las exportaciones de la aplicación y verifica propiedades de los archivos. |
| `impresion-navegador.pdf`, `impresion-navegador-p1.png`, `impresion-navegador-p2.png`, `a4-vertical-300-p1.png` | `auditar.py` genera el PDF mediante impresión de Chromium y [rasterizar.py](scripts/rasterizar.py) renderiza las páginas. Revisa la imagen antes de compartir cualquier salida de una ejecución nueva. |
| `titulo-desborde.png`, `contraste-guardar-320.png` y los recortes sin mapa | Ejecuta `complementar.py`, `tactil.py` y al final `rasterizar.py`. |
| `firefox-colombia-1440.png`, `firefox-previa-390.png` | `firefox.py` realiza las capturas mediante BiDi en la sesión local. |
| Resultados con las listas, fragmentos e identificador omitidos | Los scripts generan los JSON completos en el directorio local. Revisa su contenido antes de distribuirlos. |

WebKit, un dispositivo físico y la impresión en papel siguen pendientes. El índice documenta la repetición de las pruebas realizadas y los insumos para quienes tengan acceso al checkout.
