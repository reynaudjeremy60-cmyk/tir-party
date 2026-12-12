// Données du jeu : armes, mondes, campagne, sauvegarde.
export const W = 1280, H = 720;

export const WEAPONS = [
  { id: 'bille', name: 'Bille', desc: 'Fiable, et tu en as autant que tu veux.', price: 0, ammo: Infinity, dmg: 26, radius: 40 },
  { id: 'flechette', name: 'Fléchette', desc: 'Rapide et précise. Le vent la dévie à peine.', price: 0, ammo: 3, dmg: 34, radius: 24, grav: 0.75, wind: 0.3, speed: 1.2 },
  { id: 'teleport', name: 'Téléporteur', desc: 'Touche un endroit : ton jouet s’y déplace.', price: 150, ammo: 2, dmg: 0, radius: 0, target: true, teleport: true },
  { id: 'marteau', name: 'Marteau en mousse', desc: 'Au contact : envoie valser le jouet d’en face.', price: 180, ammo: 3, dmg: 15, radius: 0, melee: true },
  { id: 'pistolet', name: 'Pistolet à eau', desc: 'Rafale de 7 gouttes qui repoussent l’adversaire.', price: 160, ammo: 3, dmg: 6, radius: 16, carve: 9, push: 330, grav: 0.6, wind: 0.4, speed: 1.05, burst: 7, shot: 'goutte' },
  { id: 'seche', name: 'Sèche-cheveux', desc: 'Presque pas de dégâts, mais souffle les jouets très loin.', price: 220, ammo: 2, dmg: 6, radius: 170, carve: 0, push: 980, grav: 0.3, wind: 0, speed: 1.1 },
  { id: 'aimant', name: 'Aimant géant', desc: 'Aspire tous les jouets alentour vers le point d’impact.', price: 260, ammo: 2, dmg: 8, radius: 240, carve: 18, push: 640, pull: true },
  { id: 'puante', name: 'Bombe puante', desc: 'Nuage vert : les jouets touchés perdent 7 PV pendant 3 tours.', price: 300, ammo: 2, dmg: 10, radius: 95, carve: 16, push: 120, poison: 3 },
  { id: 'bowling', name: 'Boule de bowling', desc: 'Lourde : roule le long du décor, puis explose fort.', price: 340, ammo: 1, dmg: 48, radius: 64, bounce: true, fuse: 3.4, grav: 1.5, roll: true },
  { id: 'feu', name: 'Feu d’artifice', desc: 'Éclate en 8 étincelles explosives tout autour.', price: 450, ammo: 1, dmg: 24, radius: 40, grav: 0.15, wind: 0, speed: 1.0, cluster: 8, radial: true },
  { id: 'dico', name: 'Gros dico', desc: 'Touche une cible : un énorme dictionnaire lui tombe dessus.', price: 500, ammo: 1, dmg: 55, radius: 88, push: 520, target: true, strike: 1, wind: 0 },
  { id: 'ballon', name: 'Ballon à eau', desc: 'Énorme éclaboussure, mais le vent l’emporte.', price: 200, ammo: 2, dmg: 22, radius: 80, grav: 0.8, wind: 1.8 },
  { id: 'fusee', name: 'Fusée', desc: 'File tout droit, sans se soucier du vent.', price: 250, ammo: 2, dmg: 42, radius: 58, grav: 0.12, wind: 0, speed: 1.05 },
  { id: 'ressort', name: 'Ressort fou', desc: 'Explose à chacun de ses 3 rebonds.', price: 300, ammo: 2, dmg: 18, radius: 32, pops: 3 },
  { id: 'petard', name: 'Pétard', desc: 'Rebondit partout avant d’exploser.', price: 320, ammo: 2, dmg: 38, radius: 54, bounce: true, fuse: 2.6 },
  { id: 'reveil', name: 'Réveil piégé', desc: 'Pose-le à tes pieds et file : énorme explosion après 3 secondes.', price: 380, ammo: 1, dmg: 60, radius: 96, bounce: true, fuse: 3, drop: true },
  { id: 'confettis', name: 'Bombe à confettis', desc: 'Explose, puis projette 5 mini-bombes.', price: 420, ammo: 1, dmg: 20, radius: 44, cluster: 5 },
  { id: 'lego', name: 'Pluie de briques', desc: 'Se sépare en 5 briques au sommet du tir.', price: 480, ammo: 1, dmg: 13, radius: 26, split: 5 },
  { id: 'de', name: 'Pluie de dés', desc: 'Touche une cible : 4 dés tombent du ciel.', price: 520, ammo: 1, dmg: 22, radius: 36, target: true, strike: 4, wind: 0.3 },
  { id: 'avion', name: 'Avion en papier', desc: 'Plane longtemps. Touche l’écran pour le faire piquer.', price: 650, ammo: 1, dmg: 40, radius: 46, grav: 0.22, wind: 1.2, speed: 0.75, dive: true }
];
export const weaponById = id => WEAPONS.find(w => w.id === id);

