import math
import random


def _smooth(t):
    return t * t * (3 - 2 * t)


def value_noise(seed, freq):
    rnd = random.Random(seed)
    grid = [[rnd.random() for _ in range(freq + 1)] for _ in range(freq + 1)]

    def at(u, v):
        u = min(max(u, 0.0), 1.0) * freq
        v = min(max(v, 0.0), 1.0) * freq
        x0 = min(int(u), freq - 1)
        y0 = min(int(v), freq - 1)
        tx = _smooth(u - x0)
        ty = _smooth(v - y0)
        a = grid[y0][x0]
        b = grid[y0][x0 + 1]
        c = grid[y0 + 1][x0]
        d = grid[y0 + 1][x0 + 1]
        top = a + (b - a) * tx
        bottom = c + (d - c) * tx
        return top + (bottom - top) * ty

    return at


_n1 = value_noise(7, 6)
_n2 = value_noise(13, 12)
_n3 = value_noise(29, 24)


def fbm(u, v):
    return _n1(u, v) * 0.55 + _n2(u, v) * 0.3 + _n3(u, v) * 0.15


WORLD = 260
WATER_LEVEL = -1.4


def height_at(x, z):
    u = (x + WORLD / 2) / WORLD
    v = (z + WORLD / 2) / WORLD
    h = (fbm(u, v) - 0.42) * 26

    d_town = math.hypot(x, z)
    flat = min(max((d_town - 28) / 18, 0), 1)
    flat = flat * flat * (3 - 2 * flat)
    h = 0.4 + (h - 0.4) * flat

    river_x = 78 + math.sin(z * 0.025) * 12
    d_river = abs(x - river_x)
    if d_river < 14:
        bed = -2.6 + d_river * 0.2
        h = min(h, bed)

    edge = max(abs(x), abs(z))
    rim = WORLD / 2 - 26
    if edge > rim:
        h += (edge - rim) * 0.9

    return h
