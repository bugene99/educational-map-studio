"""Biblioteca común de las herramientas de datos de Educational Map Studio (T2).

Solo usa la biblioteca estándar de Python (3.10 o posterior). Lee `index.html`
como texto, sin ejecutarlo, y localiza cada bloque de datos geográficos con un
ancla de texto que debe aparecer exactamente una vez. Las posiciones se expresan
en caracteres del texto decodificado como UTF-8; la reconstrucción se verifica
siempre con el SHA-256 de los bytes.

Ningún resultado de este módulo contiene geometrías: las funciones de medida
devuelven tamaños, recuentos, extensiones y huellas criptográficas.
"""

from __future__ import annotations

import gzip
import hashlib
import json
import re
from dataclasses import dataclass
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "data" / "manifiesto.json"
FINGERPRINTS = ROOT / "tools" / "referencia" / "huellas_v2.json"

# Blob auditado de la versión 2.0 (tests/BASELINE.md).
V2_SHA256 = "9cbd8546eab649c9e40ffb1dba953bacd9ab687ef43c80eeabca0b58758e3a08"
V2_GIT_BLOB = "ff903cf5d0a32161b52bd58d0c1fdf76342dcf5b"

PLACEHOLDER = "⟦EMS-DATOS:{id}⟧"  # ⟦EMS-DATOS:id⟧, ausente del HTML original


@dataclass(frozen=True)
class BlockSpec:
    """Cómo encontrar un bloque. `anchor` precede inmediatamente al valor."""

    id: str
    anchor: str
    kind: str  # "svg-d" (atributo d), "json" (literal JSON) o "template" (plantilla JS `...`)
    key: str | None = None  # clave para huellas por entidad en colecciones

    @property
    def extension(self) -> str:
        return ".json" if self.kind == "json" else ".txt"


def _svg(layer: str) -> BlockSpec:
    return BlockSpec(f"svg.{layer}", f'<g id="{layer}"', "svg-d")


# Orden de aparición en index.html v2.0.
BLOCKS: tuple[BlockSpec, ...] = (
    _svg("landLayer"),
    _svg("borderLayer"),
    _svg("riverLayer"),
    _svg("lakeLayer"),
    _svg("coastLayer"),
    BlockSpec("js.labels", "const map=$('map');const labels=", "json"),
    BlockSpec("js.countries", "const countries=", "json", key="code"),
    BlockSpec("js.projTable", ",projTable=", "json"),
    BlockSpec("js.embeddedDepartments", "const embeddedDepartments=", "json", key="divipola_dep"),
    BlockSpec("js.embeddedNational", "const embeddedNational=", "json"),
    BlockSpec("js.catalogRows", "const catalogRows=", "json", key="name"),
    BlockSpec("js.localContext", "const localContext=", "json", key="*"),
    BlockSpec("js.localCatalog", "const localCatalog=", "json", key="name"),
    BlockSpec("js.bogotaGeometry", "const bogotaGeometry=", "json"),
    BlockSpec("js.COLOMBIA_CONTEXT_PATH", "const COLOMBIA_CONTEXT_PATH=`", "template"),
    BlockSpec("js.SAN_ANDRES_PATH", "const SAN_ANDRES_PATH=`", "template"),
    BlockSpec("js.islandCards", "const islandCards=", "json", key="name"),
    BlockSpec("js.riverLines", "const riverLines=", "json", key="*"),
)
BLOCKS_BY_ID = {b.id: b for b in BLOCKS}


class DataError(Exception):
    """El HTML no tiene la estructura esperada; nunca se ignora en silencio."""


def read_text(path: Path) -> str:
    # newline="" conserva los finales de línea tal cual para reconstruir los mismos bytes.
    with open(path, encoding="utf-8", newline="") as handle:
        return handle.read()


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_text(text: str) -> str:
    return sha256_bytes(text.encode("utf-8"))


def gzip_size(text: str, level: int = 6) -> int:
    return len(gzip.compress(text.encode("utf-8"), compresslevel=level, mtime=0))