// r : rayon de la zone touchée, cy : hauteur de son centre, top : hauteur du jouet, cy2 : second cercle pour les grands jouets, hp : bonus ou malus de points de vie
export const TOYS = [
  ['trex', 'T-rex', 0, 30, 55, 112, 0, 1.15], ['poupee', 'Poupée', 0, 21, 34, 114, 84, 1], ['soldatvert', 'Petit soldat', 0, 20, 30, 96, 70, 1], ['vache', 'Vache', 0, 26, 34, 80, 0, 1.15],
  ['briques', 'Bonhomme en briques', 0, 24, 42, 90, 0, 1], ['nounours', 'Nounours', 0, 22, 36, 82, 0, 1], ['poule', 'Poule', 0, 18, 22, 52, 0, 0.85], ['canard', 'Canard', 0, 20, 24, 58, 0, 0.85],
  ['cochon', 'Cochon', 40, 22, 24, 52, 0, 0.85], ['mouton', 'Mouton', 40, 24, 30, 64, 0, 1], ['lapin', 'Lapin', 40, 19, 30, 84, 0, 0.85], ['cheval', 'Cheval', 60, 26, 52, 108, 0, 1.15],
  ['commando', 'Commando', 60, 21, 32, 102, 76, 1], ['robot', 'Robot mécanique', 60, 22, 42, 96, 0, 1], ['robotbriques', 'Robot en briques', 70, 24, 38, 82, 0, 1],
  ['triceratops', 'Tricératops', 80, 28, 36, 78, 0, 1.15], ['stegosaure', 'Stégosaure', 80, 28, 36, 76, 0, 1.15], ['rockeuse', 'Rockeuse', 80, 21, 34, 114, 84, 1], ['char', 'Char d’assaut', 90, 26, 24, 60, 0, 1.15],
  ['pirate', 'Capitaine pirate', 90, 22, 34, 112, 82, 1], ['ninja', 'Ninja', 100, 21, 32, 106, 78, 1], ['princesse', 'Princesse', 100, 24, 30, 118, 84, 1], ['astronaute', 'Astronaute', 100, 22, 34, 110, 84, 1],
  ['diplodocus', 'Diplodocus', 110, 26, 42, 128, 0, 1.15], ['sirene', 'Sirène', 110, 22, 30, 110, 80, 1], ['chevalier', 'Chevalier', 120, 21, 34, 116, 86, 1], ['combattant', 'Combattant', 130, 21, 32, 112, 78, 1],
  ['heros', 'Super-héros', 130, 21, 34, 110, 82, 1], ['licorne', 'Licorne', 140, 26, 52, 112, 0, 1.15], ['dragon', 'Dragon', 150, 28, 40, 108, 0, 1.15]
].map(([id, name, price, r, cy, top, cy2, hp]) => ({ id, name, price, r, cy, top, cy2, hp }));
// Point d'attache du lanceur : [vers l'avant, hauteur, 1 si monté sur le dos (quatre pattes)]
const MOUNTS = {
  trex: [16, 56, 0], poupee: [8, 62, 0], soldatvert: [8, 54, 0], vache: [-4, 62, 1], briques: [10, 48, 0], nounours: [10, 36, 0], poule: [0, 34, 1], canard: [-2, 36, 1],
  cochon: [-2, 46, 1], mouton: [-2, 60, 1], lapin: [8, 28, 0], cheval: [-6, 72, 1], commando: [8, 58, 0], robot: [10, 42, 0], robotbriques: [10, 60, 1],
  triceratops: [-10, 62, 1], stegosaure: [-22, 44, 1], rockeuse: [8, 62, 0], char: [0, 44, 1], pirate: [8, 60, 0], ninja: [8, 58, 0], princesse: [8, 62, 0], astronaute: [8, 60, 0],
  diplodocus: [-8, 64, 1], sirene: [8, 60, 0], chevalier: [8, 60, 0], combattant: [8, 58, 0], heros: [8, 60, 0], licorne: [-6, 68, 1], dragon: [-6, 58, 1]
};
TOYS.forEach(t => { [t.mx, t.my, t.quad] = MOUNTS[t.id]; });
export const toyById = id => TOYS.find(t => t.id === id);
export const TEAM_SIZE = 4;      // jouets gardés dans l'équipe ; chaque mode en fait jouer 2, 3 ou 4

