import math
import random

from ursina import *
from ursina.lights import DirectionalLight, AmbientLight
from ursina.prefabs.sky import Sky
from ursina.shaders import lit_with_shadows_shader

from src import settings as s
from src.noise import height_at, WATER_LEVEL, WORLD

LIT = lit_with_shadows_shader


def lit(entity):
    entity.shader = LIT
    return entity


def terrain_color(h, x, z):
    if h < WATER_LEVEL + 0.9:
        base = Color(0.76, 0.69, 0.50, 1)
    elif h < 1.2:
        base = Color(0.56, 0.66, 0.36, 1)
    elif h < 9:
        base = Color(0.46, 0.59, 0.31, 1)
    elif h < 16:
        base = Color(0.52, 0.46, 0.36, 1)
    else:
        base = Color(0.58, 0.58, 0.62, 1)
    var = 1 + 0.08 * math.sin(x * 0.9) * math.cos(z * 0.8)
    return Color(base[0] * var, base[1] * var, base[2] * var, 1)


def build_terrain():
    n = 96
    half = WORLD / 2
    step = WORLD / n
    verts = []
    cols = []
    tris = []
    for j in range(n + 1):
        for i in range(n + 1):
            x = -half + i * step
            z = -half + j * step
            h = height_at(x, z)
            verts.append(Vec3(x, h, z))
            cols.append(terrain_color(h, x, z))
    for j in range(n):
        for i in range(n):
            a = j * (n + 1) + i
            tris.append((a, a + 1, a + n + 1))
            tris.append((a + 1, a + n + 2, a + n + 1))
    mesh = Mesh(vertices=verts, colors=cols, triangles=tris, mode='triangle')
    ground = Entity(model=mesh, double_sided=True)
    ground.collider = Mesh(vertices=verts, triangles=tris)
    return ground


def build_water():
    water = Entity(model='plane', scale=(48, 1, WORLD + 60),
                   position=(79, WATER_LEVEL + 0.35, 0),
                   color=Color(0.22, 0.45, 0.58, 0.75))
    return water


def add_building(x, z, w, d, hgt, wall, roof, two_story=False, porch=False):
    y = height_at(x, z)
    root = Entity(position=(x, y, z))
    lit(Entity(parent=root, model='cube', collider='box', scale=(w, hgt, d),
               y=hgt / 2, color=wall))
    lit(Entity(parent=root, model='cube', scale=(w + 0.9, 0.3, d + 0.9),
               y=hgt + 0.35, color=roof))
    Entity(parent=root, model='quad', scale=(1.2, 2.3), color=color.rgb(58, 38, 24),
           position=(0, 1.15, d / 2 + 0.03))
    for side in (-1, 1):
        Entity(parent=root, model='quad', scale=(1.0, 1.0),
               color=color.rgb(150, 200, 220),
               position=(side * w / 2 + side * 0.03, hgt * 0.6, 0), rotation_y=side * 90)
    if two_story:
        lit(Entity(parent=root, model='cube', collider='box', scale=(w * 0.9, hgt * 0.7, d * 0.9),
                   y=hgt + hgt * 0.7 / 2 + 0.3, color=wall))
        lit(Entity(parent=root, model='cube', scale=(w * 0.9 + 0.7, 0.3, d * 0.9 + 0.7),
                   y=hgt + hgt * 0.7 + 0.6, color=roof))
    if porch:
        lit(Entity(parent=root, model='cube', scale=(w * 0.9, 0.15, 3), y=0.5, z=d / 2 + 1.6,
                   color=Color(0.45, 0.3, 0.18, 1)))
        for px in (-w * 0.42, w * 0.42):
            lit(Entity(parent=root, model='cube', scale=(0.25, 2.6, 0.25),
                       position=(px, 1.3, d / 2 + 2.9), color=Color(0.4, 0.27, 0.16, 1)))
    return root


def add_lamp(x, z, lamps):
    y = height_at(x, z)
    post = lit(Entity(model='cube', scale=(0.15, 4, 0.15), position=(x, y + 2, z),
                      color=color.rgb(40, 35, 30)))
    glow = Entity(model='quad', scale=(0.6, 0.8), position=(x, y + 4.1, z),
                  color=Color(1, 0.85, 0.4, 0.9), billboard=True, unlit=True)
    lamps.append(glow)


def add_cactus(x, z):
    y = height_at(x, z)
    lit(Entity(model='cube', scale=(0.5, 2.4, 0.5), position=(x, y + 1.2, z),
               color=color.rgb(60, 110, 55), collider='box'))
    lit(Entity(model='cube', scale=(1.2, 0.4, 0.4), position=(x + 0.6, y + 1.6, z),
               color=color.rgb(60, 110, 55)))
    lit(Entity(model='cube', scale=(0.4, 1.0, 0.4), position=(x + 1.1, y + 2.1, z),
               color=color.rgb(60, 110, 55)))


