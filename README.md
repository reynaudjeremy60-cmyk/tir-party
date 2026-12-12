# Tir Party

Bataille au tour par tour entre équipes de jouets, façon Worms, dans une chambre d'enfant. Jouable sur téléphone, tablette et ordinateur.

- Campagne contre l'ordinateur (2 mondes, 8 niveaux), partie rapide, duel à 2 sur le même écran
- Duel en ligne à deux, avec un code de partie (Supabase Realtime, aucune donnée enregistrée)
- 30 jouets à collectionner, équipes de 2 à 4 à placer sur le décor, 20 armes (à acheter ou à gagner), 3 améliorations, progression sauvegardée sur l'appareil
- Recul des explosions, dégâts de chute, saut, caisses surprises, lanceur articulé
- Grande carte « La chambre » (3600 × 1200) avec caméra qui suit l'action, vue d'ensemble et mort subite
- Site statique, sans étape de build : Phaser 4 (dans `vendor/`), tout le reste en JavaScript natif

Pour tester en local : `python3 -m http.server` puis ouvrir http://localhost:8000

## Graphismes

Les décors, tanks et projectiles sont des rendus 3D (Blender / Cycles), rangés dans `assets/`.
Les scripts qui les produisent sont dans `tools/rendu/` (`pip install bpy`, puis `python3 bureau.py`, `lit.py`, `sprites.py all`, `hero.py`, `post.py`).
