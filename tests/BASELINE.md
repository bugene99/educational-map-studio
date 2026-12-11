# Resultados de la línea base v2.0

**Tarea:** [Issue #5](https://github.com/bugene99/educational-map-studio/issues/5). **Base de la rama:** `74be5c56b0b428dd012b72a83bb8e722f2e27d6b` de `main`. **HTML:** blob `ff903cf5d0a32161b52bd58d0c1fdf76342dcf5b`, SHA-256 `9cbd8546eab649c9e40ffb1dba953bacd9ab687ef43c80eeabca0b58758e3a08`.

## Entorno y comandos

11 de diciembre de 2026, Linux x86_64 6.18.64 en Codex Cloud, AMD EPYC 9V74 con cuota de 4 CPU y 32 GiB. Python 3.12.14, pytest 9.0.2, Playwright 1.62.0, Chromium 156.0.8078.79 headless, axe-core 4.10.3, PyMuPDF 1.26.6, Pillow 13.0.0, PROJ 9.5.1 (pyproj 3.7.2) y GEOS 3.13.1 (Shapely 2.1.2).

```sh
export EMS_CHROMIUM=/usr/bin/chromium
./tests/run.sh --baseline-v2 -q
./tests/run.sh --baseline-v2 -m performance -q -s
```

## Dos ejecuciones completas

| Ejecución | Funcionales aprobadas | XFAIL estrictos | Fallos o XPASS | Rendimiento aprobado |
| --- | ---: | ---: | ---: | ---: |
| 1 | 84 | 21 | 0 | 4 |
| 2 | 84 | 21 | 0 | 4 |

Hubo **105 contratos funcionales** y **4 pruebas de rendimiento** en cada ejecución, en dos invocaciones de pytest. La comparación de JUnit por identificador dio los mismos resultados y ningún error de consola detectado en ambos recorridos. La ejecución funcional selecciona 105 casos. La invocación de rendimiento selecciona los 4 restantes.

### Rendimiento medido

Mediana (mín.–máx.) de cinco muestras frías por perfil. Tiempos en milisegundos y heap JS en MiB, tomado tras forzar GC. Las 30 muestras transfirieron **12.482.753 bytes** en la carga inicial y **0 bytes adicionales** al cambiar a Colombia. El presupuesto de la línea base era de 13.000.000 bytes.

| Ejecución y perfil | DCL | Primera acción | Cambio a Colombia | PNG 300 DPI | PDF 300 DPI | Heap JS |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 · escritorio | 827 (768–1.024) | 1.129 (1.009–1.371) | 137 (124–208) | 590 (533–633) | 558 (507–634) | 22,32 (22,31–22,4) |
| 1 · cpu-x4 | 3.905 (3.279–4.289) | 4.114 (3.601–4.560) | 577 (469–827) | 2.275 (2.139–2.529) | 2.412 (2.272–2.836) | 22,4 (22,3–22,48) |
| 1 · movil-10mbps | 11.705 (11.339–11.878) | 11.932 (11.581–12.077) | 450 (435–510) | 2.237 (2.061–2.308) | 2.295 (2.026–2.774) | 22,4 (22,16–22,48) |
| 2 · escritorio | 829 (789–997) | 1.091 (974–1.191) | 152 (138–215) | 583 (544–685) | 513 (502–649) | 22,32 (22,3–22,32) |
| 2 · cpu-x4 | 3.974 (3.613–4.299) | 4.245 (3.814–4.854) | 582 (447–818) | 2.382 (2.203–2.880) | 2.229 (2.074–2.741) | 22,38 (22,21–22,4) |
| 2 · movil-10mbps | 11.821 (11.437–11.940) | 12.046 (11.631–12.182) | 501 (419–556) | 2.435 (2.144–2.551) | 2.434 (2.112–2.958) | 22,55 (22,46–22,55) |

Con un GeoJSON sintético de **19.998.261 bytes**, el máximo intervalo entre fotogramas fue **2.233 ms** y **2.617 ms**, y la importación completa tardó **7.439 ms** y **7.115 ms**, respectivamente. Ambos casos pasan el límite de 10 s de la línea base para el intervalo. H-09 sigue documentado como un bloqueo perceptible.

## Aserciones de especial interés

- Las exportaciones pasaron los 20 cruces de papel, orientación y DPI y las 20 huellas de SVG. El [JSON de huellas](svg-baseline.json) es la evidencia geométrica versionada. Los archivos descargados, los PDF nativos, el HTML auditado y los JUnit completos permanecen fuera del cambio del PR.
- **H-04.** Se reprodujeron dos páginas al imprimir 4:3, 1:1 y 3:4 en Carta y A4, y en la vista inicial de Colombia. **2:1 y 16:9 sí dieron una hoja** en ambos formatos en Chromium 156. El resultado de 16:9 acota la afirmación de la revisión que atribuía el fallo a todas las proporciones distintas de 2:1.
- **H-08.** Se aceptó una línea con longitud fuera de rango bajo la proyección departamental y un conjunto con 33 polígonos idénticos. Las cargas sintéticas válidas, el rechazo de tipos y nombres duplicados y la preservación de la última capa se verificaron por separado.
- **H-10.** Los tres grupos bajo el umbral provisional son los nombres del mundo, las cartelas insulares y la leyenda territorial. La medida es tipográfica, en puntos al imprimir en Carta con el mapa ajustado.
- **H-11, H-16 y H-19.** Cuatro títulos departamentales presentan capitalización incorrecta, y «San Martín» figura dos veces con el mismo nombre. El buscador conserva el mapa sin anunciar que no hay resultados. La placa del título es demasiado estrecha para la entrada de 80 caracteres anchos.
- **Revisión §7.2.8.** Los puntos de control de San Andrés y Providencia están cubiertos. Los puntos de Malpelo y Gorgona quedan fuera del contorno nacional embebido. Son dos casos esperados separados de la prueba de topología de los 33 departamentos. Se comprobó cobertura en esos puntos, sin certificar la presencia o ausencia en todas las capas de datos ni el alcance jurídico de los polígonos.

Los casos de rendimiento y las limitaciones están descritos en el [README](README.md). Los perfiles temporales no equivalen a una medición en dispositivos físicos. La revisión de fuentes y el criterio territorial quedan sujetos a las decisiones del proyecto.
