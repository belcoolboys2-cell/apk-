'use strict';

const DAY_LENGTH = 240;
const WORLD = 200;

const WEAPONS = [
    { name: 'Револьвер', dmg: 34, rate: 0.42, mag: 6, magSize: 6, reload: 2.0, ammo: 24, range: 120 },
    { name: 'Винчестер', dmg: 55, rate: 1.0, mag: 10, magSize: 10, reload: 3.0, ammo: 0, range: 220 },
];
const RIFLE_PRICE = 100;
const SUPPLY_PRICE = 15;

function groundH(x, z) {
    let h = Math.sin(x * 0.02) * Math.cos(z * 0.025) * 3 + Math.sin(x * 0.05 + z * 0.03) * 1.5;
    const d = Math.hypot(x, z);
    const flat = Math.min(Math.max((d - 25) / 20, 0), 1);
    return 0.5 * (1 - flat) + h * flat;
}

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x87b0d8);
scene.fog = new THREE.Fog(0x87b0d8, 70, 240);

const camera = new THREE.PerspectiveCamera(75, window.innerWidth / window.innerHeight, 0.1, 600);
const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(window.innerWidth, window.innerHeight);
renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
document.body.appendChild(renderer.domElement);

window.addEventListener('resize', () => {
    camera.aspect = window.innerWidth / window.innerHeight;
    camera.updateProjectionMatrix();
    renderer.setSize(window.innerWidth, window.innerHeight);
});

const hemi = new THREE.HemisphereLight(0xcfe0ff, 0x9a8a60, 0.85);
scene.add(hemi);
const sun = new THREE.DirectionalLight(0xffeecc, 0.9);
sun.position.set(60, 90, 30);
scene.add(sun);

const terrainGeo = new THREE.PlaneGeometry(WORLD * 2, WORLD * 2, 72, 72);
terrainGeo.rotateX(-Math.PI / 2);
{
    const pos = terrainGeo.attributes.position;
    const colors = new Float32Array(pos.count * 3);
    for (let i = 0; i < pos.count; i++) {
        const x = pos.getX(i), z = pos.getZ(i);
        const h = groundH(x, z);
        pos.setY(i, h);
        let r, g, b;
        if (h < 1.0) { r = 0.72; g = 0.65; b = 0.44; }
        else if (h < 6) { r = 0.52; g = 0.62; b = 0.34; }
        else if (h < 9) { r = 0.5; g = 0.5; b = 0.36; }
        else { r = 0.56; g = 0.55; b = 0.56; }
        const v = 0.94 + 0.06 * Math.sin(x * 0.7) * Math.cos(z * 0.6);
        colors[i * 3] = r * v; colors[i * 3 + 1] = g * v; colors[i * 3 + 2] = b * v;
    }
    terrainGeo.setAttribute('color', new THREE.BufferAttribute(colors, 3));
    terrainGeo.computeVertexNormals();
}
const terrain = new THREE.Mesh(terrainGeo, new THREE.MeshLambertMaterial({ vertexColors: true }));
scene.add(terrain);

const obstacles = [];
const worldMeshes = [terrain];
function building(x, z, w, d, h, wallHex, roofHex) {
    const y = groundH(x, z);
    const wall = new THREE.Mesh(
        new THREE.BoxGeometry(w, h, d),
        new THREE.MeshLambertMaterial({ color: wallHex }));
    wall.position.set(x, y + h / 2, z);
    scene.add(wall);
    const roof = new THREE.Mesh(
        new THREE.BoxGeometry(w + 0.8, 0.3, d + 0.8),
        new THREE.MeshLambertMaterial({ color: roofHex }));
    roof.position.set(x, y + h + 0.2, z);
    scene.add(roof);
    const door = new THREE.Mesh(
        new THREE.PlaneGeometry(1.2, 2.3),
        new THREE.MeshLambertMaterial({ color: 0x3a2818 }));
    door.position.set(x, y + 1.15, z + d / 2 + 0.03);
    scene.add(door);
    obstacles.push({ x, z, hw: w / 2 + 0.5, hd: d / 2 + 0.5 });
    worldMeshes.push(wall, roof);
}
building(-8, -6, 10, 12, 4.5, 0xa0643c, 0x5a2d19);
building(2, 10, 11, 8, 3.8, 0x8c8c82, 0x46372a);
building(9, -4, 9, 9, 3.6, 0x96826a, 0x503220);
building(-16, 8, 8, 8, 3.4, 0x785a46, 0x4b2d19);
building(-2, -20, 9, 8, 3.4, 0x826950, 0x55321e);
building(18, 6, 8, 8, 3.6, 0x917355, 0x4b2d19);
[[13, 1], [-13, -10], [-6, 16], [10, 14]].forEach(([x, z]) => {
    const y = groundH(x, z);
    const c = new THREE.Mesh(new THREE.BoxGeometry(0.6, 2.6, 0.6),
        new THREE.MeshLambertMaterial({ color: 0x3c6e37 }));
    c.position.set(x, y + 1.3, z);
    scene.add(c);
    worldMeshes.push(c);
});

