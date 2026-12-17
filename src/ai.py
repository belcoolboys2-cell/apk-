import math
import random

from ursina import *

from src import settings as s
from src.noise import height_at


def _tracer_to(a, b):
    delta = b - a
    dist = delta.length()
    if dist < 0.5:
        return
    line = Entity(model='cube', color=Color(1, 0.7, 0.3, 0.8), unlit=True)
    line.position = (a + b) / 2
    line.look_at(b)
    line.scale = Vec3(0.025, 0.025, dist)
    destroy(line, delay=0.06)


class Gunman(Entity):
    def __init__(self, game, position, coat):
        super().__init__(position=position)
        self.game = game
        self.health = 70
        self.alive = True
        self.fire_cd = random.uniform(1, 2)
        self.alert = False
        self.hitbox = Entity(parent=self, model=None, collider='box', scale=(0.7, 2, 0.7), y=1)
        Entity(parent=self, model='cube', scale=(0.55, 0.7, 0.32), y=1.2, color=coat)
        Entity(parent=self, model='cube', scale=(0.33, 0.33, 0.33), y=1.75,
               color=Color(0.85, 0.65, 0.5, 1))
        self.hat = Entity(parent=self, model='cube', scale=(0.62, 0.09, 0.62), y=1.95,
                          color=Color(0.15, 0.13, 0.11, 1))
        self.gun = Entity(parent=self, model='cube', scale=(0.08, 0.1, 0.45),
                          position=(0.3, 1.2, 0.35), color=Color(0.2, 0.2, 0.22, 1))
        self.legs = []
        for sx in (-0.13, 0.13):
            leg = Entity(parent=self, model='cube', scale=(0.18, 0.75, 0.18), position=(sx, 0.38, 0),
                         color=Color(0.2, 0.2, 0.2, 1))
            self.legs.append(leg)

    def take_damage(self, dmg):
        if not self.alive:
            return
        self.health -= dmg
        self.alert = True
        if self.health <= 0:
            self.die()

    def die(self):
        self.alive = False
        self.hitbox.enabled = False
        self.rotation_z = 90
        self.y += 0.2
        self.on_death()
        destroy(self, delay=20)

    def on_death(self):
        pass

    def fire_at_player(self):
        player = self.game.player
        if player.dead:
            return
        muzzle = self.position + Vec3(0, 1.3, 0)
        dist = (player.position - self.position).length()
        chance = clamp(0.75 - dist / 80, 0.1, 0.75)
        _tracer_to(muzzle, player.position + Vec3(0, 1.4, 0)
                   + Vec3(random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1))
                   * (2 if random.random() > chance else 0.1))
        if random.random() < chance:
            player.take_damage(9, self.position)

    def face_towards(self, point):
        d = point - self.position
        self.rotation_y = math.degrees(math.atan2(d.x, d.z))

    def update(self):
        if not self.alive:
            return
        self.y = max(height_at(self.x, self.z), 0.3)
        player = self.game.player
        if player.dead:
            return
        dist = (player.position - self.position).length()
        engaged = self.alert or self.is_engaged(dist)
        if engaged:
            self.face_towards(player.position)
            desired = 14
            if dist > desired + 4:
                d = (player.position - self.position).normalized()
                self.position += d * 3.5 * time.dt
            elif dist < desired - 6:
                d = (player.position - self.position).normalized()
                self.position -= d * 3 * time.dt
            self.fire_cd -= time.dt
            if self.fire_cd <= 0 and dist < 55:
                self.fire_at_player()
                self.fire_cd = random.uniform(1.2, 2.2)
        self._animate(engaged)

    def _animate(self, moving):
        phase = math.sin(time.time() * 8) if moving else 0
        for i, leg in enumerate(self.legs):
            leg.rotation_x = phase * 25 * (1 if i == 0 else -1)

    def is_engaged(self, dist):
        return False


class Bandit(Gunman):
    def __init__(self, game, camp_center, index):
        pos = (camp_center[0] + random.uniform(-6, 6), camp_center[1] + random.uniform(-6, 6))
        super().__init__(game, Vec3(pos[0], height_at(pos[0], pos[1]), pos[1]),
                         coat=Color(0.3, 0.2, 0.18, 1))
        self.camp = camp_center
        self.wander_target = None
        self.bounty = 15 + index * 5

    def is_engaged(self, dist):
        if dist < 26:
            return True
        return False

    def hear_gunshot(self, pos):
        if (Vec3(pos) - self.position).length() < 70:
            self.alert = True

    def on_death(self):
        self.game.on_bandit_killed(self)


class Lawman(Gunman):
    def __init__(self, game):
        spawn = (9, 2)
        super().__init__(game, Vec3(spawn[0], height_at(spawn[0], spawn[1]), spawn[1]),
                         coat=Color(0.2, 0.25, 0.45, 1))
        self.alert = True

    def is_engaged(self, dist):
        return True

    def update(self):
        super().update()
        if self.alive and self.game.wanted_sys.heat <= 0:
            destroy(self)
            if self in self.game.lawmen:
                self.game.lawmen.remove(self)


class WantedSystem(Entity):
    def __init__(self, game):
        super().__init__()
        self.game = game
        self.heat = 0
        self.calm_timer = 0
        self.spawn_cd = 0

    def on_gunshot(self, pos, victim_civilian):
        in_town = math.hypot(pos.x, pos.z) < s.TOWN_RADIUS + 8
        if not in_town:
            return
        self.heat = min(3, self.heat + (1 if victim_civilian else 0.4))
        self.calm_timer = 0
        self.game.hud.refresh_wanted()

    def clear(self):
        self.heat = 0
        for lm in list(self.game.lawmen):
            destroy(lm)
        self.game.lawmen = []
        self.game.hud.refresh_wanted()

    def update(self):
        if self.heat <= 0:
            return
        player = self.game.player
        dist_town = math.hypot(player.x, player.z)
        if dist_town > 130:
            self.calm_timer += time.dt
            if self.calm_timer > 18:
                self.heat = max(0, self.heat - time.dt * 0.15)
                self.game.hud.refresh_wanted()
        else:
            self.calm_timer = 0
        wanted_count = int(self.heat + 0.001)
        self.spawn_cd -= time.dt
        if len(self.game.lawmen) < wanted_count and self.spawn_cd <= 0:
            self.game.lawmen.append(Lawman(self.game))
            self.game.hud.notify('Шериф и его помощники охотятся на вас!')
            self.spawn_cd = 6
