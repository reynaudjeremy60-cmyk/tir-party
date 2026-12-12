"""Zones : la cuisine, la salle de bain, le grenier, la cabane dans l'arbre (36 x 12 unités chacune)."""
import sys, math, random
sys.path.insert(0, '/home/claude/render')
from tp3d import *
import toys as T
import bpy, bmesh
from zones1 import speckle, hill, sky, cloud, sun_lights, tree

OUT = '/home/claude/render/out/'
WU, HU = 36.0, 12.0
P = T.P; F = T.F; E = T.E
TOYC = ['#EF4B3F', '#4F8DF5', '#FFC533', '#35C2A1', '#B06BE8', '#FF8A3D', '#FF8FC7']
def G(c='#BFE6FF'): return mat('glass', c, rough=0.08, coat=1.0)
def M(c='#C9CEDA'): return P(c, rough=0.22, metal=1.0)

def tiles(c1, c2, size=1.5, y=9.8, z0=-2, z1=14):
    box('wall', -8, 44, z0, z1, y, y + 0.1, P(c1, rough=0.35, coat=0.5), bevel=0)
    j = P(c2, rough=0.8, coat=0)
    x = -8.0
    while x < 44: box('jv', x, x + 0.07, z0, z1, y - 0.03, y, j, bevel=0); x += size
    z = z0
    while z < z1: box('jh', -8, 44, z, z + 0.07, y - 0.03, y, j, bevel=0); z += size
def pipe(pts, r, m):
    for a, b in zip(pts, pts[1:]): stick('pipe', a, b, r, m)
    for p in pts: E(p, (r, r, r), m)