def add_campfire(x, z):
    y = height_at(x, z)
    for a in range(4):
        ang = a * math.pi / 2
        lit(Entity(model='cube', scale=(1.4, 0.25, 0.25),
                   position=(x + math.cos(ang) * 0.1, y + 0.15, z + math.sin(ang) * 0.1),
                   rotation_y=ang * 57.3, color=color.rgb(70, 45, 25)))
    fire = Entity(model='quad', scale=(0.9, 1.1), position=(x, y + 0.8, z),
                  color=Color(1, 0.55, 0.1, 0.95), billboard=True, unlit=True)
    return fire


def build_town(game):
    lamps = []
    add_building(-8, -6, 10, 12, 4.5, color.rgb(160, 100, 60), color.rgb(90, 45, 25),
                 two_story=True, porch=True)
    add_building(9, -4, 9, 9, 3.6, color.rgb(150, 130, 90), color.rgb(80, 50, 30))
    add_building(2, 10, 11, 8, 3.8, color.rgb(140, 140, 130), color.rgb(70, 55, 40))
    add_building(-16, 8, 8, 8, 3.4, color.rgb(120, 90, 70), color.rgb(75, 45, 25))
    add_building(-2, -20, 9, 8, 3.4, color.rgb(130, 105, 80), color.rgb(85, 50, 30))
    add_building(18, 6, 8, 8, 3.6, color.rgb(145, 115, 85), color.rgb(75, 45, 25))
    add_lamp(-3, -2, lamps)
    add_lamp(6, 2, lamps)
    add_lamp(0, 14, lamps)
    add_lamp(-12, -14, lamps)
    for x, z in [(-13, 1), (13, -10), (-6, 16), (10, 14), (-20, -2), (16, -16)]:
        add_cactus(x, z)
    for x, z in [(-11, -9), (12, 10), (-18, 14), (7, -13)]:
        y = height_at(x, z)
        lit(Entity(model='cube', scale=(0.9, 1.1, 0.9), position=(x, y + 0.55, z),
                   color=color.rgb(105, 70, 40), collider='box'))
    posts = [(-14, -10), (-10, -10), (-10, -14), (-14, -14)]
    for i in range(len(posts)):
        x1, z1 = posts[i]
        x2, z2 = posts[(i + 1) % len(posts)]
        steps = int(math.hypot(x2 - x1, z2 - z1) / 2)
        for k in range(steps):
            t = k / steps
            px, pz = x1 + (x2 - x1) * t, z1 + (z2 - z1) * t
            y = height_at(px, pz)
            lit(Entity(model='cube', scale=(0.12, 1.3, 0.12), position=(px, y + 0.65, pz),
                       color=color.rgb(90, 60, 35)))
    add_campfire(9, 12)
    game.lamps = lamps


class DayNightCycle(Entity):
    def __init__(self):
        super().__init__()
        self.t = 0.22
        self._player = None
        self._lamps = []
        self.sun = DirectionalLight(shadows=True)
        self.ambient = AmbientLight()
        self.ambient.color = Color(0.6, 0.6, 0.65, 1)
        self.sky = Sky()
        self.star_holder = Entity()
        self.stars = []
        rnd = random.Random(5)
        for _ in range(170):
            a = rnd.uniform(0, math.tau)
            r = rnd.uniform(260, 380)
            star = Entity(parent=self.star_holder, model='quad',
                          scale=rnd.uniform(0.6, 1.8),
                          position=Vec3(math.cos(a) * r, rnd.uniform(90, 330), math.sin(a) * r),
                          color=Color(1, 1, 1, 0), billboard=True, unlit=True)
            self.stars.append(star)

    def update(self):
        player = self._player
        if player is not None:
            self.star_holder.position = player.position
        self.t = (self.t + time.dt / s.DAY_LENGTH) % 1
        ang = self.t * math.tau
        d = max(0.0, math.sin(ang))
        self.sun.look_at(Vec3(math.cos(ang), -max(d, 0.08) - 0.15, 0.35))
        if d > 0.5:
            k = (d - 0.5) * 2
            amb = lerp(Color(0.55, 0.36, 0.26, 1), Color(0.78, 0.75, 0.68, 1), k)
        else:
            k = d * 2
            amb = lerp(Color(0.13, 0.15, 0.28, 1), Color(0.55, 0.36, 0.26, 1), k)
        self.ambient.color = amb
        self.sky.color = lerp(Color(0.10, 0.12, 0.24, 1), Color(1, 1, 1, 1), d)
        for star in self.stars:
            star.color = Color(1, 1, 1, (1 - d) * 0.9)
        for lamp in getattr(self, '_lamps', []):
            lamp.color = Color(1, 0.85, 0.4, (1 - d) * 0.95 + 0.05)

    def bind(self, player, lamps):
        self._player = player
        self._lamps = lamps


def build_world(game):
    game.terrain = build_terrain()
    game.water = build_water()
    build_town(game)
    cycle = DayNightCycle()
    return cycle
