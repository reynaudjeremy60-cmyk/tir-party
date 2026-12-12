// Scène de combat : équipes de jouets, terrain destructible, physique des projectiles, tours de jeu, IA et jeu en ligne.
/* global Phaser */
import { W, H, WORLDS, weaponById, toyById } from './data.js?v=16';
import * as Art from './art.js?v=16';
import { sfx } from './sfx.js?v=16';

const G = 900, DT = 1 / 120, GAP = 64, CHUNK = 1024;
let VMAX = 1050;      // vitesse de tir maximale, plus grande sur les grandes cartes
const AI_LEVELS = [{ sa: 0.15, sp: 0.11 }, { sa: 0.06, sp: 0.045 }, { sa: 0.02, sp: 0.014 }];
const AI_WEAPONS = ['bille', 'flechette', 'ballon', 'petard', 'lego', 'avion', 'fusee', 'seche', 'bowling'];
const LEGO_CHILD = { id: 'lego', dmg: 13, radius: 26 };
const CONF_CHILD = { id: 'confettis', dmg: 14, radius: 28, small: true };
const SPARK_CHILD = { id: 'etincelle', dmg: 15, radius: 32, fuse: 0.8, small: true };
const SAY = { hit: ['Aïe !', 'Ouille !', 'Hé !', 'Ça pique !'], kill: ['Et toc !', 'Bien fait !', 'Bim !'], miss: ['Raté…', 'Zut !', 'Flûte !'], turn: ['À moi !', 'J’y vais !', 'Attention…'], fall: ['Aaaah !', 'Ouh là !'], scared: ['Oh non !', '!!!'] };
const hexInt = c => parseInt(c.slice(1), 16);

/* ---------- Terrain ---------- */

class Terrain {
  // Le décor est découpé en bandes : une explosion ne renvoie à la carte graphique que les bandes touchées.
  constructor(scene, world, w, h) {
    this.w = w; this.h = h; this.mask = new Uint8Array(w * h); this.chunks = [];
    const src = scene.textures.get('ter-' + world).getSourceImage();
    for (let x0 = 0, i = 0; x0 < w; x0 += CHUNK, i++) {
      const cw = Math.min(CHUNK, w - x0), key = 'terrain-' + i;
      if (scene.textures.exists(key)) scene.textures.remove(key);
      const tex = scene.textures.createCanvas(key, cw, h), ctx = tex.getContext();
      ctx.drawImage(src, x0, 0, cw, h, 0, 0, cw, h);
      const d = ctx.getImageData(0, 0, cw, h).data;
      for (let y = 0; y < h; y++) for (let x = 0; x < cw; x++) this.mask[y * w + x0 + x] = d[(y * cw + x) * 4 + 3] > 100 ? 1 : 0;
      tex.refresh();
      scene.add.image(x0, 0, key).setOrigin(0).setDepth(2);
      this.chunks.push({ x0, cw, tex, ctx });
    }
    if (w > 2000) scene.textures.remove('ter-' + world);      // l'image d'origine ne sert plus : on libère la mémoire
    this.scene = scene; this.seen = new Uint8Array(w * h); this.queue = new Int32Array(w * h); this.islandN = 0;
    this.initAnchors();
  }
  // Remplit this.queue avec tous les pixels solides reliés à i0 (4 voisins) et renvoie leur nombre.
  flood(i0, mark) {
    const w = this.w, h = this.h, m = this.mask, seen = this.seen, q = this.queue;
    let head = 0, tail = 0; q[tail++] = i0; seen[i0] = mark;
    while (head < tail) {
      const i = q[head++], x = i % w;
      if (x > 0 && m[i - 1] && !seen[i - 1]) { seen[i - 1] = mark; q[tail++] = i - 1; }
      if (x < w - 1 && m[i + 1] && !seen[i + 1]) { seen[i + 1] = mark; q[tail++] = i + 1; }
      if (i >= w && m[i - w] && !seen[i - w]) { seen[i - w] = mark; q[tail++] = i - w; }
      if (i < w * (h - 1) && m[i + w] && !seen[i + w]) { seen[i + w] = mark; q[tail++] = i + w; }
    }
    return tail;
  }
  // Au départ, chaque bloc de décor est « posé » : ses pixels du bas servent de points d'ancrage.
  initAnchors() {
    const w = this.w, n = w * this.h, m = this.mask, q = this.queue, list = [];
    this.seen.fill(0);
    for (let i0 = 0; i0 < n; i0++) {
      if (!m[i0] || this.seen[i0]) continue;
      const count = this.flood(i0, 1);
      let maxY = 0;
      for (let k = 0; k < count; k++) { const y = (q[k] / w) | 0; if (y > maxY) maxY = y; }
      for (let k = 0; k < count; k++) if (((q[k] / w) | 0) >= maxY - 5) list.push(q[k]);
    }
    this.anchors = Int32Array.from(list);
  }
  // Après une explosion : renvoie les morceaux qui ne tiennent plus à rien.
  findIslands() {
    const w = this.w, n = w * this.h, m = this.mask, seen = this.seen, q = this.queue, out = [];
    seen.fill(0);
    for (let k = 0; k < this.anchors.length; k++) { const a = this.anchors[k]; if (m[a] && !seen[a]) this.flood(a, 1); }
    for (let i0 = 0; i0 < n; i0++) {
      if (!m[i0] || seen[i0]) continue;
      const count = this.flood(i0, 2);
      let x0 = w, x1 = 0, y0 = this.h, y1 = 0;
      for (let k = 0; k < count; k++) { const i = q[k], x = i % w, y = (i / w) | 0; if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; }
      out.push(this.lift(q.slice(0, count), x0, y0, x1 - x0 + 1, y1 - y0 + 1));
    }
    return out;
  }
  // Découpe un morceau du décor dans sa propre image et l'efface du terrain.
  lift(pixels, x0, y0, bw, bh) {
    const w = this.w, m = this.mask, local = new Uint8Array(bw * bh), key = 'ile-' + (this.islandN++);
    for (let k = 0; k < pixels.length; k++) { const i = pixels[k]; local[((i / w | 0) - y0) * bw + (i % w - x0)] = 1; m[i] = 0; }
    const tex = this.scene.textures.createCanvas(key, bw, bh), ictx = tex.getContext();
    for (const ch of this.chunks) {
      const a = Math.max(x0, ch.x0), b = Math.min(x0 + bw, ch.x0 + ch.cw);
      if (a >= b) continue;
      const rw = b - a, src = ch.ctx.getImageData(a - ch.x0, y0, rw, bh), dst = ictx.createImageData(rw, bh), sd = src.data, dd = dst.data;
      for (let y = 0; y < bh; y++) for (let x = 0; x < rw; x++) {
        const j = (y * rw + x) * 4;
        if (local[y * bw + (a - x0) + x]) { dd[j] = sd[j]; dd[j + 1] = sd[j + 1]; dd[j + 2] = sd[j + 2]; dd[j + 3] = sd[j + 3]; sd[j + 3] = 0; }
        else if (!m[(y0 + y) * w + a + x]) sd[j + 3] = 0;
      }
      ch.ctx.putImageData(src, a - ch.x0, y0); ictx.putImageData(dst, a - x0, 0); ch.tex.refresh();
    }
    tex.refresh();
    const bottoms = new Int16Array(bw).fill(-1);
    for (let x = 0; x < bw; x++) for (let y = bh - 1; y >= 0; y--) if (local[y * bw + x]) { bottoms[x] = y; break; }
    return { x: x0, y: y0, w: bw, h: bh, local, bottoms, key, tex, count: pixels.length, vy: 0, hit: new Set() };
  }
  // Repose un morceau tombé : il redevient du décor.
  stamp(is) {
    const w = this.w, x0 = is.x, y0 = Math.round(is.y);
    for (let y = 0; y < is.h; y++) { const gy = y0 + y; if (gy < 0 || gy >= this.h) continue; for (let x = 0; x < is.w; x++) if (is.local[y * is.w + x] && x0 + x >= 0 && x0 + x < w) this.mask[gy * w + x0 + x] = 1; }
    for (const ch of this.chunks) {
      if (ch.x0 >= x0 + is.w || ch.x0 + ch.cw <= x0) continue;
      ch.ctx.drawImage(is.tex.getSourceImage(), x0 - ch.x0, y0); ch.tex.refresh();
    }
  }
  solid(x, y) {
    x |= 0; y |= 0;
    if (x < 0 || x >= this.w || y < 0 || y >= this.h) return false;
    return this.mask[y * this.w + x] === 1;
  }
  groundY(x, from) {
    x = Math.max(0, Math.min(this.w - 1, x | 0));
    for (let y = Math.max(0, from | 0); y < this.h; y++) if (this.mask[y * this.w + x]) return y;
    return this.h + 400;
  }
  colorAt(x, y) {
    x = Math.max(0, Math.min(this.w - 1, x | 0)); y = Math.max(0, Math.min(this.h - 1, y | 0));
    const ch = this.chunks.find(c => x >= c.x0 && x < c.x0 + c.cw);
    const d = ch.ctx.getImageData(x - ch.x0, y, 1, 1).data;
    return d[3] > 100 ? (d[0] << 16) | (d[1] << 8) | d[2] : 0;
  }
  carve(cx, cy, r) {
    for (const ch of this.chunks) {
      if (ch.x0 > cx + r + 8 || ch.x0 + ch.cw < cx - r - 8) continue;
      const c = ch.ctx, lx = cx - ch.x0;
      c.save();
      c.globalCompositeOperation = 'source-atop'; c.fillStyle = 'rgba(35,22,30,0.5)';
      c.beginPath(); c.arc(lx, cy, r + 8, 0, 7); c.fill();
      c.globalCompositeOperation = 'destination-out'; c.fillStyle = '#000';
      c.beginPath(); c.arc(lx, cy, r, 0, 7); c.fill();
      c.restore();
      ch.tex.refresh();
    }
    const W = this.w, H = this.h;
    const x0 = Math.max(0, Math.floor(cx - r)), x1 = Math.min(W - 1, Math.ceil(cx + r));
    const y0 = Math.max(0, Math.floor(cy - r)), y1 = Math.min(H - 1, Math.ceil(cy + r));
    for (let y = y0; y <= y1; y++) for (let x = x0; x <= x1; x++) {
      if ((x - cx) * (x - cx) + (y - cy) * (y - cy) < r * r) this.mask[y * W + x] = 0;
    }
  }
}

