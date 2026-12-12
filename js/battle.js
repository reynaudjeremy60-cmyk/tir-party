// Scène de combat : terrain destructible, physique des projectiles, tours de jeu et IA.
/* global Phaser */
import { W, H, WORLDS, weaponById } from './data.js';
import * as Art from './art.js';
import { sfx } from './sfx.js';

const G = 900, VMAX = 1050, DT = 1 / 120, TURN_TIME = 30, BED = H - 30;
const AI_LEVELS = [{ sa: 0.15, sp: 0.11 }, { sa: 0.06, sp: 0.045 }, { sa: 0.02, sp: 0.014 }];
const LEGO_CHILD = { id: 'lego', dmg: 13, radius: 26 };

/* ---------- Terrain ---------- */

class Terrain {
  constructor(scene, world) {
    if (scene.textures.exists('terrain')) scene.textures.remove('terrain');
    this.tex = scene.textures.createCanvas('terrain', W, H);
    this.ctx = this.tex.getContext();
    this.ctx.drawImage(scene.textures.get('ter-' + world).getSourceImage(), 0, 0);
    const d = this.ctx.getImageData(0, 0, W, H).data;
    this.mask = new Uint8Array(W * H);
    for (let i = 0; i < W * H; i++) this.mask[i] = d[i * 4 + 3] > 100 ? 1 : 0;
    this.tex.refresh();
  }
  solid(x, y) {
    x |= 0; y |= 0;
    if (x < 0 || x >= W || y < 0) return false;
    if (y >= BED) return true;
    return this.mask[y * W + x] === 1;
  }
  groundY(x, from) {
    x = Math.max(0, Math.min(W - 1, x | 0));
    for (let y = Math.max(0, from | 0); y < BED; y++) if (this.mask[y * W + x]) return y;
    return BED;
  }
  carve(cx, cy, r) {
    const c = this.ctx;
    c.save(); c.beginPath(); c.rect(0, 0, W, BED - 2); c.clip();
    c.globalCompositeOperation = 'source-atop'; c.fillStyle = 'rgba(35,22,30,0.5)';
    c.beginPath(); c.arc(cx, cy, r + 8, 0, 7); c.fill();
    c.globalCompositeOperation = 'destination-out'; c.fillStyle = '#000';
    c.beginPath(); c.arc(cx, cy, r, 0, 7); c.fill();
    c.restore();
    const x0 = Math.max(0, Math.floor(cx - r)), x1 = Math.min(W - 1, Math.ceil(cx + r));
    const y0 = Math.max(0, Math.floor(cy - r)), y1 = Math.min(BED - 3, Math.ceil(cy + r));
    for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) {
      if ((x - cx) * (x - cx) + (y - cy) * (y - cy) < r * r) this.mask[y * W + x] = 0;
    }
    this.tex.refresh();
  }
}

/* ---------- Physique (partagée par le jeu et par les simulations de l'IA) ---------- */

function newProj(w, x, y, angle, power, owner) {
  const v = VMAX * power * (w.speed || 1);
  return { w, x, y, vx: Math.cos(angle) * v, vy: Math.sin(angle) * v, t: 0, owner, gm: w.grav == null ? 1 : w.grav, wm: w.wind == null ? 1 : w.wind };
}
function dive(p) { p.dived = true; p.vx *= 0.15; p.vy = 780; p.gm = 1; p.wm = 0.2; }
const tankCenter = t => ({ x: t.x, y: t.y - 22 * t.scale, r: 25 * t.scale });

