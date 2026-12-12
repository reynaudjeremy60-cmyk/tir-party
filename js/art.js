// Les décors, tanks et projectiles sont des rendus 3D (dossier assets/).
// Ce fichier charge ces images et fabrique les petites textures de particules.
export const INK = '#171C3A';
export const hex = color => color.replace('#', '').toUpperCase();
export const tankUrl = color => 'assets/tank-' + hex(color) + '.png';
export const barrelUrl = color => 'assets/barrel-' + hex(color) + '.png';
export const heroUrl = color => 'assets/hero-' + hex(color) + '.png';
export const projUrl = id => 'assets/p-' + id + '.png';
export const PROJ_IDS = ['bille', 'flechette', 'ballon', 'petard', 'lego', 'avion'];

function img(scene, key, url) { if (!scene.textures.exists(key)) scene.load.image(key, url); }
export function preload(scene, world, colors) {
  img(scene, 'bg-' + world, 'assets/bg-' + world + '.jpg');
  img(scene, 'ter-' + world, 'assets/terrain-' + world + '.png');
  colors.forEach(c => { img(scene, 'tank-' + c, tankUrl(c)); img(scene, 'barrel-' + c, barrelUrl(c)); });
  PROJ_IDS.forEach(id => img(scene, 'p-' + id, projUrl(id)));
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
  canvasTex(scene, 'bit', 12, 8, c => { c.fillStyle = '#fff'; c.fillRect(0, 0, 12, 8); });
  canvasTex(scene, 'arrow', 40, 34, c => {
    c.beginPath(); c.moveTo(6, 5); c.lineTo(34, 5); c.lineTo(20, 28); c.closePath();
    const g = c.createLinearGradient(0, 4, 0, 28); g.addColorStop(0, '#FFE27A'); g.addColorStop(1, '#F5A800');
    c.shadowColor = 'rgba(10,12,40,0.55)'; c.shadowBlur = 5; c.shadowOffsetY = 2;
    c.fillStyle = g; c.fill();
  });
}