export const UPGRADES = [
  { id: 'power', name: 'Puissance', desc: '+6 % de dégâts par niveau', prices: [80, 160, 280, 450] },
  { id: 'armor', name: 'Blindage', desc: '+12 points de vie par niveau', prices: [80, 160, 280, 450] },
  { id: 'fuel', name: 'Carburant', desc: '+25 % de déplacement par niveau', prices: [60, 120, 200, 320] }
];

export const COLORS = ['#35C2A1', '#FFC533', '#EF4B3F', '#4F8DF5', '#B06BE8', '#FF8A3D'];

export const WORLDS = {
  chambre: { id: 'chambre', name: 'La chambre', tagline: 'Grande carte : du bureau jusqu’au lit, avec du vide entre les meubles.', windMax: 0.7, w: 3600, h: 1200, vmax: 1500, bgScale: 2 },
  plage: { id: 'plage', name: 'La plage', tagline: 'Château de sable, bouée et ponton : attention à l’eau.', story: 'Les pirates ont pris le château de sable.', windMax: 1, w: 3600, h: 1200, vmax: 1500, bgScale: 2, water: { y: 880, x: [[1430, 1720], [2400, 3600]] },
    stages: [
      { name: 'Les Baigneurs', par: 9, ai: 1, hp: 90, toys: ['canard', 'lapin', 'cochon'], weapons: ['bille', 'teleport', 'flechette', 'ballon', 'fusee', 'marteau', 'seche'] },
      { name: 'Les Moussaillons', par: 10, ai: 1, hp: 100, toys: ['pirate', 'sirene', 'canard'], weapons: ['bille', 'teleport', 'flechette', 'ballon', 'fusee', 'marteau', 'seche'] },
      { name: 'Les Plongeurs', par: 10, ai: 2, hp: 100, toys: ['astronaute', 'robot', 'heros'], weapons: ['bille', 'teleport', 'flechette', 'petard', 'fusee', 'de', 'marteau', 'seche', 'bowling'] },
      { name: 'Capitaine Barbe-Bleue', par: 12, ai: 2, hp: 80, toys: ['pirate', 'sirene', 'ninja'], weapons: ['bille', 'teleport', 'petard', 'lego', 'avion', 'fusee', 'de', 'marteau', 'seche', 'bowling'], boss: true, bossHp: 180 }
    ] },
  bac: { id: 'bac', name: 'Le bac à sable', tagline: 'Camion-benne, tour de seaux et toboggan.', story: 'Qui sera le roi du bac à sable ?', windMax: 0.6, w: 3600, h: 1200, vmax: 1500, bgScale: 2,
    stages: [
      { name: 'Les Bâtisseurs', par: 9, ai: 1, hp: 90, toys: ['briques', 'robotbriques', 'soldatvert'], weapons: ['bille', 'teleport', 'flechette', 'ballon', 'fusee', 'marteau', 'seche'] },
      { name: 'Les Camionneurs', par: 10, ai: 1, hp: 100, toys: ['char', 'commando', 'robot'], weapons: ['bille', 'teleport', 'flechette', 'petard', 'fusee', 'de', 'marteau', 'seche', 'bowling'] },
      { name: 'Les Farceurs', par: 11, ai: 2, hp: 80, toys: ['lapin', 'canard', 'poule', 'cochon'], weapons: ['bille', 'teleport', 'flechette', 'petard', 'fusee', 'de', 'marteau', 'seche', 'bowling'] },
      { name: 'Roi du Sable', par: 12, ai: 2, hp: 80, toys: ['trex', 'triceratops', 'stegosaure'], weapons: ['bille', 'teleport', 'petard', 'lego', 'avion', 'fusee', 'de', 'marteau', 'seche', 'bowling'], boss: true, bossHp: 190 }
    ] },
  jardin: { id: 'jardin', name: 'Le jardin', tagline: 'Nain de jardin, champignons et mare à traverser.', story: 'Un dragon s’est installé au fond du jardin.', windMax: 0.8, w: 3600, h: 1200, vmax: 1500, water: { y: 960, x: [[1320, 2080]] },
    stages: [
      { name: 'Les Fermiers', par: 10, ai: 1, hp: 100, toys: ['vache', 'cheval', 'mouton'], weapons: ['bille', 'teleport', 'flechette', 'ballon', 'fusee', 'marteau', 'seche'] },
      { name: 'Les Chevaliers', par: 10, ai: 2, hp: 100, toys: ['chevalier', 'princesse', 'licorne'], weapons: ['bille', 'teleport', 'flechette', 'petard', 'fusee', 'de', 'marteau', 'seche', 'bowling'] },
      { name: 'Les Géants', par: 11, ai: 2, hp: 100, toys: ['diplodocus', 'trex', 'triceratops'], weapons: ['bille', 'teleport', 'petard', 'lego', 'avion', 'fusee', 'de', 'marteau', 'seche', 'bowling'] },
      { name: 'Dragon du Jardin', par: 13, ai: 2, hp: 90, toys: ['dragon', 'chevalier', 'combattant'], weapons: ['bille', 'teleport', 'petard', 'lego', 'avion', 'fusee', 'de', 'marteau', 'seche', 'bowling'], boss: true, bossHp: 200 }
    ] },
  magasin: { id: 'magasin', name: 'Le magasin de jouets', tagline: 'Étagères, petit train, montagne de cadeaux et comptoir.', story: 'La nuit, les jouets du magasin se disputent la vitrine.', windMax: 0.4, w: 3600, h: 1200, vmax: 1500,
    stages: [
      { name: 'Les Peluches', par: 10, ai: 1, hp: 100, toys: ['nounours', 'lapin', 'licorne'], weapons: ['bille', 'teleport', 'flechette', 'ballon', 'fusee', 'marteau', 'seche'] },
      { name: 'Les Briques', par: 10, ai: 2, hp: 100, toys: ['briques', 'robotbriques', 'robot'], weapons: ['bille', 'teleport', 'flechette', 'petard', 'fusee', 'de', 'marteau', 'seche', 'bowling'] },
      { name: 'Les Vedettes', par: 11, ai: 2, hp: 100, toys: ['rockeuse', 'poupee', 'princesse', 'heros'], weapons: ['bille', 'teleport', 'flechette', 'petard', 'fusee', 'de', 'marteau', 'seche', 'bowling'] },
      { name: 'Le Roi de la Vitrine', par: 13, ai: 2, hp: 90, toys: ['robot', 'astronaute', 'combattant'], weapons: ['bille', 'teleport', 'petard', 'lego', 'avion', 'fusee', 'de', 'marteau', 'seche', 'bowling', 'reveil'], boss: true, bossHp: 200 }
    ] },
  voiture: { id: 'voiture', name: 'La voiture', tagline: 'Banquette arrière, tablette et plage arrière : pas de vide, mais de sacrées chutes.', story: 'Sur la route des vacances, la banquette arrière devient un champ de bataille.', windMax: 0.3, w: 3600, h: 1200, vmax: 1500,
    stages: [
      { name: 'Les Voyageurs', par: 10, ai: 1, hp: 100, toys: ['canard', 'nounours', 'poule'], weapons: ['bille', 'teleport', 'flechette', 'ballon', 'fusee', 'marteau', 'seche'] },
      { name: 'Les Pilotes', par: 10, ai: 2, hp: 100, toys: ['char', 'commando', 'soldatvert'], weapons: ['bille', 'teleport', 'flechette', 'petard', 'fusee', 'de', 'marteau', 'seche', 'bowling'] },
      { name: 'Les Aventuriers', par: 11, ai: 2, hp: 100, toys: ['pirate', 'ninja', 'chevalier', 'astronaute'], weapons: ['bille', 'teleport', 'flechette', 'petard', 'fusee', 'de', 'marteau', 'seche', 'bowling'] },
      { name: 'Le Chef de Bord', par: 13, ai: 2, hp: 90, toys: ['heros', 'combattant', 'dragon'], weapons: ['bille', 'teleport', 'petard', 'lego', 'avion', 'fusee', 'de', 'marteau', 'seche', 'bowling', 'reveil'], boss: true, bossHp: 210 }
    ] },
  cuisine: { id: 'cuisine', name: 'La cuisine', tagline: 'Grille-pain, évier plein d’eau, casseroles et frigo.', story: 'À l’heure du goûter, la cuisine est sans pitié.', windMax: 0.4, w: 3600, h: 1200, vmax: 1500, water: { y: 990, x: [[1460, 1940]] },
    stages: [
      { name: 'Les Gourmands', par: 10, ai: 1, hp: 100, toys: ['cochon', 'poule', 'vache'], weapons: ['bille', 'teleport', 'flechette', 'ballon', 'fusee', 'marteau', 'seche'] },
      { name: 'Les Marmitons', par: 10, ai: 2, hp: 100, toys: ['lapin', 'canard', 'mouton', 'cheval'], weapons: ['bille', 'teleport', 'flechette', 'petard', 'fusee', 'de', 'marteau', 'seche', 'bowling'] },
      { name: 'Les Casse-Croûte', par: 11, ai: 2, hp: 100, toys: ['robot', 'briques', 'robotbriques'], weapons: ['bille', 'teleport', 'flechette', 'petard', 'fusee', 'de', 'marteau', 'seche', 'bowling'] },
      { name: 'Le Grand Chef', par: 13, ai: 2, hp: 90, toys: ['nounours', 'ninja', 'pirate'], weapons: ['bille', 'teleport', 'petard', 'lego', 'avion', 'fusee', 'de', 'marteau', 'seche', 'bowling', 'reveil'], boss: true, bossHp: 220 }
    ] },
  bain: { id: 'bain', name: 'La salle de bain', tagline: 'Baignoire remplie, bateau, mousse et douche : gare au plongeon.', story: 'C’est l’heure du bain, et personne ne veut se mouiller.', windMax: 0.3, w: 3600, h: 1200, vmax: 1500, water: { y: 880, x: [[1090, 2510]] },
    stages: [
      { name: 'Les Barboteurs', par: 10, ai: 1, hp: 100, toys: ['canard', 'sirene', 'cochon'], weapons: ['bille', 'teleport', 'flechette', 'ballon', 'fusee', 'marteau', 'seche'] },
      { name: 'Les Matelots', par: 10, ai: 2, hp: 100, toys: ['pirate', 'soldatvert', 'commando'], weapons: ['bille', 'teleport', 'flechette', 'petard', 'fusee', 'de', 'marteau', 'seche', 'bowling'] },
      { name: 'Les Savonneux', par: 11, ai: 2, hp: 100, toys: ['licorne', 'princesse', 'poupee', 'rockeuse'], weapons: ['bille', 'teleport', 'flechette', 'petard', 'fusee', 'de', 'marteau', 'seche', 'bowling'] },
      { name: 'Capitaine Mousse', par: 13, ai: 2, hp: 90, toys: ['sirene', 'pirate', 'heros'], weapons: ['bille', 'teleport', 'petard', 'lego', 'avion', 'fusee', 'de', 'marteau', 'seche', 'bowling', 'reveil'], boss: true, bossHp: 220 }
    ] },
  grenier: { id: 'grenier', name: 'Le grenier', tagline: 'Malle, cartons, valises, poutre et trappe ouverte.', story: 'Les vieux jouets oubliés du grenier se réveillent.', windMax: 0.2, w: 3600, h: 1200, vmax: 1500,
    stages: [
      { name: 'Les Oubliés', par: 10, ai: 1, hp: 100, toys: ['nounours', 'cheval', 'soldatvert'], weapons: ['bille', 'teleport', 'flechette', 'ballon', 'fusee', 'marteau', 'seche'] },
      { name: 'Les Antiquités', par: 11, ai: 2, hp: 100, toys: ['chevalier', 'princesse', 'char'], weapons: ['bille', 'teleport', 'flechette', 'petard', 'fusee', 'de', 'marteau', 'seche', 'bowling'] },
      { name: 'Les Poussiéreux', par: 11, ai: 2, hp: 100, toys: ['robot', 'astronaute', 'commando', 'ninja'], weapons: ['bille', 'teleport', 'flechette', 'petard', 'fusee', 'de', 'marteau', 'seche', 'bowling'] },
      { name: 'Le Gardien du Grenier', par: 14, ai: 2, hp: 90, toys: ['chevalier', 'dragon', 'combattant'], weapons: ['bille', 'teleport', 'petard', 'lego', 'avion', 'fusee', 'de', 'marteau', 'seche', 'bowling', 'reveil'], boss: true, bossHp: 230 }
    ] },
  cabane: { id: 'cabane', name: 'La cabane dans l’arbre', tagline: 'Deux plates-formes, un pont de singe et le vide en dessous.', story: 'Dernier combat, tout en haut de l’arbre.', windMax: 1, w: 3600, h: 1200, vmax: 1500,
    stages: [
      { name: 'Les Grimpeurs', par: 10, ai: 1, hp: 100, toys: ['lapin', 'mouton', 'poule'], weapons: ['bille', 'teleport', 'flechette', 'ballon', 'fusee', 'marteau', 'seche'] },
      { name: 'Les Explorateurs', par: 11, ai: 2, hp: 100, toys: ['pirate', 'astronaute', 'heros'], weapons: ['bille', 'teleport', 'flechette', 'petard', 'fusee', 'de', 'marteau', 'seche', 'bowling'] },
      { name: 'Les Dinos', par: 12, ai: 2, hp: 100, toys: ['trex', 'triceratops', 'stegosaure', 'diplodocus'], weapons: ['bille', 'teleport', 'flechette', 'petard', 'fusee', 'de', 'marteau', 'seche', 'bowling'] },
      { name: 'Le Roi de la Cabane', par: 14, ai: 2, hp: 90, toys: ['dragon', 'licorne', 'chevalier', 'ninja'], weapons: ['bille', 'teleport', 'petard', 'lego', 'avion', 'fusee', 'de', 'marteau', 'seche', 'bowling', 'reveil'], boss: true, bossHp: 240 }
    ] },
  bureau: {
    id: 'bureau', name: 'Le bureau', chapter: 'La chambre, côté bureau', tagline: 'Petite arène : livres, gomme et trousse.', windMax: 0.6, map: 'chambre', story: 'Les jouets du bureau défendent leur territoire.',
    stages: [
      { name: 'Les Plastocs', par: 6, ai: 0, hp: 60, toys: ['soldatvert', 'commando'], weapons: ['bille', 'flechette'] },
      { name: 'La Ferme', par: 8, ai: 0, hp: 70, toys: ['vache', 'cochon', 'mouton'], weapons: ['bille', 'flechette', 'ballon'] },
      { name: 'Les Dinos', par: 9, ai: 1, hp: 80, toys: ['trex', 'triceratops', 'stegosaure'], weapons: ['bille', 'teleport', 'flechette', 'ballon', 'fusee', 'marteau', 'seche'] },
      { name: 'Général Chenille', par: 11, ai: 1, hp: 60, toys: ['char', 'soldatvert', 'commando'], weapons: ['bille', 'teleport', 'flechette', 'petard', 'fusee', 'marteau', 'seche'], boss: true, bossHp: 160 }
    ]
  },
  lit: {
    id: 'lit', name: 'Le lit', chapter: 'La chambre, côté lit', tagline: 'Petite arène : collines de couette et courant d’air.', windMax: 1, map: 'chambre', story: 'Le clan du lit t’attend de l’autre côté de la chambre.',
    stages: [
      { name: 'Les Poupées', par: 9, ai: 1, hp: 90, toys: ['poupee', 'rockeuse', 'princesse'], weapons: ['bille', 'teleport', 'ballon', 'fusee', 'marteau', 'seche'] },
      { name: 'Les Ombres', par: 10, ai: 1, hp: 100, toys: ['ninja', 'pirate', 'robot'], weapons: ['bille', 'teleport', 'flechette', 'petard', 'de', 'marteau', 'bowling'] },
      { name: 'Les Héros', par: 10, ai: 2, hp: 100, toys: ['combattant', 'heros', 'chevalier'], weapons: ['bille', 'teleport', 'flechette', 'lego', 'fusee', 'de', 'marteau', 'seche', 'bowling'] },
      { name: 'Dragon Rouge', par: 12, ai: 2, hp: 80, toys: ['dragon', 'licorne', 'diplodocus'], weapons: ['bille', 'teleport', 'petard', 'lego', 'avion', 'fusee', 'de', 'marteau', 'seche', 'bowling'], boss: true, bossHp: 190 }
    ]
  }
};
export const WORLD_ORDER = ['bureau', 'lit', 'plage', 'bac', 'jardin', 'magasin', 'voiture', 'cuisine', 'bain', 'grenier', 'cabane'];            // chapitres de la campagne
export const MAP_ORDER = ['chambre', 'plage', 'bac', 'jardin', 'magasin', 'voiture', 'cuisine', 'bain', 'grenier', 'cabane', 'bureau', 'lit'];   // cartes proposées en partie libre
export const AI_NAMES = ['Facile', 'Normal', 'Difficile'];