function makeHumanoid(coatHex, skinHex, hatHex, scale) {
    const g = new THREE.Group();
    const body = new THREE.Mesh(new THREE.BoxGeometry(0.55, 0.7, 0.3),
        new THREE.MeshLambertMaterial({ color: coatHex }));
    body.position.y = 1.25;
    const head = new THREE.Mesh(new THREE.BoxGeometry(0.33, 0.33, 0.33),
        new THREE.MeshLambertMaterial({ color: skinHex }));
    head.position.y = 1.75;
    const hat = new THREE.Mesh(new THREE.BoxGeometry(0.6, 0.09, 0.6),
        new THREE.MeshLambertMaterial({ color: hatHex }));
    hat.position.y = 1.95;
    const legL = new THREE.Mesh(new THREE.BoxGeometry(0.18, 0.75, 0.18),
        new THREE.MeshLambertMaterial({ color: 0x33333d }));
    legL.position.set(-0.14, 0.38, 0);
    const legR = legL.clone();
    legR.position.x = 0.14;
    g.add(body, head, hat, legL, legR);
    g.userData.legs = [legL, legR];
    g.scale.setScalar(scale || 1);
    return g;
}

const player = makeHumanoid(0x734d33, 0xd9a67c, 0x402a17, 1);
player.userData.kind = 'player';
player.position.set(4, groundH(4, 18), 18);
scene.add(player);

const MERCHANT = { x: 2, z: 16.5 };
const merchant = makeHumanoid(0xa68040, 0xd9a67c, 0x5a4526, 1);
merchant.userData.kind = 'npc';
merchant.position.set(MERCHANT.x, groundH(MERCHANT.x, MERCHANT.z), MERCHANT.z);
scene.add(merchant);

const CAMPS = [[60, -55], [-60, 55], [80, 15]];
const bandits = [];
function spawnBandit(camp) {
    const g = makeHumanoid(0x4d332e, 0xd9a67c, 0x262220, 1);
    g.userData.kind = 'bandit';
    const x = camp[0] + (Math.random() - 0.5) * 12;
    const z = camp[1] + (Math.random() - 0.5) * 12;
    g.position.set(x, groundH(x, z), z);
    scene.add(g);
    bandits.push({ group: g, hp: 70, cd: Math.random() * 2 + 1, dead: false, respawn: 0, camp });
}
CAMPS.forEach(camp => { for (let i = 0; i < 3; i++) spawnBandit(camp); });

const deer = [];
function spawnDeer() {
    const g = new THREE.Group();
    const mat = new THREE.MeshLambertMaterial({ color: 0x8c6138 });
    const body = new THREE.Mesh(new THREE.BoxGeometry(0.7, 0.8, 1.4), mat);
    body.position.y = 0.9;
    const head = new THREE.Mesh(new THREE.BoxGeometry(0.3, 0.3, 0.5), mat);
    head.position.set(0, 1.25, 0.85);
    const l1 = new THREE.Mesh(new THREE.BoxGeometry(0.14, 0.7, 0.14), mat);
    l1.position.set(-0.22, 0.35, -0.45);
    const l2 = l1.clone(); l2.position.x = 0.22;
    const l3 = l1.clone(); l3.position.z = 0.45;
    const l4 = l1.clone(); l4.position.set(0.22, 0.35, 0.45);
    g.add(body, head, l1, l2, l3, l4);
    g.userData.kind = 'deer';
    const x = (Math.random() - 0.5) * 160;
    const z = (Math.random() - 0.5) * 160;
    g.position.set(x, groundH(x, z), z);
    scene.add(g);
    deer.push({ group: g, hp: 40, dead: false, target: null, wait: 0, respawn: 0, legs: [l1, l2, l3, l4] });
}
for (let i = 0; i < 6; i++) spawnDeer();

