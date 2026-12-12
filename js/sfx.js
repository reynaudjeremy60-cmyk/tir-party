// Petits effets sonores synthétisés (aucun fichier audio à charger).
let ac = null;
function ctx() {
  if (!ac) { const C = window.AudioContext || window.webkitAudioContext; if (!C) return null; ac = new C(); }
  if (ac.state === 'suspended') ac.resume();
  return ac;
}
function tone(freq, dur, type = 'sine', vol = 0.15, slide = 0, delay = 0) {
  if (sfx.muted) return; const a = ctx(); if (!a) return;
  const t = a.currentTime + delay, o = a.createOscillator(), g = a.createGain();
  o.type = type; o.frequency.setValueAtTime(freq, t);
  if (slide) o.frequency.exponentialRampToValueAtTime(Math.max(30, freq + slide), t + dur);
  g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(0.001, t + dur);
  o.connect(g).connect(a.destination); o.start(t); o.stop(t + dur + 0.02);
}
function noise(dur, vol = 0.3, cutoff = 900) {
  if (sfx.muted) return; const a = ctx(); if (!a) return;
  const n = Math.floor(a.sampleRate * dur), buf = a.createBuffer(1, n, a.sampleRate), d = buf.getChannelData(0);
  for (let i = 0; i < n; i++) d[i] = (Math.random() * 2 - 1) * (1 - i / n);
  const s = a.createBufferSource(), f = a.createBiquadFilter(), g = a.createGain();
  s.buffer = buf; f.type = 'lowpass'; f.frequency.value = cutoff; g.gain.value = vol;
  s.connect(f).connect(g).connect(a.destination); s.start();
}
export const sfx = {
  muted: false,
  click() { tone(520, 0.07, 'triangle', 0.12, 200); },
  shoot() { tone(300, 0.18, 'square', 0.1, -180); noise(0.12, 0.15, 1800); },
  boom(big) { noise(big ? 0.55 : 0.35, big ? 0.45 : 0.3, big ? 500 : 800); tone(110, 0.3, 'sine', 0.25, -70); },
  splash() { noise(0.4, 0.3, 2600); tone(500, 0.2, 'sine', 0.08, -300); },
  bounce() { tone(240, 0.08, 'triangle', 0.12, -80); },
  coin() { tone(880, 0.09, 'square', 0.08); tone(1320, 0.14, 'square', 0.08, 0, 0.08); },
  win() { [523, 659, 784, 1047].forEach((f, i) => tone(f, 0.22, 'triangle', 0.14, 0, i * 0.13)); },
  lose() { [392, 330, 262].forEach((f, i) => tone(f, 0.3, 'triangle', 0.13, 0, i * 0.18)); }
};

