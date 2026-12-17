import math

from ursina import *

from src import settings as s
from src.noise import height_at, WATER_LEVEL


def lock_mouse(locked=True, visible=None):
    try:
        mouse.locked = locked
        if visible is not None:
            mouse.visible = visible
    except Exception:
        pass


class Horse(Entity):
    def __init__(self, game, position):
        super().__init__(position=position)
        self.game = game
        self.state = 'idle'
        self.legs = []
        body = Color(0.42, 0.28, 0.16, 1)
        self.body = Entity(parent=self, model='cube', scale=(0.9, 1.0, 2.2), y=1.3, color=body)
        self.neck = Entity(parent=self, model='cube', scale=(0.5, 1.1, 0.5), position=(0, 2.0, 0.9),
                           rotation_x=20, color=body)
        self.head = Entity(parent=self, model='cube', scale=(0.45, 0.45, 0.9),
                           position=(0, 2.6, 1.4), color=Color(0.3, 0.2, 0.11, 1))
        self.tail = Entity(parent=self, model='cube', scale=(0.2, 0.8, 0.25),
                           position=(0, 1.3, -1.2), rotation_x=25, color=Color(0.2, 0.13, 0.07, 1))
        for sx in (-0.3, 0.3):
            for sz in (-0.8, 0.8):
                leg = Entity(parent=self, model='cube', scale=(0.22, 1.0, 0.22),
                             position=(sx, 0.5, sz), color=body)
                self.legs.append(leg)

    def update(self):
        self.y = max(height_at(self.x, self.z), WATER_LEVEL + 0.2)
        moving = False
        if self.state == 'come' and self.game.player and not self.game.player.mounted:
            to_player = self.game.player.position - self.position
            to_player.y = 0
            dist = to_player.length()
            if dist < 3.2:
                self.state = 'idle'
            else:
                self.rotation_y = math.degrees(math.atan2(to_player.x, to_player.z))
                self.position += to_player.normalized() * s.HORSE_SPEED * 0.8 * time.dt
                moving = True
        elif self.state == 'ridden':
            moving = self.game.player.move_input.length() > 0
        self._animate(moving)

    def _animate(self, moving):
        phase = math.sin(time.time() * 9) if moving else 0
        for i, leg in enumerate(self.legs):
            leg.rotation_x = phase * 30 * (1 if i % 2 == 0 else -1)

    def whistle(self):
        if self.state != 'ridden':
            self.state = 'come'