let money = 60, kills = 0, rifleOwned = false;
try {
    const saved = JSON.parse(localStorage.getItem('dnh_save') || '{}');
    if (typeof saved.money === 'number') money = saved.money;
    if (typeof saved.kills === 'number') kills = saved.kills;
    rifleOwned = !!saved.rifle;
} catch (e) { }
function saveGame() {
    try { localStorage.setItem('dnh_save', JSON.stringify({ money, kills, rifleOwned })); } catch (e) { }
}

const playerState = {
    hp: 100, weapon: 0,
    mag: [WEAPONS[0].mag, 0],
    reserve: [WEAPONS[0].ammo, 0],
    cd: 0, reloading: 0, walkPhase: 0, dead: false, regen: 0,
};
if (rifleOwned) playerState.mag[1] = WEAPONS[1].mag;

let yaw = Math.PI, pitch = 0.3;
const CAM_DIST = 6.5;

const joyState = { active: false, id: null, ox: 0, oy: 0, x: 0, y: 0 };
const lookState = { active: false, id: null, lx: 0, ly: 0 };
const keys = {};

const joyEl = document.getElementById('joy');
const knobEl = document.getElementById('knob');

function joyStart(id, x, y) {
    joyState.active = true; joyState.id = id;
    joyState.ox = x; joyState.oy = y; joyState.x = 0; joyState.y = 0;
    joyEl.style.display = 'block';
    joyEl.style.left = (x - 60) + 'px';
    joyEl.style.top = (y - 60) + 'px';
    knobEl.style.transform = 'translate(0px, 0px)';
}
function joyMove(x, y) {
    let dx = x - joyState.ox, dy = y - joyState.oy;
    const len = Math.hypot(dx, dy);
    if (len > 55) { dx *= 55 / len; dy *= 55 / len; }
    joyState.x = dx / 55; joyState.y = dy / 55;
    knobEl.style.transform = 'translate(' + dx + 'px,' + dy + 'px)';
}
function joyEnd() {
    joyState.active = false; joyState.x = 0; joyState.y = 0;
    joyEl.style.display = 'none';
}

function onTouchStart(e) {
    for (const t of e.changedTouches) {
        if (t.clientX < window.innerWidth * 0.4 && !joyState.active) {
            joyStart(t.identifier, t.clientX, t.clientY);
        } else if (!lookState.active) {
            lookState.active = true; lookState.id = t.identifier;
            lookState.lx = t.clientX; lookState.ly = t.clientY;
        }
    }
    e.preventDefault();
}
function onTouchMove(e) {
    for (const t of e.changedTouches) {
        if (joyState.active && t.identifier === joyState.id) joyMove(t.clientX, t.clientY);
        else if (lookState.active && t.identifier === lookState.id) {
            yaw -= (t.clientX - lookState.lx) * 0.006;
            pitch = Math.min(Math.max(pitch + (t.clientY - lookState.ly) * 0.005, 0.05), 1.1);
            lookState.lx = t.clientX; lookState.ly = t.clientY;
        }
    }
    e.preventDefault();
}
function onTouchEnd(e) {
    for (const t of e.changedTouches) {
        if (joyState.active && t.identifier === joyState.id) joyEnd();
        else if (lookState.active && t.identifier === lookState.id) lookState.active = false;
    }
}
renderer.domElement.addEventListener('touchstart', onTouchStart, { passive: false });
renderer.domElement.addEventListener('touchmove', onTouchMove, { passive: false });
renderer.domElement.addEventListener('touchend', onTouchEnd);
renderer.domElement.addEventListener('touchcancel', onTouchEnd);

let mouseDown = false;
renderer.domElement.addEventListener('mousedown', e => { mouseDown = true; });
window.addEventListener('mouseup', () => { mouseDown = false; });
window.addEventListener('mousemove', e => {
    if (!mouseDown) return;
    yaw -= e.movementX * 0.004;
    pitch = Math.min(Math.max(pitch + e.movementY * 0.003, 0.05), 1.1);
});
window.addEventListener('keydown', e => {
    keys[e.code] = true;
    if (e.code === 'KeyR') reload();
    if (e.code === 'Digit1') switchWeapon(0);
    if (e.code === 'Digit2') switchWeapon(1);
    if (e.code === 'Space') shoot();
});
window.addEventListener('keyup', e => { keys[e.code] = false; });

