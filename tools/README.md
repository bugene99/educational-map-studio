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
| `extraer_datos.py DESTINO` | Extrae cada bloque **sin modificarlo** a `DESTINO/bloques/` y escribe `esqueleto.html` con marcadores `⟦EMS-DATOS:id⟧` y `extraccion.json`. Exige el SHA-256 del HTML vigente, también si se especifica `--html`. La comprobación ocurre antes de escribir el esqueleto o los bloques. | Directorio externo |
| `reconstruir_html.py ORIGEN SALIDA` | Verifica bloques, esqueleto y origen. Escribe la reconstrucción solo si su SHA-256 coincide con el HTML vigente. | HTML externo |
| `validar_equivalencia.py` | Equivalencia cartográfica. En modo **exacto**, compara las huellas por bloque y por entidad (para T3). En modo **con tolerancia**, mide en mm impresos (para T6): atributos, partes significativas (islas, lagos y tramos), Hausdorff y extensión. | Informe; JSON opcional |
| `relaciones_bloques.py` | Duplicados, derivaciones, extensiones y atributos sin uso, calculados con los propios datos. | `docs/architecture/evidencias/relaciones_bloques.json` |
| `evaluar_compresion.py` | Mide gzip y Brotli, la recodificación entera sin pérdida con verificación de ida y vuelta, los escenarios de carga y los niveles de detalle. `--validar-lod` valida el nivel mundial con la tolerancia. | `docs/architecture/evidencias/compresion.json` |

## Cuando cambia `index.html`

El SHA-256 de referencia es fijo y **no se flexibiliza**. Tras cualquier cambio aprobado de `index.html` (por ejemplo, el PR #26) hay que seguir [ACTUALIZACION_REFERENCIA.md](../docs/architecture/ACTUALIZACION_REFERENCIA.md).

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

Usa el `index.html` vigente y las referencias SVG de T1 posteriores al retiro del CNMH. El arnés combina `tests/svg-baseline.json` con las cinco referencias vigentes de `tests/svg-after-cnmh.json` al ejecutarse con sus opciones por defecto. Instala las dependencias y prepara Chromium según [tests/README.md](../tests/README.md).

Desde la raíz, comprueba el SHA-256 del HTML reconstruido antes de seguir con T1.

```sh
sha256sum -c <<'EOF'
c5eebf8aaccaa6d30659544ffbc1b705052fc40838c52a61c4fec01262f96bc3  /tmp/ems-rebuild/index.html
EOF
```

```sh
workdir=$(mktemp -d /tmp/ems-t1.XXXXXXXX)
cp -r tests "$workdir/tests"
cp /tmp/ems-rebuild/index.html "$workdir/index.html"
cd "$workdir"
./tests/run.sh -p no:cacheprovider -k 'svg_reference or topology or control_points'
```

Para ejecutar todo T1 sobre esa misma copia, usa `./tests/run.sh -p no:cacheprovider`. Conserva las referencias versionadas.

## Forma normal y huellas

Dos datos son **geométricamente idénticos** cuando coincide su forma normal:

- Los trazados SVG (`M`, `L`, `Z`) se descomponen en subtrayectos.
- Los números se convierten en decimales exactos normalizados. `1.50` y `1.5` son iguales; `-0` y `0` también.
- Las claves JSON se ordenan.

La huella es el SHA-256 de esa forma serializada. Cambiar la escritura (espacios, ceros finales, orden de claves) **no** cambia la huella. Mover un vértice, reordenar entidades o cambiar un nombre **sí** la cambia.

La huella no sustituye a las huellas SVG de T1. El SVG exportado depende también del formato textual de los números en los atributos `d`. Por eso T3 debe superar ambas comprobaciones.

## Límites

- `validar_equivalencia.py` acota Hausdorff en los dos sentidos. En cada intervalo de longitud ℓ, las distancias de sus extremos dan una cota inferior y su máximo más ℓ/2 da una cota superior, porque la distancia a un conjunto cambia como máximo lo recorrido. Si ambos extremos tienen el mismo segmento como testigo, basta el máximo de sus distancias a ese segmento por convexidad. Se subdividen los intervalos inciertos hasta resolver el umbral o alcanzar la resolución numérica. Solo una cota superior dentro del umbral certifica equivalencia. Un intervalo que cruza el umbral se reporta como no concluyente y no pasa.
- La comparación se realiza por entidad en coordenadas euclidianas de los bloques con la escala indicada. Las pruebas de cobertura, fronteras compartidas y salida proyectada se detallan en ARQUITECTURA_V3.md §8. T1 incluye topología de departamentos.
- `ems_proyecciones.py` reproduce las fórmulas de la aplicación. No se valida contra PROJ: eso lo hace T1.
- La simplificación de `evaluar_compresion.py` es una estimación por anillo. No es el algoritmo propuesto para producción.
