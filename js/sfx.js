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
