import math
import random

from ursina import *

from src.noise import height_at, WATER_LEVEL


class Animal(Entity):
    def __init__(self, game, kind, position):
        super().__init__(position=position)
        self.game = game
        self.kind = kind
        self.alive = True
        self.flee_timer = 0
        self.target = None
        self.wait = 0
        if kind == 'deer':
            scale, body_col = (1.0, 1.0, 1.0), Color(0.55, 0.38, 0.22, 1)
            self.health = 60
        else:
            scale, body_col = (0.45, 0.45, 0.45), Color(0.75, 0.72, 0.65, 1)
            self.health = 20
        self.body = Entity(parent=self, model='cube', scale=(0.7 * scale[0], 0.8 * scale[1], 1.4 * scale[2]),
                           y=0.9 * scale[1], color=body_col)
        self.head = Entity(parent=self, model='cube', scale=(0.3 * scale[0], 0.3 * scale[1], 0.5),
                           position=(0, 1.2 * scale[1], 0.85 * scale[2]), color=body_col)
        if kind == 'deer':
            for sx in (-0.12, 0.12):
                Entity(parent=self, model='cube', scale=(0.06, 0.5, 0.06),
                       position=(sx, 1.55, 0.8), rotation_z=random.uniform(-25, 25),
                       color=Color(0.4, 0.3, 0.18, 1))
        self.legs = []
        for sx in (-0.22, 0.22):
            for sz in (-0.45, 0.45):
                self.legs.append(Entity(parent=self, model='cube',
                                        scale=(0.14 * scale[0], 0.7 * scale[1], 0.14),
                                        position=(sx * scale[0], 0.35 * scale[1], sz * scale[2]),
                                        color=body_col))
        self.hitbox = Entity(parent=self, model=None, collider='box',
                             scale=(1.0 * scale[0], 1.6 * scale[1], 1.8 * scale[2]), y=0.9)

    def take_damage(self, dmg):
        if not self.alive:
            return
        self.health -= dmg
        self.flee_timer = 10
        if self.health <= 0:
            self.die()

    def die(self):
        self.alive = False
        self.hitbox.enabled = False
        self.rotation_z = 90
        self.game.player.meat += 1
        self.game.hud.notify('+1 мясо (продайте торговцу)')
        destroy(self, delay=15)

    def update(self):
        if not self.alive:
            return
        self.y = max(height_at(self.x, self.z), WATER_LEVEL + 0.3)
        player = self.game.player
        dist = (player.position - self.position).length()
        if dist < 13:
            self.flee_timer = max(self.flee_timer, 1.5)
        if self.flee_timer > 0:
            self.flee_timer -= time.dt
            away = (self.position - player.position)
            away.y = 0
            if away.length() > 0.1:
                self.rotation_y = math.degrees(math.atan2(away.x, away.z))
                self.position += away.normalized() * 7 * time.dt
                self._animate(True)
            return
        if self.wait > 0:
            self.wait -= time.dt
            self._animate(False)
            return
        if self.target is None:
            self.target = (self.x + random.uniform(-20, 20), self.z + random.uniform(-20, 20))
        to_target = Vec3(self.target[0] - self.x, 0, self.target[1] - self.z)
        if to_target.length() < 1:
            self.target = None
            self.wait = random.uniform(1, 5)
            return
        self.rotation_y = math.degrees(math.atan2(to_target.x, to_target.z))
        self.position += to_target.normalized() * 2.2 * time.dt
        self._animate(True)

    def _animate(self, moving):
        phase = math.sin(time.time() * 8) if moving else 0
        for i, leg in enumerate(self.legs):
            leg.rotation_x = phase * 28 * (1 if i % 2 == 0 else -1)

    def hear_gunshot(self, pos):
        if (Vec3(pos) - self.position).length() < 50:
            self.flee_timer = 8


def spawn_animals(game):
    animals = []
    spots = [(-60, -50), (-80, 20), (30, -70), (40, 60), (-30, 70), (60, 30), (-100, -20), (70, -30)]
    for i, (x, z) in enumerate(spots):
        kind = 'deer' if i % 2 == 0 else 'rabbit'
        animals.append(Animal(game, kind, Vec3(x, height_at(x, z), z)))
    return animals
