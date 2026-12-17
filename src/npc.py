import math
import random

from ursina import *

from src import settings as s
from src.noise import height_at


class NPC(Entity):
    def __init__(self, game, name, position, shirt=None, lines=None):
        super().__init__(position=position)
        self.game = game
        self.name = name
        self.health = 60
        self.alive = True
        self.flee_timer = 0
        self.lines = lines or ['Хороший день для поездки.', 'Слышал, в каньоне бандиты.']
        self.waypoints = []
        self.wp_index = 0
        self.wait = 0
        shirt = shirt or Color(random.uniform(0.3, 0.8), random.uniform(0.2, 0.6),
                               random.uniform(0.15, 0.5), 1)
        skin = Color(0.85, 0.65, 0.5, 1)
        Entity(parent=self, model='cube', scale=(0.5, 0.65, 0.3), y=1.2, color=shirt)
        Entity(parent=self, model='cube', scale=(0.32, 0.32, 0.32), y=1.72, color=skin)
        Entity(parent=self, model='cube', scale=(0.6, 0.07, 0.6), y=1.92,
               color=Color(0.3, 0.22, 0.14, 1))
        for sx in (-0.34, 0.34):
            Entity(parent=self, model='cube', scale=(0.15, 0.55, 0.15), position=(sx, 1.2, 0), color=shirt)
        for sx in (-0.13, 0.13):
            Entity(parent=self, model='cube', scale=(0.18, 0.75, 0.18), position=(sx, 0.38, 0),
                   color=Color(0.25, 0.25, 0.3, 1))
        self.hitbox = Entity(parent=self, model=None, collider='box', scale=(0.7, 2, 0.7), y=1)

    def interact_prompt(self):
        return f'E — поговорить с {self.name}'

    def interact(self):
        if not self.alive:
            return
        self.game.hud.show_dialog(self.name, random.choice(self.lines))

    def take_damage(self, dmg):
        if not self.alive:
            return
        self.health -= dmg
        self.flee_timer = 8
        if self.health <= 0:
            self.die()

    def die(self):
        self.alive = False
        self.hitbox.enabled = False
        self.rotation_z = 90
        self.y += 0.2
        self.game.on_npc_killed(self)
        destroy(self, delay=20)

    def update(self):
        if not self.alive:
            return
        self.y = max(height_at(self.x, self.z), 0.3)
        player = self.game.player
        if self.flee_timer > 0:
            self.flee_timer -= time.dt
            away = (self.position - player.position)
            away.y = 0
            if away.length() > 0.1:
                self.rotation_y = math.degrees(math.atan2(away.x, away.z))
                self.position += away.normalized() * 5 * time.dt
            return
        if not self.waypoints:
            return
        if self.wait > 0:
            self.wait -= time.dt
            return
        target = self.waypoints[self.wp_index]
        to_target = Vec3(target[0] - self.x, 0, target[1] - self.z)
        if to_target.length() < 0.8:
            self.wp_index = (self.wp_index + 1) % len(self.waypoints)
            self.wait = random.uniform(2, 6)
            return
        self.rotation_y = math.degrees(math.atan2(to_target.x, to_target.z))
        self.position += to_target.normalized() * 1.8 * time.dt


def spawn_town_npcs(game):
    npcs = []
    people = [
        ('Бармен', (-8, -1), Color(0.7, 0.2, 0.2, 1),
         ['Виски за 2 доллара, и не спорь.', 'Слышал, дуэлянт у салуна ищет противника.']),
        ('Шериф', (9, 0), Color(0.25, 0.3, 0.5, 1),
         ['Держи порядок, иначе мне придётся держать тебя.', 'Бандиты в лагере к востоку — зачистишь, заплачу.']),
        ('Ковбой Джо', (-3, 6), None,
         ['Моя лошадь быстрее твоей.', 'Ночью в прерии не ловко без фонаря.']),
        ('Фермер', (5, 8), Color(0.4, 0.55, 0.3, 1),
         ['Урожай в этом год хорош.', 'Осторожнее с шерифом, он не шутит.']),
        ('Доктор', (-14, 10), Color(0.85, 0.85, 0.8, 1),
         ['Аптечка у торговца. Не откладывайте лечение.', 'Пулевое ранение? У меня большая практика.']),
        ('Мисс Анна', (-2, -18), Color(0.8, 0.5, 0.6, 1),
         ['Какая погоня сегодня красивая!', 'Говорят, в пещере спрятано золото.']),
        ('Старатель', (16, 8), Color(0.5, 0.4, 0.3, 1),
         ['Золото есть, но река его прячет.', 'Продай мне мясо, торговец берёт дорого.']),
        ('Пастух', (18, -14), Color(0.6, 0.45, 0.35, 1),
         ['Волки задрали овцу у каньона.', 'Хорошая лошадь — лучший друг.']),
    ]
    for name, pos, shirt, lines in people:
        x, z = pos
        npc = NPC(game, name, Vec3(x, height_at(x, z), z), shirt=shirt, lines=lines)
        npc.waypoints = [(x + random.uniform(-8, 8), z + random.uniform(-8, 8)) for _ in range(3)]
        npcs.append(npc)
    merchant = Merchant(game, Vec3(2, height_at(2, 12), 13.5))
    npcs.append(merchant)
    return npcs


class Merchant(NPC):
    def __init__(self, game, position):
        super().__init__(game, 'Торговец', position, shirt=Color(0.65, 0.5, 0.25, 1),
                         lines=['Товар — лучший на всём фронтире!', 'Оружие, патроны, аптечки — всё есть.'])
        self.waypoints = []

    def interact_prompt(self):
        return 'E — лавка торговца'

    def interact(self):
        self.game.hud.open_shop()