/* ---------- Physique (partagée par le jeu et par les simulations de l'IA) ---------- */

function newProj(w, x, y, angle, power, owner) {
  const v = VMAX * power * (w.speed || 1);
  return { w, x, y, vx: Math.cos(angle) * v, vy: Math.sin(angle) * v, t: 0, owner, gm: w.grav == null ? 1 : w.grav, wm: w.wind == null ? 1 : w.wind };
}
function dive(p) { p.dived = true; p.vx *= 0.15; p.vy = 780; p.gm = 1; p.wm = 0.2; }
const center = u => ({ x: u.x, y: u.y - u.cy, r: u.r });
const circles = u => (u.cy2 ? [u.cy, u.cy2] : [u.cy]);

function reflect(p, ter, nx, ny) {
  let ax = 0, ay = 0;
  for (let k = 0; k < 12; k++) {
    const a = k * Math.PI / 6, dx = Math.cos(a), dy = Math.sin(a);
    if (ter.solid(nx + dx * 7, ny + dy * 7)) { ax -= dx; ay -= dy; }
  }
  const len = Math.hypot(ax, ay);
  if (len < 0.01) { ax = 0; ay = -1; } else { ax /= len; ay /= len; }
  const vn = p.vx * ax + p.vy * ay;
  if (vn < 0) { p.vx = (p.vx - 1.5 * vn * ax) * 0.8; p.vy = (p.vy - 1.5 * vn * ay) * 0.8; }
  return ay;
}
// Avance un projectile d'un pas. Renvoie null, 'boom', 'pop', 'out', 'split' ou 'bounce'.
function stepProj(p, env) {
  const w = p.w;
  p.t += DT;
  if (p.rest) return p.t >= w.fuse ? 'boom' : null;
  p.vy += G * p.gm * DT;
  p.vx += env.wind * 130 * p.wm * DT;
  if (w.split && !p.hasSplit && p.vy >= 0) { p.hasSplit = true; return 'split'; }
  const nx = p.x + p.vx * DT, ny = p.y + p.vy * DT;
  if (w.dive && !p.dived && env.autoDiveX != null && p.t > 0.3 && Math.abs(nx - env.autoDiveX) < 16) dive(p);
  if (!w.drop) {
    for (let i = 0; i < env.units.length; i++) {
      const u = env.units[i];
      if (!u.alive || (i === p.owner && p.t < 0.3)) continue;
      for (const cy of circles(u)) {
        if ((nx - u.x) ** 2 + (ny - (u.y - cy)) ** 2 < (u.r + 5) ** 2) { p.x = nx; p.y = ny; p.direct = i; return 'boom'; }
      }
    }
  }
  const ter = env.terrain;
  if (ter.solid(nx, ny) || ter.solid((p.x + nx) / 2, (p.y + ny) / 2)) {
    if (w.pops) { reflect(p, ter, nx, ny); p.vy -= 120; p.hits = (p.hits || 0) + 1; return p.hits >= w.pops ? 'boom' : 'pop'; }
    if (!w.bounce) { p.x = nx; p.y = ny; return 'boom'; }
    const ay = reflect(p, ter, nx, ny);
    if (w.drop) { p.vx *= 0.5; p.vy *= 0.5; }
    if (w.roll) { p.vy *= 0.35; p.vx *= 0.97; }
    if (Math.hypot(p.vx, p.vy) < 60 && ay < -0.4) { p.rest = true; p.vx = p.vy = 0; }
    return p.t >= w.fuse ? 'boom' : 'bounce';
  }
  p.x = nx; p.y = ny;
  if (w.fuse && p.t >= w.fuse) return 'boom';
  if (nx < -160 || nx > ter.w + 160 || ny > ter.h + 60 || p.t > 14) return 'out';
  return null;
}
function splitProj(p) {
  const kids = [], n = p.w.split;
  for (let i = 0; i < n; i++) kids.push({ w: LEGO_CHILD, x: p.x, y: p.y, vx: p.vx + (i - (n - 1) / 2) * 55, vy: p.vy, t: 0.3, owner: p.owner, gm: 1, wm: 1 });
  return kids;
}
function clusterProj(p) {
  const kids = [], n = p.w.cluster;
  for (let i = 0; i < n; i++) {
    if (p.w.radial) { const a = i * 2 * Math.PI / n + 0.3; kids.push({ w: SPARK_CHILD, x: p.x, y: p.y - 6, vx: Math.cos(a) * 430, vy: Math.sin(a) * 430 - 120, t: 0.3, owner: p.owner, gm: 0.5, wm: 0 }); }
    else kids.push({ w: CONF_CHILD, x: p.x, y: p.y - 8, vx: (i - (n - 1) / 2) * 95, vy: -330 - 60 * (i % 2), t: 0.3, owner: p.owner, gm: 1, wm: 0.6 });
  }
  return kids;
}
function blastDamage(w, bx, by, unit, mul) {
  const reach = w.radius + unit.r, d = Math.min(...circles(unit).map(cy => Math.hypot(bx - unit.x, by - (unit.y - cy))));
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
      else if (ev === 'pop') { booms.push({ x: p.x, y: p.y, w: p.w }); next.push(p); }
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
const gauss = () => (Math.random() + Math.random() + Math.random() + Math.random() - 2) / 0.58;

/* ---------- Scène ---------- */

export class BattleScene extends Phaser.Scene {
  constructor() { super('battle'); }
  init(cfg) { this.cfg = cfg; }
  preload() {
    const toys = new Set(); this.cfg.teams.forEach(t => t.toys.forEach(u => toys.add(u.id)));
    Art.preload(this, this.cfg.world, [...toys]);
  }

  create() {
    const cfg = this.cfg, world = WORLDS[cfg.world];
    this.world = world;
    Art.ensureCommon(this);
    const ww = this.ww = world.w || W, wh = this.wh = world.h || H;
    VMAX = world.vmax || 1050;
    this.add.image(0, 0, 'bg-' + world.id).setOrigin(0).setDisplaySize(ww, wh);
    this.terrain = new Terrain(this, world.id, ww, wh);
    this.big = ww > 2000; this.mapZoom = Math.min(this.scale.width / ww, H / wh); this.view = this.big ? 'map' : 'follow';
    this.camPos = { x: ww / 2, y: wh / 2 }; this.focus = null;
    this.followZoom = this.big ? 0.8 : 1;
    this.cameras.main.setZoom(this.big ? this.mapZoom : 1).centerOn(ww / 2, wh / 2);

    this.units = [];
    this.teams = cfg.teams.map((tm, ti) => ({
      idx: ti, name: tm.name, color: tm.color, tint: hexInt(tm.color), ai: tm.ai, remote: !!tm.remote, dmgMul: tm.dmgMul || 1,
      fuelMax: 260 * (tm.fuel || 1) * (ww > W ? 3 : 1), weapons: tm.weapons.map(id => ({ id, ammo: weaponById(id).ammo })), weapon: 'bille', ptr: -1, dealt: 0, turns: 0, units: []
    }));
    const most = Math.max(...cfg.teams.map(t => t.toys.length));
    for (let row = 0; row < most; row++) cfg.teams.forEach((tm, ti) => {       // ordre de placement : une équipe après l'autre
      const toy = tm.toys[row]; if (!toy) return;
      const k = toy.scale || 1, def = toyById(toy.id), team = this.teams[ti];
      const u = {
        idx: this.units.length, team, toy: toy.id, name: toy.name || def.name, k, r: def.r * k, cy: def.cy * k, cy2: def.cy2 * k, top: def.top * k, mx: def.mx * k, my: def.my * k, quad: !!def.quad, kick: 0, walk: 0, vx: 0, vy: 0, air: false, fresh: true, rot: 0, bob: 0, squash: 1, poison: 0, idle: 1 + Math.random() * 4, x: 0, y: 0, drawY: 0,
        hp: toy.hp, maxHp: toy.hp, alive: true, placed: false, facing: 1, angle: -0.9, power: 0.6, tilt: 0, shownHp: -1
      };
      u.ring = this.add.image(0, 0, 'ring').setTint(team.tint).setScale(u.r / 28).setDepth(3).setVisible(false);
      u.body = this.add.image(0, 0, 'toy-' + toy.id).setOrigin(0.5, 0.9167).setScale(0.5 * k).setDepth(5).setVisible(false);
      u.mount = this.add.image(0, 0, 'mount').setScale(0.5 * k).setDepth(5.2).setVisible(false);
      u.gun = this.add.image(0, 0, 'launcher').setOrigin(0.25, 0.5).setScale(0.46 * k).setTint(team.tint).setDepth(5.4).setVisible(false);
      u.label = this.add.text(0, 0, '', { fontFamily: '"Titan One", sans-serif', fontSize: '21px', color: tm.color, stroke: Art.INK, strokeThickness: 6 }).setOrigin(0.5, 1).setDepth(9).setVisible(false);
      team.units.push(u); this.units.push(u);
    });

    this.gfx = this.add.graphics().setDepth(8);
    this.arrow = this.add.image(0, 0, 'arrow').setDepth(9).setVisible(false);
    this.tweens.add({ targets: this.arrow, scale: 0.8, duration: 450, yoyo: true, repeat: -1 });
    this.held = this.add.image(0, 0, 'p-bille').setScale(0.3).setDepth(6).setVisible(false);
    this.cross = this.add.image(0, 0, 'cross').setDepth(9).setTint(0xFFC533).setVisible(false);
    this.tweens.add({ targets: this.cross, angle: 90, duration: 1400, repeat: -1 });
    this.ghost = this.add.image(0, 0, 'toy-' + this.units[0].toy).setOrigin(0.5, 0.9167).setScale(0.5).setAlpha(0.6).setDepth(7).setVisible(false);

    this.fxFire = this.add.particles(0, 0, 'soft', { emitting: false, speed: { min: 60, max: 420 }, lifespan: { min: 300, max: 700 }, scale: { start: 0.9, end: 0 }, tint: [0xFFC533, 0xFF8A3D, 0xEF4B3F, 0xFFF4D6], blendMode: 'ADD', gravityY: -80 }).setDepth(10);
    this.fxSmoke = this.add.particles(0, 0, 'soft', { emitting: false, speed: { min: 20, max: 120 }, lifespan: { min: 600, max: 1200 }, scale: { start: 0.6, end: 1.8 }, alpha: { start: 0.5, end: 0 }, tint: 0x3A3F63, gravityY: -60 }).setDepth(9);
    this.fxBits = this.add.particles(0, 0, 'bit', { emitting: false, speed: { min: 150, max: 520 }, angle: { min: 200, max: 340 }, lifespan: { min: 600, max: 1100 }, rotate: { min: 0, max: 360 }, scale: { start: 1, end: 0.4 }, gravityY: 900, tint: [0xFFC533, 0xEF4B3F, 0x35C2A1, 0x4F8DF5, 0xFFF4D6, 0xFF8FC7] }).setDepth(10);
    this.fxWater = this.add.particles(0, 0, 'dot', { emitting: false, speed: { min: 120, max: 560 }, angle: { min: 190, max: 350 }, lifespan: { min: 500, max: 1000 }, scale: { start: 0.9, end: 0.2 }, gravityY: 1000, tint: [0x4F8DF5, 0x9CC8FF, 0xFFFFFF] }).setDepth(10);
    this.fxStar = this.add.particles(0, 0, 'soft', { emitting: false, speed: { min: 40, max: 220 }, lifespan: { min: 300, max: 800 }, scale: { start: 0.5, end: 0 }, tint: [0x4F8DF5, 0xB06BE8, 0xFF8FC7, 0xFFFFFF], blendMode: 'ADD' }).setDepth(10);
    this.fxGas = this.add.particles(0, 0, 'soft', { emitting: false, speed: { min: 20, max: 150 }, lifespan: { min: 900, max: 1800 }, scale: { start: 0.7, end: 2.2 }, alpha: { start: 0.55, end: 0 }, tint: [0x7BE06A, 0xB6F08A, 0x4CA85A], gravityY: -40 }).setDepth(10);
    this.add.particles(0, 0, 'soft', { x: { min: 0, max: ww }, y: { min: 0, max: wh }, frequency: 260, lifespan: 7000, speedX: { min: -14, max: 14 }, speedY: { min: -10, max: 6 }, scale: { min: 0.08, max: 0.22 }, alpha: { start: 0, end: 0.35, ease: 'Sine.easeInOut' }, tint: 0xFFF1C8, blendMode: 'ADD' }).setDepth(1.5);
    this.fxDebris = this.add.particles(0, 0, 'bit', { emitting: false, speed: { min: 180, max: 640 }, angle: { min: 205, max: 335 }, lifespan: { min: 700, max: 1300 }, rotate: { min: 0, max: 360 }, scale: { start: 1.5, end: 0.5 }, gravityY: 1100 }).setDepth(10);
    this.fxFlame = this.add.particles(0, 0, 'soft', { emitting: false, speed: { min: 10, max: 60 }, lifespan: 420, scale: { start: 0.45, end: 0 }, tint: [0xFFC533, 0xFF8A3D, 0xEF4B3F], blendMode: 'ADD' }).setDepth(6);
    this.fxTrail = this.add.particles(0, 0, 'soft', { emitting: false, speed: 0, lifespan: 350, scale: { start: 0.28, end: 0 }, alpha: { start: 0.7, end: 0 }, tint: 0xFFF4D6 }).setDepth(6);

    this.projs = []; this.team = null; this.active = null; this.turnTeam = -1; this.state = 'place'; this.wind = 0; this.moveDir = 0; this.message = '';
    this.turnTime = this.big ? 45 : 30;
    this.dragging = false; this.timeLeft = this.turnTime; this.acc = 0; this.over = false; this.firstShot = true; this.target = null; this.fuel = 0;
    this.rand = cfg.seed != null ? mulberry(cfg.seed) : Math.random;
    this.net = cfg.net || null; this.turnCount = 0; this.fires = {}; this.results = {}; this.dives = {}; this.places = {}; this.aimClock = 0; this.awaiting = false;
    this.placeI = 0; this.uacc = 0; this.crates = []; this.islands = []; this.collapseIn = 0; this.aiWalk = null; this.slow = 1; this.hitStop = 0; this.charging = false; this.charge = 0; this.turnKills = 0; this.turnHits = 0; this.turnSelf = 0; this.suddenAt = this.big ? 26 : 34; this.suddenTold = false;
    if (this.net) this.net.handler = (type, d) => this.onNet(type, d);

    this.input.on('pointerdown', p => this.onPointer(p, 'down'));
    this.input.on('pointermove', p => this.onPointer(p, 'move'));
    this.input.on('pointerup', p => this.onPointer(p, 'up'));
    this.time.addEvent({ delay: 120, loop: true, callback: () => this.pushHud() });
    this.time.delayedCall(400, () => this.placeNext());
    this.pushHud();
  }

  local(team) { return !!team && team.ai == null && !team.remote; }
  env(extra) { return Object.assign({ wind: this.wind, terrain: this.terrain, units: this.units }, extra); }
  mid(u) { return { x: u.x + u.facing * u.mx, y: u.drawY - u.my }; }
  muzzle(u) { const c = this.mid(u); return { x: c.x + Math.cos(u.angle) * 50 * u.k, y: c.y + Math.sin(u.angle) * 50 * u.k }; }
  alive(team) { return team.units.filter(u => u.alive); }

  /* --- Placement des jouets --- */
  validSpot(x) { return x >= 40 && x <= this.ww - 40 && this.terrain.groundY(x, 0) < this.wh && !this.units.some(u => u.placed && Math.abs(u.x - x) < GAP); }
  placeNext() {
    if (this.over) return;
    if (this.placeI >= this.units.length) {
      this.ghost.setVisible(false); this.message = ''; this.state = 'wait'; this.view = 'follow';
      this.time.delayedCall(700, () => this.nextTurn());
      return this.pushHud();
    }
    this.state = 'place';
    const u = this.units[this.placeI], team = u.team;
    const left = team.units.filter(k => !k.placed).length;
    if (team.ai != null) {
      this.message = team.name + ' place ses jouets…';
      this.time.delayedCall(380, () => { let x, n = 0; do { x = 50 + Math.random() * (this.ww - 100); } while (!this.validSpot(x) && n++ < 300); this.placeUnit(x); });
    } else if (team.remote) {
      this.message = team.name + ' place ses jouets…';
      if (this.places[this.placeI] != null) this.placeUnit(this.places[this.placeI]);
    } else {
      this.message = (this.teams.filter(t => this.local(t)).length > 1 ? team.name + ' : ' : '') + 'touche le décor pour poser ' + u.name + ' (' + left + ' à placer)';
      this.ghost.setTexture('toy-' + u.toy).setScale(0.5 * u.k);
    }
    this.pushHud();
  }
  placeUnit(x) {
    const u = this.units[this.placeI];
    if (!u || u.placed) return;
    if (this.net && this.local(u.team)) this.net.send('place', { i: this.placeI, x });
    u.x = x; u.y = Math.max(-60, this.terrain.groundY(x, 0) - 300); u.drawY = u.y; u.air = true; u.vx = 0; u.vy = 0; u.fresh = true; u.placed = true;
    u.facing = x < this.ww / 2 ? 1 : -1; u.angle = u.facing > 0 ? -0.9 : -Math.PI + 0.9;
    u.body.setVisible(true); u.ring.setVisible(true); u.label.setVisible(true);
    sfx.bounce();
    this.ghost.setVisible(false);
    this.placeI++;
    this.time.delayedCall(260, () => this.placeNext());
  }

  /* --- Tours --- */
  nextTurn() {
    if (this.over) return;
    this.turnCount++;
    this.wind = Math.round((this.rand() * 2 - 1) * this.world.windMax * 100) / 100;
    let ti = this.turnTeam;
    do { ti = (ti + 1) % this.teams.length; } while (!this.alive(this.teams[ti]).length);
    this.turnTeam = ti;
    const team = this.team = this.teams[ti];
    do { team.ptr = (team.ptr + 1) % team.units.length; } while (!team.units[team.ptr].alive);
    const u = this.active = team.units[team.ptr]; team.turns++; this.aiWalk = null;
    this.fuel = team.fuelMax; this.timeLeft = this.turnTime; this.moveDir = 0; this.dragging = false; this.target = null;
    if (!team.weapons.find(w => w.id === team.weapon && w.ammo > 0)) team.weapon = 'bille';
    this.state = 'aim'; this.focus = null; if (this.big && team.ai == null && !team.remote) this.view = 'follow';
    if (this.turnCount % 3 === 0 && this.crates.length < 3) this.dropCrate();
    if (team.ai != null) { this.message = u.name + ' réfléchit…'; this.aiTurn(u); }
    else if (team.remote) this.message = 'Au tour de ' + team.name;
    else this.message = this.firstShot ? 'Pose le doigt sur ton jouet, tire vers l’arrière comme un lance-pierre, puis relâche' : 'À toi de jouer avec ' + u.name;
    this.free = false; this.turnDealt = team.dealt; this.turnKills = 0; this.turnHits = 0; this.turnSelf = 0; this.charging = false;
    if (Math.random() < 0.4) this.say(u, 'turn');
    this.pushHud();
    if (team.remote && this.fires[this.turnCount]) this.remoteFire(this.fires[this.turnCount]);
  }

  /* --- Caisses surprises --- */
  dropCrate() {
    const x = 80 + this.rand() * (this.ww - 160), type = this.rand() < 0.5 ? 'soin' : 'armes', y = this.terrain.groundY(x, 0);
    if (y > this.wh) return;
    const sprite = this.add.image(x, -40, 'p-caisse-' + type).setScale(0.36).setDepth(4);
    this.tweens.add({ targets: sprite, y: y - 14, duration: 700, ease: 'Bounce.easeOut' });
    this.crates.push({ x, y, type, sprite });
  }
  checkCrates() {
    for (const c of this.crates) {
      const u = this.units.find(k => k.alive && k.placed && Math.abs(k.x - c.x) < 36 && Math.abs(k.y - c.y) < 50);
      if (!u) continue;
      c.taken = true; c.sprite.destroy(); sfx.coin(); this.fxStar.explode(18, c.x, c.y - 14);
      if (c.type === 'soin') { u.hp = Math.min(Math.round(u.maxHp * 1.3), u.hp + 30); this.popText(u.x, u.y - u.top - 24, '+30', '#6FE3C8'); }
      else {
        const all = this.cfg.allWeapons || [], missing = all.filter(id => !u.team.weapons.some(w => w.id === id));
        const lim = u.team.weapons.filter(w => w.ammo !== Infinity);
        if (missing.length && (this.rand() < 0.6 || !lim.length)) { const id = missing[Math.floor(this.rand() * missing.length)]; u.team.weapons.push({ id, ammo: 1 }); this.popText(u.x, u.y - u.top - 24, 'Nouvelle arme : ' + weaponById(id).name, '#FFC533', 26); }
        else if (lim.length) { const w = lim[Math.floor(this.rand() * lim.length)]; w.ammo++; this.popText(u.x, u.y - u.top - 24, '+1 ' + weaponById(w.id).name, '#FFC533', 26); }
      }
    }
    this.crates = this.crates.filter(c => !c.taken);
  }

  /* --- Décor qui s'écroule --- */
  collapse() {
    for (const is of this.terrain.findIslands()) {
      if (is.count < 70) { this.textures.remove(is.key); this.fxSmoke.explode(3, is.x + is.w / 2, is.y + is.h / 2); continue; }      // miettes
      is.sprite = this.add.image(is.x, is.y, is.key).setOrigin(0).setDepth(2.2);
      this.islands.push(is);
    }
  }
  stepIsland(is) {
    const ter = this.terrain;
    is.vy += G * DT;
    const target = is.y + is.vy * DT;
    let y = Math.floor(is.y), landed = false;
    const touches = yy => { for (let c = 0; c < is.w; c += 2) { const b = is.bottoms[c]; if (b >= 0 && ter.solid(is.x + c, yy + b + 1)) return true; } return false; };
    while (y <= target) { if (touches(y)) { landed = true; break; } y++; }
    if (landed) {
      is.y = y; ter.stamp(is); is.sprite.destroy(); this.textures.remove(is.key); is.done = true;
      this.fxSmoke.explode(Math.min(24, 6 + is.w / 12), is.x + is.w / 2, is.y + is.h);
      if (is.vy > 240) { this.cameras.main.shake(180, Math.min(0.02, is.count / 400000 + 0.005)); sfx.boom(is.count > 9000); }
      return;
    }
    is.y = target; is.sprite.y = is.y;
    for (const u of this.units) {          // un morceau qui tombe écrase les jouets en dessous
      if (!u.alive || !u.placed || is.hit.has(u.idx) || is.vy < 170) continue;
      const lx = Math.round(u.x - is.x); if (lx < 0 || lx >= is.w) continue;
      const b = is.bottoms[lx]; if (b < 0) continue;
      const by = is.y + b;
      if (by > u.y - u.top && by < u.y) {
        is.hit.add(u.idx);
        const dmg = Phaser.Math.Clamp(Math.round(is.vy / 13), 8, 45);
        u.hp = Math.max(0, u.hp - dmg); this.popText(u.x, u.y - u.top - 24, '-' + dmg, '#FF8FC7'); this.say(u, 'hit');
        if (this.team && u.team !== this.team) { this.team.dealt += dmg; this.turnHits += dmg; }
        u.air = true; u.jumping = false; u.vx += (u.x < is.x + is.w / 2 ? -1 : 1) * 190; u.vy = Math.max(u.vy, 80);
      }
    }
    if (is.y > this.wh + 60) { is.sprite.destroy(); this.textures.remove(is.key); is.done = true; }
  }

  /* --- Physique des jouets : recul, chutes, saut --- */
  stepUnit(u) {
    const ter = this.terrain;
    if (!u.air) {
      if (u === this.active && this.state === 'aim' && u.team.remote) return;      // piloté par l'adversaire
      const gy = ter.groundY(u.x, u.y - 30);
      if (gy > u.y + 4) { u.air = true; u.vx = 0; u.vy = 0; } else { u.y = gy; return; }
    }
    u.vy += G * DT; if (!u.jumping) u.rot += u.vx * DT * 0.022;
    if (u.vy > 620 && !u.screamed && !u.fresh) { u.screamed = true; this.say(u, 'fall'); }
    let nx = u.x + u.vx * DT, ny = u.y + u.vy * DT;
    if (u.vx) {
      const wx = nx + Math.sign(u.vx) * u.r * 0.6;
      if (ter.solid(wx, ny - u.cy)) { u.vx = u.jumping ? 0 : -u.vx * 0.35; nx = u.x; }
      else if (ter.solid(wx, ny - 8)) {
        // petit rebord : on se hisse dessus au lieu de rebondir
        let up = 0; for (let dy = 12; dy <= 52; dy += 4) if (!ter.solid(wx, ny - dy)) { up = dy; break; }
        if (up) ny -= up; else { u.vx = u.jumping ? 0 : -u.vx * 0.35; nx = u.x; }
      }
    }
    if (u.vy < 0 && ter.solid(nx, ny - u.top * 0.8)) { u.vy = 0; ny = u.y; }
    if (u.vy >= 0 && ter.solid(nx, ny)) {
      const impact = u.vy;
      u.x = nx; u.y = ter.groundY(nx, ny - 30);
      if (impact > 560 && !u.fresh) {
        let dmg = Math.round((impact - 560) / 12);
        if (this.state === 'aim') dmg = Math.min(dmg, u.hp - 1);
        if (dmg > 0) { u.hp = Math.max(0, u.hp - dmg); this.popText(u.x, u.y - u.top - 24, '-' + dmg, '#FF8FC7'); sfx.bounce(); }
      }
      if (impact > 320 && !u.bounced && !u.jumping) { u.vy = -impact * 0.28; u.vx *= 0.5; u.bounced = true; u.y -= 2; }
      else { u.air = false; u.jumping = false; u.vx = u.vy = 0; u.bounced = false; u.fresh = false; u.screamed = false; u.rot = 0; if (impact > 200) { this.fxSmoke.explode(4, u.x, u.y); this.tweens.add({ targets: u, squash: 0.78, duration: 90, yoyo: true }); } }
      return;
    }
    u.x = nx; u.y = ny;
    let wl = this.world.water;
    if (wl && u.y > wl.y && wl.x.some(r => u.x > r[0] && u.x < r[1])) { wl = wl.y; this.fxWater.explode(46, u.x, wl); sfx.splash(); u.hp = 0; u.air = false; u.out = true; return; }
    if (u.x < -50 || u.x > this.ww + 50 || u.y > this.wh + 70) { u.hp = 0; u.air = false; u.out = true; }
  }
  jump() {
    const u = this.active;
    if (this.state !== 'aim' || !this.local(this.team) || u.air || this.fuel < 20) return;
    this.fuel -= 20; u.air = true; u.jumping = true; u.vy = -640; u.vx = u.facing * 300; u.y -= 3; sfx.bounce();
  }

  /* --- Partie en ligne --- */
  onNet(type, d) {
    if (this.over || !d) return;
    const u = this.active, remoteTurn = this.state === 'aim' && this.team && this.team.remote;
    if (type === 'place') {
      this.places[d.i] = d.x;
      if (this.state === 'place' && d.i === this.placeI && this.units[d.i].team.remote) this.placeUnit(d.x);
    } else if (type === 'aim') {
      if (remoteTurn && d.n === this.turnCount) this.applyAim(u, d);
    } else if (type === 'fire') {
      this.fires[d.n] = d;
      if (remoteTurn && d.n === this.turnCount) this.remoteFire(d);
    } else if (type === 'dive') this.dives[d.n] = d.t;
    else if (type === 'result') {
      this.results[d.n] = d;
      if (this.awaiting && d.n === this.turnCount) { this.awaiting = false; this.resolve(); }
    }
  }
  applyAim(u, d) {
    u.x = d.x; u.y = d.y; u.air = false; u.vx = u.vy = 0; u.angle = d.a; u.power = d.p; u.facing = d.f; this.team.weapon = d.w;
    this.target = d.tx != null ? { x: d.tx, y: d.ty } : null;
  }
  aimData(u) { return { n: this.turnCount, x: u.x, y: u.y, a: u.angle, p: u.power, w: this.team.weapon, f: u.facing, tx: this.target ? this.target.x : null, ty: this.target ? this.target.y : null }; }
  remoteFire(d) { const u = this.active; this.applyAim(u, d); u.drawY = d.y; this.fire(true); }

  /* --- Commandes du joueur --- */
  onPointer(ptr, kind) {
    const wp = this.cameras.main.getWorldPoint(ptr.x, ptr.y), p = { x: wp.x, y: wp.y, isDown: ptr.isDown };
    if (this.state === 'place') {
      const u = this.units[this.placeI];
      if (!u || u.placed || !this.local(u.team)) return;
      if (kind === 'up') { if (this.validSpot(p.x)) this.placeUnit(p.x); return; }
      const ok = this.validSpot(p.x);
      this.ghost.setVisible(true).setPosition(p.x, this.terrain.groundY(Phaser.Math.Clamp(p.x, 0, this.ww - 1), 0) + 4).setTint(ok ? 0xffffff : 0xff5555).setFlipX(p.x > this.ww / 2);
      return;
    }
    if (this.state === 'flying' && kind === 'down') {
      const av = this.projs.find(q => q.w.dive && !q.dived && this.local(this.units[q.owner].team));
      if (av) { dive(av); sfx.bounce(); if (this.net) this.net.send('dive', { n: this.turnCount, t: av.t }); }
      return;
    }
    if (this.state !== 'aim') return;
    const mine = this.local(this.team), u = this.active, cam = this.cameras.main, w = weaponById(this.team.weapon);
    if (kind === 'down') {
      const c = this.mid(u), sx = (c.x - cam.worldView.x) * cam.zoom, sy = (c.y - cam.worldView.y) * cam.zoom;
      const near = Math.hypot(ptr.x - sx, ptr.y - sy) < 150;
      this.pd = { x: ptr.x, y: ptr.y, ox: ptr.x, oy: ptr.y, cx: this.camPos.x, cy: this.camPos.y, moved: false, mode: !mine ? 'pan' : w.target ? 'tap' : (!this.big || near || this.view === 'map') ? 'aim' : 'pan' };
      this.dragging = this.pd.mode === 'aim';
    }
    const pd = this.pd;
    if (!pd) return;
    if (Math.hypot(ptr.x - pd.x, ptr.y - pd.y) > 12) pd.moved = true;
    if (kind === 'up') {
      if (pd.mode === 'tap' && !pd.moved) { this.target = { x: Phaser.Math.Clamp(p.x, 30, this.ww - 30), y: Phaser.Math.Clamp(p.y, 20, this.wh - 40) }; u.facing = p.x >= u.x ? 1 : -1; }
      const shoot = pd.mode === 'aim' && this.pull && this.pull.d >= 34 && !u.air;
      this.dragging = false; this.pd = null; this.pull = null;
      if (shoot) this.fire();          // lance-pierre : on relâche, ça part
      return;
    }
    if (!ptr.isDown) return;
    if (pd.mode !== 'aim') {
      // déplacement de la carte au doigt
      if (pd.moved && this.big && this.view === 'follow') { this.free = true; this.camPos.x = pd.cx - (ptr.x - pd.x) / cam.zoom; this.camPos.y = pd.cy - (ptr.y - pd.y) / cam.zoom; }
      return;
    }
    // Lance-pierre : on tire le doigt vers l'arrière ; plus on tire loin, plus le tir est fort.
    const dx = pd.ox - ptr.x, dy = pd.oy - ptr.y, d = Math.hypot(dx, dy);
    const c0 = this.mid(u); this.pull = { x: c0.x - dx / cam.zoom, y: c0.y - dy / cam.zoom, d };
    if (d < 34) return;                // trop court : relâcher ici annule le tir
    if (w.melee || w.drop) { u.facing = dx >= 0 ? 1 : -1; return; }
    let a = Math.atan2(dy, dx);
    if (a > 0) a = a > Math.PI / 2 ? Math.PI : 0;       // on ne tire pas vers le bas
    a = Phaser.Math.Clamp(a, -Math.PI + 0.03, -0.03);
    u.angle = a; u.facing = Math.cos(a) >= 0 ? 1 : -1;
    u.power = Phaser.Math.Clamp((d - 34) / 210, 0.12, 1);
  }
  selectWeapon(id) {
    if (this.state !== 'aim' || !this.local(this.team)) return;
    const slot = this.team.weapons.find(x => x.id === id);
    if (!slot || slot.ammo <= 0) return;
    this.team.weapon = id; this.target = null; sfx.click();
    const w = weaponById(id);
    this.message = w.target ? 'Touche l’endroit visé, puis appuie sur Tirer' : w.drop ? 'Tirer pose le réveil à tes pieds : il explose après 3 secondes' : w.melee ? 'Approche-toi d’un adversaire, puis appuie sur Tirer' : '';
    this.pushHud();
  }
  setMove(dir) { this.moveDir = dir; }
  chargeStart() { if (this.state === 'aim' && this.local(this.team) && !this.active.air) this.fire(); }
  chargeRelease() {}

  fire(fromNet) {
    if (this.state !== 'aim') return;
    const team = this.team, u = this.active;
    if (team.remote && fromNet !== true) return;
    const slot = team.weapons.find(w => w.id === team.weapon), w = weaponById(team.weapon);
    if (!slot || (slot.ammo <= 0 && fromNet !== true)) return;
    if (u.air && fromNet !== true) return;
    if (w.target && !this.target) { this.message = 'Touche d’abord l’endroit visé'; return this.pushHud(); }
    if (this.net && !team.remote) this.net.send('fire', this.aimData(u));
    slot.ammo--; this.firstShot = false; this.free = false;
    this.state = 'flying'; this.moveDir = 0; this.message = '';
    const c = { x: u.x, y: u.y - u.cy };
    if (w.teleport) {
      const tx = this.target.x, ty = this.target.y;
      this.fxStar.explode(26, u.x, c.y);
      u.x = tx; u.y = this.terrain.solid(tx, ty) ? this.terrain.groundY(tx, 0) : this.terrain.groundY(tx, ty); u.drawY = u.y;
      this.fxStar.explode(26, u.x, u.y - u.cy); sfx.coin();
    } else if (w.melee) {
      const sw = this.add.image(u.x + u.facing * (u.r + 10), u.y - u.cy - 10, 'p-marteau').setScale(0.5).setDepth(7).setFlipX(u.facing < 0).setAngle(-70 * u.facing);
      this.tweens.add({ targets: sw, angle: 60 * u.facing, duration: 160, ease: 'Cubic.easeIn', onComplete: () => this.time.delayedCall(120, () => sw.destroy()) });
      sfx.shoot();
      for (const o of this.units) {
        const dx = (o.x - u.x) * u.facing;
        if (o === u || !o.alive || dx < -10 || dx > u.r + o.r + 46 || Math.abs(o.y - u.y) > 70) continue;
        const dmg = Math.round(w.dmg * team.dmgMul);
        o.hp = Math.max(0, o.hp - dmg); if (o.team !== team) team.dealt += dmg;
        o.air = true; o.jumping = false; o.vx = u.facing * 470; o.vy = -380; o.y -= 3; o.bounced = false;
        this.popText(o.x, o.y - o.top - 24, '-' + dmg, '#FFC533'); this.fxBits.explode(10, o.x, o.y - o.cy); sfx.boom(false);
        this.cameras.main.shake(140, 0.006);
      }
    } else if (w.strike) {
      for (let i = 0; i < w.strike; i++) {
        this.spawn({ w, x: this.target.x + (i - (w.strike - 1) / 2) * 46, y: -30 - i * 26, vx: 0, vy: 260, t: 0.3, owner: u.idx, gm: 1, wm: w.wind });
      }
      sfx.shoot();
    } else if (w.drop) {
      this.spawn({ w, x: c.x + u.facing * 6, y: c.y, vx: u.facing * 70, vy: -150, t: 0, owner: u.idx, gm: 1, wm: 0 });
      sfx.click();
    } else {
      const m = this.muzzle(u);
      this.spawn(newProj(w, m.x, m.y, u.angle, u.power, u.idx));
      if (w.burst) this.burst = { left: w.burst - 1, wait: 9, w, u };
      this.fxSmoke.explode(6, m.x, m.y); sfx.shoot();
      this.tweens.add({ targets: u.body, scaleX: 0.5 * u.k * 0.9, duration: 70, yoyo: true });
      u.kick = 14; this.tweens.add({ targets: u, kick: 0, duration: 320, ease: 'Back.easeOut' });
      if (w.dive && this.local(team)) this.message = 'Touche l’écran pour faire piquer l’avion';
    }
    this.target = null;
    this.pushHud();
  }
  spawn(p) {
    p.sprite = this.add.image(p.x, p.y, 'p-' + (p.w.shot || p.w.id)).setScale(p.w.small || p.w.shot ? 0.22 : p.w.id === 'dico' ? 0.7 : 0.38).setDepth(7);
    this.projs.push(p);
  }

  /* --- IA --- */
  aiTurn(u) {
    const team = u.team, lvl = AI_LEVELS[team.ai];
    const think = () => {
      if (this.over || this.state !== 'aim' || this.active !== u) return;
      const foes = this.units.filter(o => o.alive && o.team !== team);
      // un adversaire à portée de main : coup de marteau
      const ham = team.weapons.find(w => w.id === 'marteau' && w.ammo > 0), close = foes.find(f => Math.abs(f.x - u.x) < u.r + f.r + 36 && Math.abs(f.y - u.y) < 70);
      if (ham && close && !u.air) { u.facing = close.x >= u.x ? 1 : -1; team.weapon = 'marteau'; return this.time.delayedCall(450, () => this.fire()); }
      const stock = team.weapons.filter(w => w.ammo > 0 && AI_WEAPONS.includes(w.id)).map(w => w.id);
      let pool = stock;
      if (team.ai === 0) pool = [Math.random() < 0.7 ? 'bille' : Phaser.Utils.Array.GetRandom(stock)];
      else if (team.ai === 1) pool = [Phaser.Utils.Array.GetRandom(stock), 'bille'];
      const nearest = foes.reduce((a, b) => (Math.abs(b.x - u.x) < Math.abs(a.x - u.x) ? b : a));
      const env = this.env({ autoDiveX: nearest.x });
      let best = null;
      for (const id of new Set(pool)) {
        const w = weaponById(id);
        for (let a = -3.05; a <= -0.09; a += 0.06) {
          u.angle = a; const m = this.muzzle(u);
          for (let pw = 0.3; pw <= 1.001; pw += 0.07) {
            const booms = simulate(w, m.x, m.y, a, pw, u.idx, env);
            let score = 0, near = 5000;
            for (const b of booms) {
              for (const o of this.units) {
                if (!o.alive) continue;
                const d = blastDamage(b.w, b.x, b.y, o, 1);
                if (o.team === team) score -= 1.6 * d;
                else {
                  score += d + (d >= o.hp ? 25 : 0) + (d ? (100 - Math.min(100, o.hp)) / 12 : 0);      // achève les plus faibles
                  // souffler un jouet vers le vide, c'est encore mieux
                  if (b.w.push > 500 && !b.w.pull && Math.hypot(b.x - o.x, b.y - (o.y - o.cy)) < 140) {
                    const dir = o.x >= b.x ? 1 : -1;
                    if (this.terrain.groundY(o.x + dir * 150, 0) > this.wh || this.terrain.groundY(o.x + dir * 240, 0) > this.wh || o.x + dir * 240 < 0 || o.x + dir * 240 > this.ww) score += 55;
                  }
                }
              }
              for (const f of foes) near = Math.min(near, Math.hypot(b.x - f.x, b.y - (f.y - f.cy)));
            }
            score -= near / 400;
            if (!best || score > best.score) best = { score, a, pw, id };
          }
        }
      }
      // pluie de dés : utile quand aucun tir direct n'est bon
      const dice = team.weapons.find(w => w.id === 'de' && w.ammo > 0);
      if (dice && team.ai >= 1 && best.score < 12) {
        const tgt = foes.reduce((a, b) => (b.hp < a.hp ? b : a));
        if (!team.units.some(k => k.alive && Math.abs(k.x - tgt.x) < 110)) {
          team.weapon = 'de'; this.target = { x: tgt.x + gauss() * 240 * lvl.sa, y: tgt.y - tgt.cy };
          return this.time.delayedCall(700, () => this.fire());
        }
      }
      // aucun tir valable : l'ordi se téléporte près d'un adversaire
      const tp = team.weapons.find(w => w.id === 'teleport' && w.ammo > 0);
      if (tp && team.ai >= 1 && best.score < 3) {
        const side = u.x < nearest.x ? -1 : 1;
        for (const off of [200, 260, 150, -200, -260]) {
          const x = nearest.x + side * off;
          if (x > 60 && x < this.ww - 60 && this.terrain.groundY(x, 0) < this.wh && !this.units.some(k => k.alive && k !== u && Math.abs(k.x - x) < 50)) {
            team.weapon = 'teleport'; this.target = { x, y: this.terrain.groundY(x, 0) - 12 };
            return this.time.delayedCall(600, () => this.fire());
          }
        }
      }
      const ta = Phaser.Math.Clamp(best.a + gauss() * lvl.sa, -3.1, -0.04);
      const tpw = Phaser.Math.Clamp(best.pw + gauss() * lvl.sp, 0.2, 1);
      team.weapon = best.id; u.facing = Math.cos(ta) >= 0 ? 1 : -1;
      const from = { a: (u.facing > 0 ? -0.5 : -Math.PI + 0.5) };
      u.angle = from.a; u.power = tpw;
      this.tweens.add({
        targets: from, a: ta, duration: 650, ease: 'Sine.easeInOut',
        onUpdate: () => { u.angle = from.a; },
        onComplete: () => { u.angle = ta; this.time.delayedCall(250, () => this.fire()); }
      });
    };
    this.time.delayedCall(700, () => {
      if (this.over || this.state !== 'aim' || this.active !== u) return;
      // l'ordi se déplace un peu avant de tirer : il s'approche si l'adversaire est loin, recule s'il est collé
      const foes = this.units.filter(o => o.alive && o.team !== team);
      const near = foes.reduce((a, b) => (Math.abs(b.x - u.x) < Math.abs(a.x - u.x) ? b : a)), dist = Math.abs(near.x - u.x);
      if (team.ai >= 1 && !u.air && Math.random() < 0.6 && (dist > 420 || dist < 110)) {
        const toward = near.x >= u.x ? 1 : -1;
        this.aiWalk = { dir: dist > 420 ? toward : -toward, t: 0.5 + Math.random() * 0.8, done: () => this.time.delayedCall(250, think) };
      } else think();
    });
  }

  /* --- Explosions --- */
  explode(p) {
    const w = p.w, x = p.x, y = p.y, big = w.radius > 50;
    const cr = w.carve != null ? w.carve : w.radius;
    if (cr > 0) this.collapseIn = 16;      // dans quelques pas, on vérifie ce qui ne tient plus
    const debris = cr > 0 ? this.terrain.colorAt(x, y + Math.min(cr, 20)) : 0;
    if (cr > 0) this.terrain.carve(x, y, cr);
    const n = Math.round(Math.min(w.radius, 110) / 2.5);
    if (w.id === 'ballon' || w.id === 'pistolet') { this.fxWater.explode(w.id === 'pistolet' ? 8 : n + 20, x, y); sfx.splash(); }
    else if (w.id === 'puante') { this.fxGas.explode(46, x, y); sfx.splash(); }
    else if (w.id === 'seche' || w.id === 'aimant') { this.fxStar.explode(40, x, y); this.fxSmoke.explode(14, x, y); sfx.boom(false); }
    else {
      this.fxFire.explode(n, x, y); this.fxSmoke.explode(Math.round(n / 2), x, y);
      if (w.id !== 'bille' && w.id !== 'flechette') this.fxBits.explode(w.id === 'confettis' ? 30 : 14, x, y);
      sfx.boom(big);
    }
    const fr = Math.min(w.radius, 110);
    const flash = this.add.image(x, y, 'soft').setDepth(11).setScale(fr / 22).setBlendMode('ADD');
    this.tweens.add({ targets: flash, alpha: 0, scale: fr / 12, duration: 260, onComplete: () => flash.destroy() });
    this.cameras.main.shake(big ? 380 : 200, big ? 0.02 : 0.01);
    if (big) this.cameras.main.flash(140, 255, 244, 214);
    for (const [delay, col] of [[0, 0xFFF4D6], [90, 0xFFC533]]) {       // ondes de choc
      const ring = this.add.circle(x, y, 10).setStrokeStyle(8, col, 0.9).setDepth(11);
      this.tweens.add({ targets: ring, radius: fr * 2.1, alpha: 0, delay, duration: 420, ease: 'Cubic.easeOut', onUpdate: () => ring.setStrokeStyle(Math.max(1, 8 * ring.alpha), col, ring.alpha), onComplete: () => ring.destroy() });
    }
    if (cr > 0 && debris) { this.fxDebris.setParticleTint(debris); this.fxDebris.explode(Math.round(8 + cr / 5), x, y); }
    this.focus = { x, y, until: this.time.now + 900 };
    const shooter = this.units[p.owner];
    for (const u of this.units) {
      if (!u.alive) continue;
      let dmg = blastDamage(w, x, y, u, shooter.team.dmgMul);
      if (!dmg) continue;
      const direct = p.direct === u.idx && !w.small;
      if (direct) { dmg = Math.round(dmg * 1.25); this.popText(u.x, u.drawY - u.top - 62, 'Coup direct !', '#FFFFFF', 26); }
      if (w.poison) { u.poison = w.poison; u.body.setTint(0x9BE88A); }
      const wasAlive = u.hp > 0;
      u.hp = Math.max(0, u.hp - dmg);
      const foe = u.team !== shooter.team;
      if (foe) this.turnHits += dmg; else this.turnSelf += dmg;
      if (direct || dmg >= 35) this.hitStop = 0.07;
      if (wasAlive && u.hp <= 0) {       // ralenti sur le K.O.
        this.turnKills += foe ? 1 : 0; this.slow = 0.25;
        this.tweens.add({ targets: this, slow: 1, delay: 500, duration: 500 });
        this.popText(u.x, u.drawY - u.top - 70, 'K.O. !', '#EF4B3F', 60);
      }
      if (foe) shooter.team.dealt += dmg;
      this.popText(u.x, u.drawY - u.top - 24, '-' + dmg, foe ? '#FFC533' : '#FF8FC7');
      let ix = u.x - x, iy = (u.y - u.cy) - y; const d = Math.hypot(ix, iy) || 1;
      ix /= d; iy /= d; if (w.pull) { ix = -ix; iy = -iy; }
      iy -= 0.75; const nrm = Math.hypot(ix, iy) || 1, pw = (w.push != null ? w.push : 190 + w.dmg * 11) * Math.max(0.3, 1 - d / (w.radius + u.r));
      u.vx += ix / nrm * pw + (direct && p.vx ? p.vx * 0.2 : 0); u.vy += iy / nrm * pw; u.air = true; u.jumping = false; u.bounced = false; u.y -= 3;
      u.body.setTint(0xff6666); this.time.delayedCall(160, () => { if (u.poison) u.body.setTint(0x9BE88A); else u.body.clearTint(); });
      if (Math.random() < 0.5) this.say(u, 'hit');
      this.tweens.add({ targets: u.body, scaleY: 0.5 * u.k * 0.82, duration: 80, yoyo: true });
    }
  }
  say(u, kind) {
    if (!u || !u.alive || u.talking) return;
    const list = SAY[kind], str = list[Math.floor(Math.random() * list.length)];
    u.talking = true;
    const tx = this.add.text(u.x, u.y - u.top - 34, str, { fontFamily: '"Baloo 2", sans-serif', fontStyle: 'bold', fontSize: '22px', color: Art.INK, backgroundColor: '#FFF4D6', padding: { x: 9, y: 3 } }).setOrigin(0.5, 1).setDepth(12).setScale(0.3);
    this.tweens.add({ targets: tx, scale: 1, duration: 160, ease: 'Back.easeOut' });
    this.tweens.add({ targets: tx, alpha: 0, y: tx.y - 18, delay: 1000, duration: 300, onComplete: () => { tx.destroy(); u.talking = false; } });
  }
  popText(x, y, str, color, size = 38) {
    const tx = this.add.text(x, y, str, { fontFamily: '"Titan One", sans-serif', fontSize: size + 'px', color, stroke: Art.INK, strokeThickness: 8 }).setOrigin(0.5).setDepth(12).setScale(0.2);
    this.tweens.add({ targets: tx, scale: 1, duration: 220, ease: 'Back.easeOut' });
    this.tweens.add({ targets: tx, y: y - 70, alpha: 0, delay: 650, duration: 600, ease: 'Cubic.easeIn', onComplete: () => tx.destroy() });
  }

  resolve() {
    this.state = 'resolve'; this.message = '';
    const team = this.team, n = this.turnCount;
    for (const c of this.crates) { const gy = this.terrain.groundY(c.x, c.y - 30); if (gy !== c.y) { c.y = gy; c.sprite.y = gy - 14; if (gy > this.wh) { c.taken = true; c.sprite.destroy(); } } }
    this.crates = this.crates.filter(c => !c.taken);
    if (this.net && team.remote) {
      // le tireur fait foi : on attend son résultat, puis on s'aligne dessus
      const r = this.results[n];
      if (!r && !this.gaveUp) {
        this.awaiting = true; this.pushHud();
        this.time.delayedCall(8000, () => { if (this.awaiting && this.turnCount === n) { this.awaiting = false; this.gaveUp = true; this.resolve(); } });
        return;
      }
      this.gaveUp = false;
      if (r) r.units.forEach((k, i) => { const u = this.units[i]; if (u.alive) { u.x = k.x; u.y = k.y; u.hp = k.hp; u.air = false; u.vx = u.vy = 0; } });
    } else if (this.net) this.net.send('result', { n, units: this.units.map(k => ({ x: k.x, y: k.y, hp: k.hp })) });
    for (const u of this.units) if (u.alive && u.poison > 0 && u.hp > 0) { u.hp = Math.max(0, u.hp - 7); u.poison--; this.popText(u.x, u.y - u.top - 24, '-7', '#9BE88A', 30); if (!u.poison) u.body.clearTint(); }
    if (this.active && this.active.alive && this.local(team) && team.dealt === this.turnDealt && Math.random() < 0.6) this.say(this.active, 'miss');
    const cheer = this.turnKills >= 3 ? 'Carnage !' : this.turnKills === 2 ? 'Doublé !' : this.turnHits >= 70 ? 'Énorme !' : this.turnHits >= 40 ? 'Joli tir !' : this.turnSelf > 0 && !this.turnHits ? 'Oups…' : '';
    if (cheer && this.cfg.onCheer) this.cfg.onCheer(cheer);
    // mort subite : passé un certain nombre de tours, tout le monde perd des points de vie
    if (this.turnCount >= this.suddenAt) {
      for (const u of this.units) if (u.alive && u.hp > 0) { u.hp = Math.max(0, u.hp - 8); }
      if (!this.suddenTold) { this.suddenTold = true; this.popText(this.camPos.x, this.camPos.y - 60, 'Mort subite !', '#FF8FC7', 54); }
    }
    const dead = this.units.filter(u => u.alive && u.hp <= 0);
    for (const u of dead) {
      u.alive = false;
      if (!u.out) { this.fxBits.explode(40, u.x, u.drawY - 20); this.fxFire.explode(30, u.x, u.drawY - 20); sfx.boom(true); } else sfx.lose();
      u.ring.setVisible(false); u.label.setVisible(false); u.gun.setVisible(false); u.mount.setVisible(false);
      if (!u.out) { const gh = this.add.image(u.x, u.drawY - u.cy, 'toy-' + u.toy).setScale(0.5 * u.k).setTint(0xffffff).setTintMode(Phaser.TintModes.FILL).setAlpha(0.7).setDepth(11); this.tweens.add({ targets: gh, y: gh.y - 220, alpha: 0, scale: 0.3 * u.k, duration: 1300, ease: 'Sine.easeOut', onComplete: () => gh.destroy() }); this.fxStar.explode(30, u.x, u.drawY - u.cy); }
      if (this.active && this.active !== u && this.active.alive && this.active.team !== u.team) this.say(this.active, 'kill');
      this.tweens.add({ targets: u.body, alpha: 0, angle: '+=140', y: '-=60', duration: 700 });
    }
    const left = this.teams.filter(t => this.alive(t).length);
    if (left.length < 2) {
      this.over = true; this.state = 'over';
      if (left.length) for (const k of this.alive(left[0])) this.tweens.add({ targets: k, bob: -26, duration: 260, yoyo: true, repeat: 5, ease: 'Sine.easeOut', delay: Math.random() * 200 });
      this.time.delayedCall(1900, () => this.cfg.onEnd({ winner: left.length ? left[0].idx : -1, teams: this.teams }));
    } else this.time.delayedCall(dead.length ? 900 : 650, () => this.nextTurn());
    this.pushHud();
  }

  /* --- Boucle --- */
  update(time, delta) {
    if (this.hitStop > 0) { this.hitStop -= delta / 1000; this.updateCamera(); return; }      // micro-arrêt sur les gros coups
    const dt = Math.min(delta, 50) / 1000 * this.slow;
    if (this.charging) {
      if (this.state !== 'aim') this.charging = false;
      else {
        this.charge += this.chargeDir * dt / 1.25;
        if (this.charge >= 1) { this.charge = 1; this.chargeDir = -1; } else if (this.charge <= 0.12) { this.charge = 0.12; this.chargeDir = 1; }
        this.active.power = this.charge;
      }
    }
    if (this.state === 'aim' && this.aiWalk && this.active) {
      const u = this.active, aw = this.aiWalk, ter = this.terrain, nx = u.x + aw.dir * 150 * dt;
      aw.t -= dt;
      if (aw.t <= 0 || u.air || nx < 50 || nx > this.ww - 50 || ter.solid(nx, u.y - 40) || ter.groundY(nx + aw.dir * 30, u.y - 40) > u.y + 100) { this.aiWalk = null; aw.done(); }
      else { const gy = ter.groundY(nx, u.y - 40); u.x = nx; if (gy <= u.y + 10) u.y = gy; u.facing = aw.dir; u.walk += dt * 16; }
    }
    if (this.state === 'aim' && this.local(this.team)) {
      const u = this.active;
      if (this.net) { this.aimClock += dt; if (this.aimClock > 0.1) { this.aimClock = 0; this.net.send('aim', this.aimData(u)); } }
      if (this.moveDir && this.fuel > 0 && !u.air) {
        const step = 150 * dt, nx = Phaser.Math.Clamp(u.x + this.moveDir * step, 34, this.ww - 34), ter = this.terrain;
        if (u.facing !== this.moveDir) { u.facing = this.moveDir; u.angle = -Math.PI - u.angle; }
        if (!ter.solid(nx, u.y - 40)) {
          const gy = ter.groundY(nx, u.y - 40);
          if (nx !== u.x) { u.x = nx; if (gy <= u.y + 10) u.y = gy; this.fuel = Math.max(0, this.fuel - step); u.walk += dt * 16; }
        } else if (!ter.solid(nx + this.moveDir * 8, u.y - 120) && this.fuel >= 8) {
          // obstacle bas : le jouet saute par-dessus tout seul
          this.fuel -= 8; u.air = true; u.jumping = true; u.vy = -500; u.vx = this.moveDir * 150; u.y -= 3; sfx.bounce();
        }
      } else if (this.moveDir && u.air && u.jumping) {
        u.vx = Phaser.Math.Clamp(u.vx + this.moveDir * 520 * dt, -300, 300);      // un peu de contrôle en l'air
      }
      this.timeLeft -= dt;
      if (this.timeLeft <= 0 && !u.air) { this.charging = false; const tw = weaponById(this.team.weapon); if ((tw.target && !this.target) || tw.melee) this.team.weapon = 'bille'; this.fire(); }
    }
    if (this.state === 'flying') {
      this.acc += dt;
      const env = this.env();
      while (this.acc >= DT) {
        this.acc -= DT;
        const next = [];
        if (this.burst && --this.burst.wait <= 0) {
          const bu = this.burst, m = this.muzzle(bu.u);
          this.spawn(newProj(bu.w, m.x, m.y, bu.u.angle + (bu.left % 3 - 1) * 0.02, bu.u.power, bu.u.idx)); sfx.click();
          bu.wait = 9; if (--bu.left <= 0) this.burst = null;
        }
        for (const p of this.projs) {
          const owner = this.units[p.owner];
          env.autoDiveX = null;
          if (p.w.dive && owner.team.ai != null) { const foes = this.units.filter(o => o.alive && o.team !== owner.team); if (foes.length) env.autoDiveX = foes.reduce((a, b) => (Math.abs(b.x - owner.x) < Math.abs(a.x - owner.x) ? b : a)).x; }
          if (p.w.dive && !p.dived && owner.team.remote && this.dives[this.turnCount] != null && p.t >= this.dives[this.turnCount]) dive(p);
          const ev = stepProj(p, env);
          if (ev === 'boom') { this.explode(p); p.sprite.destroy(); if (p.w.cluster) clusterProj(p).forEach(k => { this.spawn(k); next.push(this.projs.pop()); }); }
          else if (ev === 'pop') { this.explode(p); next.push(p); }
          else if (ev === 'out') p.sprite.destroy();
          else if (ev === 'split') { p.sprite.destroy(); sfx.bounce(); splitProj(p).forEach(k => { this.spawn(k); next.push(this.projs.pop()); }); }
          else { if (ev === 'bounce') sfx.bounce(); next.push(p); }
        }
        this.projs = next;
      }
      for (const p of this.projs) {
        p.sprite.setPosition(p.x, p.y);
        if (['bille', 'petard', 'lego', 'confettis', 'ressort', 'de', 'bowling', 'etincelle', 'aimant', 'puante', 'dico'].includes(p.w.id)) p.sprite.rotation += p.w.id === 'dico' ? 0.04 : 0.2; else if (p.w.id === 'reveil') p.sprite.rotation = Math.sin(p.t * 40) * 0.12; else if (!p.rest) p.sprite.rotation = Math.atan2(p.vy, p.vx);
        if (p.w.id === 'fusee' || p.w.id === 'feu' || p.w.id === 'petard' || p.w.id === 'etincelle') this.fxFlame.emitParticleAt(p.x, p.y, 2); else if (!p.w.drop) this.fxTrail.emitParticleAt(p.x, p.y, 1);
      }
      if (!this.projs.length && !this.burst && !this.islands.length && !this.collapseIn && !this.units.some(k => k.alive && k.placed && k.air)) this.resolve();
    }
    if (this.state !== 'over') {
      this.uacc += dt;
      while (this.uacc >= DT) {
        this.uacc -= DT;
        if (this.collapseIn > 0 && --this.collapseIn === 0) this.collapse();
        if (this.islands.length) { for (const is of this.islands) this.stepIsland(is); this.islands = this.islands.filter(is => !is.done); }
        for (const u of this.units) if (u.alive && u.placed) this.stepUnit(u);
      }
      if (this.crates.length) this.checkCrates();
    }
    for (const u of this.units) {
      if (!u.alive || !u.placed) continue;
      u.drawY = u.y;
      const yl = this.terrain.groundY(u.x - 14, u.y - 30), yr = this.terrain.groundY(u.x + 14, u.y - 30);
      u.tilt = Phaser.Math.Clamp(Math.atan2(yr - yl, 28), -0.5, 0.5) * 0.45;
      // petite vie : respiration, dandinement en marchant, corps qui se penche avec la visée
      const isActive = u === this.active && (this.state === 'aim' || this.state === 'flying');
      const moving = isActive && this.state === 'aim' && ((this.moveDir && this.fuel > 0) || !!this.aiWalk);
      if (!moving) u.walk = 0;
      const hop = moving ? Math.abs(Math.sin(u.walk)) * 5 : 0, sway = moving ? Math.sin(u.walk) * 0.09 : 0;
      const elev = Math.abs(Math.sin(u.angle)), lean = isActive && !u.quad ? -u.facing * (elev - 0.5) * 0.14 : 0;
      const breathe = (1 + 0.022 * Math.sin(time / 380 + u.idx * 1.7)) * u.squash;
      // au repos : petits sauts et demi-tours de temps en temps
      if (!isActive && !u.air && (u.idle -= dt) <= 0) {
        u.idle = 2.5 + Math.random() * 4;
        if (Math.random() < 0.6) this.tweens.add({ targets: u, bob: -9, duration: 150, yoyo: true, ease: 'Sine.easeOut' }); else u.facing = -u.facing;
      }
      const scared = !u.air && this.projs.some(q => Math.abs(q.x - u.x) < 190 && Math.abs(q.y - u.y) < 230 && q.owner !== u.idx);
      if (scared && !u.wasScared && Math.random() < 0.35) this.say(u, 'scared');
      u.wasScared = scared;
      const shake = scared ? Math.sin(time / 22) * 0.07 : 0;
      u.body.setPosition(u.x, u.drawY + 5 - hop + u.bob).setRotation(u.tilt + sway + lean + shake + (u.air ? u.rot : 0)).setFlipX(u.facing < 0);
      if (u.air) u.body.setOrigin(0.5, 0.6).setY(u.drawY + 5 - u.top * 0.42); else u.body.setOrigin(0.5, 0.9167);
      if (!this.tweens.isTweening(u.body)) u.body.setScale(0.5 * u.k * (2 - u.squash > 1.15 ? 1.12 : 1), 0.5 * u.k * breathe);
      const w = isActive ? weaponById(u.team.weapon) : null, armed = !!w && !w.target && !w.drop && !w.melee;
      u.gun.setVisible(armed); u.mount.setVisible(armed && u.quad);
      if (armed) {
        const gx = u.x + u.facing * u.mx, gy = u.drawY - u.my - hop;
        u.gun.setPosition(gx - Math.cos(u.angle) * u.kick, gy - Math.sin(u.angle) * u.kick).setRotation(u.angle).setFlipY(Math.cos(u.angle) < 0);
        u.mount.setPosition(gx, gy + 7 * u.k);
      }
      u.ring.setPosition(u.x, u.drawY + 3).setRotation(u.tilt * 2);
      u.label.setPosition(u.x, u.drawY - u.top - 2);
      if (u.shownHp !== u.hp) { u.shownHp = u.hp; u.label.setText(String(u.hp)); }
    }
    this.drawOverlay();
    this.updateCamera();
  }

  toggleView() { if (this.big && this.state !== 'place') { this.view = this.view === 'map' ? 'follow' : 'map'; sfx.click(); } }
  updateCamera() {
    if (!this.big) { this.cameras.main.centerOn(this.ww / 2, this.wh / 2); return; }
    this.mapZoom = Math.min(this.scale.width / this.ww, H / this.wh);
    const cam = this.cameras.main, want = this.view === 'map' ? this.mapZoom : this.followZoom;
    cam.setZoom(Math.abs(cam.zoom - want) < 0.002 ? want : cam.zoom + (want - cam.zoom) * 0.14);
    let tx = this.camPos.x, ty = this.camPos.y;
    if (this.view === 'map') { tx = this.ww / 2; ty = this.wh / 2; }
    else if (this.free && this.state === 'aim') { /* le joueur déplace la carte lui-même */ }
    else if (this.projs.length) { const p = this.projs[this.projs.length - 1]; tx = p.x; ty = p.y; }
    else if (this.focus && this.time.now < this.focus.until) { tx = this.focus.x; ty = this.focus.y; }
    else {
      const flyer = this.units.find(u => u.alive && u.placed && u.air && this.state !== 'place');
      const u = flyer || this.active;
      if (u && (this.state === 'aim' || this.state === 'flying' || this.state === 'resolve')) { tx = u.x; ty = u.y - 130; }
    }
    if (!this.dragging) { this.camPos.x += (tx - this.camPos.x) * 0.11; this.camPos.y += (ty - this.camPos.y) * 0.11; }
    const hw = this.scale.width / 2 / cam.zoom, hh = H / 2 / cam.zoom;
    const cx = hw * 2 >= this.ww ? this.ww / 2 : Phaser.Math.Clamp(this.camPos.x, hw, this.ww - hw);
    const cy = hh * 2 >= this.wh ? this.wh / 2 : Phaser.Math.Clamp(this.camPos.y, hh, this.wh - hh);
    cam.centerOn(cx, cy);
  }

  drawOverlay() {
    const g = this.gfx; g.clear();
    const u = this.active, show = this.state === 'aim' && u && u.alive;
    this.arrow.setVisible(!!show); this.held.setVisible(false); this.cross.setVisible(false);
    if (!show) return;
    this.arrow.setPosition(u.x, u.drawY - u.top - 44);
    const w = weaponById(this.team.weapon);
    if (w.target) {
      if (this.target) this.cross.setVisible(true).setPosition(this.target.x, this.target.y);
      return;
    }
    if (w.melee) { this.held.setVisible(true).setTexture('p-marteau').setScale(0.44).setPosition(u.x + u.facing * (u.r + 8), u.drawY - u.cy - 12).setRotation(-0.5 * u.facing).setFlipX(u.facing < 0); return; }
    this.held.setFlipX(false);
    if (w.drop) { this.held.setVisible(true).setTexture('p-' + w.id).setScale(0.3).setPosition(u.x + u.facing * (u.r + 14), u.drawY - 20).setRotation(0); return; }
    const m = this.muzzle(u);
    this.held.setVisible(true).setTexture('p-' + w.id).setScale(0.24).setPosition(m.x + Math.cos(u.angle) * 6, m.y + Math.sin(u.angle) * 6).setRotation(['bille', 'lego', 'confettis', 'ressort'].includes(w.id) ? 0 : u.angle);
    if (!this.local(this.team)) return;
    const pulling = this.dragging && this.pull && this.pull.d >= 34;
    if (this.dragging && this.pull) {
      // élastique entre le jouet et le doigt
      const c = this.mid(u), col = pulling ? 0xFFF4D6 : 0x8A90B3;
      g.lineStyle(9, 0x171C3A, 0.85).lineBetween(c.x, c.y, this.pull.x, this.pull.y);
      g.lineStyle(5, col, 1).lineBetween(c.x, c.y, this.pull.x, this.pull.y);
      g.fillStyle(0x171C3A, 0.85).fillCircle(this.pull.x, this.pull.y, 17); g.fillStyle(col, 1).fillCircle(this.pull.x, this.pull.y, 12);
    }
    if (pulling) {
      const k = (u.power - 0.12) / 0.88, bw = 150, bx = u.x - bw / 2, by = u.drawY - u.top - 84;
      const col = k < 0.5 ? 0x35C2A1 : k < 0.8 ? 0xFFC533 : 0xEF4B3F;
      g.fillStyle(0x171C3A, 0.95).fillRoundedRect(bx - 5, by - 5, bw + 10, 30, 12);
      g.fillStyle(0x343B6B, 1).fillRoundedRect(bx, by, bw, 20, 8);
      g.fillStyle(col, 1).fillRoundedRect(bx, by, Math.max(14, bw * k), 20, 8);
      g.fillStyle(0xffffff, 0.35).fillRoundedRect(bx + 3, by + 3, Math.max(8, bw * k - 6), 6, 3);
    }
    if (this.big && this.view === 'follow' && !this.dragging) {      // cercle : pose le doigt ici pour viser
      const c = this.mid(u), rr = 150 / this.cameras.main.zoom, pulse = 0.25 + 0.12 * Math.sin(this.time.now / 300);
      g.lineStyle(5, 0xFFF4D6, pulse).strokeCircle(c.x, c.y, rr); g.fillStyle(0xFFF4D6, pulse * 0.18).fillCircle(c.x, c.y, rr);
    }
    // trajectoire en pointillés (début du tir seulement, pour garder du défi)
    const p = newProj(w, m.x, m.y, u.angle, u.power, u.idx), env = this.env();
    const steps = pulling ? 230 : 96;
    for (let i = 1; i <= steps; i++) {
      const ev = stepProj(p, env);
      if (ev && ev !== 'bounce') break;
      if (i % 8 === 0) { const a = 1 - i / (steps + 14); g.fillStyle(0x171C3A, a).fillCircle(p.x, p.y, 7); g.fillStyle(0xFFF4D6, a).fillCircle(p.x, p.y, 4.5); }
    }
  }

  pushHud() {
    if (!this.cfg.onHud || !this.teams) return;
    const team = this.team, u = this.active, playing = this.state === 'aim' || this.state === 'flying' || this.state === 'resolve';
    this.cfg.onHud({
      state: this.state, turn: playing && team ? team.idx : (this.state === 'place' && this.units[this.placeI] ? this.units[this.placeI].team.idx : -1),
      wind: this.wind, message: this.message, timeLeft: Math.max(0, Math.ceil(this.timeLeft)),
      human: this.state === 'aim' && this.local(team), unit: u ? u.name : '',
      teams: this.teams.map(t => ({ name: t.name, color: t.color, hp: t.units.reduce((s, k) => s + (k.alive ? k.hp : 0), 0), maxHp: t.units.reduce((s, k) => s + k.maxHp, 0), alive: this.alive(t).length, count: t.units.length })),
      weapon: team ? team.weapon : null, weapons: team ? team.weapons : [], fuel: team ? this.fuel / team.fuelMax : 0, big: this.big, view: this.view, charging: this.charging, charge: this.charge
    });
  }
}
