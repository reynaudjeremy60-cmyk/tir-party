// Menus, équipe, boutique, HUD et lancement des parties.
/* global Phaser */
import { W, H, WEAPONS, UPGRADES, COLORS, TOYS, TEAM_SIZE, WORLDS, WORLD_ORDER, MAP_ORDER, AI_NAMES, save, loadSave, persist, playerStats, worldUnlocked, stageUnlocked, weaponById, toyById } from './data.js?v=16';
import { BattleScene } from './battle.js?v=16';
import { toyUrl, projUrl } from './art.js?v=16';
import { sfx } from './sfx.js?v=16';
import { joinRoom, newCode } from './net.js?v=16';

const $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
const el = (tag, cls, html) => { const e = document.createElement(tag); if (cls) e.className = cls; if (html != null) e.innerHTML = html; return e; };
const starRow = n => '<span class="star-row">' + [1, 2, 3].map(i => '<span class="' + (i <= n ? 'on' : '') + '">★</span>').join('') + '</span>';
const ALL = WEAPONS.map(w => w.id);
const otherColor = c => (c === '#EF4B3F' ? '#4F8DF5' : '#EF4B3F');
const shuffle = a => { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };

loadSave();
save.team = save.team.filter(id => save.toys.includes(id)).slice(0, TEAM_SIZE);
for (const t of TOYS) { if (save.team.length >= TEAM_SIZE) break; if (save.toys.includes(t.id) && !save.team.includes(t.id)) save.team.push(t.id); }
sfx.muted = save.muted;
sfx.setMusic(save.music !== false); sfx.music('menu');

/* ---------- Navigation ---------- */
let current = 'home';
function go(name) {
  current = name;
  $$('.screen').forEach(s => { s.hidden = s.id !== 's-' + name; });
  $('#btn-back').hidden = name === 'home';
  if (name === 'campaign') renderCampaign();
  if (name === 'garage') renderGarage();
  if (name === 'team') renderTeam();
  if (name === 'quick') renderPicks('#quick-worlds', quick);
  if (name === 'duel') renderPicks('#duel-worlds', duel);
  if (name === 'online') openOnline();
  refreshTop();
}
function refreshTop() {
  $('#coins').textContent = save.coins;
  const b = $('#btn-sound'); b.textContent = save.muted ? 'Son coupé' : 'Son activé'; b.setAttribute('aria-pressed', String(!save.muted));
  $$('.js-music').forEach(m => { m.textContent = save.music !== false ? 'Musique activée' : 'Musique coupée'; m.setAttribute('aria-pressed', String(save.music !== false)); });
  const order = [save.team[1], save.team[0], save.team[2]].filter(Boolean);
  $('#hero-team').innerHTML = order.map(id => '<img src="' + toyUrl(id) + '" alt="">').join('');
}
document.addEventListener('click', e => {
  const b = e.target.closest('[data-go]');
  if (b) { sfx.click(); go(b.dataset.go); }
});
$('#btn-back').onclick = () => { sfx.click(); leaveRoom(); go('home'); };
$('#btn-sound').onclick = () => { save.muted = !save.muted; sfx.muted = save.muted; persist(); refreshTop(); sfx.click(); };

$$('.js-music').forEach(m => { m.onclick = () => { save.music = save.music === false; sfx.setMusic(save.music); persist(); refreshTop(); sfx.click(); }; });

/* ---------- Campagne ---------- */
function renderCampaign() {
  const box = $('#campaign-worlds'); box.innerHTML = '';
  WORLD_ORDER.forEach(id => {
    const w = WORLDS[id], open = worldUnlocked(id);
    const card = el('div', 'world' + (open ? '' : ' locked'), '<h3>' + (w.chapter || w.name) + '</h3><p>' + (open ? w.story : 'Bats le chef du chapitre précédent pour ouvrir celui-ci.') + '</p>');
    const grid = el('div', 'stages');
    w.stages.forEach((st, i) => {
      const b = el('button', 'stage-btn' + (st.boss ? ' boss' : ''), '<b>' + st.name + '</b><small>' + (st.boss ? 'Chef · ' : '') + AI_NAMES[st.ai] + ' · ' + st.toys.length + ' jouets · ' + st.par + ' tours</small><br>' + starRow(save.stars[id + '-' + i] || 0));
      b.disabled = !stageUnlocked(id, i);
      b.onclick = () => startCampaign(id, i);
      grid.appendChild(b);
    });
    card.appendChild(grid); box.appendChild(card);
  });
}

