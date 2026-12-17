import math
import random

from ursina import *

from src import settings as s
from src.noise import height_at


class Duelist(Entity):
    def __init__(self, game, position):
        super().__init__(position=position)
        self.game = game
        self.health = 80
        self.alive = True
        self.hitbox = Entity(parent=self, model=None, collider='box', scale=(0.7, 2, 0.7), y=1)
        Entity(parent=self, model='cube', scale=(0.55, 0.7, 0.32), y=1.2,
               color=Color(0.15, 0.15, 0.18, 1))
        Entity(parent=self, model='cube', scale=(0.33, 0.33, 0.33), y=1.75,
               color=Color(0.8, 0.6, 0.45, 1))
        Entity(parent=self, model='cube', scale=(0.65, 0.1, 0.65), y=1.95, color=Color(0, 0, 0, 1))
        Entity(parent=self, model='cube', scale=(0.08, 0.1, 0.45), position=(0.3, 1.2, 0.35),
               color=Color(0.25, 0.2, 0.15, 1))

    def interact_prompt(self):
        return 'E — вызвать на дуэль'

    def interact(self):
        self.game.duel.start(self)

    def take_damage(self, dmg):
        if not self.alive:
            return
        self.health -= dmg
        if self.health <= 0:
            self.alive = False
            self.hitbox.enabled = False
            self.rotation_z = 90
            self.game.hud.notify('Дуэлянт мёртв. Салун затих...')
            destroy(self, delay=20)


class Duel(Entity):
    def __init__(self, game):
        super().__init__()
        self.game = game
        self.state = 'idle'
        self.timer = 0

    def start(self, opponent):
        if self.state != 'idle' or self.game.player.dead:
            return
        self.state = 'ready'
        self.timer = random.uniform(2.5, 5.5)
        self.game.hud.show_duel('Приготовьтесь... не стреляйте раньше времени!')

    def on_shoot(self):
        if self.state == 'ready':
            self._lose('Рано! Вы опозорены (-$%d)' % s.DUEL_PENALTY)
        elif self.state == 'live':
            self._win()

    def _win(self):
        application.time_scale = 1
        self.state = 'idle'
        self.game.player.money += s.DUEL_REWARD
        self.game.player.honor = min(100, self.game.player.honor + 5)
        self.game.hud.show_duel('ПОБЕДА! +$%d' % s.DUEL_REWARD)
        invoke(self.game.hud.hide_duel, delay=2)
        self.game.hud.refresh_money()

    def _lose(self, reason):
        application.time_scale = 1
        self.state = 'idle'
        self.game.player.money = max(0, self.game.player.money - s.DUEL_PENALTY)
        self.game.player.honor = max(0, self.game.player.honor - 3)
        self.game.hud.show_duel(reason)
        invoke(self.game.hud.hide_duel, delay=2)
        self.game.hud.refresh_money()

    def update(self):
        if self.state == 'ready':
            self.timer -= time.dt
            if self.timer <= 0:
                self.state = 'live'
                self.timer = 1.5
                application.time_scale = 0.35
                self.game.hud.show_duel('СТРЕЛЯЙ!')
        elif self.state == 'live':
            self.timer -= time.dt
            if self.timer <= 0:
                self._lose('Медленно... Противник оказался быстрее (-$%d)' % s.DUEL_PENALTY)