class Player(Entity):
    def __init__(self, game):
        super().__init__(position=(4, 0, 12))
        self.game = game
        self.health = s.MAX_HEALTH
        self.stamina = s.MAX_STAMINA
        self.money = s.START_MONEY
        self.honor = s.START_HONOR
        self.meat = 0
        self.velocity_y = 0
        self.grounded = True
        self.dead = False
        self.cinematic = False
        self.mounted = None
        self.injured_until = 0
        self.move_input = Vec3(0, 0, 0)
        self.legs = []
        skin = Color(0.85, 0.65, 0.5, 1)
        shirt = Color(0.45, 0.3, 0.2, 1)
        self.torso = Entity(parent=self, model='cube', scale=(0.55, 0.7, 0.3), y=1.25, color=shirt)
        self.head = Entity(parent=self, model='cube', scale=(0.35, 0.35, 0.35), y=1.8, color=skin)
        self.hat = Entity(parent=self, model='cube', scale=(0.7, 0.08, 0.7), y=2.0,
                          color=Color(0.25, 0.16, 0.1, 1))
        self.hat_top = Entity(parent=self, model='cube', scale=(0.35, 0.22, 0.35), y=2.1,
                              color=Color(0.25, 0.16, 0.1, 1))
        for sx in (-0.38, 0.38):
            Entity(parent=self, model='cube', scale=(0.16, 0.6, 0.16), position=(sx, 1.25, 0), color=shirt)
        for sx in (-0.14, 0.14):
            leg = Entity(parent=self, model='cube', scale=(0.2, 0.8, 0.2), position=(sx, 0.4, 0),
                         color=Color(0.2, 0.2, 0.3, 1))
            self.legs.append(leg)
        self.camera_pivot = Entity(parent=self, y=2.3)
        camera.parent = self.camera_pivot
        camera.position = Vec3(0.7, 1.3, -6.2)
        camera.rotation = Vec3(0, 0, 0)
        camera.fov = 80
        if getattr(camera, 'lens', None) is not None:
            camera.clip_plane_far = 800
        lock_mouse(True, False)
        self.cam_dist = 6.2

    def move_speed(self):
        mult = 0.6 if time.time() < self.injured_until else 1.0
        return s.WALK_SPEED * mult

    def update(self):
        if self.dead:
            return
        sens = 40
        if not self.cinematic:
            self.rotation_y += mouse.velocity[0] * sens
            self.camera_pivot.rotation_x = clamp(
                self.camera_pivot.rotation_x - mouse.velocity[1] * sens * 0.6, -55, 40)
            camera.position = lerp(camera.position, Vec3(0.7, 1.3, -self.cam_dist), time.dt * 10)
        else:
            self.camera_pivot.rotation_y += time.dt * 14
            camera.position = lerp(camera.position, Vec3(0, 2.4, -9), time.dt * 4)

        ax = held_keys['d'] - held_keys['a']
        az = held_keys['w'] - held_keys['s']
        self.move_input = Vec3(ax, 0, az).normalized() if (ax or az) else Vec3(0, 0, 0)
        sprinting = (held_keys['shift'] and self.move_input.length() > 0
                     and self.stamina > 1)
        if self.mounted:
            speed = s.HORSE_SPEED if sprinting else s.HORSE_SPEED * 0.6
            horse = self.mounted
            horse.position += (self.forward * self.move_input.z
                               + self.right * self.move_input.x).normalized() * speed * time.dt
            horse.rotation_y = self.rotation_y
            self.position = horse.position + Vec3(0, 1.2, 0)
            if sprinting:
                self.stamina = max(0, self.stamina - 8 * time.dt)
        else:
            speed = self.move_speed() * (s.SPRINT_MULT if sprinting else 1)
            self.position += (self.forward * self.move_input.z
                              + self.right * self.move_input.x).normalized() * speed * time.dt
            self.velocity_y -= s.GRAVITY * time.dt
            self.y += self.velocity_y * time.dt
            ground = max(height_at(self.x, self.z), WATER_LEVEL + 0.3)
            if self.y <= ground:
                self.y = ground
                self.velocity_y = 0
                self.grounded = True

        if sprinting:
            self.stamina = max(0, self.stamina - 6 * time.dt)
        else:
            self.stamina = min(s.MAX_STAMINA, self.stamina + 10 * time.dt)
        if self.health < s.MAX_HEALTH and self.stamina > s.MAX_STAMINA * 0.8:
            self.health = min(s.MAX_HEALTH, self.health + 1.2 * time.dt)

        moving = self.move_input.length() > 0
        phase = math.sin(time.time() * 10) if moving else 0
        for i, leg in enumerate(self.legs):
            leg.rotation_x = phase * 35 * (1 if i == 0 else -1)
        if self.mounted:
            self.legs[0].rotation_x = -60
            self.legs[1].rotation_x = -60

    def jump(self):
        if self.grounded and not self.mounted and not self.dead:
            self.velocity_y = s.JUMP_VELOCITY
            self.grounded = False

    def take_damage(self, dmg, from_pos=None):
        if self.dead:
            return
        self.health -= dmg
        self.game.hud.flash_damage()
        if dmg >= 18 and random.random() < 0.35:
            self.injured_until = time.time() + 15
            self.game.hud.notify('Ранение в ногу — вы хромаете')
        if self.health <= 0:
            self.die()

    def die(self):
        self.dead = True
        self.health = 0
        lock_mouse(False, True)
        self.game.hud.show_death()

    def respawn(self):
        self.dead = False
        self.health = s.MAX_HEALTH
        self.stamina = s.MAX_STAMINA
        self.money = max(0, self.money - 20)
        self.injured_until = 0
        self.position = Vec3(4, height_at(4, 12), 12)
        if self.mounted:
            self.mounted.state = 'idle'
            self.mounted = None
        self.game.wanted_sys.clear()
        lock_mouse(True, False)
        self.game.hud.hide_death()
        self.game.hud.notify('Вы очнулись в городке (-$20)')

    def toggle_cinematic(self):
        self.cinematic = not self.cinematic

    def toggle_mount(self):
        if self.dead:
            return
        if self.mounted:
            horse = self.mounted
            self.mounted = None
            horse.state = 'idle'
            self.position = horse.position + self.right * 1.5
            self.game.hud.notify('Слезли с лошади')
        else:
            horse = self.game.horse
            if horse and (horse.position - self.position).length() < 4:
                self.mounted = horse
                horse.state = 'ridden'
                self.game.hud.notify('Оседлали лошадь — Shift: галоп, G: слезть')
            else:
                self.game.hud.notify('Лошадь далеко — позовите её клавишей F')