/* ---------- Musique de fond (synthétisée, deux airs originaux en boucle) ---------- */
const R = 0;
const TUNES = {
  // Menu : boîte à musique tranquille, en fa majeur.
  menu: { bpm: 88, vol: 0.5, drums: false,
    chords: [[53, 57, 60], [50, 53, 57], [46, 50, 53], [48, 52, 55], [53, 57, 60], [50, 53, 57], [46, 50, 53], [48, 52, 55]],
    lead: [[77, R, R, 81, R, 84, R, R], [81, R, 77, R, 74, R, R, R], [74, R, R, 77, R, 82, R, 81], [79, R, R, R, 76, R, 79, R],
      [84, R, 81, R, 77, R, 81, R], [86, R, R, 81, R, 77, R, R], [82, R, 81, 79, R, 77, R, 74], [72, R, 76, R, 79, R, R, R]] },
  // Bataille : petite marche sautillante de jouets, en do majeur.
  battle: { bpm: 116, vol: 0.34, drums: true,
    chords: [[48, 52, 55], [45, 48, 52], [41, 45, 48], [43, 47, 50], [48, 52, 55], [40, 43, 47], [41, 45, 48], [43, 47, 50]],
    lead: [[72, R, 76, 79, R, 76, 72, R], [69, R, 72, 76, R, 72, 69, R], [77, R, 76, 74, 72, R, 74, 76], [74, R, 71, 67, R, R, 67, 71],
      [72, R, 76, 79, R, 84, 79, R], [76, R, 79, 83, R, 79, 76, R], [77, 76, 74, 72, 74, 76, 77, 79], [84, R, 79, R, 74, R, 71, R]] }
};
const hz = m => 440 * Math.pow(2, (m - 69) / 12);
const mus = { want: null, tune: null, step: 0, next: 0, timer: null, gain: null };
function mOut(a) {
  if (!mus.gain) { mus.gain = a.createGain(); mus.gain.gain.value = 0; mus.gain.connect(a.destination); }
  return mus.gain;
}
function mNote(a, midi, t, dur, type, vol) {
  const o = a.createOscillator(), g = a.createGain();
  o.type = type; o.frequency.value = hz(midi);
  g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(vol, t + 0.012); g.gain.exponentialRampToValueAtTime(0.0008, t + dur);
  o.connect(g).connect(mOut(a)); o.start(t); o.stop(t + dur + 0.03);
}
let hatBuf = null;
function mHat(a, t, vol) {
  if (!hatBuf) { const n = Math.floor(a.sampleRate * 0.05); hatBuf = a.createBuffer(1, n, a.sampleRate); const d = hatBuf.getChannelData(0); for (let i = 0; i < n; i++) d[i] = (Math.random() * 2 - 1) * (1 - i / n); }
  const s = a.createBufferSource(), f = a.createBiquadFilter(), g = a.createGain();
  s.buffer = hatBuf; f.type = 'highpass'; f.frequency.value = 6000; g.gain.value = vol;
  s.connect(f).connect(g).connect(mOut(a)); s.start(t);
}
function mKick(a, t, vol) {
  const o = a.createOscillator(), g = a.createGain();
  o.frequency.setValueAtTime(130, t); o.frequency.exponentialRampToValueAtTime(45, t + 0.12);
  g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(0.001, t + 0.16);
  o.connect(g).connect(mOut(a)); o.start(t); o.stop(t + 0.2);
}
function mStep(a, T, i, t) {           // i : croche dans la boucle de 8 mesures
  const bar = Math.floor(i / 8) % 8, k = i % 8, ch = T.chords[bar], e = 60 / T.bpm / 2;
  const n = T.lead[bar][k];
  if (n) { mNote(a, n, t, e * 2.6, 'triangle', 0.2); mNote(a, n + 12, t, e * 1.1, 'sine', 0.07); }
  if (T.drums) {
    if (k % 4 === 0) { mNote(a, ch[0] - 12, t, e * 1.7, 'triangle', 0.3); mKick(a, t, 0.32); }
    if (k % 4 === 2) { mNote(a, ch[2] - 12, t, e * 1.5, 'triangle', 0.2); mNote(a, ch[1] + 12, t, e * 0.8, 'square', 0.035); mNote(a, ch[2] + 12, t, e * 0.8, 'square', 0.035); }
    if (k % 2 === 1) mHat(a, t, 0.05);
  } else {
    const arp = [ch[0], ch[2], ch[1] + 12, ch[2], ch[0] + 12, ch[2], ch[1] + 12, ch[2]];
    mNote(a, arp[k], t, e * 2.2, 'sine', k === 0 ? 0.16 : 0.09);
    if (k === 0) mNote(a, ch[0] - 12, t, e * 7, 'sine', 0.14);
  }
}
function mTick() {
  const a = ac; if (!a || a.state !== 'running' || !mus.tune) return;
  const T = TUNES[mus.tune], e = 60 / T.bpm / 2;
  if (mus.next < a.currentTime) mus.next = a.currentTime + 0.06;     // retour d'onglet : on repart d'ici
  while (mus.next < a.currentTime + 0.35) { mStep(a, T, mus.step, mus.next); mus.step = (mus.step + 1) % 64; mus.next += e; }
}
function mApply() {
  const name = sfx.musicOn && !document.hidden ? mus.want : null;
  if (name === mus.tune) return;
  const a = name ? ctx() : ac;
  if (a && mus.gain) { const t = a.currentTime; mus.gain.gain.cancelScheduledValues(t); mus.gain.gain.setTargetAtTime(0, t, 0.08); }
  mus.tune = null; clearInterval(mus.timer); mus.timer = null;
  if (!name || !a) return;
  const g = mOut(a), t0 = a.currentTime + 0.3;
  g.gain.setTargetAtTime(TUNES[name].vol, t0, 0.25);
  mus.tune = name; mus.step = 0; mus.next = t0;
  mus.timer = setInterval(mTick, 90);
}
sfx.musicOn = true;
sfx.music = name => { mus.want = name; mApply(); };
sfx.setMusic = on => { sfx.musicOn = on; mApply(); };
sfx.musicState = () => ({ want: mus.want, tune: mus.tune, step: mus.step, running: !!ac && ac.state === 'running' });
document.addEventListener('visibilitychange', mApply);
// Le navigateur n'autorise le son qu'après un premier toucher.
const unlock = () => { const a = ctx(); if (a && a.state === 'running') { removeEventListener('pointerdown', unlock, true); removeEventListener('keydown', unlock, true); } };
addEventListener('pointerdown', unlock, true); addEventListener('keydown', unlock, true);