def brotli_size(text: str, quality: int = 11) -> int | None:
    try:
        import brotli  # opcional: solo para evaluar compresión
    except ImportError:
        return None
    return len(brotli.compress(text.encode("utf-8"), quality=quality))


_DECODER = json.JSONDecoder()


def locate(text: str, spec: BlockSpec) -> tuple[int, int]:
    """Devuelve (inicio, fin) del valor del bloque. Falla si el ancla no es única."""
    count = text.count(spec.anchor)
    if count != 1:
        raise DataError(f"{spec.id}: el ancla {spec.anchor!r} aparece {count} veces; se esperaba 1")
    pos = text.index(spec.anchor) + len(spec.anchor)
    if spec.kind == "svg-d":
        # <g id="capa" ...><path d="VALOR"/></g>
        match = re.compile(r'[^>]*><path d="').match(text, pos)
        if not match:
            raise DataError(f"{spec.id}: no se encontró <path d=\"...\"> dentro del grupo")
        start = match.end()
        end = text.index('"', start)
    elif spec.kind == "template":
        start = pos
        end = text.index("`", start)
    elif spec.kind == "json":
        start = pos
        try:
            _, end = _DECODER.raw_decode(text, start)
        except json.JSONDecodeError as error:
            raise DataError(f"{spec.id}: el literal no es JSON válido ({error})") from error
    else:  # pragma: no cover - protección ante especificaciones nuevas
        raise DataError(f"{spec.id}: tipo desconocido {spec.kind}")
    if end <= start:
        raise DataError(f"{spec.id}: bloque vacío")
    return start, end


def locate_all(text: str) -> dict[str, tuple[int, int]]:
    spans = {spec.id: locate(text, spec) for spec in BLOCKS}
    ordered = sorted(spans.values())
    for (_, end), (start, _) in zip(ordered, ordered[1:]):
        if start < end:
            raise DataError("Hay bloques superpuestos; revisa las anclas")
    return spans


def line_of(text: str, offset: int) -> int:
    return text.count("\n", 0, offset) + 1


# --- Forma normal geométrica -------------------------------------------------
#
# Dos bloques son geométricamente idénticos si su forma normal coincide, aunque
# cambie la escritura (ceros finales, espacios, orden de claves JSON). Los trazados
# SVG se convierten en listas de subtrayectos; los números, en decimales exactos
# normalizados. La huella es el SHA-256 de la forma normal serializada.

_PATH_RE = re.compile(r"^M[-0-9.,LMZ]+$")
_TOKEN_RE = re.compile(r"[MLZ]|-?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?")


def canonical_number(value) -> str:
    number = Decimal(str(value)) if not isinstance(value, Decimal) else value
    if number.is_zero():
        return "0"
    text = format(number.normalize(), "f")
    return text


def is_path(value) -> bool:
    return isinstance(value, str) and len(value) > 2 and bool(_PATH_RE.match(value))


def parse_path(d: str) -> list[dict]:
    """Analiza un trazado con comandos absolutos M, L y Z (los únicos presentes en v2.0)."""
    if not _PATH_RE.match(d):
        raise DataError("Trazado con comandos distintos de M, L y Z")
    subpaths, current, pending = [], None, []
    for token in _TOKEN_RE.findall(d):
        if token in "ML":
            if pending:
                raise DataError("Coordenada incompleta en el trazado")
            if token == "M":
                current = {"closed": False, "points": []}
                subpaths.append(current)
            elif current is None:
                raise DataError("Trazado que empieza sin M")
        elif token == "Z":
            if current is None or pending:
                raise DataError("Z fuera de lugar")
            current["closed"] = True
        else:
            pending.append(token)
            if len(pending) == 2:
                if current is None:
                    raise DataError("Coordenada antes de M")
                current["points"].append((pending[0], pending[1]))
                pending = []
    if pending:
        raise DataError("Coordenada incompleta al final del trazado")
    return subpaths