# =============================== LA CUISINE ===============================
def terrain_cuisine():
    wd = wood('cab', '#E9C48A', '#C4955A'); top = speckle('top', '#F3EFE6', '#DDD6C8', scale=30, rough=0.3)
    steel = M(); blk = P('#2B2F44', rough=0.5)
    # plan de travail de gauche
    box('cab1', -1, 14.0, -1, 3.5, 0.1, 0.9, wd, bevel=0.05); box('top1', -1, 14.6, 3.5, 3.85, 0.05, 0.95, top, bevel=0.06)
    for x in (0.4, 3.8, 7.2, 10.6): box('door', x, x + 3.0, 0.0, 3.0, 0.05, 0.12, P('#35C2A1', rough=0.45), bevel=0.06); E((x + 2.6, 0.03, 2.4), (0.14, 0.1, 0.14), steel)
    # grille-pain et ses tartines
    box('toaster', 1.2, 4.2, 3.85, 5.5, 0.15, 0.85, P('#EF4B3F', rough=0.25, coat=0.8), bevel=0.3, seg=5)
    for x in (2.0, 3.0): box('toast', x, x + 0.45, 5.2, 6.3, 0.25, 0.75, speckle('toast', '#E8B56B', '#C98B3F', scale=25), bevel=0.12, seg=4)
    box('lever', 4.2, 4.5, 4.6, 4.85, 0.4, 0.6, blk, bevel=0.04)
    # saladier de fruits
    prism('bowl', [(5.6, 5.0), (9.2, 5.0), (8.5, 3.85), (6.3, 3.85)], 0.15, 0.85, P('#4F8DF5', rough=0.25, coat=0.8), bevel=0.1)
    for (x, z, r, c) in [(6.4, 5.25, 0.5, '#EF4B3F'), (7.4, 5.35, 0.55, '#FF8A3D'), (8.4, 5.25, 0.5, '#7BC043'), (6.9, 5.95, 0.45, '#FFC533'), (7.9, 6.0, 0.45, '#EF4B3F')]:
        E((x, 0.5, z), (r, r, r * 0.95), P(c, rough=0.35, coat=0.5))
    # boîte de céréales et bouteille de lait
    box('cereal', 10.4, 12.2, 3.85, 7.0, 0.2, 0.8, P('#FFC533', rough=0.5), bevel=0.04); box('cerband', 10.4, 12.2, 5.6, 6.5, 0.18, 0.82, P('#EF4B3F', rough=0.5), bevel=0.02)
    E((11.3, 0.17, 4.8), (0.5, 0.05, 0.5), P('#FFF4D6')); cyl('milk', (13.3, 0.5, 4.75), 0.5, 1.8, P('#FFFFFF', rough=0.25, coat=0.8), bevel=0.1); cyl('milkn', (13.3, 0.5, 5.9), 0.26, 0.5, P('#FFFFFF', rough=0.25), bevel=0.04); cyl('milkc', (13.3, 0.5, 6.22), 0.3, 0.18, P('#4F8DF5'), bevel=0.04)
    # évier : deux parois, le robinet passe au-dessus
    box('sinkl', 14.0, 14.6, -1, 3.5, 0.1, 0.9, steel, bevel=0.04); box('sinkr', 19.4, 20.0, -1, 3.5, 0.1, 0.9, steel, bevel=0.04)
    pipe([(19.75, 0.5, 3.8), (19.75, 0.5, 7.2), (19.0, 0.5, 7.9), (17.6, 0.5, 7.9), (17.0, 0.5, 7.3)], 0.2, steel)
    box('handle', 20.0, 20.9, 4.6, 4.85, 0.35, 0.65, steel, bevel=0.08)
    E((16.0, 0.5, 2.55), (0.9, 0.5, 0.3), P('#FFE066', rough=0.9, coat=0)); box('spg', 15.2, 16.8, 2.45, 2.75, 0.3, 0.7, P('#35C2A1', rough=0.9, coat=0), bevel=0.08)
    # cuisinière
    box('stove', 20.0, 29.2, -1, 3.5, 0.1, 0.9, P('#F3F4F8', rough=0.3, coat=0.6), bevel=0.05); box('hob', 20.0, 29.4, 3.5, 3.85, 0.05, 0.95, blk, bevel=0.05)
    box('oven', 21.2, 28.0, 0.2, 2.6, 0.04, 0.12, P('#2B2F44', rough=0.2, coat=0.9), bevel=0.1); box('ohandle', 21.6, 27.6, 2.75, 2.95, 0.0, 0.1, steel, bevel=0.05)
    for x in (22.0, 24.0, 26.0): cyl('knob', (x, 0.04, 3.2), 0.2, 0.1, P('#EF4B3F'), axis='Y')
    cyl('pot', (22.6, 0.5, 4.85), 1.4, 2.0, P('#B06BE8', rough=0.25, coat=0.8), bevel=0.08); cyl('lid', (22.6, 0.5, 5.95), 1.5, 0.2, P('#9A55D6', rough=0.25, coat=0.8), bevel=0.06); E((22.6, 0.5, 6.25), (0.28, 0.28, 0.22), blk)
    for x in (20.95, 24.25): box('ear', x - 0.25, x + 0.25, 5.2, 5.4, 0.35, 0.65, blk, bevel=0.06)
    cyl('pan', (26.6, 0.5, 4.2), 1.3, 0.7, blk, r2=1.45, bevel=0.05); box('panh', 27.9, 31.0, 4.35, 4.6, 0.38, 0.62, P('#EF4B3F', rough=0.4), bevel=0.1, seg=4)
    E((26.3, 0.5, 4.6), (0.7, 0.6, 0.12), P('#FFFFFF', rough=0.6)); E((26.3, 0.5, 4.7), (0.3, 0.3, 0.14), P('#FFC533', rough=0.4))
    # étagère à épices
    box('spice', 21.0, 28.0, 8.0, 8.3, 0.1, 0.9, wood('sp', '#C98B4B', '#8E5A2B'), bevel=0.05)
    for x in (21.6, 27.2): prism('sbr', [(x, 8.0), (x + 0.5, 8.0), (x + 0.25, 7.5)], 0.3, 0.7, wood('sp2', '#8E5A2B', '#6B4424'))
    for i, c in enumerate(['#EF4B3F', '#FFC533', '#7BC043', '#FF8A3D']): cyl('jar', (22.2 + i * 1.1, 0.5, 8.75), 0.36, 0.9, G('#FFF4D6'), bevel=0.05); cyl('jarf', (22.2 + i * 1.1, 0.5, 8.6), 0.3, 0.5, P(c, rough=0.8)); cyl('jarl', (22.2 + i * 1.1, 0.5, 9.27), 0.38, 0.16, P('#8E5A2B'), bevel=0.03)
    # réfrigérateur
    box('fridge', 31.6, 37, -1, 7.2, 0.1, 0.9, P('#DCEBF7', rough=0.25, coat=0.8), bevel=0.2, seg=5); box('fline', 31.6, 37, 4.2, 4.28, 0.08, 0.12, P('#9FB4C7'), bevel=0)
    box('fh1', 32.1, 32.35, 4.7, 6.4, 0.0, 0.1, steel, bevel=0.06); box('fh2', 32.1, 32.35, 1.6, 3.8, 0.0, 0.1, steel, bevel=0.06)
    for (x, z, c) in [(33.6, 5.9, '#EF4B3F'), (34.6, 5.3, '#FFC533'), (35.2, 6.3, '#35C2A1'), (33.9, 2.9, '#B06BE8')]: cyl('magnet', (x, 0.06, z), 0.25, 0.08, P(c), axis='Y')
    cyl('cookie', (34.3, 0.5, 7.9), 0.8, 1.3, G('#FFE9C2'), bevel=0.1); cyl('cookl', (34.3, 0.5, 8.65), 0.7, 0.2, P('#EF4B3F'), bevel=0.05)