const fireBtn = document.getElementById('fire');
const reloadBtn = document.getElementById('reload');
const swapBtn = document.getElementById('swap');
const buyBtn = document.getElementById('buy');
fireBtn.addEventListener('touchstart', e => { e.preventDefault(); shoot(); });
reloadBtn.addEventListener('touchstart', e => { e.preventDefault(); reload(); });
swapBtn.addEventListener('touchstart', e => { e.preventDefault(); switchWeapon(playerState.weapon === 0 ? 1 : 0); });
buyBtn.addEventListener('touchstart', e => { e.preventDefault(); buy(); });
fireBtn.addEventListener('mousedown', e => { e.preventDefault(); shoot(); });
reloadBtn.addEventListener('mousedown', e => { e.preventDefault(); reload(); });
swapBtn.addEventListener('mousedown', e => { e.preventDefault(); switchWeapon(playerState.weapon === 0 ? 1 : 0); });
buyBtn.addEventListener('mousedown', e => { e.preventDefault(); buy(); });

let audioCtx = null;
function playTone(freq, dur, type, vol) {
    try {
        if (!audioCtx) audioCtx = new (window.AudioContext || window.webkitAudioContext)();
        const o = audioCtx.createOscillator();
        const g = audioCtx.createGain();
        o.type = type || 'square';
        o.frequency.value = freq;
        g.gain.setValueAtTime(vol || 0.08, audioCtx.currentTime);
        g.gain.exponentialRampToValueAtTime(0.0001, audioCtx.currentTime + dur);
        o.connect(g); g.connect(audioCtx.destination);
        o.start(); o.stop(audioCtx.currentTime + dur);
    } catch (e) { }
}
function playShot() {
    playTone(90, 0.12, 'sawtooth', 0.15);
    playTone(45, 0.18, 'triangle', 0.12);
}

const particles = [];
function spawnParticles(pos, hex, count, speed, size) {
    for (let i = 0; i < count; i++) {
        const m = new THREE.Mesh(new THREE.BoxGeometry(size, size, size),
            new THREE.MeshBasicMaterial({ color: hex }));
        m.position.copy(pos);
        scene.add(m);
        particles.push({
            mesh: m, ttl: 0.7,
            vx: (Math.random() - 0.5) * speed,
            vy: Math.random() * speed * 0.7,
            vz: (Math.random() - 0.5) * speed,
        });
    }
}
const tracers = [];
function spawnTracer(a, b, hex) {
    const geo = new THREE.BufferGeometry().setFromPoints([a.clone(), b.clone()]);
    const line = new THREE.Line(geo, new THREE.LineBasicMaterial({ color: hex || 0xffe08a }));
    scene.add(line);
    tracers.push({ line, ttl: 0.07 });
}

