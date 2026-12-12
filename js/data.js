// Données du jeu : armes, mondes, campagne, sauvegarde.
export const W = 1280, H = 720;

export const WEAPONS = [
  { id: 'bille', name: 'Bille', desc: 'Fiable, et tu en as autant que tu veux.', price: 0, ammo: Infinity, dmg: 26, radius: 40 },
  { id: 'flechette', name: 'Fléchette ventouse', desc: 'Rapide et précise. Le vent la dévie à peine.', price: 120, ammo: 3, dmg: 34, radius: 24, grav: 0.75, wind: 0.3, speed: 1.2 },
  { id: 'ballon', name: 'Ballon à eau', desc: 'Énorme éclaboussure, mais le vent l’emporte.', price: 200, ammo: 2, dmg: 22, radius: 80, grav: 0.8, wind: 1.8 },
  { id: 'petard', name: 'Pétard', desc: 'Rebondit partout avant d’exploser.', price: 320, ammo: 2, dmg: 38, radius: 54, bounce: true, fuse: 2.6 },
  { id: 'lego', name: 'Pluie de briques', desc: 'Se sépare en 5 briques au sommet du tir.', price: 480, ammo: 1, dmg: 13, radius: 26, split: 5 },
  { id: 'avion', name: 'Avion en papier', desc: 'Plane longtemps. Touche l’écran pour le faire piquer.', price: 650, ammo: 1, dmg: 40, radius: 46, grav: 0.22, wind: 1.2, speed: 0.75, dive: true }
];
export const weaponById = id => WEAPONS.find(w => w.id === id);

export const UPGRADES = [
  { id: 'power', name: 'Puissance', desc: '+6 % de dégâts par niveau', prices: [80, 160, 280, 450] },
  { id: 'armor', name: 'Blindage', desc: '+12 points de vie par niveau', prices: [80, 160, 280, 450] },
  { id: 'fuel', name: 'Carburant', desc: '+25 % de déplacement par niveau', prices: [60, 120, 200, 320] }
];

export const COLORS = ['#35C2A1', '#FFC533', '#EF4B3F', '#4F8DF5', '#B06BE8', '#FF8A3D'];

export const WORLDS = {
  bureau: {
    id: 'bureau', name: 'Le bureau', tagline: 'Livres, gomme et trousse : attention aux rebonds.', windMax: 0.6,
    spawns: [170, 1100],
    stages: [
      { name: 'Soldat Plastoc', ai: 0, hp: 80, color: '#7FA35B', weapons: ['bille'] },
      { name: 'Robot Rouillé', ai: 0, hp: 100, color: '#B8743C', weapons: ['bille', 'flechette'] },
      { name: 'Dino Grognon', ai: 1, hp: 100, color: '#5DAA4A', weapons: ['bille', 'flechette', 'ballon'] },
      { name: 'Capitaine Taille-Crayon', ai: 1, hp: 160, color: '#8A8FA3', weapons: ['bille', 'flechette', 'petard'], boss: true }
    ]
  },
  lit: {
    id: 'lit', name: 'Le lit', tagline: 'Collines de couette et courant d’air de la fenêtre.', windMax: 1,
    spawns: [150, 1120],
    stages: [
      { name: 'Nounours Blindé', ai: 1, hp: 110, color: '#C28B5A', weapons: ['bille', 'ballon'] },
      { name: 'Lapin Ninja', ai: 1, hp: 120, color: '#E9E4F5', weapons: ['bille', 'flechette', 'petard'] },
      { name: 'Licorne Laser', ai: 2, hp: 120, color: '#FF8FC7', weapons: ['bille', 'flechette', 'lego'] },
      { name: 'Roi Oreiller', ai: 2, hp: 190, color: '#FFF4D6', weapons: ['bille', 'petard', 'lego', 'avion'], boss: true }
    ]
  }
};
export const WORLD_ORDER = ['bureau', 'lit'];
export const AI_NAMES = ['Facile', 'Normal', 'Difficile'];

const KEY = 'tirparty-save-v1';
const fresh = () => ({ coins: 0, owned: ['bille'], up: { power: 0, armor: 0, fuel: 0 }, stars: {}, color: COLORS[0], muted: false, seenTips: false, name: '' });
export let save = fresh();
export function loadSave() {
  try { const raw = localStorage.getItem(KEY); if (raw) save = Object.assign(fresh(), JSON.parse(raw)); } catch (e) { /* stockage indisponible */ }
  return save;
}
export function persist() { try { localStorage.setItem(KEY, JSON.stringify(save)); } catch (e) { /* ignore */ } }

export function playerStats() {
  return { hp: 100 + 12 * save.up.armor, dmgMul: 1 + 0.06 * save.up.power, fuel: 1 + 0.25 * save.up.fuel };
}
export function worldUnlocked(id) {
  if (id === 'bureau') return true;
  return !!save.stars['bureau-3'];
}
export function stageUnlocked(world, i) {
  if (!worldUnlocked(world)) return false;
  return i === 0 || !!save.stars[world + '-' + (i - 1)];
}