def bg_cuisine():
    tiles('#FFF7EA', '#E6D8C0', 1.5)
    box('floor', -8, 44, -1.2, 0.6, 2.0, 9.8, P('#E8C9A0', rough=0.6), bevel=0)
    box('water', 14.2, 19.8, -2, 2.45, 1.0, 2.2, mat('wat', '#3FA9E0', rough=0.05, coat=1.0, emit='#3FA9E0', strength=0.25), bevel=0)
    box('sinkback', 14.0, 20.0, -2, 3.6, 2.2, 2.4, M('#AEB6C4'), bevel=0)
    # fenêtre, horloge, ustensiles suspendus, placards du haut
    box('wframe', 13.0, 21.0, 5.0, 10.6, 9.5, 9.8, P('#FFFFFF', rough=0.4), bevel=0.08); box('wglass', 13.4, 20.6, 5.4, 10.2, 9.45, 9.5, mat('sk', '#9FD8FF', emit='#BFE6FF', strength=1.0), bevel=0)
    box('wbar', 16.9, 17.1, 5.4, 10.2, 9.4, 9.45, P('#FFFFFF'), bevel=0); box('wbar2', 13.4, 20.6, 7.7, 7.9, 9.36, 9.4, P('#FFFFFF'), bevel=0)
    for x in (12.2, 20.2): box('curt', x, x + 1.6, 5.0, 10.9, 9.2, 9.4, P('#EF4B3F', rough=0.8, coat=0), bevel=0.2, seg=4)
    cyl('clock', (5.5, 9.6, 8.6), 1.3, 0.2, P('#35C2A1'), axis='Y'); cyl('clockf', (5.5, 9.45, 8.6), 1.1, 0.1, P('#FFF4D6'), axis='Y')
    stick('h1', (5.5, 9.38, 8.6), (5.5, 9.38, 9.4), 0.05, P('#2B2F44')); stick('h2', (5.5, 9.38, 8.6), (6.1, 9.38, 8.3), 0.05, P('#2B2F44'))
    box('rail', 23.0, 31.0, 9.6, 9.75, 9.3, 9.5, M(), bevel=0.03)
    for i, c in enumerate(['#EF4B3F', '#FFC533', '#35C2A1', '#4F8DF5']):
        x = 24 + i * 1.8; stick('ut', (x, 9.4, 9.6), (x, 9.4, 7.6), 0.07, P(c)); E((x, 9.4, 7.2), (0.4, 0.1, 0.55), P(c))
    for x in (-6, -1.2, 29.6, 34.4, 39.2): box('upc', x, x + 4.4, 9.9, 14, 8.6, 9.8, wood('up', '#E9C48A', '#C4955A'), bevel=0.06)