const raycaster = new THREE.Raycaster();
function shoot() {
    if (playerState.dead || playerState.cd > 0 || playerState.reloading > 0) return;
    const w = WEAPONS[playerState.weapon];
    if (playerState.mag[playerState.weapon] <= 0) {
        playTone(1200, 0.05, 'square', 0.05);
        return;
    }
    playerState.mag[playerState.weapon]--;
    playerState.cd = w.rate;
    playShot();
    const dir = new THREE.Vector3();
    camera.getWorldDirection(dir);
    raycaster.set(camera.position.clone(), dir);
    raycaster.far = w.range;
    const targets = worldMeshes.concat(
        bandits.filter(b => !b.dead).map(b => b.group),
        deer.filter(d => !d.dead).map(d => d.group));
    const hits = raycaster.intersectObjects(targets, true);
    const muzzle = player.position.clone().add(new THREE.Vector3(0, 1.4, 0));
    let end = camera.position.clone().add(dir.clone().multiplyScalar(w.range));
    if (hits.length > 0) {
        end = hits[0].point;
        let obj = hits[0].object;
        while (obj && !obj.userData.kind) obj = obj.parent;
        if (obj && (obj.userData.kind === 'bandit' || obj.userData.kind === 'deer')) {
            const target = obj.userData.kind === 'bandit'
                ? bandits.find(b => b.group === obj)
                : deer.find(d => d.group === obj);
            if (target) {
                target.hp -= w.dmg;
                spawnParticles(end, 0xaa2222, 5, 3, 0.09);
                playTone(200, 0.06, 'square', 0.06);
                if (target.hp <= 0) killTarget(obj.userData.kind, target);
            }
        } else {
            spawnParticles(end, 0x9a9178, 3, 2, 0.07);
        }
    }
    spawnTracer(muzzle, end);
    updateHud();
}
function killTarget(kind, target) {
    target.dead = true;
    target.group.rotation.z = Math.PI / 2;
    target.group.position.y += 0.3;
    target.respawn = 25;
    if (kind === 'bandit') { money += 15; kills += 1; }
    else money += 10;
    playTone(150, 0.2, 'triangle', 0.08);
    saveGame();
    updateHud();
}
function reload() {
    if (playerState.dead || playerState.reloading > 0) return;
    const i = playerState.weapon, w = WEAPONS[i];
    if (playerState.mag[i] >= w.magSize || playerState.reserve[i] <= 0) return;
    playerState.reloading = w.reload;
    playTone(700, 0.08, 'square', 0.06);
    updateHud();
}
function switchWeapon(i) {
    if (i === 1 && !rifleOwned) return;
    playerState.weapon = i;
    playerState.reloading = 0;
    playTone(500, 0.06, 'square', 0.05);
    updateHud();
}
function buy() {
    const d = Math.hypot(player.position.x - MERCHANT.x, player.position.z - MERCHANT.z);
    if (d > 5) return;
    if (!rifleOwned) {
        if (money < RIFLE_PRICE) return notify('Не хватает денег на винчестер ($100)');
        money -= RIFLE_PRICE;
        rifleOwned = true;
        playerState.mag[1] = WEAPONS[1].mag;
        notify('Куплен винчестер! Кнопка 🔁');
    } else {
        if (money < SUPPLY_PRICE) return notify('Не хватает денег ($15)');
        money -= SUPPLY_PRICE;
        playerState.reserve[0] += 12;
        if (rifleOwned) playerState.reserve[1] += 8;
        playerState.hp = Math.min(100, playerState.hp + 25);
        notify('Патроны + аптечка');
    }
    playTone(900, 0.1, 'triangle', 0.07);
    saveGame();
    updateHud();
}
function notify(text) {
    const el = document.getElementById('notify');
    el.textContent = text;
    el.style.opacity = 1;
    clearTimeout(notify._t);
    notify._t = setTimeout(() => { el.style.opacity = 0; }, 2500);
}

const hpFill = document.getElementById('hp-fill');
const ammoEl = document.getElementById('ammo');
const moneyEl = document.getElementById('money');
const killsEl = document.getElementById('kills');
const buyBtnEl = document.getElementById('buy');
function updateHud() {
    const w = WEAPONS[playerState.weapon];
    hpFill.style.width = Math.max(0, playerState.hp) + '%';
    const rel = playerState.reloading > 0 ? ' ...' : '';
    ammoEl.textContent = w.name + ' ' + playerState.mag[playerState.weapon] + '/' + w.magSize +
        ' (' + playerState.reserve[playerState.weapon] + ')' + rel;
    moneyEl.textContent = '$' + money;
    killsEl.textContent = 'Бандиты: ' + kills;
}

const deathOverlay = document.getElementById('death');
function die() {
    playerState.dead = true;
    deathOverlay.style.display = 'flex';
}
deathOverlay.addEventListener('touchstart', respawn);
deathOverlay.addEventListener('mousedown', respawn);
function respawn() {
    playerState.dead = false;
    playerState.hp = 100;
    money = Math.max(0, money - 20);
    player.position.set(4, groundH(4, 18), 18);
    deathOverlay.style.display = 'none';
    saveGame();
    updateHud();
}

function blocked(x, z) {
    for (const o of obstacles) {
        if (Math.abs(x - o.x) < o.hw && Math.abs(z - o.z) < o.hd) return true;
    }
    return false;
}

let dayT = 0.3;
const dayCol = new THREE.Color(0x87b0d8);
const nightCol = new THREE.Color(0x141a30);
const tmpCol = new THREE.Color();

