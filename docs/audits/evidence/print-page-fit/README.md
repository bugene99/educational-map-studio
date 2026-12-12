# Impresión nativa del mapa

Desde el menú de impresión del navegador, la página toma las medidas elegidas en Exportar e imprimir. El mapa usa el encuadre completo, aunque el editor esté ampliado, y recupera el encuadre del editor al cerrar la impresión. La vista previa y las descargas conservan su propio encuadre.

El modo «Ajustar a la hoja» reserva sitio para los créditos. En modo «Ancho exacto» se conserva el ancho seleccionado cuando mapa y créditos caben en la hoja. Si no caben, la impresión muestra un aviso. En el diálogo del navegador, conserva el papel seleccionado y la escala al 100 %.

## Comprobaciones

```sh
./tests/run.sh -k native_print
```

La matriz de impresión usa Playwright con Chromium 156.0.8078.79. Cada PDF se rasterizó con MuPDF y Poppler a 45 DPI. Se comprobaron el tamaño de la hoja, el centrado y las dimensiones del fondo del mapa, la proporción, los márgenes, los títulos, las escalas, los puntos cardinales y los créditos. Las opciones automáticas de orientación y proporción forman parte de la matriz. Las capturas se rasterizaron con Poppler a 1050 px en el lado mayor.

La auditoría local comparó por SHA-256 los 16 bloques cartográficos contra `main` en `ffd44de`. Se usó el arnés de #19 en una copia temporal y las evidencias se generaron con el HTML posterior al retiro del CNMH.

## Resultados

- **270 combinaciones aprobadas**. Cinco papeles (Carta, Oficio, Legal, A4 y personalizado), tres opciones de orientación y seis de proporción, repetidas para mundo, Colombia y Antioquia.
- **Tres casos adicionales aprobados**. Personalizado vertical con ancho exacto de 12,3 cm y margen cero a 390 px, papel compacto horizontal de 8 × 12 cm y leyenda territorial en A4.
- **12 pruebas nativas aprobadas** en la rama. **60 pruebas reutilizadas del PR #19 y 8 comprobaciones finales aprobadas**, incluidas vista normal, vista previa, PNG, PDF directo y las huellas SVG.

## Capturas

| Mundo · A4 horizontal 4:3 | Colombia · Carta horizontal 1:1 | Antioquia · personalizado vertical 3:4 |
| --- | --- | --- |
| [Mapa impreso](mundo-a4.png) | [Mapa impreso](colombia-carta.png) | [Mapa impreso](antioquia-personalizado.png) |

## Límites

La verificación se hizo en PDF. Una impresora física puede imponer márgenes adicionales. Firefox ESR no pudo ejecutar el contenido en el entorno de pruebas y WebKit no estaba disponible.