# =============================== LA SALLE DE BAIN ===============================
def terrain_bain():
    white = P('#FAFCFF', rough=0.2, coat=0.9); steel = M(); wd = wood('bw', '#D9B37C', '#B08850')
    # meuble du lavabo
    box('vanity', -1, 8.0, -1, 3.6, 0.1, 0.9, wd, bevel=0.05); box('vtop', -1, 8.4, 3.6, 3.95, 0.05, 0.95, white, bevel=0.08)
    for x in (0.5, 4.3): box('vdoor', x, x + 3.3, 0.2, 3.1, 0.05, 0.12, P('#4F8DF5', rough=0.45), bevel=0.06); E((x + 2.9, 0.03, 2.5), (0.14, 0.1, 0.14), steel)
    cyl('mug', (2.0, 0.5, 4.6), 0.6, 1.3, P('#35C2A1', rough=0.3, coat=0.7), bevel=0.06)
    stick('tb1', (1.8, 0.5, 4.6), (1.2, 0.5, 7.0), 0.1, P('#EF4B3F')); box('tbh1', 0.95, 1.35, 6.9, 7.6, 0.4, 0.6, P('#FFFFFF', rough=0.9), bevel=0.05)
    stick('tb2', (2.2, 0.5, 4.6), (2.9, 0.5, 6.9), 0.1, P('#FFC533')); box('tbh2', 2.75, 3.15, 6.8, 7.5, 0.4, 0.6, P('#FFFFFF', rough=0.9), bevel=0.05)
    box('soap', 4.4, 5.8, 3.95, 4.5, 0.25, 0.75, P('#FF8FC7', rough=0.3, coat=0.6), bevel=0.2, seg=5)
    cyl('tube', (7.0, 0.5, 4.15), 0.26, 1.6, P('#4F8DF5', rough=0.35, coat=0.6), axis='X', r2=0.12); cyl('tcap', (6.1, 0.5, 4.15), 0.2, 0.3, P('#FFFFFF'), axis='X')
    # étagère murale et flacons
    box('wshelf', 1.5, 7.0, 8.3, 8.58, 0.1, 0.9, white, bevel=0.05)
    for i, (c, h) in enumerate([('#B06BE8', 1.4), ('#FFC533', 1.0), ('#35C2A1', 1.6)]): cyl('bottle', (2.6 + i * 1.6, 0.5, 8.58 + h / 2), 0.42, h, P(c, rough=0.25, coat=0.8), bevel=0.1); cyl('bcap', (2.6 + i * 1.6, 0.5, 8.7 + h), 0.2, 0.3, P('#FFFFFF'), bevel=0.04)
    # baignoire vue en coupe : deux bords, de l'eau entre les deux
    box('tubl', 10.0, 10.9, -1, 4.3, 0.1, 0.9, white, bevel=0.2, seg=5); box('tubr', 25.1, 26.0, -1, 4.3, 0.1, 0.9, white, bevel=0.2, seg=5)
    box('riml', 9.7, 11.2, 4.1, 4.5, 0.05, 0.95, white, bevel=0.15, seg=4); box('rimr', 24.8, 26.3, 4.1, 4.5, 0.05, 0.95, white, bevel=0.15, seg=4)
    # jouets de bain qui flottent
    yel = P('#FFD23F', rough=0.3, coat=0.7)
    E((13.6, 0.5, 4.0), (1.3, 0.6, 0.8), yel); E((14.5, 0.5, 5.0), (0.6, 0.55, 0.58), yel); E((15.15, 0.5, 4.95), (0.3, 0.2, 0.13), P('#FF8A3D')); E((12.4, 0.5, 4.5), (0.4, 0.3, 0.3), yel)
    E((14.7, 0.08, 5.15), (0.08, 0.05, 0.09), P('#2B2F44'))
    prism('hull', [(17.6, 4.3), (21.6, 4.3), (20.9, 3.3), (18.3, 3.3)], 0.15, 0.85, P('#EF4B3F', rough=0.3, coat=0.7), bevel=0.08)
    box('cabin', 18.9, 20.3, 4.3, 5.1, 0.25, 0.75, P('#FFFFFF', rough=0.3, coat=0.6), bevel=0.08); cyl('funnel', (19.6, 0.5, 5.5), 0.28, 0.8, P('#4F8DF5'), bevel=0.04)
    for (x, z, r) in [(22.6, 3.75, 0.5), (23.3, 3.9, 0.6), (24.0, 3.75, 0.5), (23.0, 4.35, 0.42), (23.7, 4.4, 0.4), (16.3, 3.7, 0.4), (16.8, 3.85, 0.45)]: E((x, 0.5, z), (r, r * 0.8, r), P('#FFFFFF', rough=0.15, coat=1.0))
    # douche : la colonne monte et le pommeau avance au-dessus du bain
    pipe([(25.55, 0.5, 4.5), (25.55, 0.5, 9.4), (22.6, 0.5, 9.4)], 0.16, steel); prism('head', [(21.6, 9.0), (23.6, 9.0), (23.2, 9.5), (22.0, 9.5)], 0.25, 0.75, steel, bevel=0.06)
    box('tap', 24.0, 25.2, 5.2, 5.5, 0.3, 0.7, steel, bevel=0.1)
    # panier à linge, serviettes
    box('basket', 27.6, 30.6, -1, 3.3, 0.1, 0.9, speckle('wick', '#D9A866', '#B98545', scale=40), bevel=0.2, seg=4); box('brim', 27.4, 30.8, 3.2, 3.55, 0.05, 0.95, wood('wk', '#B98545', '#8E5A2B'), bevel=0.1)
    for i, c in enumerate(['#35C2A1', '#FFFFFF', '#FF8FC7']): box('towel', 27.8 + i * 0.1, 30.4 - i * 0.1, 3.55 + i * 0.42, 3.97 + i * 0.42, 0.15, 0.85, F(c), bevel=0.16, seg=5)
    # toilettes
    box('wcfoot', 32.2, 34.0, -1, 2.2, 0.2, 0.8, white, bevel=0.3, seg=5); prism('bowl', [(31.4, 3.2), (34.6, 3.2), (34.2, 2.0), (32.0, 2.0)], 0.12, 0.88, white, bevel=0.2)
    box('wclid', 31.3, 34.6, 3.2, 3.5, 0.1, 0.9, P('#4F8DF5', rough=0.3, coat=0.7), bevel=0.12, seg=4)
    box('tank', 34.5, 37, -1, 5.6, 0.15, 0.85, white, bevel=0.2, seg=5); box('tanklid', 34.3, 37, 5.6, 5.9, 0.1, 0.9, white, bevel=0.1); cyl('flush', (35.6, 0.5, 6.0), 0.25, 0.16, steel, bevel=0.04)
    cyl('roll', (35.9, 0.5, 6.55), 0.55, 0.7, P('#FFFFFF', rough=0.95, coat=0), axis='Y', bevel=0.04); cyl('rollc', (35.9, 0.12, 6.55), 0.2, 0.06, P('#D9B37C'), axis='Y')