/* ---------- Partie rapide et duel ---------- */
const quick = { world: 'chambre', level: 0 }, duel = { world: 'chambre' }, online = { world: 'chambre' };
function renderPicks(sel, state) {
  const box = $(sel); box.innerHTML = '';
  MAP_ORDER.forEach(id => {
    const w = WORLDS[id];
    const b = el('button', 'pick' + (state.world === id ? ' on' : ''), '<img src="assets/' + (w.w ? 'thumb-' : 'menu-') + id + '.jpg" alt="" loading="lazy"><b>' + w.name + '</b><span>' + w.tagline + '</span>');
    b.onclick = () => { state.world = id; sfx.click(); renderPicks(sel, state); };
    box.appendChild(b);
  });
}
$$('#quick-level button').forEach(b => {
  b.onclick = () => { quick.level = +b.dataset.v; $$('#quick-level button').forEach(x => x.classList.toggle('on', x === b)); sfx.click(); };
});
function syncSizes() { $$('.size-seg button').forEach(b => b.classList.toggle('on', +b.dataset.v === save.size)); }
$$('.size-seg button').forEach(b => { b.onclick = () => { save.size = +b.dataset.v; persist(); syncSizes(); sfx.click(); }; });
if (![2, 3, 4].includes(save.size)) save.size = 3;
syncSizes();
$('#quick-play').onclick = () => startQuick();
$('#duel-play').onclick = () => startDuel();

/* ---------- Mon équipe ---------- */
function renderTeam() {
  const slots = $('#team-slots'); slots.innerHTML = ''; slots.style.setProperty('--team', save.color);
  for (let i = 0; i < TEAM_SIZE; i++) {
    const id = save.team[i], b = el('button', '', id ? '<img src="' + toyUrl(id) + '" alt="' + toyById(id).name + '">' : '');
    b.onclick = () => { if (id && save.team.length > 1) { save.team.splice(i, 1); persist(); sfx.click(); renderTeam(); refreshTop(); } };
    slots.appendChild(b);
  }
  const box = $('#toybox'); box.innerHTML = '';
  TOYS.forEach(t => {
    const owned = save.toys.includes(t.id), inTeam = save.team.includes(t.id), poor = !owned && save.coins < t.price;
    const b = el('button', 'toy' + (inTeam ? ' in' : '') + (owned ? '' : ' locked') + (poor ? ' poor' : ''), '<img src="' + toyUrl(t.id) + '" alt="" loading="lazy">' + t.name + (t.hp > 1 ? '<small>Costaud</small>' : t.hp < 1 ? '<small>Petit, dur à toucher</small>' : '') + (owned ? '' : '<span class="price"><i class="coin"></i>' + t.price + '</span>'));
    b.onclick = () => {
      if (!owned) { if (poor) return; save.coins -= t.price; save.toys.push(t.id); sfx.coin(); }
      else if (inTeam) { if (save.team.length <= 1) return; save.team = save.team.filter(x => x !== t.id); sfx.click(); }
      else { if (save.team.length >= TEAM_SIZE) save.team.shift(); save.team.push(t.id); sfx.click(); }
      persist(); renderTeam(); refreshTop();
    };
    box.appendChild(b);
  });
  const cl = $('#shop-colors'); cl.innerHTML = '';
  COLORS.forEach(c => {
    const b = el('button', save.color === c ? 'on' : ''); b.style.backgroundColor = c; b.setAttribute('aria-label', 'Couleur ' + c);
    b.onclick = () => { save.color = c; persist(); sfx.click(); renderTeam(); };
    cl.appendChild(b);
  });
}

