TITLE = 'Dust & Honor'
VERSION = '0.1.0'

WORLD_SIZE = 260
TOWN_RADIUS = 30
DAY_LENGTH = 300

GRAVITY = 22
WALK_SPEED = 6.5
SPRINT_MULT = 1.7
HORSE_SPEED = 13
JUMP_VELOCITY = 8

MAX_HEALTH = 100
MAX_STAMINA = 100

START_MONEY = 60
START_HONOR = 50

WEAPONS = {
    'revolver': dict(label='Револьвер', damage=34, pellets=1, fire_rate=0.42, mag_size=6,
                     reload_time=2.2, spread=0.014, shoot_range=90, price=0, ammo_price=6, ammo_pack=12),
    'repeater': dict(label='Винчестер', damage=55, pellets=1, fire_rate=1.0, mag_size=10,
                     reload_time=3.2, spread=0.007, shoot_range=170, price=120, ammo_price=8, ammo_pack=10),
    'shotgun': dict(label='Обрез', damage=11, pellets=8, fire_rate=0.85, mag_size=2,
                    reload_time=2.6, spread=0.045, shoot_range=30, price=90, ammo_price=8, ammo_pack=8),
}
WEAPON_ORDER = ('revolver', 'repeater', 'shotgun')

MEDKIT_PRICE = 15
MEAT_SELL_PRICE = 10
DUEL_REWARD = 50
DUEL_PENALTY = 20

TOWN_CENTER = (0, 0)
