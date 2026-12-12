# Herramientas de datos · T2

Scripts reproducibles para inventariar, extraer, reconstruir y validar los datos cartográficos de `index.html`. Acompañan a [INVENTARIO_DATOS.md](../docs/architecture/INVENTARIO_DATOS.md) y [ARQUITECTURA_V3.md](../docs/architecture/ARQUITECTURA_V3.md).

- **Requisitos:** Python 3.10 o posterior, solo biblioteca estándar. `pytest` para `tools/tests/`. El paquete opcional `brotli` añade la medida Brotli en `evaluar_compresion.py`.
- **Solo leen `index.html`.** No lo modifican ni ejecutan su JavaScript.
- **Geometrías fuera del repositorio.** `extraer_datos.py` y `reconstruir_html.py` se niegan a escribir dentro del checkout. Sus salidas contienen datos de terceros sin autorización de redistribución (DANE/ytolosa y OSM condicionados; los datos del CNMH ya se retiraron, PR #22). No las incorpores al repositorio ni las publiques.
- **Resultados versionados sin coordenadas.** Solo se guardan tamaños, recuentos, extensiones, distancias y SHA-256.
- **No forman parte del sitio.** Cuando se configure GitHub Pages, excluir `tools/`, `tests/` y `docs/` del artefacto desplegado (AGENTS.md).

## Scripts

| Script | Qué hace | Salida |
| --- | --- | --- |
| `ems_datos.py` | Biblioteca común. Define los 16 bloques y sus anclas de texto únicas. Incluye la forma normal geométrica, las huellas SHA-256, el esqueleto y la reconstrucción. | — |
| `ems_proyecciones.py` | Reimplementa `project` (Robinson por tabla) y `projectCol` (EPSG:9377), y añade la inversa numérica. Sirve para comparar bloques. | — |
| `inventario_datos.py` | Mide cada bloque: línea, bytes, gzip, SHA-256, huella, vértices, partes, extensión y escritura de números. `--actualizar` reescribe las medidas de `data/manifiesto.json` y `tools/referencia/huellas_actuales.json`. `--comprobar` falla si no coinciden con el HTML. | Tabla; JSON opcional |
| `extraer_datos.py DESTINO` | Extrae cada bloque **sin modificarlo** a `DESTINO/bloques/` y escribe `esqueleto.html` con marcadores `⟦EMS-DATOS:id⟧` y `extraccion.json`. Lee solo el `index.html` indicado (`--html`); no admite blobs de Git. | Directorio externo |
| `reconstruir_html.py ORIGEN SALIDA` | Verifica el SHA-256 de cada bloque y del esqueleto, ensambla el HTML y exige el SHA-256 de origen. | HTML externo |
| `validar_equivalencia.py` | Equivalencia cartográfica. En modo **exacto**, compara las huellas por bloque y por entidad (para T3). En modo **con tolerancia**, mide en mm impresos (para T6): atributos, partes significativas (islas, lagos y tramos), Hausdorff y extensión. | Informe; JSON opcional |
| `relaciones_bloques.py` | Duplicados, derivaciones, extensiones y atributos sin uso, calculados con los propios datos. | `docs/architecture/evidencias/relaciones_bloques.json` |
| `evaluar_compresion.py` | Mide gzip y Brotli, la recodificación entera sin pérdida con verificación de ida y vuelta, los escenarios de carga y los niveles de detalle. `--validar-lod` valida el nivel mundial con la tolerancia. | `docs/architecture/evidencias/compresion.json` |

## Uso reproducible

Desde la raíz del repositorio:

```sh
python3 tools/inventario_datos.py --comprobar
```

```sh
python3 tools/extraer_datos.py /tmp/ems-extraccion
```

```sh
python3 tools/reconstruir_html.py /tmp/ems-extraccion /tmp/ems-rebuild/index.html
```

```sh
python3 tools/validar_equivalencia.py --bloques /tmp/ems-extraccion/bloques
```

```sh
python3 -m pytest -q -p no:cacheprovider tools/tests
```

`relaciones_bloques.py` tarda unos 20 s y `inventario_datos.py`, unos 25 s. `evaluar_compresion.py --validar-lod` necesita varios minutos.

### Pruebas T1 sobre el HTML reconstruido

La reconstrucción es idéntica byte a byte. Aun así, para comprobar las huellas SVG en el navegador se sirve una copia externa con la suite T1. Los comandos siguen [tests/README.md](../tests/README.md):

```sh
mkdir -p /tmp/ems-rebuild-checkout && cp -r tests /tmp/ems-rebuild-checkout/
```

```sh
cp /tmp/ems-rebuild/index.html /tmp/ems-rebuild-checkout/index.html
```

```sh
cd /tmp/ems-rebuild-checkout && ./tests/run.sh --baseline-v2 -k "svg_reference or topology or control_points"
```

## Forma normal y huellas

Dos datos son **geométricamente idénticos** cuando coincide su forma normal:

- Los trazados SVG (`M`, `L`, `Z`) se descomponen en subtrayectos.
- Los números se convierten en decimales exactos normalizados. `1.50` y `1.5` son iguales; `-0` y `0` también.
- Las claves JSON se ordenan.

La huella es el SHA-256 de esa forma serializada. Cambiar la escritura (espacios, ceros finales, orden de claves) **no** cambia la huella. Mover un vértice, reordenar entidades o cambiar un nombre **sí** la cambia.

La huella no sustituye a las huellas SVG de T1. El SVG exportado depende también del formato textual de los números en los atributos `d`. Por eso T3 debe superar ambas comprobaciones.

## Límites

- `validar_equivalencia.py` mide la distancia de Hausdorff con un muestreo cada tolerancia/2, así que el error de muestreo es ≤ tolerancia/4. Compara entidad por entidad: no detecta huecos ni solapes **entre** entidades vecinas. Esos casos los cubre `tests/test_cartography.py` para los departamentos. Para países aún falta una prueba de topología (ver ARQUITECTURA_V3.md §8).
- `ems_proyecciones.py` reproduce las fórmulas de la aplicación. No se valida contra PROJ: eso lo hace T1.
- La simplificación de `evaluar_compresion.py` es una estimación por anillo. No es el algoritmo propuesto para producción.