function updatePlayer(dt) {
    if (playerState.dead) return;
    let mx = 0, mz = 0;
    if (joyState.active) { mx = joyState.x; mz = joyState.y; }
    if (keys['KeyW'] || keys['ArrowUp']) mz -= 1;
    if (keys['KeyS'] || keys['ArrowDown']) mz += 1;
    if (keys['KeyA'] || keys['ArrowLeft']) mx -= 1;
    if (keys['KeyD'] || keys['ArrowRight']) mx += 1;
    const len = Math.hypot(mx, mz);
    if (len > 1) { mx /= len; mz /= len; }
    const a = yaw;
    const fx = -Math.sin(a), fz = -Math.cos(a);
    const rx = Math.cos(a), rz = -Math.sin(a);
    const vx = (fx * -mz + rx * mx) * 6.5;
    const vz = (fz * -mz + rz * mx) * 6.5;
    const nx = player.position.x + vx * dt;
    const nz = player.position.z + vz * dt;
    if (!blocked(nx, player.position.z) && Math.abs(nx) < WORLD - 4) player.position.x = nx;
    if (!blocked(player.position.x, nz) && Math.abs(nz) < WORLD - 4) player.position.z = nz;
    player.position.y = groundH(player.position.x, player.position.z);
    if (len > 0.1) {
        playerState.walkPhase += dt * 9;
        const targetRot = Math.atan2(vx, vz);
        let diff = targetRot - player.rotation.y;
        while (diff > Math.PI) diff -= Math.PI * 2;
        while (diff < -Math.PI) diff += Math.PI * 2;
        player.rotation.y += diff * Math.min(1, dt * 10);
    } else playerState.walkPhase = 0;
    const swing = Math.sin(playerState.walkPhase) * 0.5;
    player.userData.legs[0].rotation.x = swing;
    player.userData.legs[1].rotation.x = -swing;

    if (playerState.hp < 100) {
        playerState.regen += dt;
        if (playerState.regen > 3) { playerState.hp += 2 * dt; updateHud(); }
    }
    if (playerState.cd > 0) playerState.cd -= dt;
    if (playerState.reloading > 0) {
        playerState.reloading -= dt;
        if (playerState.reloading <= 0) {
            const i = playerState.weapon, w = WEAPONS[i];
            const take = Math.min(w.magSize - playerState.mag[i], playerState.reserve[i]);
            playerState.mag[i] += take;
            playerState.reserve[i] -= take;
            updateHud();
        }
    }
    if (playerState.hp <= 0) die();
    const nearMerchant = Math.hypot(player.position.x - MERCHANT.x, player.position.z - MERCHANT.z) < 5;
    buyBtnEl.style.display = nearMerchant ? 'flex' : 'none';
    buyBtnEl.textContent = rifleOwned ? '🛒 $15' : '🛒 Винчестер $100';
}

function updateBandits(dt) {
    for (const b of bandits) {
        if (b.dead) {
            b.respawn -= dt;
            if (b.respawn <= 0) {
                b.dead = false;
                b.hp = 70;
                b.group.rotation.z = 0;
                const x = b.camp[0] + (Math.random() - 0.5) * 12;
                const z = b.camp[1] + (Math.random() - 0.5) * 12;
                b.group.position.set(x, groundH(x, z), z);
            }
            continue;
        }
        const g = b.group;
        g.position.y = groundH(g.position.x, g.position.z);
        const dx = player.position.x - g.position.x;
        const dz = player.position.z - g.position.z;
        const dist = Math.hypot(dx, dz);
        if (!playerState.dead && dist < 35) {
            const targetRot = Math.atan2(dx, dz);
            g.rotation.y = targetRot;
            if (dist > 14) {
                g.position.x += dx / dist * 3.5 * dt;
                g.position.z += dz / dist * 3.5 * dt;
            }
            b.cd -= dt;
            if (b.cd <= 0 && dist < 30) {
                b.cd = 1.4 + Math.random();
                const from = g.position.clone().add(new THREE.Vector3(0, 1.4, 0));
                const to = player.position.clone().add(new THREE.Vector3(0, 1.3, 0));
                spawnTracer(from, to.add(new THREE.Vector3(
                    (Math.random() - 0.5) * 2, (Math.random() - 0.5) * 2, (Math.random() - 0.5) * 2)), 0xff8855);
                playTone(120, 0.08, 'sawtooth', 0.04);
                if (Math.random() < Math.max(0.1, 0.55 - dist / 80)) {
                    playerState.hp -= 8;
                    flashDamage();
                    updateHud();
                }
            }
        }
        const walk = dist < 35 && dist > 14;
        const swing = walk ? Math.sin(performance.now() * 0.008) * 0.4 : 0;
        g.userData.legs[0].rotation.x = swing;
        g.userData.legs[1].rotation.x = -swing;
    }
}