// Avance un projectile d'un pas. Renvoie null, 'boom', 'out', 'split' ou 'bounce'.
function stepProj(p, env) {
  const w = p.w;
  p.t += DT;
  if (p.rest) return p.t >= w.fuse ? 'boom' : null;
  p.vy += G * p.gm * DT;
  p.vx += env.wind * 130 * p.wm * DT;
  if (w.split && !p.hasSplit && p.vy >= 0) { p.hasSplit = true; return 'split'; }
  const nx = p.x + p.vx * DT, ny = p.y + p.vy * DT;
  if (w.dive && !p.dived && env.autoDiveX != null && p.t > 0.3 && Math.abs(nx - env.autoDiveX) < 16) dive(p);
  for (let i = 0; i < env.tanks.length; i++) {
    const t = env.tanks[i];
    if (!t.alive || (i === p.owner && p.t < 0.3)) continue;
    const c = tankCenter(t);
    if ((nx - c.x) ** 2 + (ny - c.y) ** 2 < (c.r + 5) ** 2) { p.x = nx; p.y = ny; return 'boom'; }
  }
  const ter = env.terrain;
  if (ter.solid(nx, ny) || ter.solid((p.x + nx) / 2, (p.y + ny) / 2)) {
    if (!w.bounce) { p.x = nx; p.y = ny; return 'boom'; }
    let ax = 0, ay = 0;
    for (let k = 0; k < 12; k++) {
      const a = k * Math.PI / 6, dx = Math.cos(a), dy = Math.sin(a);
      if (ter.solid(nx + dx * 7, ny + dy * 7)) { ax -= dx; ay -= dy; }
    }
    const len = Math.hypot(ax, ay);
    if (len < 0.01) { ax = 0; ay = -1; } else { ax /= len; ay /= len; }
    const vn = p.vx * ax + p.vy * ay;
    if (vn < 0) { p.vx = (p.vx - 1.5 * vn * ax) * 0.8; p.vy = (p.vy - 1.5 * vn * ay) * 0.8; }
    if (Math.hypot(p.vx, p.vy) < 60 && ay < -0.4) { p.rest = true; p.vx = p.vy = 0; }
    return p.t >= w.fuse ? 'boom' : 'bounce';
  }
  p.x = nx; p.y = ny;
  if (w.fuse && p.t >= w.fuse) return 'boom';
  if (nx < -160 || nx > W + 160 || ny > H + 60 || p.t > 14) return 'out';
  return null;
}
function splitProj(p) {
  const kids = [];
  for (let i = 0; i < p.w.split; i++) {
    kids.push({ w: LEGO_CHILD, x: p.x, y: p.y, vx: p.vx + (i - (p.w.split - 1) / 2) * 55, vy: p.vy, t: 0.3, owner: p.owner, gm: 1, wm: 1 });
  }
  return kids;
}
function blastDamage(w, bx, by, tank, mul) {
  const c = tankCenter(tank), reach = w.radius + c.r, d = Math.hypot(bx - c.x, by - c.y);
  if (d >= reach) return 0;
  return Math.max(1, Math.round(w.dmg * mul * (0.35 + 0.65 * (1 - d / reach))));
}
// Simule un tir complet et renvoie la liste des explosions.
function simulate(w, x, y, angle, power, owner, env) {
  let list = [newProj(w, x, y, angle, power, owner)];
  const booms = [];
  let guard = 0;
  while (list.length && guard++ < 4000) {
    const next = [];
    for (const p of list) {
      const ev = stepProj(p, env);
      if (ev === 'boom') booms.push({ x: p.x, y: p.y, w: p.w });
      else if (ev === 'split') next.push(...splitProj(p));
      else if (ev !== 'out') next.push(p);
    }
    list = next;
  }
  return booms;
}
function mulberry(seed) {
  let a = seed >>> 0;
  return () => { a = (a + 0x6D2B79F5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
const local = t => !!t && t.ai == null && !t.remote;
const gauss = () => (Math.random() + Math.random() + Math.random() + Math.random() - 2) / 0.58;

/* ---------- Scène ---------- */

export class BattleScene extends Phaser.Scene {
  constructor() { super('battle'); }
  init(cfg) { this.cfg = cfg; }
  preload() { Art.preload(this, this.cfg.world, this.cfg.players.map(p => p.color)); }

  create() {
    const cfg = this.cfg, world = WORLDS[cfg.world];
    this.world = world;
    Art.ensureCommon(this);
    this.add.image(0, 0, 'bg-' + world.id).setOrigin(0);
    this.terrain = new Terrain(this, world.id);
    this.add.image(0, 0, 'terrain').setOrigin(0).setDepth(2);

    this.tanks = cfg.players.map((pl, i) => {
      const s = (pl.scale || 1) * 1.18, x = world.spawns[i];
      const t = {
        idx: i, name: pl.name, color: pl.color, ai: pl.ai, remote: !!pl.remote, scale: s, x, y: this.terrain.groundY(x, 0), drawY: 0,
        hp: pl.hp, maxHp: pl.hp, dmgMul: pl.dmgMul || 1, fuelMax: 150 * (pl.fuel || 1), fuel: 0,
        angle: i === 0 ? -0.9 : -Math.PI + 0.9, power: 0.6, facing: i === 0 ? 1 : -1, alive: true, tilt: 0,
        weapons: pl.weapons.map(id => ({ id, ammo: weaponById(id).ammo })), weapon: 'bille', dealt: 0
      };
      t.drawY = t.y;
      t.shadow = this.add.image(0, 0, 'soft').setTint(0x000000).setAlpha(0.45).setScale(1.9 * s, 0.32 * s).setDepth(3);
      t.barrel = this.add.image(0, 0, 'barrel-' + pl.color).setOrigin(0.1667, 0.5).setScale(0.4 * s).setDepth(4);
      t.body = this.add.image(0, 0, 'tank-' + pl.color).setOrigin(0.5, 0.875).setScale(0.4 * s).setDepth(5);
      return t;
    });

    this.gfx = this.add.graphics().setDepth(8);
    this.bars = this.add.graphics().setDepth(9);
    this.arrow = this.add.image(0, 0, 'arrow').setDepth(9);
    this.tweens.add({ targets: this.arrow, scale: 0.8, duration: 450, yoyo: true, repeat: -1 });

    this.fxFire = this.add.particles(0, 0, 'soft', { emitting: false, speed: { min: 60, max: 420 }, lifespan: { min: 300, max: 700 }, scale: { start: 0.9, end: 0 }, tint: [0xFFC533, 0xFF8A3D, 0xEF4B3F, 0xFFF4D6], blendMode: 'ADD', gravityY: -80 }).setDepth(10);
    this.fxSmoke = this.add.particles(0, 0, 'soft', { emitting: false, speed: { min: 20, max: 120 }, lifespan: { min: 600, max: 1200 }, scale: { start: 0.6, end: 1.8 }, alpha: { start: 0.5, end: 0 }, tint: 0x3A3F63, gravityY: -60 }).setDepth(9);
    this.fxBits = this.add.particles(0, 0, 'bit', { emitting: false, speed: { min: 150, max: 520 }, angle: { min: 200, max: 340 }, lifespan: { min: 600, max: 1100 }, rotate: { min: 0, max: 360 }, scale: { start: 1, end: 0.4 }, gravityY: 900, tint: [0xFFC533, 0xEF4B3F, 0x35C2A1, 0x4F8DF5, 0xFFF4D6, 0xFF8FC7] }).setDepth(10);
    this.fxWater = this.add.particles(0, 0, 'dot', { emitting: false, speed: { min: 120, max: 560 }, angle: { min: 190, max: 350 }, lifespan: { min: 500, max: 1000 }, scale: { start: 0.9, end: 0.2 }, gravityY: 1000, tint: [0x4F8DF5, 0x9CC8FF, 0xFFFFFF] }).setDepth(10);
    this.fxTrail = this.add.particles(0, 0, 'soft', { emitting: false, speed: 0, lifespan: 350, scale: { start: 0.28, end: 0 }, alpha: { start: 0.7, end: 0 }, tint: 0xFFF4D6 }).setDepth(6);

    this.projs = []; this.turn = -1; this.state = 'intro'; this.wind = 0; this.moveDir = 0; this.message = '';
    this.dragging = false; this.timeLeft = TURN_TIME; this.acc = 0; this.over = false; this.firstShot = true;
    this.rand = cfg.seed != null ? mulberry(cfg.seed) : Math.random;
    this.net = cfg.net || null; this.turnCount = 0; this.fires = {}; this.results = {}; this.dives = {}; this.aimClock = 0; this.awaiting = false;
    if (this.net) this.net.handler = (type, d) => this.onNet(type, d);

    this.input.on('pointerdown', p => this.onPointer(p, true));
    this.input.on('pointermove', p => { if (p.isDown) this.onPointer(p, false); });
    this.input.on('pointerup', () => { this.dragging = false; });
    this.time.addEvent({ delay: 120, loop: true, callback: () => this.pushHud() });
    this.tanks.forEach(t => this.placeTank(t, true));
    this.time.delayedCall(500, () => this.nextTurn());
    this.pushHud();
  }

  get cur() { return this.tanks[this.turn]; }
  env(extra) { return Object.assign({ wind: this.wind, terrain: this.terrain, tanks: this.tanks }, extra); }
  pivot(t) { return { x: t.x + Math.sin(t.tilt) * 36 * t.scale, y: t.drawY + 5 - Math.cos(t.tilt) * 36 * t.scale }; }
  muzzle(t) { const p = this.pivot(t); return { x: p.x + Math.cos(t.angle) * 52 * t.scale, y: p.y + Math.sin(t.angle) * 52 * t.scale }; }

  placeTank(t, snap) {
    const yl = this.terrain.groundY(t.x - 16, t.y - 30), yr = this.terrain.groundY(t.x + 16, t.y - 30);
    t.tilt = Phaser.Math.Clamp(Math.atan2(yr - yl, 32), -0.6, 0.6);
    if (snap) t.drawY = t.y;
    t.body.setPosition(t.x, t.drawY + 5).setRotation(t.tilt).setFlipX(t.facing < 0);
    t.shadow.setPosition(t.x, t.drawY + 4).setRotation(t.tilt);
    const p = this.pivot(t);
    t.barrel.setPosition(p.x, p.y).setRotation(t.angle);
  }

  /* --- Tours --- */
  nextTurn() {
    if (this.over) return;
    this.turn = (this.turn + 1) % this.tanks.length;
    const t = this.cur;
    this.turnCount++;
    this.wind = Math.round((this.rand() * 2 - 1) * this.world.windMax * 100) / 100;
    t.fuel = t.fuelMax; this.timeLeft = TURN_TIME; this.moveDir = 0; this.dragging = false;
    if (!t.weapons.find(w => w.id === t.weapon && w.ammo > 0)) t.weapon = 'bille';
    this.state = 'aim';
    if (t.ai != null) { this.message = t.name + ' réfléchit…'; this.aiTurn(t); }
    else if (t.remote) this.message = 'Au tour de ' + t.name;
    else this.message = this.firstShot ? 'Glisse ton doigt pour viser, puis appuie sur Tirer' : 'À toi, ' + t.name;
    this.pushHud();
    if (t.remote && this.fires[this.turnCount]) this.remoteFire(this.fires[this.turnCount]);
  }

  /* --- Partie en ligne --- */
  onNet(type, d) {
    if (this.over || !d) return;
    if (type === 'aim') {
      const t = this.cur;
      if (this.state === 'aim' && t && t.remote && d.n === this.turnCount) { t.x = d.x; t.y = d.y; t.angle = d.a; t.power = d.p; t.weapon = d.w; t.facing = d.f; }
    } else if (type === 'fire') {
      this.fires[d.n] = d;
      if (this.state === 'aim' && this.cur && this.cur.remote && d.n === this.turnCount) this.remoteFire(d);
    } else if (type === 'dive') this.dives[d.n] = d.t;
    else if (type === 'result') {
      this.results[d.n] = d;
      if (this.awaiting && d.n === this.turnCount) { this.awaiting = false; this.resolve(); }
    }
  }
  remoteFire(d) {
    const t = this.cur;
    t.x = d.x; t.y = d.y; t.drawY = d.y; t.angle = d.a; t.power = d.p; t.weapon = d.w; t.facing = d.f;
    this.placeTank(t, true);
    this.fire(true);
  }

  onPointer(p, down) {
    if (this.state === 'flying' && down) {
      const av = this.projs.find(q => q.w.dive && !q.dived && local(this.tanks[q.owner]));
      if (av) { dive(av); sfx.bounce(); if (this.net) this.net.send('dive', { n: this.turnCount, t: av.t }); }
      return;
    }
    if (this.state !== 'aim' || !local(this.cur)) return;
    if (down) this.dragging = true;
    if (!this.dragging) return;
    const t = this.cur, pv = this.pivot(t);
    let a = Math.atan2(p.y - pv.y, p.x - pv.x);
    if (a > 0) a = a > Math.PI / 2 ? Math.PI : 0;       // on ne vise pas sous l'horizon
    a = Phaser.Math.Clamp(a, -Math.PI + 0.03, -0.03);
    t.angle = a; t.facing = Math.cos(a) >= 0 ? 1 : -1;
    t.power = Phaser.Math.Clamp(Math.hypot(p.x - pv.x, p.y - pv.y) / 330, 0.15, 1);
  }

  selectWeapon(id) {
    const t = this.cur;
    if (this.state !== 'aim' || !local(t)) return;
    const w = t.weapons.find(x => x.id === id);
    if (w && w.ammo > 0) { t.weapon = id; sfx.click(); this.pushHud(); }
  }
  setMove(dir) { this.moveDir = dir; }

  fire(fromNet) {
    if (this.state !== 'aim') return;
    if (this.cur.remote && fromNet !== true) return;
    if (this.net && !this.cur.remote) { const c = this.cur; this.net.send('fire', { n: this.turnCount, x: c.x, y: c.y, a: c.angle, p: c.power, w: c.weapon, f: c.facing }); }
    const t = this.cur, slot = t.weapons.find(w => w.id === t.weapon), w = weaponById(t.weapon);
    if (!slot || slot.ammo <= 0) return;
    slot.ammo--; this.firstShot = false;
    const m = this.muzzle(t);
    this.spawn(newProj(w, m.x, m.y, t.angle, t.power, t.idx));
    this.fxSmoke.explode(6, m.x, m.y);
    sfx.shoot();
    this.tweens.add({ targets: t.barrel, scaleX: 0.4 * t.scale * 0.75, duration: 70, yoyo: true });
    this.state = 'flying'; this.moveDir = 0;
    this.message = w.dive && local(t) ? 'Touche l’écran pour faire piquer l’avion' : '';
    this.pushHud();
  }

  spawn(p) {
    p.sprite = this.add.image(p.x, p.y, 'p-' + p.w.id).setScale(0.38).setDepth(7);
    this.projs.push(p);
  }

  /* --- IA --- */
  aiTurn(t) {
    const lvl = AI_LEVELS[t.ai], foe = this.tanks.find(o => o !== t && o.alive);
    this.time.delayedCall(700, () => {
      if (this.over || this.state !== 'aim') return;
      const stock = t.weapons.filter(w => w.ammo > 0).map(w => w.id);
      let pool = stock;
      if (t.ai === 0) pool = [Math.random() < 0.7 ? 'bille' : Phaser.Utils.Array.GetRandom(stock)];
      else if (t.ai === 1) pool = [Phaser.Utils.Array.GetRandom(stock)];
      const fc = tankCenter(foe), env = this.env({ autoDiveX: fc.x });
      let best = null;
      for (const id of pool) {
        const w = weaponById(id);
        for (let a = -3.05; a <= -0.09; a += 0.05) {
          t.angle = a; const m = this.muzzle(t);
          for (let pw = 0.3; pw <= 1.001; pw += 0.05) {
            const booms = simulate(w, m.x, m.y, a, pw, t.idx, env);
            let score = 0, near = 9999;
            for (const b of booms) {
              score += blastDamage(b.w, b.x, b.y, foe, 1) - 1.6 * blastDamage(b.w, b.x, b.y, t, 1);
              near = Math.min(near, Math.hypot(b.x - fc.x, b.y - fc.y));
            }
            if (!booms.length) near = 5000;
            score -= near / 400;
            if (!best || score > best.score) best = { score, a, pw, id };
          }
        }
      }
      const ta = Phaser.Math.Clamp(best.a + gauss() * lvl.sa, -3.1, -0.04);
      const tp = Phaser.Math.Clamp(best.pw + gauss() * lvl.sp, 0.2, 1);
      t.weapon = best.id; t.facing = Math.cos(ta) >= 0 ? 1 : -1;
      const from = { a: (t.facing > 0 ? -0.5 : -Math.PI + 0.5) };
      t.angle = from.a; t.power = tp;
      this.tweens.add({
        targets: from, a: ta, duration: 650, ease: 'Sine.easeInOut',
        onUpdate: () => { t.angle = from.a; },
        onComplete: () => { t.angle = ta; this.time.delayedCall(250, () => this.fire()); }
      });
    });
  }

  /* --- Explosions --- */
  explode(p) {
    const w = p.w, x = p.x, y = p.y, big = w.radius > 50;
    this.terrain.carve(x, y, w.radius);
    const n = Math.round(w.radius / 2.5);
    if (w.id === 'ballon') { this.fxWater.explode(n + 20, x, y); sfx.splash(); }
    else {
      this.fxFire.explode(n, x, y); this.fxSmoke.explode(Math.round(n / 2), x, y);
      if (w.id === 'lego' || w.id === 'petard') this.fxBits.explode(14, x, y);
      sfx.boom(big);
    }
    const flash = this.add.image(x, y, 'soft').setDepth(11).setScale(w.radius / 22).setBlendMode('ADD');
    this.tweens.add({ targets: flash, alpha: 0, scale: w.radius / 12, duration: 260, onComplete: () => flash.destroy() });
    this.cameras.main.shake(big ? 260 : 160, big ? 0.012 : 0.007);
    const shooter = this.tanks[p.owner];
    for (const t of this.tanks) {
      if (!t.alive) continue;
      const dmg = blastDamage(w, x, y, t, shooter.dmgMul);
      if (!dmg) continue;
      t.hp = Math.max(0, t.hp - dmg);
      if (t !== shooter) shooter.dealt += dmg;
      this.popText(t.x, t.drawY - 70 * t.scale, '-' + dmg, t === shooter ? '#FF8FC7' : '#FFC533');
      t.body.setTint(0xff6666); this.time.delayedCall(160, () => t.body.clearTint());
      this.tweens.add({ targets: t.body, scaleY: 0.4 * t.scale * 0.82, duration: 80, yoyo: true });
    }
  }
  popText(x, y, str, color) {
    const tx = this.add.text(x, y, str, { fontFamily: '"Titan One", sans-serif', fontSize: '38px', color, stroke: Art.INK, strokeThickness: 7 }).setOrigin(0.5).setDepth(12);
    this.tweens.add({ targets: tx, y: y - 60, alpha: { from: 1, to: 0 }, duration: 1100, ease: 'Cubic.easeOut', onComplete: () => tx.destroy() });
  }

  resolve() {
    this.state = 'resolve'; this.message = '';
    const shooter = this.cur, n = this.turnCount;
    for (const t of this.tanks) if (t.alive) t.y = this.terrain.groundY(t.x, t.y - 30);
    if (this.net && shooter.remote) {
      // le tireur fait foi : on attend son résultat, puis on s'aligne dessus
      const r = this.results[n];
      if (!r && !this.gaveUp) {
        this.awaiting = true; this.pushHud();
        this.time.delayedCall(8000, () => { if (this.awaiting && this.turnCount === n) { this.awaiting = false; this.gaveUp = true; this.resolve(); } });
        return;
      }
      this.gaveUp = false;
      if (r) r.tanks.forEach((k, i) => { const t = this.tanks[i]; if (t.alive) { t.x = k.x; t.y = k.y; t.hp = k.hp; } });
    } else if (this.net) this.net.send('result', { n, tanks: this.tanks.map(k => ({ x: k.x, y: k.y, hp: k.hp })) });
    const dead = this.tanks.filter(t => t.alive && t.hp <= 0);
    for (const t of dead) {
      t.alive = false;
      this.fxBits.explode(40, t.x, t.drawY - 20); this.fxFire.explode(30, t.x, t.drawY - 20); sfx.boom(true);
      t.shadow.setVisible(false);
      this.tweens.add({ targets: [t.body, t.barrel], alpha: 0, angle: '+=140', y: '-=60', duration: 700 });
    }
    const alive = this.tanks.filter(t => t.alive);
    if (alive.length < 2) {
      this.over = true; this.state = 'over';
      this.time.delayedCall(1300, () => this.cfg.onEnd({ winner: alive.length ? alive[0].idx : -1, tanks: this.tanks }));
    } else this.time.delayedCall(650, () => this.nextTurn());
    this.pushHud();
  }

  /* --- Boucle --- */
  update(time, delta) {
    const dt = Math.min(delta, 50) / 1000;
    if (this.state === 'aim' && local(this.cur)) {
      const t = this.cur;
      if (this.net) { this.aimClock += dt; if (this.aimClock > 0.1) { this.aimClock = 0; this.net.send('aim', { n: this.turnCount, x: t.x, y: t.y, a: t.angle, p: t.power, w: t.weapon, f: t.facing }); } }
      if (this.moveDir && t.fuel > 0) {
        const step = 95 * dt, nx = Phaser.Math.Clamp(t.x + this.moveDir * step, 34, W - 34);
        const other = this.tanks.find(o => o !== t && o.alive);
        const blocked = this.terrain.solid(nx, t.y - 22) || (other && Math.abs(other.x - nx) < 70 && Math.abs(other.x - nx) < Math.abs(other.x - t.x));
        if (!blocked && nx !== t.x) { t.x = nx; t.y = this.terrain.groundY(nx, t.y - 22); t.fuel = Math.max(0, t.fuel - step); }
      }
      this.timeLeft -= dt;
      if (this.timeLeft <= 0) this.fire();
    }
    if (this.state === 'flying') {
      this.acc += dt;
      const env = this.env();
      while (this.acc >= DT) {
        this.acc -= DT;
        const next = [];
        for (const p of this.projs) {
          if (this.tanks[p.owner].ai != null && p.w.dive) env.autoDiveX = tankCenter(this.tanks.find(o => o.idx !== p.owner)).x; else env.autoDiveX = null;
          if (p.w.dive && !p.dived && this.tanks[p.owner].remote && this.dives[this.turnCount] != null && p.t >= this.dives[this.turnCount]) dive(p);
          const ev = stepProj(p, env);
          if (ev === 'boom') { this.explode(p); p.sprite.destroy(); }
          else if (ev === 'out') p.sprite.destroy();
          else if (ev === 'split') { p.sprite.destroy(); sfx.bounce(); splitProj(p).forEach(k => { this.spawn(k); next.push(this.projs.pop()); }); }
          else { if (ev === 'bounce') sfx.bounce(); next.push(p); }
        }
        this.projs = next;
      }
      for (const p of this.projs) {
        p.sprite.setPosition(p.x, p.y);
        if (p.w.id === 'bille' || p.w.id === 'petard' || p.w.id === 'lego') p.sprite.rotation += 0.25; else if (!p.rest) p.sprite.rotation = Math.atan2(p.vy, p.vx);
        this.fxTrail.emitParticleAt(p.x, p.y, 1);
      }
      if (!this.projs.length) this.resolve();
    }
    for (const t of this.tanks) {
      if (!t.alive) continue;
      t.drawY = t.drawY < t.y ? Math.min(t.y, t.drawY + 520 * dt) : t.y;
      this.placeTank(t, false);
    }
    this.drawOverlay();
  }

  drawOverlay() {
    const g = this.gfx; g.clear();
    const b = this.bars; b.clear();
    for (const t of this.tanks) {
      if (!t.alive) continue;
      const bw = 74, x = t.x - bw / 2, y = t.drawY - 78 * t.scale;
      b.fillStyle(0x171C3A, 1).fillRoundedRect(x - 3, y - 3, bw + 6, 16, 6);
      const k = t.hp / t.maxHp;
      b.fillStyle(k > 0.5 ? 0x35C2A1 : k > 0.25 ? 0xFFC533 : 0xEF4B3F, 1).fillRoundedRect(x, y, Math.max(6, bw * k), 10, 4);
    }
    const t = this.cur, show = this.state === 'aim' && t && t.alive;
    this.arrow.setVisible(!!show);
    if (!show) return;
    this.arrow.setPosition(t.x, t.drawY - 112 * t.scale);
    if (!local(t)) return;
    // trajectoire en pointillés (début du tir seulement, pour garder du défi)
    const m = this.muzzle(t), p = newProj(weaponById(t.weapon), m.x, m.y, t.angle, t.power, t.idx), env = this.env();
    for (let i = 1; i <= 96; i++) {
      const ev = stepProj(p, env);
      if (ev && ev !== 'bounce') break;
      if (i % 8 === 0) { const a = 1 - i / 110; g.fillStyle(0x171C3A, a).fillCircle(p.x, p.y, 7); g.fillStyle(0xFFF4D6, a).fillCircle(p.x, p.y, 4.5); }
    }
  }

  pushHud() {
    if (!this.cfg.onHud || !this.tanks) return;
    const t = this.cur;
    this.cfg.onHud({
      state: this.state, turn: this.turn, wind: this.wind, windMax: this.world.windMax, message: this.message,
      timeLeft: Math.max(0, Math.ceil(this.timeLeft)), human: local(t) && this.state === 'aim',
      tanks: this.tanks.map(k => ({ name: k.name, hp: k.hp, maxHp: k.maxHp, color: k.color })),
      weapon: t ? t.weapon : null, weapons: t ? t.weapons : [], fuel: t ? t.fuel / t.fuelMax : 0, power: t ? t.power : 0
    });
  }
}