def bg_bain():
    tiles('#D8F3F0', '#A9D8D3', 1.5)
    box('floor', -8, 44, -1.2, 0.6, 2.0, 9.8, P('#BFD9E8', rough=0.4, coat=0.5), bevel=0)
    box('water', 10.2, 25.8, -2, 3.55, 1.0, 2.2, mat('wat', '#49B6E8', rough=0.05, coat=1.0, emit='#49B6E8', strength=0.25), bevel=0)
    box('tubback', 10.0, 26.0, -2, 4.3, 2.2, 2.5, P('#FAFCFF', rough=0.2, coat=0.9), bevel=0.1)
    box('mirror', 1.0, 7.5, 5.2, 10.4, 9.55, 9.8, P('#FFFFFF', rough=0.3), bevel=0.2, seg=4); box('mglass', 1.4, 7.1, 5.6, 10.0, 9.5, 9.55, mat('mg', '#CFEAFF', rough=0.05, metal=0.6, emit='#CFEAFF', strength=0.5), bevel=0.1)
    box('wframe', 13.5, 21.5, 6.6, 11.0, 9.5, 9.8, P('#FFFFFF', rough=0.4), bevel=0.08); box('wglass', 13.9, 21.1, 7.0, 10.6, 9.45, 9.5, mat('sk', '#C9ECFF', emit='#DDF4FF', strength=1.0), bevel=0)
    box('wbar', 17.4, 17.6, 7.0, 10.6, 9.4, 9.45, P('#FFFFFF'), bevel=0)
    box('rack', 27.5, 33.5, 8.6, 8.8, 9.3, 9.6, M(), bevel=0.05); box('rt1', 28.0, 30.2, 6.2, 8.75, 9.2, 9.4, F('#FFC533'), bevel=0.1, seg=4); box('rt2', 30.8, 33.0, 6.8, 8.75, 9.2, 9.4, F('#B06BE8'), bevel=0.1, seg=4)
    box('mat', 27.0, 34.5, 0.6, 0.7, 3.0, 6.0, F('#35C2A1'), bevel=0.04)

# =============================== LE GRENIER ===============================
def terrain_grenier():
    fl = wood('fl', '#B98A55', '#8A6238', scale=0.6); dk = wood('dk', '#8A5E35', '#5E3F22')
    box('floorL', -1, 13.6, -1, 1.0, 0.05, 0.95, fl, bevel=0.04); box('floorR', 15.6, 37, -1, 1.0, 0.05, 0.95, fl, bevel=0.04)
    # malle
    box('trunk', 1.0, 6.6, 1.0, 2.9, 0.1, 0.9, P('#3E8E7E', rough=0.5, coat=0.2), bevel=0.08)
    cyl('trunklid', (3.8, 0.5, 2.9), 0.9, 5.6, P('#35A08C', rough=0.5, coat=0.2), axis='X'); 
    for x in (1.6, 3.8, 6.0): box('strap', x - 0.15, x + 0.15, 1.0, 3.82, 0.07, 0.93, P('#8E5A2B', rough=0.6), bevel=0.02)
    box('lock', 3.5, 4.1, 2.5, 3.1, 0.0, 0.1, P('#FFC533', rough=0.25, metal=1.0), bevel=0.05)
    # cartons en escalier
    cb = speckle('cb', '#D9A866', '#C4914F', scale=14); cb2 = speckle('cb2', '#CFA05E', '#B98545', scale=14)
    box('c1', 8.0, 11.0, 1.0, 3.2, 0.1, 0.9, cb, bevel=0.04); box('c2', 11.0, 13.4, 1.0, 4.6, 0.1, 0.9, cb2, bevel=0.04); box('c3', 8.4, 10.4, 3.2, 4.8, 0.15, 0.85, cb2, bevel=0.04); box('c4', 11.3, 13.1, 4.6, 6.2, 0.15, 0.85, cb, bevel=0.04)
    for (a, b, z) in [(8.0, 11.0, 3.0), (11.0, 13.4, 4.4), (8.4, 10.4, 4.6), (11.3, 13.1, 6.0)]: box('tape', a, b, z, z + 0.2, 0.08, 0.92, P('#F4E3C0', rough=0.7), bevel=0)
    # valises empilées
    box('s1', 16.2, 20.4, 1.0, 2.4, 0.1, 0.9, P('#C8553D', rough=0.5, coat=0.2), bevel=0.2, seg=4); box('s2', 16.8, 20.0, 2.4, 3.6, 0.15, 0.85, P('#4F8DF5', rough=0.5, coat=0.2), bevel=0.2, seg=4)
    for (x, z) in [(17.2, 1.7), (19.4, 1.7), (17.6, 3.0), (19.2, 3.0)]: box('clasp', x - 0.15, x + 0.15, z - 0.2, z + 0.2, 0.04, 0.12, P('#FFC533', rough=0.25, metal=1.0), bevel=0.04)
    # guéridon et mappemonde
    box('gtop', 21.4, 25.4, 3.3, 3.6, 0.1, 0.9, dk, bevel=0.06); box('gleg', 23.0, 23.8, 1.0, 3.3, 0.3, 0.7, dk, bevel=0.1)
    cyl('gbase', (23.4, 0.5, 3.75), 0.6, 0.3, P('#FFC533', rough=0.25, metal=1.0), bevel=0.05); stick('gaxis', (23.4, 0.5, 3.8), (23.4, 0.5, 4.3), 0.08, P('#FFC533', rough=0.25, metal=1.0))
    E((23.4, 0.5, 5.3), (1.1, 1.1, 1.1), speckle('globe', '#4F8DF5', '#57B56A', scale=1.6, rough=0.3))
    # commode, radio, bougie
    box('chest', 27.0, 33.0, 1.0, 5.0, 0.1, 0.9, dk, bevel=0.06); box('chtop', 26.7, 33.3, 5.0, 5.3, 0.05, 0.95, wood('ct', '#A8743F', '#77502B'), bevel=0.06)
    for i in range(3): box('drawer', 27.4, 32.6, 1.4 + i * 1.2, 2.4 + i * 1.2, 0.05, 0.12, wood('dr', '#A8743F', '#77502B'), bevel=0.05); E((30.0, 0.02, 1.9 + i * 1.2), (0.18, 0.1, 0.18), P('#FFC533', rough=0.25, metal=1.0))
    box('radio', 27.6, 30.2, 5.3, 6.9, 0.2, 0.8, P('#EF4B3F', rough=0.35, coat=0.6), bevel=0.25, seg=5); cyl('spk', (28.4, 0.17, 6.1), 0.5, 0.06, P('#2B2F44', rough=0.8), axis='Y')
    for z in (5.8, 6.3): cyl('dial', (29.6, 0.17, z), 0.18, 0.08, P('#FFF4D6'), axis='Y')
    stick('ant', (30.0, 0.5, 6.9), (30.9, 0.5, 8.4), 0.04, M())
    cyl('candle', (32.0, 0.5, 5.9), 0.25, 1.2, P('#FFF4D6', rough=0.5), bevel=0.04); E((32.0, 0.5, 6.7), (0.12, 0.12, 0.22), mat('flame', '#FFC533', emit='#FFB020', strength=4))
    # tonneau, poutre et lanterne
    cyl('barrel', (35.0, 0.5, 2.1), 1.0, 2.2, wood('br', '#A8743F', '#77502B'), bevel=0.1)
    for z in (1.5, 2.7): cyl('hoop', (35.0, 0.5, z), 1.04, 0.16, M('#8E97A8'))
    box('beam', 14.0, 26.0, 8.5, 8.95, 0.1, 0.9, dk, bevel=0.05)
    for (a, b) in [((14.4, 0.5, 8.9), (12.6, 0.5, 12.6)), ((25.6, 0.5, 8.9), (27.4, 0.5, 12.6))]: stick('brace', a, b, 0.16, dk)
    stick('lcord', (20.0, 0.5, 8.5), (20.0, 0.5, 7.4), 0.03, P('#2B2F44')); cyl('lant', (20.0, 0.5, 6.9), 0.4, 0.9, G('#FFE9A8'), bevel=0.05); cyl('lcap', (20.0, 0.5, 7.4), 0.45, 0.12, P('#2B2F44'), bevel=0.03); cyl('lbase', (20.0, 0.5, 6.42), 0.45, 0.12, P('#2B2F44'), bevel=0.03)
    E((20.0, 0.5, 6.9), (0.15, 0.15, 0.22), mat('flame', '#FFC533', emit='#FFB020', strength=5))