function updateDeer(dt) {
    for (const d of deer) {
        if (d.dead) {
            d.respawn -= dt;
            if (d.respawn <= 0) {
                d.dead = false;
                d.hp = 40;
                d.group.rotation.z = 0;
                const x = (Math.random() - 0.5) * 160;
                const z = (Math.random() - 0.5) * 160;
                d.group.position.set(x, groundH(x, z), z);
            }
            continue;
        }
        const g = d.group;
        g.position.y = groundH(g.position.x, g.position.z);
        const pdx = player.position.x - g.position.x;
        const pdz = player.position.z - g.position.z;
        const pdist = Math.hypot(pdx, pdz);
        if (pdist < 14) {
            g.rotation.y = Math.atan2(-pdx, -pdz);
            g.position.x -= pdx / pdist * 7 * dt;
            g.position.z -= pdz / pdist * 7 * dt;
        } else {
            if (d.wait > 0) { d.wait -= dt; continue; }
            if (!d.target || Math.hypot(d.target[0] - g.position.x, d.target[1] - g.position.z) < 1) {
                d.target = [g.position.x + (Math.random() - 0.5) * 30, g.position.z + (Math.random() - 0.5) * 30];
                d.wait = Math.random() * 4;
                continue;
            }
            const tdx = d.target[0] - g.position.x;
            const tdz = d.target[1] - g.position.z;
            g.rotation.y = Math.atan2(tdx, tdz);
            g.position.x += tdx / Math.hypot(tdx, tdz) * 2 * dt;
            g.position.z += tdz / Math.hypot(tdx, tdz) * 2 * dt;
        }
    }
}

function updateEffects(dt) {
    for (let i = particles.length - 1; i >= 0; i--) {
        const p = particles[i];
        p.ttl -= dt;
        if (p.ttl <= 0) {
            scene.remove(p.mesh);
            particles.splice(i, 1);
            continue;
        }
        p.vy -= 12 * dt;
        p.mesh.position.x += p.vx * dt;
        p.mesh.position.y += p.vy * dt;
        p.mesh.position.z += p.vz * dt;
    }
    for (let i = tracers.length - 1; i >= 0; i--) {
        const t = tracers[i];
        t.ttl -= dt;
        if (t.ttl <= 0) {
            scene.remove(t.line);
            tracers.splice(i, 1);
        }
    }
}

function updateDayNight(dt) {
    dayT = (dayT + dt / DAY_LENGTH) % 1;
    const ang = dayT * Math.PI * 2;
    const daylight = Math.max(0, Math.sin(ang));
    sun.position.set(Math.cos(ang) * 100, Math.max(Math.sin(ang), 0.08) * 120, 35);
    sun.intensity = 0.25 + daylight * 0.75;
    hemi.intensity = 0.25 + daylight * 0.6;
    tmpCol.copy(nightCol).lerp(dayCol, Math.min(1, daylight * 1.4 + 0.08));
    scene.background.copy(tmpCol);
    scene.fog.color.copy(tmpCol);
}

const damageOverlay = document.getElementById('damage');
function flashDamage() {
    damageOverlay.style.opacity = 0.35;
    setTimeout(() => { damageOverlay.style.opacity = 0; }, 120);
}

function updateCamera() {
    const target = player.position;
    const cp = Math.cos(pitch);
    camera.position.set(
        target.x + Math.sin(yaw) * cp * CAM_DIST,
        target.y + 2 + Math.sin(pitch) * CAM_DIST,
        target.z + Math.cos(yaw) * cp * CAM_DIST);
    camera.lookAt(target.x, target.y + 1.6, target.z);
}

const clock = new THREE.Clock();
function animate() {
    requestAnimationFrame(animate);
    const dt = Math.min(clock.getDelta(), 0.05);
    updatePlayer(dt);
    updateBandits(dt);
    updateDeer(dt);
    updateEffects(dt);
    updateDayNight(dt);
    updateCamera();
    renderer.render(scene, camera);
}

updateHud();
notify('Добро пожаловать в Dust & Honor!');
animate();