const KEY = 'tirparty-save-v1';
const STARTERS = ['bille', 'flechette', 'pistolet', 'marteau', 'teleport', 'ballon', 'seche'];
const fresh = () => ({ coins: 0, owned: STARTERS.slice(), toys: TOYS.filter(t => !t.price).map(t => t.id), team: ['trex', 'poupee', 'soldatvert', 'vache'], size: 3, up: { power: 0, armor: 0, fuel: 0 }, stars: {}, color: COLORS[0], muted: false, seenTips: false, name: '' });
export let save = fresh();
export function loadSave() {
  try { const raw = localStorage.getItem(KEY); if (raw) save = Object.assign(fresh(), JSON.parse(raw)); STARTERS.forEach(id => { if (!save.owned.includes(id)) save.owned.push(id); }); save.toys = save.toys.filter(id => TOYS.some(t => t.id === id)); TOYS.forEach(t => { if (!t.price && !save.toys.includes(t.id)) save.toys.push(t.id); }); } catch (e) { /* stockage indisponible */ }
  return save;
}
export function persist() { try { localStorage.setItem(KEY, JSON.stringify(save)); } catch (e) { /* ignore */ } }

export function playerStats() {
  return { hp: 100 + 12 * save.up.armor, dmgMul: 1 + 0.06 * save.up.power, fuel: 1 + 0.25 * save.up.fuel };
}
export function worldUnlocked(id) {
  const i = WORLD_ORDER.indexOf(id);
  return i <= 0 || !!save.stars[WORLD_ORDER[i - 1] + '-3'];
}
export function stageUnlocked(world, i) {
  if (!worldUnlocked(world)) return false;
  return i === 0 || !!save.stars[world + '-' + (i - 1)];
}
