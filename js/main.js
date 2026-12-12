// Menus, boutique, HUD et lancement des parties.
/* global Phaser */
import { W, H, WEAPONS, UPGRADES, COLORS, WORLDS, WORLD_ORDER, AI_NAMES, save, loadSave, persist, playerStats, worldUnlocked, stageUnlocked, weaponById } from './data.js';
import { BattleScene } from './battle.js';
import { heroUrl, projUrl } from './art.js';
import { sfx } from './sfx.js';

const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
const el = (tag, cls, html) => { const e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; return e; };
const starRow = n => '<span class="star-row">' + [1, 2, 3].map(i => '<span class="' + (i <= n ? 'on' : '') + '">★</span>').join('') + '</span>';
const projImg = {};
WEAPONS.forEach(w => { projImg[w.id] = projUrl(w.id); });

loadSave();
sfx.muted = save.muted;

/* ---------- Navigation ---------- */
let current = 'home';
function go(name) {
  current = name;
  $$('.screen').forEach(s => { s.hidden = s.id !== 's-' + name; });
  $('#btn-back').hidden = name === 'home';
  if (name === 'campaign') renderCampaign();
  if (name === 'garage') renderGarage();
  if (name === 'quick') renderPicks('#quick-worlds', quick);
  if (name === 'duel') renderPicks('#duel-worlds', duel);
  refreshTop();
}
function refreshTop() {
  $('#coins').textContent = save.coins;
  const b = $('#btn-sound'); b.textContent = save.muted ? 'Son coupé' : 'Son activé'; b.setAttribute('aria-pressed', String(!save.muted));
  $('#hero-tank').src = heroUrl(save.color);
}
document.addEventListener('click', e => {
  const b = e.target.closest('[data-go]');
  if (b) { sfx.click(); go(b.dataset.go); }
});
$('#btn-back').onclick = () => { sfx.click(); go('home'); };
$('#btn-sound').onclick = () => { save.muted = !save.muted; sfx.muted = save.muted; persist(); refreshTop(); sfx.click(); };

/* ---------- Campagne ---------- */
function renderCampaign() {
  const box = $('#campaign-worlds'); box.innerHTML = '';
  WORLD_ORDER.forEach(id => {
    const w = WORLDS[id], open = worldUnlocked(id);
    const card = el('div', 'world' + (open ? '' : ' locked'), '<h3>' + w.name + '</h3><p>' + (open ? w.tagline : 'Bats le chef du bureau pour ouvrir ce monde.') + '</p>');
    const grid = el('div', 'stages');
    w.stages.forEach((st, i) => {
      const b = el('button', 'stage-btn' + (st.boss ? ' boss' : ''), '<b>' + st.name + '</b><small>' + (st.boss ? 'Chef · ' : '') + AI_NAMES[st.ai] + ' · ' + st.hp + ' PV</small><br>' + starRow(save.stars[id + '-' + i] || 0));
      b.disabled = !stageUnlocked(id, i);
      b.onclick = () => startCampaign(id, i);
      grid.appendChild(b);
    });
    card.appendChild(grid); box.appendChild(card);
  });
}

/* ---------- Partie rapide et duel ---------- */
const quick = { world: 'bureau', level: 0 }, duel = { world: 'bureau' };
function renderPicks(sel, state) {
  const box = $(sel); box.innerHTML = '';
  if (!worldUnlocked(state.world)) state.world = 'bureau';
  WORLD_ORDER.forEach(id => {
    const w = WORLDS[id], open = worldUnlocked(id) || state === duel;
    const b = el('button', 'pick' + (state.world === id ? ' on' : ''), '<b>' + w.name + '</b>' + (open ? w.tagline : 'À débloquer dans la campagne.'));
    b.disabled = !open;
    b.onclick = () => { state.world = id; sfx.click(); renderPicks(sel, state); };
    box.appendChild(b);
  });
}
$$('#quick-level button').forEach(b => {
  b.onclick = () => { quick.level = +b.dataset.v; $$('#quick-level button').forEach(x => x.classList.toggle('on', x === b)); sfx.click(); };
});
$('#quick-play').onclick = () => startQuick();
$('#duel-play').onclick = () => startDuel();

