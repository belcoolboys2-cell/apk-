import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
os.environ['DH_WINDOW_TYPE'] = 'none'

import main
from ursina import held_keys, Vec3, time, camera as game_camera

if not hasattr(game_camera, '_clip_plane_far'):
    game_camera._clip_plane_far = 500.0

game = main.game
app = main.app
player = game.player

for _ in range(30):
    app.taskMgr.step()
print('OK: world built, entities:', len(main.scene.entities) if hasattr(main, 'scene') else 'n/a')

held_keys['w'] = 1
for _ in range(60):
    app.taskMgr.step()
held_keys['w'] = 0
assert player.position.z > 12, player.position
print('OK: player moved', player.position)

game.input('1')
game.input('2')
game.weapons.shoot()
for _ in range(10):
    app.taskMgr.step()
game.weapons.reload()
for _ in range(10):
    app.taskMgr.step()
print('OK: shooting and reloading')

npc = game.npcs[0]
npc.interact()
game.hud.close_dialog()
game.hud.open_shop()
game.shop_buy('meat')
game.hud.close_shop()
print('OK: dialog and shop')

game.duel.start(game.duelist)
for _ in range(4000):
    app.taskMgr.step()
    if game.duel.state == 'live':
        game.duel.on_shoot()
        break
assert game.duel.state == 'idle'
print('OK: duel won')

bandit = game.bandits[0]
bandit.take_damage(500)
assert player.money >= 60, player.money
print('OK: bandit killed, bounty paid')

player.take_damage(200)
assert player.dead
player.respawn()
assert not player.dead
print('OK: death and respawn')

game.whistle()
for _ in range(120):
    app.taskMgr.step()
print('OK: horse whistle, distance:', (game.horse.position - player.position).length())

game.hud.toggle_pause()
game.hud.toggle_pause()
print('SMOKE TEST PASSED')