def bg_grenier():
    box('wall', -8, 44, -2, 14, 9.8, 9.9, wood('gw', '#8A6642', '#6B4C2E', scale=0.5), bevel=0)
    dk = wood('gdk', '#6B4424', '#4A2E18')
    for x in range(-8, 44, 4): box('stud', x, x + 0.4, -2, 14, 9.5, 9.8, dk, bevel=0.03)
    for (a, b) in [((-6, 9.3, 6.5), (18, 9.3, 14.5)), ((42, 9.3, 6.5), (18, 9.3, 14.5))]: stick('rafter', a, b, 0.35, dk)
    box('floor', -8, 44, -1.2, 0.9, 2.0, 9.8, wood('gfl', '#9A7046', '#77502B', scale=0.5), bevel=0)
    cyl('oeil', (18, 9.6, 9.6), 1.9, 0.3, dk, axis='Y'); cyl('oeilg', (18, 9.42, 9.6), 1.55, 0.1, mat('moon', '#BFE0FF', emit='#CFE8FF', strength=2.2), axis='Y')
    box('ob1', 17.9, 18.1, 8.05, 11.15, 9.3, 9.36, dk, bevel=0); box('ob2', 16.45, 19.55, 9.5, 9.7, 9.24, 9.3, dk, bevel=0)
    rnd = random.Random(3)
    for x0 in (-5.5, 2.5, 26.5, 34.5):
        x = x0
        for k in range(3):
            w = rnd.uniform(1.6, 2.6); h = rnd.uniform(1.2, 2.4); box('bgbox', x, x + w, 0.9, 0.9 + h, 7.2, 8.8, speckle('bgc', '#B98545', '#9A6E3A', scale=10), bevel=0.05)
            if k < 2: box('bgbox2', x + 0.2, x + w - 0.3, 0.9 + h, 0.9 + h + rnd.uniform(0.8, 1.5), 7.4, 8.6, speckle('bgc2', '#A87B45', '#8A6238', scale=10), bevel=0.05)
            x += w + 0.3
    box('frame', 7.0, 10.0, 5.0, 8.6, 9.4, 9.6, P('#C9A227', rough=0.3, metal=1.0), bevel=0.15); box('canvas', 7.4, 9.6, 5.4, 8.2, 9.36, 9.4, P('#5E8A7A', rough=0.9), bevel=0)
    cyl('wheel', (13.5, 8.6, 2.6), 1.7, 0.2, dk, axis='Y'); cyl('wheelh', (13.5, 8.45, 2.6), 1.3, 0.1, wood('gw', '#8A6642', '#6B4C2E', scale=0.5), axis='Y')

