const fs = require('fs');
const vm = require('vm');
const path = require('path');

const root = path.resolve(__dirname, '..');
const threeSrc = fs.readFileSync('/tmp/three.min.js', 'utf8');
const gameSrc = fs.readFileSync(path.join(root, 'mobile', 'game.js'), 'utf8');

const elements = {};
function fakeEl() {
    return {
        style: {}, textContent: '',
        addEventListener() {}, appendChild() {},
        setAttribute() {}, getBoundingClientRect() { return { left: 0, top: 0, width: 100, height: 100 }; },
    };
}

let rafCb = null;
const ctx = {
    console, JSON, Math, Date, Object, Array, Number, String, Boolean, Error, TypeError,
    parseInt, parseFloat, isNaN, isFinite, Infinity, NaN,
    performance, setTimeout, clearTimeout, setInterval, clearInterval,
    devicePixelRatio: 1,
    requestAnimationFrame(cb) { rafCb = cb; return 1; },
    cancelAnimationFrame() {},
    localStorage: { _s: {}, getItem(k) { return this._s[k] || null; }, setItem(k, v) { this._s[k] = String(v); } },
};
ctx.window = ctx;
ctx.self = ctx;
ctx.globalThis = ctx;
ctx.document = {
    createElement: fakeEl,
    getElementById(id) { return elements[id] || (elements[id] = fakeEl()); },
    body: fakeEl('body'),
    addEventListener() {},
};
ctx.window.addEventListener = () => {};

vm.createContext(ctx);
vm.runInContext(threeSrc, ctx, { filename: 'three.min.js' });
vm.runInContext(`
    THREE.WebGLRenderer = function () {
        return { setSize() {}, setPixelRatio() {}, domElement: { addEventListener() {}, style: {} }, render() {} };
    };
`, ctx);
vm.runInContext(gameSrc, ctx, { filename: 'game.js' });

function frames(n) {
    for (let i = 0; i < n; i++) {
        const cb = rafCb;
        rafCb = null;
        if (!cb) throw new Error('animate loop died');
        cb();
    }
}

frames(10);
console.log('OK: game booted and rendered 10 frames');

const z0 = vm.runInContext('player.position.z', ctx);
vm.runInContext(`keys['KeyW'] = true;`, ctx);
frames(120);
vm.runInContext(`keys['KeyW'] = false;`, ctx);
const z1 = vm.runInContext('player.position.z', ctx);
if (Math.abs(z1 - z0) < 0.05) throw new Error('player did not move');
console.log('OK: movement works, z:', z0.toFixed(2), '->', z1.toFixed(2));

const mag0 = vm.runInContext('playerState.mag[0]', ctx);
vm.runInContext(`
    player.rotation.y = Math.PI;
    player.position.set(60, groundH(60, -55), -55);
    bandits[0].group.position.set(60, groundH(60, -55), -50);
    camera.position.set(60, 4, -60);
`, ctx);
vm.runInContext(`
    camera.lookAt(bandits[0].group.position);
    shoot();
`, ctx);
frames(5);
const mag1 = vm.runInContext('playerState.mag[0]', ctx);
if (mag1 !== mag0 - 1) throw new Error('shot not consumed: ' + mag0 + ' -> ' + mag1);
console.log('OK: shooting consumes ammo');

vm.runInContext('killTarget("bandit", bandits[0]);', ctx);
const money1 = vm.runInContext('money', ctx);
if (money1 < 15) throw new Error('bounty not paid: ' + money1);
frames(30);
console.log('OK: bandit kill pays bounty, money =', money1);

vm.runInContext(`
    playerState.mag[0] = 0;
    playerState.reserve[0] = 12;
    reload();
    playerState.reloading = 1e-9;
`, ctx);
console.log('reload state:', vm.runInContext('JSON.stringify({mag:playerState.mag, res:playerState.reserve, w:playerState.weapon, reloading:playerState.reloading, dead:playerState.dead, hp:playerState.hp})', ctx));
frames(10);
console.log('after reload frames:', vm.runInContext('JSON.stringify({mag:playerState.mag, reloading:playerState.reloading, dead:playerState.dead})', ctx));
const mag2 = vm.runInContext('playerState.mag[0]', ctx);
if (mag2 !== 6) throw new Error('reload failed: ' + mag2);
console.log('OK: reload fills magazine');

vm.runInContext('playerState.hp = 0;', ctx);
frames(3);
const dead = vm.runInContext('playerState.dead', ctx);
if (!dead) throw new Error('player did not die');
vm.runInContext('respawn();', ctx);
const hp = vm.runInContext('playerState.hp', ctx);
if (hp !== 100) throw new Error('respawn failed');
console.log('OK: death and respawn');

vm.runInContext(`
    money = 200;
    player.position.set(2, groundH(2, 16), 16);
    buy();
`, ctx);
const rifle = vm.runInContext('rifleOwned', ctx);
if (!rifle) throw new Error('rifle not purchased');
vm.runInContext('switchWeapon(1); shoot();', ctx);
frames(5);
console.log('OK: shop purchase and rifle shot');

frames(200);
console.log('MOBILE TEST PASSED');