/* ---------- Garage ---------- */
function renderGarage() {
  const wl = $('#shop-weapons'); wl.innerHTML = '';
  WEAPONS.forEach(w => {
    const li = el('li', 'item', '<img src="' + projImg[w.id] + '" alt=""><div><b>' + w.name + '</b><small>' + w.desc + ' ' + (w.ammo === Infinity ? '' : w.ammo + ' par partie.') + '</small></div>');
    if (save.owned.includes(w.id)) li.appendChild(el('span', 'owned', 'Acquise'));
    else {
      const b = el('button', 'btn yellow', 'Acheter · ' + w.price);
      b.disabled = save.coins < w.price;
      b.onclick = () => { save.coins -= w.price; save.owned.push(w.id); persist(); sfx.coin(); renderGarage(); refreshTop(); };
      li.appendChild(b);
    }
    wl.appendChild(li);
  });
  const ul = $('#shop-upgrades'); ul.innerHTML = '';
  UPGRADES.forEach(u => {
    const lvl = save.up[u.id], max = u.prices.length;
    const pips = '<span class="pips">' + u.prices.map((_, i) => '<i class="' + (i < lvl ? 'on' : '') + '"></i>').join('') + '</span>';
    const li = el('li', 'item', '<span class="up-ico">' + u.name[0] + '</span><div><b>' + u.name + pips + '</b><small>' + u.desc + '</small></div>');
    if (lvl >= max) li.appendChild(el('span', 'owned', 'Au maximum'));
    else {
      const price = u.prices[lvl], b = el('button', 'btn yellow', 'Améliorer · ' + price);
      b.disabled = save.coins < price;
      b.onclick = () => { save.coins -= price; save.up[u.id]++; persist(); sfx.coin(); renderGarage(); refreshTop(); };
      li.appendChild(b);
    }
    ul.appendChild(li);
  });
  const cl = $('#shop-colors'); cl.innerHTML = '';
  COLORS.forEach(c => {
    const b = el('button', save.color === c ? 'on' : ''); b.style.background = c; b.setAttribute('aria-label', 'Couleur ' + c);
    b.onclick = () => { save.color = c; persist(); sfx.click(); renderGarage(); refreshTop(); };
    cl.appendChild(b);
  });
}

/* ---------- Lancement d'une partie ---------- */
let game = null, scene = null, match = null;
function me() { const s = playerStats(); return { name: 'Toi', color: save.color, ai: null, hp: s.hp, dmgMul: s.dmgMul, fuel: s.fuel, weapons: save.owned.slice() }; }
const otherColor = c => (c === '#EF4B3F' ? '#4F8DF5' : '#EF4B3F');

function startCampaign(world, i) {
  const st = WORLDS[world].stages[i];
  launch({ kind: 'campaign', world, stage: i, level: st.ai,
    players: [me(), { name: st.name, color: st.color, ai: st.ai, hp: st.hp, weapons: st.weapons, scale: st.boss ? 1.3 : 1 }] });
}
function startQuick() {
  const pool = [['bille', 'flechette'], ['bille', 'flechette', 'ballon', 'petard'], WEAPONS.map(w => w.id)][quick.level];
  launch({ kind: 'quick', world: quick.world, level: quick.level,
    players: [me(), { name: 'Ordi ' + AI_NAMES[quick.level].toLowerCase(), color: otherColor(save.color), ai: quick.level, hp: 100, weapons: pool }] });
}
function startDuel() {
  const all = WEAPONS.map(w => w.id);
  launch({ kind: 'duel', world: duel.world,
    players: [{ name: 'Joueur 1', color: save.color, ai: null, hp: 100, weapons: all }, { name: 'Joueur 2', color: otherColor(save.color), ai: null, hp: 100, weapons: all }] });
}

function launch(m) {
  sfx.click();
  match = m;
  $('#menus').hidden = true; $('#stage').hidden = false; $('#result').hidden = true; $('#pause').hidden = true;
  const el2 = document.documentElement;
  if (matchMedia('(pointer: coarse)').matches && el2.requestFullscreen && !document.fullscreenElement) {
    el2.requestFullscreen().then(() => screen.orientation && screen.orientation.lock && screen.orientation.lock('landscape').catch(() => {})).catch(() => {});
  }
  const cfg = { world: m.world, players: m.players, onHud: updateHud, onEnd: endMatch };
  const begin = () => {
    if (!game) {
      game = new Phaser.Game({
        type: Phaser.AUTO, parent: 'game', width: W, height: H, backgroundColor: '#171C3A',
        scale: { mode: Phaser.Scale.FIT, autoCenter: Phaser.Scale.NO_CENTER },
        input: { activePointers: 2 }, render: { antialias: true }, scene: []
      });
      game.scene.add('battle', BattleScene, true, cfg);
    } else {
      game.scale.refresh();
      game.scene.stop('battle'); game.scene.start('battle', cfg);
    }
    scene = () => game.scene.getScene('battle');
  };
  (document.fonts && document.fonts.load ? document.fonts.load('38px "Titan One"').catch(() => {}) : Promise.resolve()).then(begin);
}

function backToMenu() {
  if (game) game.scene.stop('battle');
  $('#stage').hidden = true; $('#menus').hidden = false;
  go(match && match.kind === 'campaign' ? 'campaign' : 'home');
}