# =============================== LA CABANE DANS L'ARBRE ===============================
def sol(x): return 2.3 + 0.35 * math.sin(x * 0.7) + 0.1 * math.sin(x * 2.4)
def terrain_cabane():
    bark = speckle('bark', '#8A5E35', '#6B4424', scale=9); pl = wood('pl', '#E0B070', '#B98545'); pl2 = wood('pl2', '#C4955A', '#9A6E3A')
    leaf = speckle('leaf', '#4DAA4A', '#35893A', scale=4); rope = P('#E9D6A8', rough=0.9, coat=0)
    # premier arbre : tronc, plancher, toit de la cabane
    prism('trunk1', [(-1, -1), (3.4, -1), (3.0, 4.0), (-1, 4.0)], 0.1, 0.9, bark, bevel=0.2)
    box('deck1', -1, 13.2, 3.9, 4.25, 0.05, 0.95, pl, bevel=0.05)
    for x in range(1, 13, 2): box('gap', x, x + 0.05, 3.9, 4.26, 0.03, 0.06, P('#8E5A2B'), bevel=0)
    prism('strut', [(3.0, 1.2), (3.4, 1.0), (8.0, 3.9), (7.2, 3.9)], 0.3, 0.7, pl2)
    prism('roof', [(2.8, 7.0), (10.6, 7.0), (6.7, 9.6)], 0.05, 0.95, P('#EF4B3F', rough=0.5, coat=0.2), bevel=0.06)
    box('rpost', 12.6, 12.95, 4.25, 5.6, 0.3, 0.7, pl2, bevel=0.04); box('rail', 10.8, 13.1, 5.5, 5.72, 0.3, 0.7, pl2, bevel=0.04)
    box('crate', 10.9, 12.3, 4.25, 5.45, 0.2, 0.8, pl2, bevel=0.05)
    # pont de singe
    n = 14
    for i in range(n):
        t = (i + 0.5) / n; x = 13.3 + t * 7.5; z = 4.0 - 1.1 * math.sin(t * math.pi) + t * 0.6
        ob = box('plank', x - 0.24, x + 0.24, z, z + 0.16, 0.1, 0.9, pl, bevel=0.03)
    pts = [(13.2 + t * 7.7, 0.5, 5.6 - 0.9 * math.sin(t * math.pi) + t * 0.6) for t in [i / 16 for i in range(17)]]
    for a, b in zip(pts, pts[1:]): stick('hand', a, b, 0.05, rope)
    for i in range(1, 16, 2): t = i / 16; x = 13.2 + t * 7.7; stick('susp', (x, 0.5, pts[i][2]), (x, 0.5, 4.05 - 1.1 * math.sin(t * math.pi) + t * 0.6), 0.03, rope)
    # deuxième arbre : tronc, plate-forme, feuillage, pneu suspendu
    prism('trunk2', [(23.4, -1), (26.4, -1), (26.0, 4.5), (23.8, 4.5)], 0.1, 0.9, bark, bevel=0.2)
    box('deck2', 20.9, 28.6, 4.5, 4.85, 0.05, 0.95, pl, bevel=0.05)
    for (a, b) in [((23.8, 0.5, 2.6), (21.4, 0.5, 4.5)), ((26.0, 0.5, 2.6), (28.1, 0.5, 4.5))]: stick('br', a, b, 0.16, pl2)
    cyl('keg', (27.4, 0.5, 5.45), 0.55, 1.2, wood('kg', '#A8743F', '#77502B'), bevel=0.08)
    for (x, z, r) in [(22.6, 9.0, 1.2), (24.4, 9.5, 1.5), (26.3, 9.1, 1.3), (25.2, 8.5, 1.1), (23.6, 8.4, 1.0)]: E((x, 0.5, z), (r, 0.45, r * 0.72), leaf)
    stick('trope', (29.4, 0.5, 8.9), (29.4, 0.5, 6.6), 0.04, rope); stick('branch', (26.8, 0.5, 9.0), (29.8, 0.5, 8.95), 0.14, bark)
    bm = bmesh.new(); 
    tyre = bpy.data.meshes.new('tyre'); bmesh.ops.create_cone(bm, cap_ends=False, segments=32, radius1=0.75, radius2=0.75, depth=0.5); bm.to_mesh(tyre); bm.free()
    cyl('tyre', (29.4, 0.5, 5.85), 0.85, 0.5, P('#2B2F44', rough=0.7, coat=0), axis='Y', bevel=0.2); cyl('tyreh', (29.4, 0.22, 5.85), 0.42, 0.06, P('#555C74', rough=0.8, coat=0), axis='Y')
    # sol à droite : herbe, échelle, seau
    hill(30.6, 37, sol, speckle('gr', '#56B047', '#3A9036', scale=7))
    for x in (30.9, 31.9): stick('lad', (x - 2.6, 0.5, 4.85), (x, 0.5, 2.3), 0.07, pl2)
    for i in range(5): t = (i + 0.5) / 5; stick('rung', (28.3 + t * 2.6, 0.5, 4.85 - t * 2.55), (29.3 + t * 2.6, 0.5, 4.85 - t * 2.55), 0.05, pl2)
    cyl('bucket', (33.6, 0.5, sol(33.6) + 0.5), 0.5, 1.0, P('#4F8DF5', rough=0.3, coat=0.7), r2=0.65, bevel=0.03)
    E((35.3, 0.5, sol(35.3) + 0.45), (0.55, 0.55, 0.55), P('#EF4B3F', rough=0.3, coat=0.7))

