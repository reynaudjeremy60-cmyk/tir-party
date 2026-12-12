// Les décors, tanks et projectiles sont des rendus 3D (dossier assets/).
// Ce fichier charge ces images et fabrique les petites textures de particules.
export const INK = '#171C3A';
export const hex = color => color.replace('#', '').toUpperCase();
export const projUrl = id => 'assets/p-' + id + '.png';
export const PROJ_IDS = ['bille', 'flechette', 'ballon', 'petard', 'lego', 'avion', 'fusee', 'confettis', 'ressort', 'reveil', 'de', 'teleport', 'marteau', 'caisse-soin', 'caisse-armes', 'pistolet', 'seche', 'aimant', 'puante', 'bowling', 'feu', 'dico', 'goutte', 'etincelle'];
export const toyUrl = id => 'assets/toy-' + id + '.png';

function img(scene, key, url) { if (!scene.textures.exists(key)) scene.load.image(key, url); }
export function preload(scene, world, toys) {
  img(scene, 'bg-' + world, 'assets/bg-' + world + '.jpg');
  img(scene, 'ter-' + world, 'assets/terrain-' + world + '.png');
  toys.forEach(id => img(scene, 'toy-' + id, toyUrl(id)));
  PROJ_IDS.forEach(id => img(scene, 'p-' + id, projUrl(id)));
  img(scene, 'launcher', 'assets/launcher.png'); img(scene, 'mount', 'assets/mount.png');
}

function canvasTex(scene, key, w, h, draw) {
  if (scene.textures.exists(key)) return;
  const t = scene.textures.createCanvas(key, w, h); draw(t.getContext()); t.refresh();
}
export function ensureCommon(scene) {
  canvasTex(scene, 'dot', 16, 16, c => { c.fillStyle = '#fff'; c.beginPath(); c.arc(8, 8, 7, 0, 7); c.fill(); });
  canvasTex(scene, 'soft', 64, 64, c => {
    const g = c.createRadialGradient(32, 32, 0, 32, 32, 32); g.addColorStop(0, 'rgba(255,255,255,1)'); g.addColorStop(1, 'rgba(255,255,255,0)');
    c.fillStyle = g; c.fillRect(0, 0, 64, 64);
  });
  canvasTex(scene, 'ring', 96, 32, c => {
    c.fillStyle = '#fff'; c.beginPath(); c.ellipse(48, 16, 44, 12, 0, 0, 7); c.fill();
    c.globalCompositeOperation = 'destination-out'; c.beginPath(); c.ellipse(48, 15, 30, 6.5, 0, 0, 7); c.fill();
  });
  canvasTex(scene, 'cross', 64, 64, c => {
    c.strokeStyle = '#fff'; c.lineWidth = 6; c.lineCap = 'round';
    c.beginPath(); c.arc(32, 32, 20, 0, 7); c.moveTo(32, 3); c.lineTo(32, 18); c.moveTo(32, 46); c.lineTo(32, 61); c.moveTo(3, 32); c.lineTo(18, 32); c.moveTo(46, 32); c.lineTo(61, 32); c.stroke();
  });
  canvasTex(scene, 'bit', 12, 8, c => { c.fillStyle = '#fff'; c.fillRect(0, 0, 12, 8); });
  canvasTex(scene, 'arrow', 40, 34, c => {
    c.beginPath(); c.moveTo(6, 5); c.lineTo(34, 5); c.lineTo(20, 28); c.closePath();
    const g = c.createLinearGradient(0, 4, 0, 28); g.addColorStop(0, '#FFE27A'); g.addColorStop(1, '#F5A800');
    c.shadowColor = 'rgba(10,12,40,0.55)'; c.shadowBlur = 5; c.shadowOffsetY = 2;
    c.fillStyle = g; c.fill();
  });
}
