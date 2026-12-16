"""Proyecciones de index.html v2.0 reimplementadas en Python para análisis fuera del navegador.

Reproducen `project` (Robinson por tabla) y `projectCol` (EPSG:9377 con la
transformación afín de la aplicación) tal como están escritas en index.html, para
comparar bloques entre sí. No sustituyen la validación con PROJ de la suite T1.
"""

from __future__ import annotations

import math

RAD = math.pi / 180


class Robinson:
    def __init__(self, table):
        self.table = [(float(a), float(b)) for a, b in table]

    def project(self, lon: float, lat: float) -> tuple[float, float]:
        p = abs(lat) * 20
        i = int(math.floor(p))
        t = p - i
        a = self.table[i]
        b = self.table[min(i + 1, len(self.table) - 1)]
        x = a[0] + (b[0] - a[0]) * t
        y = (a[1] + (b[1] - a[1]) * t) * (1 if lat > 0 else -1 if lat < 0 else 0)
        return 1000 + x * ((lon - 10 + 180 + 360) % 360 - 180), 500 - y


def project_col(lon: float, lat: float) -> tuple[float, float]:
    a, f = 6378137, 1 / 298.257222101
    e = f * (2 - f)
    ep = e / (1 - e)
    p, l, k = lat * RAD, (lon + 73) * RAD, 0.9992
    n = a / math.sqrt(1 - e * math.sin(p) ** 2)
    t = math.tan(p) ** 2
    c = ep * math.cos(p) ** 2
    big_a = l * math.cos(p)

    def m(v):
        return a * ((1 - e / 4 - 3 * e**2 / 64 - 5 * e**3 / 256) * v
                    - (3 * e / 8 + 3 * e**2 / 32 + 45 * e**3 / 1024) * math.sin(2 * v)
                    + (15 * e**2 / 256 + 45 * e**3 / 1024) * math.sin(4 * v)
                    - 35 * e**3 / 3072 * math.sin(6 * v))

    x = k * n * (big_a + (1 - t + c) * big_a**3 / 6 + (5 - 18 * t + t * t + 72 * c - 58 * ep) * big_a**5 / 120)
    y = k * (m(p) - m(4 * RAD) + n * math.tan(p) * (big_a * big_a / 2 + (5 - t + 9 * c + 4 * c * c) * big_a**4 / 24
                                                    + (61 - 58 * t + t * t + 600 * c - 330 * ep) * big_a**6 / 720))
    return 550 + x * 0.00005, 480 - y * 0.00005


def unproject_col(x: float, y: float, iterations: int = 8) -> tuple[float, float]:
    """Inversa numérica (Newton) de project_col, válida cerca de Colombia."""
    lon, lat = -73 + (x - 550) / 5.55, 4 + (480 - y) / 5.53
    h = 1e-6
    for _ in range(iterations):
        ax, ay = project_col(lon, lat)
        bx, by = project_col(lon + h, lat)
        cx, cy = project_col(lon, lat + h)
        j00, j01, j10, j11 = (bx - ax) / h, (cx - ax) / h, (by - ay) / h, (cy - ay) / h
        det = j00 * j11 - j01 * j10
        dx, dy = x - ax, y - ay
        lon += (dx * j11 - dy * j01) / det
        lat += (dy * j00 - dx * j10) / det
    return lon, lat