def bfar(x): return 2.6 + 0.6 * math.sin(x * 0.25 + 1) + 0.25 * math.sin(x * 0.7)
def bg_cabane():
    sky('#55B8F5', '#DDF4FF'); cloud(15, 10.6, 1.1); cloud(31, 9.8, 0.9)
    hill(-8, 44, bfar, speckle('farg', '#6CBF5A', '#4FA648', scale=3), y0=8.4, y1=9.6, round_front=False)
    bark = speckle('bbark', '#7A5230', '#5E3F22', scale=9); leaf = speckle('bleaf', '#3E9A4A', '#2C7A3A', scale=3)
    # tronc et feuillage du premier arbre, corps de la cabane
    prism('t1', [(-1, 4.0), (3.0, 4.0), (2.2, 14), (-1, 14)], 1.6, 2.4, bark, bevel=0.1)
    box('hut', 3.8, 9.6, 4.25, 7.2, 1.4, 2.2, wood('hut', '#D9A866', '#B98545'), bevel=0.05); box('hwin', 5.0, 6.6, 5.2, 6.5, 1.34, 1.4, mat('hw', '#2B2F44', rough=0.3), bevel=0.05)
    box('hdoor', 7.4, 8.8, 4.25, 6.6, 1.34, 1.4, P('#35C2A1', rough=0.5), bevel=0.05)
    for (x, z, r) in [(-2, 11.5, 3.0), (2.5, 12.2, 2.6), (7, 12.0, 2.8), (11, 11.4, 2.2), (4.5, 10.6, 1.6)]: E((x, 4.5, z), (r, 1.6, r * 0.75), leaf)
    prism('t2', [(23.9, 4.6), (25.9, 4.6), (25.6, 14), (24.2, 14)], 1.6, 2.4, bark, bevel=0.1)
    for (x, z, r) in [(21, 11.6, 2.6), (25, 12.2, 3.0), (29.5, 11.4, 2.5), (33, 12.0, 2.2)]: E((x, 4.5, z), (r, 1.6, r * 0.75), leaf)
    for x in (9.5, 16.5, 20.5, 34.5, 38): tree(x, 8.2, bfar(x) - 0.3, 1.5)
    box('meadow', -8, 44, -1.2, 2.2, 3.0, 8.5, speckle('mead', '#62B852', '#4FA648', scale=4), bevel=0)

ZONES = {'cuisine': (terrain_cuisine, bg_cuisine), 'bain': (terrain_bain, bg_bain), 'grenier': (terrain_grenier, bg_grenier), 'cabane': (terrain_cabane, bg_cabane)}

if __name__ == '__main__':
    test = 'test' in sys.argv
    for name in [a for a in sys.argv[1:] if a in ZONES]:
        ter, bg = ZONES[name]
        res = (900, 300, 16) if test else (3600, 1200, 56)
        reset(); setup(res[0], res[1], res[2], True, ambient=(0.8, 0.82, 1.0), amb_strength=0.33); camera(WU / 2, HU / 2, WU); sun_lights(); ter()
        if 'bgonly' not in sys.argv: render(OUT + 'terrain-' + name + '.png')
        res = (900, 300, 16) if test else (1800, 600, 72)
        reset(); setup(res[0], res[1], res[2], False, ambient=(0.8, 0.82, 1.0), amb_strength=0.33); camera(WU / 2, HU / 2, WU); sun_lights()
        before = set(bpy.context.scene.objects); ter()
        hide_from_camera([o for o in set(bpy.context.scene.objects) - before if o.type == 'MESH'])
        bg()
        if 'teronly' not in sys.argv: render(OUT + 'bg-' + name + '.png')
