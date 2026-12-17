from ursina import *

from src import settings as s


class HUD(Entity):
    def __init__(self, game):
        super().__init__(parent=camera.ui)
        self.game = game
        self.notifies = []

        Entity(parent=self, model='quad', scale=(0.012, 0.028), color=color.white)
        Entity(parent=self, model='quad', scale=(0.028, 0.012), color=color.white)

        Entity(parent=self, model='quad', scale=(0.26, 0.030), position=(-0.31, 0.46),
               color=Color(0, 0, 0, 0.55))
        self.health_fill = Entity(parent=self, model='quad', origin=(-0.5, 0),
                                  scale=(0.25, 0.022), position=(-0.435, 0.46),
                                  color=Color(0.75, 0.15, 0.15, 1))
        Entity(parent=self, model='quad', scale=(0.26, 0.018), position=(-0.31, 0.425),
               color=Color(0, 0, 0, 0.55))
        self.stamina_fill = Entity(parent=self, model='quad', origin=(-0.5, 0),
                                   scale=(0.25, 0.012), position=(-0.435, 0.425),
                                   color=Color(0.9, 0.75, 0.2, 1))

        self.ammo_text = Text(parent=self, text='', origin=(0.5, -0.5),
                              position=(0.46, -0.44), scale=1.4, color=color.white)
        self.money_text = Text(parent=self, text='', origin=(0.5, 0.5),
                               position=(0.46, 0.46), scale=1.3, color=Color(0.95, 0.85, 0.3, 1))
        self.clock_text = Text(parent=self, text='', origin=(-0.5, 0.5),
                               position=(-0.47, 0.46), scale=1.2, color=color.white)
        self.honor_text = Text(parent=self, text='', origin=(0.5, 0.42),
                               position=(0.46, 0.40), scale=1.1,
                               color=Color(0.5, 0.9, 0.5, 1))
        self.wanted_text = Text(parent=self, text='', origin=(0, 0.5), position=(0, 0.46),
                                scale=1.6, color=Color(0.95, 0.3, 0.2, 1))
        self.interact_text = Text(parent=self, text='', origin=(0, -0.5),
                                  position=(0, -0.32), scale=1.2, color=color.white)
        self.help_text = Text(parent=self, enabled=False, origin=(-0.5, -0.5),
                              position=(-0.47, -0.30), scale=0.9,
                              text='WASD — ходьба, Shift — бег, Space — прыжок\n'
                                   'ЛКМ — выстрел, R — перезарядка, 1/2/3 — оружие\n'
                                   'E — взаимодействие, F — лошадь, G — сесть/слезть\n'
                                   'C — кино-режим, H — помощь, Esc — пауза',
                              color=Color(1, 1, 1, 0.85))

        self.vignette = Entity(parent=self, model='quad', scale=(2, 1.2), color=Color(0.8, 0, 0, 0),
                               z=1)

        self.dialog_panel = Entity(parent=self, enabled=False)
        Entity(parent=self.dialog_panel, model='quad', scale=(0.62, 0.16),
               position=(0, -0.36), color=Color(0.05, 0.04, 0.03, 0.85))
        self.dialog_name = Text(parent=self.dialog_panel, text='', origin=(-0.5, 0.5),
                                position=(-0.29, -0.30), scale=1.25,
                                color=Color(0.95, 0.8, 0.4, 1))
        self.dialog_body = Text(parent=self.dialog_panel, text='', origin=(-0.5, 0.5),
                                position=(-0.29, -0.37), scale=1.1, color=color.white)
        Text(parent=self.dialog_panel, text='E — закрыть', origin=(0.5, -0.5),
             position=(0.29, -0.42), scale=0.9, color=Color(1, 1, 1, 0.6))

        self.duel_text = Text(parent=self, text='', enabled=False, origin=(0, 0),
                              position=(0, 0.15), scale=3, color=Color(1, 0.9, 0.3, 1))

        self.death_panel = Entity(parent=self, enabled=False)
        Entity(parent=self.death_panel, model='quad', scale=(2, 1.2),
               color=Color(0.2, 0, 0, 0.6))
        Text(parent=self.death_panel, text='ВЫ ПОГИБЛИ', origin=(0, 0), position=(0, 0.05),
             scale=3.2, color=Color(1, 0.3, 0.2, 1))
        Text(parent=self.death_panel, text='R — очнуться в городке', origin=(0, 0),
             position=(0, -0.1), scale=1.4, color=color.white)

        self.pause_panel = Entity(parent=self, enabled=False)
        Entity(parent=self.pause_panel, model='quad', scale=(2, 1.2),
               color=Color(0, 0, 0, 0.65))
        Text(parent=self.pause_panel, text='ПАУЗА', origin=(0, 0), position=(0, 0.2),
             scale=2.5, color=color.white)
        Text(parent=self.pause_panel,
             text='WASD — движение, Shift — бег, Space — прыжок\n'
                  'ЛКМ — выстрел, R — перезарядка, 1/2/3 — оружие\n'
                  'E — взаимодействие, F — позвать лошадь, G — сесть/слезть\n'
                  'C — кинематографичный режим, H — помощь',
             origin=(0, 0), position=(0, -0.02), scale=1.1, color=color.white)
        Text(parent=self.pause_panel, text='Esc — продолжить', origin=(0, -0.2),
             scale=1.2, color=Color(1, 1, 1, 0.7))

        self.shop_panel = Entity(parent=self, enabled=False)
        Entity(parent=self.shop_panel, model='quad', scale=(0.7, 0.8),
               color=Color(0.08, 0.06, 0.04, 0.92))
        Text(parent=self.shop_panel, text='ЛАВКА ТОРГОВЦА', origin=(0, 0.5), position=(0, 0.37),
             scale=1.6, color=Color(0.95, 0.8, 0.4, 1))
        self.shop_rows = []
        rows = [
            ('Купить винчестер — $120', lambda: self.game.shop_buy('repeater')),
            ('Купить обрез — $90', lambda: self.game.shop_buy('shotgun')),
            ('Патроны к револьверу — $6', lambda: self.game.shop_buy('ammo_revolver')),
            ('Патроны к винчестеру — $8', lambda: self.game.shop_buy('ammo_repeater')),
            ('Патроны к обрезу — $8', lambda: self.game.shop_buy('ammo_shotgun')),
            ('Аптечка — $15', lambda: self.game.shop_buy('medkit')),
            ('Продать мясо — $10', lambda: self.game.shop_buy('meat')),
        ]
        y = 0.27
        for label, action in rows:
            btn = Button(parent=self.shop_panel, text=label, scale=(0.56, 0.075),
                         position=(0, y), color=Color(0.2, 0.15, 0.1, 1),
                         highlight_color=Color(0.35, 0.25, 0.15, 1), on_click=action)
            self.shop_rows.append(btn)
            y -= 0.09
        Button(parent=self.shop_panel, text='Закрыть', scale=(0.3, 0.06), position=(0, -0.34),
               color=Color(0.4, 0.1, 0.1, 1), on_click=self.close_shop)

        self.refresh_money()
        self.refresh_honor()
        self.refresh_wanted()
        self.refresh_weapon()

    def _close_panels(self, keep=None):
        for panel in (self.dialog_panel, self.shop_panel, self.pause_panel):
            if panel is not keep:
                panel.enabled = False

    def set_bars(self, health, stamina):
        self.health_fill.scale_x = 0.25 * clamp(health / s.MAX_HEALTH, 0, 1)
        self.stamina_fill.scale_x = 0.25 * clamp(stamina / s.MAX_STAMINA, 0, 1)

    def set_clock(self, t):
        hours = (t * 24 + 6) % 24
        hh = int(hours)
        mm = int((hours - hh) * 60)
        phase = 'Ночь' if hours < 5 or hours >= 21 else ('Утро' if hours < 12 else ('День' if hours < 18 else 'Вечер'))
        self.clock_text.text = f'{hh:02d}:{mm:02d} · {phase}'

    def refresh_money(self):
        self.money_text.text = f'${self.game.player.money}'

    def refresh_honor(self):
        honor = self.game.player.honor
        col = Color(0.5, 0.9, 0.5, 1) if honor >= 50 else Color(0.95, 0.8, 0.3, 1) \
            if honor >= 25 else Color(0.95, 0.3, 0.2, 1)
        self.honor_text.color = col
        self.honor_text.text = f'Честь: {int(honor)}'

    def refresh_wanted(self):
        heat = self.game.wanted_sys.heat
        self.wanted_text.text = '★ ' * int(heat + 0.001)

    def refresh_weapon(self):
        if not hasattr(self.game, 'weapons'):
            return
        info = self.game.weapons.weapon_info()
        suffix = '...ПЕРЕЗАРЯДКА' if info['reloading'] else ''
        self.ammo_text.text = f"{info['label']}  {info['mag']}/{info['mag_size']}  ({info['reserve']}){suffix}"

    def notify(self, message):
        text = Text(parent=self, text=message, origin=(0, 0.5), position=(0, 0.30),
                    scale=1.1, color=Color(1, 1, 1, 1))
        self.notifies.append([text, 3.5])

    def update(self):
        for item in list(self.notifies):
            item[1] -= time.dt
            item[0].color = Color(1, 1, 1, clamp(item[1] / 1.5, 0, 1))
            item[0].y += time.dt * 0.02
            if item[1] <= 0:
                destroy(item[0])
                self.notifies.remove(item)
        self.vignette.color = Color(0.8, 0, 0, max(0, self.vignette.color[3] - time.dt * 1.5))

    def flash_damage(self):
        self.vignette.color = Color(0.8, 0, 0, 0.35)

    def show_dialog(self, name, line):
        self._close_panels()
        self.dialog_name.text = name
        self.dialog_body.text = line
        self.dialog_panel.enabled = True

    def close_dialog(self):
        self.dialog_panel.enabled = False

    def open_shop(self):
        self._close_panels()
        self.shop_panel.enabled = True

    def close_shop(self):
        self.shop_panel.enabled = False

    def show_duel(self, message):
        self.duel_text.text = message
        self.duel_text.enabled = True

    def hide_duel(self):
        self.duel_text.enabled = False

    def show_death(self):
        self._close_panels()
        self.death_panel.enabled = True

    def hide_death(self):
        self.death_panel.enabled = False

    def toggle_pause(self):
        self.pause_panel.enabled = not self.pause_panel.enabled
        return self.pause_panel.enabled

    def toggle_help(self):
        self.help_text.enabled = not self.help_text.enabled

    def set_interact(self, prompt):
        self.interact_text.text = prompt or ''
