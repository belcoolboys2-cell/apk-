import math
import os

from ursina import *

from src import settings as s
from src.noise import height_at
from src.world import build_world
from src.player import Player, Horse, lock_mouse
from src.weapons import WeaponSystem
from src.npc import spawn_town_npcs
from src.ai import Bandit, WantedSystem
from src.animals import spawn_animals
from src.hud import HUD
from src.duel import Duelist, Duel


class Game(Entity):
    def __init__(self):
        super().__init__()
        self.player = Player(self)
        self.wanted_sys = WantedSystem(self)
        self.hud = HUD(self)
        self.cycle = build_world(self)
        self.cycle.bind(self.player, self.lamps)
        self.horse = Horse(self, Vec3(8, height_at(8, 14), 14))
        self.weapons = WeaponSystem(self.player, self)
        self.npcs = spawn_town_npcs(self)
        self.bandits = []
        for camp in ((70, -60), (-85, 75), (110, -15)):
            for i in range(3):
                self.bandits.append(Bandit(self, camp, i))
        self.animals = spawn_animals(self)
        self.lawmen = []
        self.duelist = Duelist(self, Vec3(-4, height_at(-4, 2), 2))
        self.duel = Duel(self)
        self.paused = False
        self.hud.notify('Добро пожаловать в Dust & Honor! H — помощь')

    def update(self):
        self.hud.set_bars(self.player.health, self.player.stamina)
        self.hud.set_clock(self.cycle.t)
        prompt = None
        if not self.player.dead:
            nearest, dist = self._nearest_interactable()
            if nearest and dist < 3.5:
                prompt = nearest.interact_prompt()
        self.hud.set_interact(prompt)

    def _nearest_interactable(self):
        best = None
        best_dist = 1e9
        candidates = [npc for npc in self.npcs if npc.alive] + [self.duelist]
        for npc in candidates:
            dist = (npc.position - self.player.position).length()
            if dist < best_dist:
                best, best_dist = npc, dist
        return best, best_dist

    def try_interact(self):
        if self.hud.dialog_panel.enabled:
            self.hud.close_dialog()
            return
        if self.hud.shop_panel.enabled:
            self.hud.close_shop()
            return
        nearest, dist = self._nearest_interactable()
        if nearest and dist < 3.5:
            nearest.interact()

    def whistle(self):
        if self.player.mounted:
            return
        self.horse.whistle()
        snd = self.weapons.sounds.get('whistle')
        if snd:
            snd.play()
        self.hud.notify('Лошадь бежит к вам')

    def on_gunshot(self, pos):
        self.wanted_sys.on_gunshot(pos, victim_civilian=False)
        for npc in self.npcs:
            if npc.alive and (npc.position - pos).length() < 45:
                npc.flee_timer = max(npc.flee_timer, 5)
        for bandit in self.bandits:
            if bandit.alive:
                bandit.hear_gunshot(pos)
        for animal in self.animals:
            if animal.alive:
                animal.hear_gunshot(pos)

    def on_npc_killed(self, npc):
        self.wanted_sys.on_gunshot(npc.position, victim_civilian=True)
        self.player.honor = max(0, self.player.honor - 15)
        self.hud.notify(f'Вы убили {npc.name}. Честь падает, закон уже в пути')
        self.hud.refresh_honor()
        self.hud.refresh_wanted()

    def on_bandit_killed(self, bandit):
        self.player.money += bandit.bounty
        self.player.honor = min(100, self.player.honor + 3)
        self.hud.notify(f'Бандит повержен: +${bandit.bounty}, +3 чести')
        self.hud.refresh_money()
        self.hud.refresh_honor()

    def shop_buy(self, item):
        player = self.player
        weapons = self.weapons
        if item in ('repeater', 'shotgun'):
            price = s.WEAPONS[item]['price']
            if weapons.owned[item]:
                self.hud.notify('Уже куплено')
                return
            if player.money < price:
                self.hud.notify('Не хватает денег')
                return
            player.money -= price
            weapons.owned[item] = True
            weapons.mag[item] = s.WEAPONS[item]['mag_size']
            self.hud.notify(f'Куплено: {s.WEAPONS[item]["label"]}')
        elif item.startswith('ammo_'):
            key = item[5:]
            price = s.WEAPONS[key]['ammo_price']
            if player.money < price:
                self.hud.notify('Не хватает денег')
                return
            player.money -= price
            weapons.reserve[key] += s.WEAPONS[key]['ammo_pack']
            self.hud.notify(f'+{s.WEAPONS[key]["ammo_pack"]} патронов')
        elif item == 'medkit':
            if player.money < s.MEDKIT_PRICE:
                self.hud.notify('Не хватает денег')
                return
            if player.health >= s.MAX_HEALTH:
                self.hud.notify('Вы здоровы')
                return
            player.money -= s.MEDKIT_PRICE
            player.health = min(s.MAX_HEALTH, player.health + 50)
            player.injured_until = 0
            self.hud.notify('Аптечка использована')
        elif item == 'meat':
            if player.meat <= 0:
                self.hud.notify('Нет мяса — сходите на охоту')
                return
            earned = player.meat * s.MEAT_SELL_PRICE
            player.meat = 0
            player.money += earned
            self.hud.notify(f'Мясо продано: +${earned}')
        weapons.sounds.get('dry') and weapons.sounds['dry'].play()
        self.hud.refresh_money()
        self.hud.refresh_weapon()

    def input(self, key):
        if key == 'escape':
            self.paused = self.hud.toggle_pause()
            application.time_scale = 0 if self.paused else 1
            lock_mouse(not self.paused, self.paused)
            return
        if self.paused:
            return
        if self.player.dead:
            if key == 'r':
                self.player.respawn()
            return
        if key == 'left mouse down':
            if self.duel.state in ('ready', 'live'):
                self.duel.on_shoot()
            else:
                self.weapons.shoot()
        elif key == 'r':
            self.weapons.reload()
        elif key in ('1', '2', '3'):
            self.weapons.try_switch(int(key) - 1)
        elif key == 'space':
            self.player.jump()
        elif key == 'e':
            self.try_interact()
        elif key == 'f':
            self.whistle()
        elif key == 'g':
            self.player.toggle_mount()
        elif key == 'c':
            self.player.toggle_cinematic()
            self.hud.notify('Кино-режим ' + ('включён' if self.player.cinematic else 'выключен'))
        elif key == 'h':
            self.hud.toggle_help()
        elif key == 'scroll up':
            self.player.cam_dist = clamp(self.player.cam_dist - 0.6, 3, 10)
        elif key == 'scroll down':
            self.player.cam_dist = clamp(self.player.cam_dist + 0.6, 3, 10)


app = Ursina(title=s.TITLE, borderless=False, fullscreen=False, size=(1280, 720),
             window_type=os.environ.get('DH_WINDOW_TYPE', 'onscreen'))
window.color = color.rgb(135, 175, 215)
game = Game()
if __name__ == '__main__':
    app.run()
