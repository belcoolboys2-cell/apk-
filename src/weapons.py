import math
import os
import random

from ursina import *

from src import settings as s

SOUND_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                         'assets', 'sounds')


class ParticleSystem(Entity):
    def __init__(self):
        super().__init__()
        self.particles = []

    def spawn(self, position, color, count=6, speed=4, scale=0.1):
        for _ in range(count):
            p = Entity(model='cube', scale=scale, position=position, color=color, unlit=True)
            p.velocity = Vec3(random.uniform(-1, 1), random.uniform(0.5, 1.5),
                              random.uniform(-1, 1)).normalized() * speed * random.uniform(0.5, 1)
            p.life = 0.8
            self.particles.append(p)

    def update(self):
        for p in list(self.particles):
            p.life -= time.dt
            if p.life <= 0:
                self.particles.remove(p)
                destroy(p)
                continue
            p.velocity += Vec3(0, -14 * time.dt, 0)
            p.position += p.velocity * time.dt
            p.scale = max(0.01, p.scale_x * (1 - time.dt * 1.5))


def tracer(a, b):
    delta = b - a
    dist = delta.length()
    if dist < 0.5:
        return
    line = Entity(model='cube', color=Color(1, 0.9, 0.5, 0.85), unlit=True)
    line.position = (a + b) / 2
    line.look_at(b)
    line.scale = Vec3(0.03, 0.03, dist)
    destroy(line, delay=0.06)


def _find_target(entity):
    e = entity
    while e is not None:
        if hasattr(e, 'take_damage'):
            return e
        e = e.parent
    return None


class WeaponSystem(Entity):
    def __init__(self, player, game):
        super().__init__()
        self.player = player
        self.game = game
        self.owned = {'revolver': True, 'repeater': False, 'shotgun': False}
        self.mag = {'revolver': 6, 'repeater': 0, 'shotgun': 0}
        self.reserve = {'revolver': 24, 'repeater': 0, 'shotgun': 0}
        self.current = 'revolver'
        self.cooldown = 0
        self.reloading = 0
        self.particles = ParticleSystem()
        self.sounds = {}
        for name in ('shot', 'shotgun', 'reload', 'dry', 'hit', 'whistle'):
            try:
                self.sounds[name] = Audio(os.path.join(SOUND_DIR, name + '.wav'),
                                          autoplay=False, volume=0.6)
            except Exception:
                pass
        self.viewmodels = {}
        camera_parent = player.camera_pivot.children[0] if player.camera_pivot.children else camera
        for key in s.WEAPON_ORDER:
            group = Entity(parent=camera, position=Vec3(0.55, -0.45, 1.1), enabled=False)
            barrel_len = 0.9 if key == 'repeater' else (0.55 if key == 'revolver' else 0.7)
            barrel_w = 0.16 if key != 'shotgun' else 0.24
            Entity(parent=group, model='cube', scale=(barrel_w, barrel_w, barrel_len),
                   position=(0, 0.05, barrel_len / 2), color=Color(0.25, 0.25, 0.28, 1))
            Entity(parent=group, model='cube', scale=(0.12, 0.2, 0.35), position=(0, -0.1, -0.1),
                   color=Color(0.4, 0.25, 0.12, 1))
            self.viewmodels[key] = group
        self._show_current()
        self.kick = 0

    def _show_current(self):
        for key, group in self.viewmodels.items():
            group.enabled = key == self.current
        self.game.hud.refresh_weapon()

    def weapon_info(self):
        w = s.WEAPONS[self.current]
        return dict(label=w['label'], mag=self.mag[self.current], mag_size=w['mag_size'],
                    reserve=self.reserve[self.current], reloading=self.reloading > 0,
                    owned=self.owned)

    def _play(self, name):
        snd = self.sounds.get(name)
        if snd:
            snd.play()

    def shoot(self):
        if self.cooldown > 0 or self.reloading > 0:
            return
        w = s.WEAPONS[self.current]
        if self.mag[self.current] <= 0:
            self._play('dry')
            self.game.hud.notify('Магазин пуст — нажмите R')
            return
        self.mag[self.current] -= 1
        self.cooldown = w['fire_rate']
        self._play('shotgun' if self.current == 'shotgun' else 'shot')
        origin = camera.world_position
        muzzle = self.viewmodels[self.current].world_position + camera.forward * 0.6
        for _ in range(w['pellets']):
            direction = camera.forward
            if w['spread'] > 0:
                direction += (camera.up * random.uniform(-w['spread'], w['spread'])
                              + camera.right * random.uniform(-w['spread'], w['spread'])).normalized() * 0.5
                direction = direction.normalized()
            hit = raycast(origin, direction, distance=w['shoot_range'],
                          ignore=(self.player, self.player.mounted) if self.player.mounted else (self.player,))
            if hit.hit:
                end = hit.world_point
                target = _find_target(hit.entity)
                if target is not None:
                    falloff = 1 - clamp((end - origin).length() / w['shoot_range'], 0, 0.5)
                    target.take_damage(w['damage'] * falloff)
                    self.particles.spawn(end, Color(0.7, 0.1, 0.1, 1), count=5, scale=0.08)
                    self._play('hit')
                else:
                    self.particles.spawn(end, Color(0.6, 0.55, 0.4, 1), count=3, scale=0.07)
            else:
                end = origin + direction * w['shoot_range']
            tracer(muzzle, end)
        self.particles.spawn(muzzle, Color(1, 0.8, 0.3, 1), count=3, speed=2, scale=0.06)
        self.kick = 1
        self.player.camera_pivot.rotation_x += 1.6 if self.current != 'shotgun' else 3
        self.game.on_gunshot(self.player.world_position)
        self.game.hud.refresh_weapon()

    def reload(self):
        w = s.WEAPONS[self.current]
        if self.reloading > 0 or self.mag[self.current] >= w['mag_size'] or self.reserve[self.current] <= 0:
            return
        self.reloading = w['reload_time']
        self._play('reload')
        self.game.hud.refresh_weapon()

    def try_switch(self, index):
        key = s.WEAPON_ORDER[index]
        if key == self.current or not self.owned[key]:
            if not self.owned[key]:
                self.game.hud.notify(f'{s.WEAPONS[key]["label"]} не куплен — загляните к торговцу')
            return
        self.current = key
        self.reloading = 0
        self._show_current()

    def update(self):
        if self.cooldown > 0:
            self.cooldown -= time.dt
        if self.reloading > 0:
            self.reloading -= time.dt
            if self.reloading <= 0:
                w = s.WEAPONS[self.current]
                take = min(w['mag_size'] - self.mag[self.current], self.reserve[self.current])
                self.mag[self.current] += take
                self.reserve[self.current] -= take
                self.game.hud.refresh_weapon()
        group = self.viewmodels[self.current]
        sway = Vec3(mouse.velocity[0] * 0.05, mouse.velocity[1] * 0.05, 0)
        self.kick = max(0, self.kick - time.dt * 8)
        group.position = Vec3(0.55, -0.45, 1.1) + sway - Vec3(0, 0, self.kick * 0.25)