/* ---------- HUD ---------- */
let lastWeapons = '';
function updateHud(s) {
  s.tanks.forEach((t, i) => {
    const box = $('#pl' + i);
    box.classList.toggle('active', s.turn === i && s.state !== 'over');
    box.querySelector('.pl-name').textContent = t.name;
    box.querySelector('.pl-hp').textContent = t.hp;
    const bar = box.querySelector('.hp i'), k = t.hp / t.maxHp;
    bar.style.width = (k * 100) + '%'; bar.style.background = k > 0.5 ? 'var(--mint)' : k > 0.25 ? 'var(--yellow)' : 'var(--red)';
  });
  const k = s.wind / 1, f = $('#wind-fill');
  f.style.width = Math.abs(k) * 50 + '%'; f.style.left = k < 0 ? (50 - Math.abs(k) * 50) + '%' : '50%';
  const tm = $('#timer'); tm.textContent = s.human ? s.timeLeft : ''; tm.classList.toggle('low', s.timeLeft <= 8);
  $('#banner').textContent = s.message || '';
  $('#controls').classList.toggle('off', !s.human);
  $('#fuel-fill').style.width = (s.fuel * 100) + '%';
  const sig = s.turn + '|' + s.weapon + '|' + s.weapons.map(w => w.id + w.ammo).join(',');
  if (sig !== lastWeapons) {
    lastWeapons = sig;
    const box = $('#weapons'); box.innerHTML = '';
    s.weapons.forEach(w => {
      const def = weaponById(w.id);
      const b = el('button', 'wp' + (s.weapon === w.id ? ' on' : ''), '<img src="' + projImg[w.id] + '" alt="' + def.name + '">' + (w.ammo === Infinity ? '' : '<span>' + w.ammo + '</span>'));
      b.disabled = w.ammo <= 0; b.title = def.name;
      b.onclick = () => scene().selectWeapon(w.id);
      box.appendChild(b);
    });
  }
}
function hold(btn, dir) {
  const on = e => { e.preventDefault(); if (scene) scene().setMove(dir); }, off = () => { if (scene) scene().setMove(0); };
  btn.addEventListener('pointerdown', on); ['pointerup', 'pointerleave', 'pointercancel'].forEach(ev => btn.addEventListener(ev, off));
}
hold($('#mv-l'), -1); hold($('#mv-r'), 1);
$('#btn-fire').onclick = () => scene().fire();
$('#btn-pause').onclick = () => { sfx.click(); game.scene.pause('battle'); $('#pause').hidden = false; };
$('#resume').onclick = () => { sfx.click(); $('#pause').hidden = true; game.scene.resume('battle'); };
$('#quit').onclick = () => { sfx.click(); backToMenu(); };

/* ---------- Fin de partie ---------- */
function endMatch(r) {
  const m = match, won = r.winner === 0, p = r.tanks[0];
  let title, text, gain = 0, stars = 0, next = 'Rejouer', nextFn = () => launch(m);
  if (m.kind === 'duel') {
    title = r.winner < 0 ? 'Égalité' : r.tanks[r.winner].name + ' gagne';
    text = 'Belle bataille. On remet ça ?';
  } else {
    if (r.winner < 0) { title = 'Égalité'; text = 'Les deux tanks ont sauté en même temps.'; }
    else if (won) { title = 'Victoire'; text = 'Tu as battu ' + r.tanks[1].name + '.'; }
    else { title = 'Perdu'; text = r.tanks[1].name + ' a gagné cette fois. Retente ta chance.'; }
    gain = (won ? [25, 40, 60][m.level] : 8) + Math.floor(p.dealt / 10);
    if (won && m.kind === 'campaign') {
      const k = p.hp / p.maxHp, key = m.world + '-' + m.stage;
      stars = k > 0.66 ? 3 : k > 0.33 ? 2 : 1;
      if (!save.stars[key]) gain += 50;
      save.stars[key] = Math.max(save.stars[key] || 0, stars);
      const stages = WORLDS[m.world].stages;
      if (m.stage + 1 < stages.length) { next = 'Niveau suivant'; nextFn = () => startCampaign(m.world, m.stage + 1); }
      else { const wi = WORLD_ORDER.indexOf(m.world); if (wi + 1 < WORLD_ORDER.length) { next = 'Monde suivant'; nextFn = () => startCampaign(WORLD_ORDER[wi + 1], 0); text += ' Un nouveau monde s’ouvre.'; } }
    }
    save.coins += gain; persist();
  }
  if (m.kind === 'duel' || won) sfx.win(); else sfx.lose();
  $('#res-title').textContent = title; $('#res-text').textContent = text;
  $('#res-stars').innerHTML = stars ? [1, 2, 3].map(i => '<span class="' + (i <= stars ? 'on' : '') + '">★</span>').join('') : '';
  $('#res-stars').hidden = !stars;
  $('#res-gain').textContent = gain ? '+' + gain + ' pièces' : ''; $('#res-gain').hidden = !gain;
  $('#res-next').textContent = next; $('#res-next').onclick = nextFn;
  $('#result').hidden = false;
}
$('#res-menu').onclick = () => { sfx.click(); backToMenu(); };

// Petit accès pour les tests automatiques.
window.__tp = { get scene() { return scene && scene(); }, save, go, launch: { startCampaign, startQuick, startDuel } };

go('home');
