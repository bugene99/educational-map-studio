# Evidencias de la revisión territorial de Claude

Estas evidencias respaldan el informe [REVISION_CLAUDE_TERRITORIAL.md](../../REVISION_CLAUDE_TERRITORIAL.md) (Issue #11).

## Qué contiene y qué no

- **No contiene geometrías** de `index.html` ni de terceros. Solo atributos:
  - códigos, nombres y continentes;
  - extensiones (*bounds*) en grados del departamento 88;
  - resultados de punto en polígono;
  - atributos descriptivos de Natural Earth.
- **Natural Earth** es de dominio público, pero sus capas no se copian aquí. Se descargan desde `https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/`. El 11-12-2026 el archivo `VERSION` decía `5.2.0-pre`.

## Scripts

| Script | Qué hace | Requisitos |
| --- | --- | --- |
| `scripts/territorial.py` | Ejecuta 77 puntos de control con las funciones `project` e `isPointInFill` de la aplicación. También inventaría continentes y opciones del selector, e inspecciona el panel Israel/Palestina. | `servidor.py` de las evidencias de Codex v2 en `127.0.0.1:3012`; Playwright. Ruta del navegador en `EMS_CHROMIUM`. |
| `scripts/archipielago_dane.py` | Calcula la extensión del departamento 88 y del contorno nacional embebidos. | Igual que el anterior. |
| `scripts/natural_earth_cotejo.py` | Coteja `countries` con Natural Earth 10m (códigos y `NAME_ES`). Calcula las distancias de SER y BJN a las coordenadas publicadas de Serranilla y Bajo Nuevo. | Shapely, pyproj. Uso: `python -I natural_earth_cotejo.py index.html DIR_NE`. |

## Resultados

| Archivo | Contenido |
| --- | --- |
| `resultados/territorial.json` | Puntos de control: coordenadas SVG, entidades que los contienen y, si no hay coincidencia, la entidad cercana por *bounds*. Incluye continentes, opciones de ámbito, selector de país y panel Israel/Palestina. |
| `resultados/natural_earth_cotejo.json` | 258/258 códigos; 0 diferencias de nombre; distancias de SER y BJN. |
| `resultados/natural_earth_atributos.json` | Atributos de las 31 entidades marcadas en Natural Earth 10m y de las 99 áreas de `ne_10m_admin_0_disputed_areas`. Sin geometría. |
| `resultados/inventario_entidades.json` | Código, nombre y continente de las 258 entidades de `countries`. |
| `resultados/archipielago_dane.json` | Extensión del departamento 88 (3 partes) y del contorno nacional. |

## Entorno y límites

- **Entorno:** Chrome for Testing 158.0.8127.88 con Playwright para Python. `index.html` con blob `ff903cf5d0a32161b52bd58d0c1fdf76342dcf5b`.
- **Interpretación de «cercana @0.000»:** en `territorial.json` indica que el punto cae dentro del rectángulo envolvente de esa entidad, no dentro de su polígono. Es solo una pista de diagnóstico.
- **Alcance:** los resultados describen la asignación del SVG de v2.0. No prueban soberanía ni control.