def normal_form(value):
    """Forma normal de un valor JSON o de un trazado (números como cadenas exactas)."""
    if isinstance(value, dict):
        return {k: normal_form(v) for k, v in value.items()}
    if isinstance(value, list):
        return [normal_form(v) for v in value]
    if is_path(value):
        return {
            "path": [
                {"z": sp["closed"], "p": [[canonical_number(x), canonical_number(y)] for x, y in sp["points"]]}
                for sp in parse_path(value)
            ]
        }
    if isinstance(value, bool) or value is None or isinstance(value, str):
        return value
    return canonical_number(value)


def fingerprint(value) -> str:
    data = json.dumps(normal_form(value), sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return sha256_text(data)


def block_value(spec: BlockSpec, raw: str):
    """Valor analizable del texto bruto de un bloque (Decimal exacto en JSON)."""
    if spec.kind == "json":
        return json.loads(raw, parse_float=Decimal, parse_int=Decimal)
    return raw


def feature_items(spec: BlockSpec, value) -> list[tuple[str, object]]:
    """Entidades con identificador estable, para localizar diferencias."""
    if spec.key is None:
        return []
    if spec.key == "*":
        return [(str(k), v) for k, v in value.items()]
    if spec.id == "js.embeddedDepartments":
        return [(str(f["properties"][spec.key]), f) for f in value["features"]]
    items = [(str(entry[spec.key]), entry) for entry in value]
    keys = [k for k, _ in items]
    if len(set(keys)) != len(keys):
        raise DataError(f"{spec.id}: la clave {spec.key} no es única")
    return items


# --- Recorrido de coordenadas -----------------------------------------------


def iter_raw_geometries(value):
    """Genera (tipo, [(x, y), ...]) con las coordenadas como cadenas tal como están escritas.

    tipo es "cerrado" o "abierto". En GeoJSON, los anillos de Polygon y MultiPolygon
    son cerrados; LineString y MultiLineString son abiertos. Se omiten los metadatos
    de encuadre y rótulo (bounds, label, anchor, box, label_point).
    """
    def pairs(seq):
        return [(str(x), str(y)) for x, y in seq]

    if isinstance(value, str):
        if is_path(value):
            for sp in parse_path(value):
                yield ("cerrado" if sp["closed"] else "abierto", sp["points"])
        return
    if isinstance(value, dict):
        gtype = value.get("type")
        coords = value.get("coordinates")
        if gtype == "Polygon":
            for ring in coords:
                yield "cerrado", pairs(ring)
            return
        if gtype == "MultiPolygon":
            for poly in coords:
                for ring in poly:
                    yield "cerrado", pairs(ring)
            return
        if gtype == "LineString":
            yield "abierto", pairs(coords)
            return
        if gtype == "MultiLineString" or (gtype is None and coords is not None):
            for line in coords:
                yield "abierto", pairs(line)
            return
        for key, item in value.items():
            if key in ("bounds", "label", "anchor", "box", "label_point"):
                continue
            yield from iter_raw_geometries(item)
        return
    if isinstance(value, list):
        # Listas de líneas [[x, y], ...] (riverLines: nombre -> lista de líneas)
        if (value and isinstance(value[0], list) and value[0] and isinstance(value[0][0], list)
                and value[0][0] and not isinstance(value[0][0][0], list)):
            for line in value:
                yield "abierto", pairs(line)
            return
        for item in value:
            yield from iter_raw_geometries(item)


def iter_geometries(value):
    """Como iter_raw_geometries, con coordenadas float."""
    for kind, pts in iter_raw_geometries(value):
        yield kind, [(float(x), float(y)) for x, y in pts]


def ring_area(points) -> float:
    area = 0.0
    for (x1, y1), (x2, y2) in zip(points, points[1:] + points[:1]):
        area += x1 * y2 - x2 * y1
    return area / 2


def numbers_in(raw: str) -> list[str]:
    return re.findall(r"-?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?", raw)


def decimal_histogram(numbers: list[str]) -> dict[str, int]:
    hist: dict[str, int] = {}
    for n in numbers:
        mantissa = n.split("e")[0].split("E")[0]
        k = len(mantissa.split(".")[1]) if "." in mantissa else 0
        hist[str(k)] = hist.get(str(k), 0) + 1
    return dict(sorted(hist.items(), key=lambda kv: int(kv[0])))


def number_format(numbers: list[str]) -> str:
    """Clasifica la escritura de las coordenadas para saber si una recodificación es reversible."""
    hist = decimal_histogram(numbers)
    keys = [int(k) for k in hist]
    trailing = any(n.endswith("0") and "." in n for n in numbers)
    if len(keys) == 1:
        return f"fijo-{keys[0]}"
    if not trailing:
        return f"minimo-hasta-{max(keys)}"
    return "mixto"


def measure_block(spec: BlockSpec, raw: str, *, with_brotli: bool = False) -> dict:
    value = block_value(spec, raw)
    vertices = rings_closed = rings_open = 0
    xmin = ymin = float("inf")
    xmax = ymax = float("-inf")
    for kind, pts in iter_geometries(value):
        if kind == "cerrado":
            rings_closed += 1
        else:
            rings_open += 1
        vertices += len(pts)
        for x, y in pts:
            xmin, xmax = min(xmin, x), max(xmax, x)
            ymin, ymax = min(ymin, y), max(ymax, y)
    numbers = numbers_in(raw)
    coordinates = [c for _, pts in iter_raw_geometries(value) for pair in pts for c in pair]
    result = {
        "bytes": len(raw.encode("utf-8")),
        "gzip6": gzip_size(raw, 6),
        "gzip9": gzip_size(raw, 9),
        "sha256": sha256_text(raw),
        "huella_geometrica": fingerprint(value),
        "numeros": len(numbers),
        "decimales": decimal_histogram(numbers),
        "escritura": number_format(numbers),
        "escritura_coordenadas": number_format(coordinates) if coordinates else None,
        "vertices": vertices,
        "partes_cerradas": rings_closed,
        "partes_abiertas": rings_open,
        "extension": [round(v, 6) for v in (xmin, ymin, xmax, ymax)] if vertices else None,
    }
    items = feature_items(spec, value)
    if items:
        result["entidades"] = len(items)
    if with_brotli:
        result["brotli11"] = brotli_size(raw)
    return result


def extract_blocks(text: str) -> dict[str, str]:
    return {bid: text[s:e] for bid, (s, e) in locate_all(text).items()}


def skeleton(text: str) -> str:
    """HTML con cada bloque sustituido por un marcador único."""
    marker = PLACEHOLDER.format(id="")[:-1]
    if marker in text:
        raise DataError("El HTML ya contiene el marcador de extracción")
    parts, cursor = [], 0
    for bid, (start, end) in sorted(locate_all(text).items(), key=lambda kv: kv[1][0]):
        parts.append(text[cursor:start])
        parts.append(PLACEHOLDER.format(id=bid))
        cursor = end
    parts.append(text[cursor:])
    return "".join(parts)


def rebuild(skeleton_text: str, blocks: dict[str, str]) -> str:
    result = skeleton_text
    for bid in BLOCKS_BY_ID:
        marker = PLACEHOLDER.format(id=bid)
        if result.count(marker) != 1:
            raise DataError(f"El esqueleto debe contener una vez el marcador de {bid}")
        result = result.replace(marker, blocks[bid])
    if PLACEHOLDER.format(id="")[:-1] in result:
        raise DataError("Quedan marcadores sin sustituir")
    return result


def inside_repository(path: Path) -> bool:
    return path.resolve().is_relative_to(ROOT)


def git_blob_text(blob: str) -> str:
    import subprocess

    data = subprocess.run(
        ["git", "-C", str(ROOT), "cat-file", "-p", blob], check=True, capture_output=True
    ).stdout
    return data.decode("utf-8")