/* ---------- Armes et améliorations ---------- */
function renderGarage() {
  const wl = $('#shop-weapons'); wl.innerHTML = '';
  WEAPONS.forEach(w => {
    const li = el('li', 'item', '<img src="' + projUrl(w.id) + '" alt=""><div><b>' + w.name + '</b><small>' + w.desc + ' ' + (w.ammo === Infinity ? '' : w.ammo + ' par partie.') + '</small></div>');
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
}

/* ---------- Plein écran ---------- */
// Le jeu occupe toute la largeur de l'écran : la zone visible s'élargit sur les téléphones allongés.
const gameWidth = () => Math.max(960, Math.min(1800, Math.round(H * window.innerWidth / Math.max(1, window.innerHeight))));
const fsEl = () => document.fullscreenElement || document.webkitFullscreenElement;
const canFs = () => { const r = document.documentElement; return !!(r.requestFullscreen || r.webkitRequestFullscreen); };
const standalone = () => matchMedia('(display-mode: fullscreen), (display-mode: standalone)').matches || window.navigator.standalone === true;
function goFullscreen() {
  const r = document.documentElement, req = r.requestFullscreen || r.webkitRequestFullscreen;
  if (!req || fsEl() || standalone()) return;
  try {
    const p = req.call(r, { navigationUI: 'hide' });
    if (p && p.then) p.then(() => { const o = window.screen.orientation; if (o && o.lock) o.lock('landscape').catch(() => {}); }).catch(() => {});
  } catch (e) { /* refusé par le navigateur */ }
}
function refreshFs() { $('#btn-full').hidden = !canFs() || !!fsEl() || standalone(); }
$('#btn-full').onclick = () => { sfx.click(); goFullscreen(); };
['fullscreenchange', 'webkitfullscreenchange'].forEach(ev => document.addEventListener(ev, refreshFs));
addEventListener('resize', () => { if (game && !$('#stage').hidden) game.scale.setGameSize(gameWidth(), H); });
refreshFs();
// iPhone : Safari n'autorise pas le plein écran, sauf si le jeu est lancé depuis l'écran d'accueil
if (/iPhone|iPod/.test(navigator.userAgent) && !standalone() && !save.iosTip) $('#ios-tip').hidden = false;
$('#ios-ok').onclick = () => { $('#ios-tip').hidden = true; save.iosTip = true; persist(); };

/* ---------- Lancement d'une partie ---------- */
let game = null, scene = null, match = null;
const squad = (ids, hp) => ids.map(id => ({ id, hp: Math.round(hp * toyById(id).hp) }));
function me(n) { const s = playerStats(); return { name: 'Ton équipe', color: save.color, ai: null, dmgMul: s.dmgMul, fuel: s.fuel, weapons: save.owned.slice(), toys: squad(save.team.slice(0, n), s.hp) }; }
const randomToys = (n, avoid = []) => shuffle(TOYS.map(t => t.id).filter(id => !avoid.includes(id))).slice(0, n);

function startCampaign(world, i) {
  const st = WORLDS[world].stages[i];
  const toys = st.toys.map((id, k) => (st.boss && k === 0 ? { id, hp: st.bossHp, scale: 1.4, name: st.name } : { id, hp: st.hp }));
  launch({ kind: 'campaign', world: WORLDS[world].map || world, chapter: world, stage: i, level: st.ai, teams: [me(3), { name: st.name, color: otherColor(save.color), ai: st.ai, weapons: st.weapons, toys }] });
}
function startQuick() {
  const pool = [['bille', 'flechette'], ['bille', 'flechette', 'ballon', 'petard', 'fusee', 'teleport'], ALL.filter(id => id !== 'marteau')][quick.level];
  launch({ kind: 'quick', world: quick.world, level: quick.level,
    teams: [me(save.size), { name: 'Ordi ' + AI_NAMES[quick.level].toLowerCase(), color: otherColor(save.color), ai: quick.level, weapons: pool, toys: squad(randomToys(save.size, save.team), 100) }] });
}
function startDuel() {
  launch({ kind: 'duel', world: duel.world,
    teams: [{ name: 'Joueur 1', color: save.color, ai: null, weapons: ALL, toys: squad(save.team.slice(0, save.size), 100) },
      { name: 'Joueur 2', color: otherColor(save.color), ai: null, weapons: ALL, toys: squad(randomToys(save.size, save.team), 100) }] });
}

function launch(m) {
  sfx.click(); sfx.music('battle');
  match = m;
  $('#menus').hidden = true; $('#stage').hidden = false; $('#result').hidden = true; $('#pause').hidden = true; $('#picker').hidden = true;
  if (matchMedia('(pointer: coarse)').matches) goFullscreen();
  const cfg = { world: m.world, teams: m.teams, onHud: updateHud, onEnd: endMatch, seed: m.seed, net: m.net, allWeapons: ALL, onCheer: showCheer };
  const begin = () => {
    if (!game) {
      game = new Phaser.Game({
        type: Phaser.AUTO, parent: 'game', width: gameWidth(), height: H, backgroundColor: '#171C3A',
        scale: { mode: Phaser.Scale.FIT, autoCenter: Phaser.Scale.NO_CENTER },
        input: { activePointers: 2 }, render: { antialias: true }, scene: []
      });
      game.scene.add('battle', BattleScene, true, cfg);
    } else {
      game.scale.setGameSize(gameWidth(), H); game.scale.refresh();
      game.scene.stop('battle'); game.scene.start('battle', cfg);
    }
    scene = () => game.scene.getScene('battle');
  };
  (document.fonts && document.fonts.load ? document.fonts.load('38px "Titan One"').catch(() => {}) : Promise.resolve()).then(begin);
}

function backToMenu() {
  sfx.music('menu');
  if (game) game.scene.stop('battle');
  leaveRoom();
  $('#stage').hidden = true; $('#menus').hidden = false;
  go(match && match.kind === 'campaign' ? 'campaign' : 'home');
}

/* ---------- HUD ---------- */
let lastWeapons = '', hud = null;
function updateHud(s) {
  hud = s;
  s.teams.forEach((t, i) => {
    const box = $('#pl' + i);
    box.classList.toggle('active', s.turn === i && s.state !== 'over');
    box.style.setProperty('--tc', t.color);
    box.querySelector('.pl-name').textContent = t.name;
    box.querySelector('.pl-hp').innerHTML = Array.from({ length: t.count }, (_, k) => '<i class="' + (k < t.alive ? '' : 'out') + '"></i>').join('');
    const bar = box.querySelector('.hp i');
    bar.style.width = (t.hp / t.maxHp * 100) + '%'; bar.style.backgroundColor = t.color;
  });
  const k = s.wind, f = $('#wind-fill');
  f.style.width = Math.abs(k) * 50 + '%'; f.style.left = k < 0 ? (50 - Math.abs(k) * 50) + '%' : '50%';
  const tm = $('#timer'); tm.textContent = s.human ? s.timeLeft : ''; tm.classList.toggle('low', s.timeLeft <= 8);
  $('#banner').textContent = s.message || '';
  $('#controls').classList.toggle('off', !s.human);
  if (!s.human) $('#picker').hidden = true;
  $('#fuel-fill').style.width = (s.fuel * 100) + '%';
  $('#btn-fire').textContent = s.charging ? 'Relâche !' : 'Tirer'; $('#btn-fire').classList.toggle('hot', !!s.charging);
  $('#btn-map').hidden = !s.big || s.state === 'place'; $('#btn-map').textContent = s.view === 'map' ? 'Zoom' : 'Carte';
  const sig = s.turn + '|' + s.weapon + '|' + s.weapons.map(w => w.id + w.ammo).join(',');
  if (sig !== lastWeapons && s.weapon) {
    lastWeapons = sig;
    const def = weaponById(s.weapon), slot = s.weapons.find(w => w.id === s.weapon);
    $('#wp-img').src = projUrl(s.weapon); $('#wp-name').textContent = def.name;
    $('#wp-ammo').textContent = (slot && slot.ammo !== Infinity ? 'Reste ' + slot.ammo + ' · ' : '') + 'changer d’arme';
    if (!$('#picker').hidden) renderPicker();
  }
}
function renderPicker() {
  const box = $('#wgrid'); box.innerHTML = '';
  if (!hud) return;
  WEAPONS.forEach(def => {
    const w = hud.weapons.find(x => x.id === def.id);
    const b = el('button', 'wcard' + (hud.weapon === def.id ? ' on' : '') + (w ? '' : ' locked'), '<img src="' + projUrl(def.id) + '" alt="">' + def.name + (w ? '<span class="n">' + (w.ammo === Infinity ? '∞' : w.ammo) + '</span>' : '<span class="n lock">à gagner</span>'));
    b.disabled = !w || w.ammo <= 0; b.title = def.desc;
    b.onclick = () => { scene().selectWeapon(def.id); $('#picker').hidden = true; };
    box.appendChild(b);
  });
}
$('#wp-btn').onclick = () => { sfx.click(); renderPicker(); $('#picker').hidden = false; };
$('#picker').onclick = e => { if (e.target.id === 'picker') $('#picker').hidden = true; };
function showCheer(text) {
  const c = $('#cheer'); c.textContent = text; c.classList.remove('go'); void c.offsetWidth; c.classList.add('go');
}
function hold(btn, dir) {
  const on = e => { e.preventDefault(); if (scene) scene().setMove(dir); }, off = () => { if (scene) scene().setMove(0); };
  btn.addEventListener('pointerdown', on); ['pointerup', 'pointerleave', 'pointercancel'].forEach(ev => btn.addEventListener(ev, off));
}
hold($('#mv-l'), -1); hold($('#mv-r'), 1);
{
  const fb = $('#btn-fire');
  fb.addEventListener('pointerdown', e => { e.preventDefault(); scene().chargeStart(); });
  ['pointerup', 'pointerleave', 'pointercancel'].forEach(ev => fb.addEventListener(ev, () => scene() && scene().chargeRelease()));
}
$('#jump').onclick = () => scene().jump();
$('#btn-map').onclick = () => scene().toggleView();
$('#btn-pause').onclick = () => { sfx.click(); if (match.kind !== 'online') game.scene.pause('battle'); $('#resume').textContent = match.kind === 'online' ? 'Continuer' : 'Reprendre'; $('#pause').hidden = false; };
$('#resume').onclick = () => { sfx.click(); $('#pause').hidden = true; game.scene.resume('battle'); };
$('#quit').onclick = () => { sfx.click(); if (room) room.net.send('bye', {}); backToMenu(); };

/* ---------- Fin de partie ---------- */
function endMatch(r) {
  sfx.music(null);
  const m = match, won = r.winner === 0, mine = r.teams[0];
  let title, text, gain = 0, stars = 0, prize = null, goals = null, next = 'Rejouer', nextFn = () => launch(m);
  if (m.kind === 'online') {
    const ok = r.winner === room.me;
    title = r.winner < 0 ? 'Égalité' : ok ? 'Victoire' : 'Perdu';
    text = r.winner < 0 ? 'Tous les jouets sont tombés en même temps.' : ok ? 'Tu as battu ' + r.teams[1 - room.me].name + '.' : r.teams[r.winner].name + ' gagne cette manche.';
    gain = ok ? 20 : 5; save.coins += gain; persist();
    next = 'Revanche';
    nextFn = () => { sfx.click(); if (room.host) startRound(); else { room.net.send('rematch', {}); $('#res-next').textContent = 'En attente…'; $('#res-next').disabled = true; } };
  } else if (m.kind === 'duel') {
    title = r.winner < 0 ? 'Égalité' : r.teams[r.winner].name + ' gagne';
    text = 'Belle bataille. On remet ça ?';
  } else {
    if (r.winner < 0) { title = 'Égalité'; text = 'Tous les jouets sont tombés en même temps.'; }
    else if (won) { title = 'Victoire'; text = 'Tu as battu ' + r.teams[1].name + '.'; }
    else { title = 'Perdu'; text = r.teams[1].name + ' a gagné cette fois. Retente ta chance.'; }
    gain = (won ? [25, 40, 60][m.level] : 8) + Math.floor(mine.dealt / 10);
    if (won && m.kind === 'campaign') {
      const k = mine.units.reduce((s, u) => s + (u.alive ? u.hp : 0), 0) / mine.units.reduce((s, u) => s + u.maxHp, 0), key = m.chapter + '-' + m.stage;
      const stg = WORLDS[m.chapter].stages[m.stage], fast = mine.turns <= stg.par, intact = mine.units.every(u => u.alive);
      stars = 1 + (fast ? 1 : 0) + (intact ? 1 : 0); goals = [['Victoire', true], ['En ' + stg.par + ' tours ou moins (' + mine.turns + ')', fast], ['Aucun jouet perdu', intact]];
      gain += 15 * (stars - 1);
      if (!save.stars[key]) gain += 50;
      save.stars[key] = Math.max(save.stars[key] || 0, stars);
      const stages = WORLDS[m.chapter].stages;
      if (m.stage + 1 < stages.length) { next = 'Niveau suivant'; nextFn = () => startCampaign(m.chapter, m.stage + 1); }
      else { const wi = WORLD_ORDER.indexOf(m.chapter); if (wi + 1 < WORLD_ORDER.length) { next = 'Monde suivant'; nextFn = () => startCampaign(WORLD_ORDER[wi + 1], 0); text += ' Un nouveau chapitre s’ouvre.'; } }
    }
    // une arme à gagner : toujours en campagne, de temps en temps en partie rapide
    const locked = WEAPONS.filter(w => !save.owned.includes(w.id)).sort((a, b) => a.price - b.price);
    if (won && locked.length && (m.kind === 'campaign' || Math.random() < 0.4)) {
      prize = locked[Math.floor(Math.random() * Math.min(3, locked.length))];
      save.owned.push(prize.id);
    }
    save.coins += gain; persist();
  }
  if (m.kind === 'duel' || (m.kind === 'online' ? r.winner === room.me : won)) sfx.win(); else sfx.lose();
  $('#res-title').textContent = title; $('#res-text').textContent = text;
  $('#res-stars').innerHTML = stars ? [1, 2, 3].map(i => '<span class="' + (i <= stars ? 'on' : '') + '">★</span>').join('') : '';
  $('#res-stars').hidden = !stars;
  $('#res-goals').hidden = !goals; if (goals) $('#res-goals').innerHTML = goals.map(g => '<li class="' + (g[1] ? 'ok' : 'ko') + '">' + g[0] + '</li>').join('');
  $('#res-gain').textContent = gain ? '+' + gain + ' pièces' : ''; $('#res-gain').hidden = !gain;
  $('#res-prize').hidden = !prize; if (prize) $('#res-prize').innerHTML = '<img src="' + projUrl(prize.id) + '" alt=""><span>Arme gagnée<b>' + prize.name + '</b></span>';
  $('#res-next').textContent = next; $('#res-next').onclick = nextFn; $('#res-next').disabled = false; $('#res-next').hidden = false;
  $('#picker').hidden = true; $('#result').hidden = false;
}
$('#res-menu').onclick = () => { sfx.click(); if (room) room.net.send('bye', {}); backToMenu(); };

/* ---------- En ligne ---------- */
let room = null;
function leaveRoom() { if (room) { clearInterval(room.helloTimer); room.net.close(); room = null; } }
function openOnline() {
  leaveRoom();
  $('#online-setup').hidden = false; $('#online-wait').hidden = true;
  $('#on-name').value = save.name || '';
  renderPicks('#online-worlds', online);
}
function myName() { const n = ($('#on-name').value || '').trim().slice(0, 12); save.name = n; persist(); return n; }
function waitScreen(text, code, note) {
  $('#online-setup').hidden = true; $('#online-wait').hidden = false;
  $('#wait-text').textContent = text; $('#wait-code').textContent = code || ''; $('#wait-note').textContent = note || '';
}
async function enterRoom(code, host) {
  const name = myName() || (host ? 'Joueur 1' : 'Joueur 2');
  waitScreen('Connexion…', '', '');
  let net;
  try { net = await joinRoom(code); }
  catch (e) { waitScreen('Connexion impossible', '', 'Vérifie ta connexion Internet, puis réessaie.'); return; }
  if (current !== 'online') { net.close(); return; }
  room = { net, code, host, me: host ? 0 : 1, name, color: save.color, toys: save.team.slice(), world: online.world, started: false, peer: null };
  net.onMessage = onRoomMessage;
  net.onPeers = n => { if (room && n < 2 && room.started) opponentLeft(); };
  if (host) waitScreen('Donne ce code à ton adversaire', code, 'La partie démarre dès qu’il a rejoint.');
  else {
    waitScreen('Recherche de la partie ' + code + '…', '', 'Si rien ne se passe, vérifie le code avec l’autre joueur.');
    const hello = () => { if (room && !room.started) room.net.send('hello', { name: room.name, color: room.color, toys: room.toys }); };
    hello(); room.helloTimer = setInterval(hello, 1500);
  }
}
function onRoomMessage(type, d) {
  if (!room) return;
  if (type === 'hello' && room.host) {
    if (room.started) return;
    const toys = (d.toys || []).filter(id => toyById(id)).slice(0, TEAM_SIZE);
    room.peer = { name: d.name || 'Joueur 2', color: d.color === room.color ? otherColor(room.color) : d.color, toys: toys.length >= 2 ? toys : ['trex', 'poupee', 'soldatvert', 'vache'] };
    startRound();
  } else if (type === 'start' && !room.host) {
    clearInterval(room.helloTimer); room.started = true;
    launchOnline(d);
  } else if (type === 'rematch' && room.host) startRound();
  else if (type === 'bye') opponentLeft();
  else if (room.net.handler) room.net.handler(type, d);
}
function startRound() {
  if (!room || !room.host || !room.peer) return;
  room.started = true;
  const n = Math.min(save.size, room.peer.toys.length, room.toys.length);
  const d = { world: room.world, seed: Math.floor(Math.random() * 2147483647), teams: [{ name: room.name, color: room.color, toys: room.toys.slice(0, n) }, Object.assign({}, room.peer, { toys: room.peer.toys.slice(0, n) })] };
  room.net.send('start', d);
  launchOnline(d);
}
function launchOnline(d) {
  room.net.handler = null;
  launch({ kind: 'online', world: d.world, seed: d.seed, net: room.net,
    teams: d.teams.map((t, i) => ({ name: t.name, color: t.color, ai: null, weapons: ALL, toys: squad(t.toys, 100), remote: i !== room.me })) });
}
function opponentLeft() {
  if (!room || !room.started) return;
  room.started = false;
  if (game) game.scene.stop('battle');
  $('#res-title').textContent = 'Partie interrompue'; $('#res-text').textContent = 'Ton adversaire a quitté la partie.';
  $('#res-stars').hidden = true; $('#res-gain').hidden = true; $('#res-prize').hidden = true; $('#res-goals').hidden = true; $('#res-next').hidden = true; $('#pause').hidden = true; $('#picker').hidden = true;
  $('#result').hidden = false;
}
$('#on-create').onclick = () => { sfx.click(); enterRoom(newCode(), true); };
$('#on-join').onclick = () => {
  const code = ($('#on-code').value || '').trim().toUpperCase();
  if (code.length !== 4) { $('#on-code').focus(); return; }
  sfx.click(); enterRoom(code, false);
};
$('#on-cancel').onclick = () => { sfx.click(); openOnline(); };
addEventListener('pagehide', () => { if (room) { room.net.send('bye', {}); room.net.close(); } });

// Petit accès pour les tests automatiques.
window.__tp = { get scene() { return scene && scene(); }, save, go, launch: { startCampaign, startQuick, startDuel } };

go('home');
