"""Zones d'intérieur : le magasin de jouets, la voiture (36 x 12 unités chacune)."""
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

def gift(x0, x1, z0, z1, col, rib='#FFFFFF', y0=0.1, y1=0.9):
    box('gift', x0, x1, z0, z1, y0, y1, P(col, rough=0.45, coat=0.3), bevel=0.06)
    xm = (x0 + x1) / 2; r = P(rib, rough=0.4)
    box('rib', xm - 0.16, xm + 0.16, z0 - 0.01, z1 + 0.02, y0 - 0.02, y1 + 0.02, r, bevel=0.01)
    zm = (z0 + z1) / 2; box('rib2', x0 - 0.01, x1 + 0.01, zm - 0.14, zm + 0.14, y0 - 0.02, y1 + 0.02, r, bevel=0.01)

# =============================== LE MAGASIN DE JOUETS ===============================
def terrain_magasin():
    wd = wood('shelf', '#E9BC7C', '#BE8A4E'); wd2 = wood('dark', '#A8743F', '#77502B')
    # grande étagère en escalier, fixée au bord gauche
    box('post', -1, 0.5, -1, 9.6, 0.1, 0.9, wd2, bevel=0.04)
    box('plinth', 0.3, 10.2, -1, 1.6, 0.1, 0.9, wd2, bevel=0.06)
    box('b1', 0.3, 8.0, 3.95, 4.25, 0.1, 0.9, wd, bevel=0.05); box('b2', 0.3, 5.6, 6.65, 6.95, 0.1, 0.9, wd, bevel=0.05)
    prism('br1', [(7.0, 3.95), (7.6, 3.95), (7.6, 3.5)], 0.3, 0.7, wd2); prism('br2', [(4.6, 6.65), (5.2, 6.65), (5.2, 6.2)], 0.3, 0.7, wd2)
    # jouets posés sur l'étagère
    gift(8.3, 9.7, 1.6, 2.8, '#EF4B3F'); E((6.2, 0.5, 2.25), (0.65, 0.65, 0.65), P('#4F8DF5', rough=0.25, coat=0.8))
    for i, (r, c) in enumerate([(0.62, '#EF4B3F'), (0.52, '#FFC533'), (0.42, '#35C2A1'), (0.32, '#4F8DF5')]):
        cyl('ring', (2.2, 0.5, 1.78 + i * 0.36), r, 0.34, P(c, rough=0.3, coat=0.7), bevel=0.12)
    cyl('drum', (6.4, 0.5, 4.75), 0.75, 1.0, P('#EF4B3F', rough=0.35), bevel=0.05); cyl('drumtop', (6.4, 0.5, 5.27), 0.78, 0.08, P('#FFF4D6'), bevel=0.02)
    gift(1.2, 2.5, 4.25, 5.4, '#B06BE8', '#FFC533'); gift(3.3, 4.5, 6.95, 8.0, '#35C2A1')
    E((1.6, 0.5, 7.5), (0.55, 0.55, 0.55), P('#FFC533', rough=0.3, coat=0.7))
    # table du petit train
    box('ttop', 11.6, 19.6, 3.1, 3.45, 0.1, 0.9, wd, bevel=0.05)
    for x in (12.0, 18.6): box('tleg', x, x + 0.6, -1, 3.1, 0.15, 0.85, wd2, bevel=0.04)
    box('trail', 11.9, 19.3, 3.45, 3.55, 0.3, 0.7, P('#8E6A44', rough=0.7), bevel=0.01)
    red = P('#EF4B3F', rough=0.3, coat=0.7); blu = P('#4F8DF5', rough=0.3, coat=0.7); yel = P('#FFC533', rough=0.3, coat=0.7); blk = P('#2B2F44', rough=0.5)
    box('loco', 12.3, 14.4, 3.75, 4.6, 0.15, 0.85, red, bevel=0.1); box('cab', 13.4, 14.4, 4.6, 5.5, 0.15, 0.85, blu, bevel=0.08)
    box('cabroof', 13.25, 14.55, 5.5, 5.68, 0.1, 0.9, yel, bevel=0.05); cyl('chim', (12.75, 0.5, 4.95), 0.2, 0.7, blk, r2=0.27)
    box('w1', 14.8, 16.5, 3.75, 4.4, 0.15, 0.85, yel, bevel=0.08); box('w2', 16.9, 18.6, 3.75, 4.4, 0.15, 0.85, P('#35C2A1', rough=0.3, coat=0.7), bevel=0.08)
    for x in (15.2, 15.65, 16.1): E((x, 0.5, 4.55), (0.26, 0.26, 0.26), P(TOYC[int(x * 7) % 7], rough=0.3))
    box('cargo', 17.2, 18.3, 4.4, 5.0, 0.2, 0.8, P('#B06BE8', rough=0.4), bevel=0.05)
    for x in (12.7, 13.9, 15.15, 16.15, 17.25, 18.25): cyl('wh', (x, 0.1, 3.75), 0.24, 0.1, blk, axis='Y'); cyl('hub', (x, 0.04, 3.75), 0.1, 0.05, yel, axis='Y')
    # balançoire suspendue au plafond
    box('swing', 13.6, 17.8, 7.9, 8.15, 0.15, 0.85, wd, bevel=0.05)
    for x in (13.9, 17.5): stick('rope', (x, 0.5, 8.1), (x, 0.5, 12.6), 0.05, P('#F4E3C0', rough=0.9))
    for i, dx in enumerate((-0.5, 0.5)):
        prism('star', [(15.7 + dx + 0.42 * math.cos(a * math.pi / 5 + math.pi / 2) * (1 if a % 2 == 0 else 0.45), 8.62 + 0.42 * math.sin(a * math.pi / 5 + math.pi / 2) * (1 if a % 2 == 0 else 0.45)) for a in range(10)], 0.4, 0.6, P('#FFC533', rough=0.3, coat=0.8), bevel=0.02)
    # montagne de cadeaux
    gift(21.2, 24.2, -1, 2.5, '#EF4B3F', '#FFC533'); gift(24.2, 27.6, -1, 4.0, '#4F8DF5')
    gift(24.9, 27.1, 4.0, 5.8, '#FFC533', '#EF4B3F'); gift(25.5, 26.7, 5.8, 6.9, '#35C2A1')
    for (x, z, c) in [(21.9, 6.4, '#FF8FC7'), (22.9, 7.2, '#35C2A1'), (23.6, 6.2, '#B06BE8')]:
        E((x, 0.5, z), (0.62, 0.5, 0.76), P(c, rough=0.2, coat=0.9)); stick('str', (x, 0.5, z - 0.75), (22.7, 0.5, 2.5), 0.025, P('#FFFFFF'))
    # comptoir et caisse
    box('counter', 29.0, 37, -1, 3.8, 0.1, 0.9, wood('ct', '#D79A5B', '#A8703A'), bevel=0.06); box('ctop', 28.6, 37, 3.8, 4.1, 0.05, 0.95, P('#FFF4D6', rough=0.3, coat=0.6), bevel=0.06)
    for x in (29.6, 31.8, 34.0): box('panel', x, x + 1.7, 0.2, 3.2, 0.06, 0.12, P('#35C2A1', rough=0.5), bevel=0.05)
    box('till', 30.2, 32.4, 4.1, 5.2, 0.15, 0.85, P('#EF4B3F', rough=0.3, coat=0.7), bevel=0.12)
    prism('screen', [(30.5, 5.2), (32.1, 5.2), (31.9, 6.0), (30.7, 6.0)], 0.25, 0.75, P('#2B2F44', rough=0.3), bevel=0.05)
    for i in range(4):
        for j in range(2): box('key', 30.5 + i * 0.42, 30.82 + i * 0.42, 4.35 + j * 0.38, 4.62 + j * 0.38, 0.1, 0.16, P('#FFF4D6'), bevel=0.03)
    cyl('jar', (33.6, 0.5, 4.75), 0.55, 1.3, mat('glass', '#BFE6FF', rough=0.1, coat=1.0), bevel=0.08); cyl('lid', (33.6, 0.5, 5.47), 0.5, 0.16, P('#FFC533'), bevel=0.04)
    for i in range(9): E((33.3 + (i % 3) * 0.3, 0.12, 4.35 + (i // 3) * 0.3), (0.13, 0.13, 0.13), P(TOYC[i % 7], rough=0.2))
    for i, c in enumerate(['#4F8DF5', '#FFC533', '#EF4B3F']): box('book', 34.6 + i * 0.05, 35.9 - i * 0.08, 4.1 + i * 0.3, 4.4 + i * 0.3, 0.15, 0.85, P(c, rough=0.5), bevel=0.03)

def bg_magasin():
    box('wall', -8, 44, -2, 14, 9.8, 9.9, P('#FFE3B5', rough=0.9, coat=0), bevel=0)
    for i in range(27): box('stripe', -8 + i * 2, -7.2 + i * 2, -2, 14, 9.74, 9.8, P('#FFD08A', rough=0.9, coat=0), bevel=0)
    box('floor', -8, 44, -1.2, 1.0, 2.0, 9.8, wood('fl', '#C9895A', '#A56A3F', scale=0.4), bevel=0)
    wd = wood('bs', '#C98B4B', '#8E5A2B'); rnd = random.Random(7)
    for z in (3.4, 6.1, 8.8):
        box('bshelf', -8, 44, z - 0.25, z, 8.6, 9.74, wd, bevel=0.03)
        x = -6.5
        while x < 43:
            s = rnd.uniform(0.9, 1.7); c = P(rnd.choice(TOYC), rough=0.5); k = rnd.random()
            if k < 0.45: box('bx', x, x + s, z, z + rnd.uniform(0.8, 1.9), 8.8, 9.5, c, bevel=0.06)
            elif k < 0.7: E((x + s / 2, 9.1, z + s * 0.45), (s * 0.45, s * 0.45, s * 0.45), c)
            elif k < 0.85: cyl('bc', (x + s / 2, 9.1, z + 0.6), s * 0.4, 1.2, c, bevel=0.05)
            else: prism('bt', [(x, z), (x + s, z), (x + s / 2, z + s * 1.1)], 8.9, 9.4, c)
            x += s + rnd.uniform(0.25, 0.8)
    # guirlande de fanions
    for i in range(30):
        x = -5 + i * 1.6; z = 11.6 - 0.5 * math.sin((i % 10) / 9 * math.pi)
        prism('flag', [(x - 0.45, z), (x + 0.45, z), (x, z - 0.95)], 8.9, 8.95, P(TOYC[i % 7], rough=0.6), bevel=0.0)
    # gros jouets posés au sol du fond
    cyl('bigdrum', (20.2, 6.5, 1.9), 1.5, 1.8, P('#4F8DF5', rough=0.4), bevel=0.05)
    for i, c in enumerate(['#EF4B3F', '#FFC533', '#35C2A1']): box('blk', 9.5 + i * 0.5, 11.5 - i * 0.5 + 0.0, 1.0 + i * 1.3, 2.3 + i * 1.3, 5.6, 7.0, P(c, rough=0.4), bevel=0.08)

# =============================== LA VOITURE ===============================
def bench(x): return 3.75 + 0.22 * math.sin((x - 13) * 0.55) + 0.06 * math.sin(x * 2.3)
def terrain_voiture():
    fab = speckle('fabric', '#62739A', '#506088', scale=22); fab2 = speckle('fabric2', '#7284AC', '#62739A', scale=22)
    pl = P('#3A3F52', rough=0.6, coat=0.1); pl2 = P('#555C74', rough=0.55, coat=0.1)
    # plancher, dossier du siège avant et sa tablette
    box('floor', -1, 12.7, -1, 1.2, 0.1, 0.9, speckle('mat', '#2E3242', '#242838', scale=30), bevel=0.05)
    prism('fseat', [(0.8, 1.0), (4.7, 1.0), (5.0, 3.2), (4.4, 8.1), (2.3, 8.3), (1.3, 3.2)], 0.1, 0.9, fab, bevel=0.22)
    box('fhead', 2.3, 4.5, 8.75, 10.2, 0.15, 0.85, fab2, bevel=0.4, seg=6)
    for x in (2.9, 3.9): stick('rod', (x, 0.5, 8.1), (x, 0.5, 8.9), 0.07, P('#C9CEDA', rough=0.2, metal=1.0))
    box('tray', 4.7, 8.4, 5.3, 5.55, 0.1, 0.9, pl2, bevel=0.06); prism('hinge', [(4.6, 5.3), (5.4, 5.3), (4.7, 4.6)], 0.3, 0.7, pl)
    cyl('cup', (7.4, 0.5, 6.1), 0.42, 1.1, P('#FF8A3D', rough=0.3, coat=0.6), r2=0.52, bevel=0.03); stick('straw', (7.45, 0.5, 6.5), (7.9, 0.5, 7.4), 0.05, P('#FFFFFF'))
    # dans le creux : ballon, cartable couché (sert de marche)
    E((8.2, 0.5, 1.95), (0.75, 0.75, 0.75), P('#FFC533', rough=0.3, coat=0.7))
    box('bag0', 10.2, 12.7, 1.2, 2.5, 0.12, 0.88, P('#EF4B3F', rough=0.6, coat=0.1), bevel=0.3, seg=5); box('bag0p', 10.7, 12.1, 1.5, 2.2, 0.06, 0.14, P('#C93A30', rough=0.6), bevel=0.1)
    # banquette
    hill(12.6, 30.2, bench, fab)
    for x in (18.4, 24.4): box('seam', x, x + 0.08, -1, 3.6, 0.02, 0.06, P('#465577', rough=0.9, coat=0), bevel=0)
    # rehausseur, sac à dos, brique de jus, tablette
    rh = P('#35C2A1', rough=0.4, coat=0.4)
    box('boost', 14.0, 17.6, 3.75, 4.6, 0.1, 0.9, rh, bevel=0.22, seg=5); box('boostb', 16.8, 17.6, 4.5, 6.3, 0.1, 0.9, rh, bevel=0.22, seg=5)
    box('pack', 20.0, 22.7, 3.7, 6.3, 0.12, 0.88, P('#4F8DF5', rough=0.6, coat=0.1), bevel=0.55, seg=6); box('pocket', 20.5, 22.2, 4.0, 5.2, 0.05, 0.14, P('#3B73D6', rough=0.6), bevel=0.2, seg=4)
    stick('zip', (20.5, 0.06, 5.5), (22.2, 0.06, 5.5), 0.04, P('#FFC533'))
    box('juice', 24.6, 25.4, 3.75, 5.0, 0.25, 0.75, P('#FF8FC7', rough=0.4, coat=0.5), bevel=0.05); stick('jstraw', (25.1, 0.5, 5.0), (25.35, 0.5, 5.6), 0.04, P('#FFFFFF'))
    # dossier arrière, appui-tête, ceinture (rampe), plage arrière
    prism('back', [(28.4, 3.0), (31.4, 3.0), (32.9, 8.6), (30.9, 8.8)], 0.1, 0.9, fab, bevel=0.22)
    box('bhead', 31.0, 33.1, 9.1, 10.5, 0.15, 0.85, fab2, bevel=0.4, seg=6)
    for x in (31.6, 32.5): stick('rod', (x, 0.5, 8.6), (x, 0.5, 9.2), 0.07, P('#C9CEDA', rough=0.2, metal=1.0))
    stick('belt', (31.0, 0.5, 8.5), (26.2, 0.5, 3.95), 0.1, P('#2B2F44', rough=0.7, coat=0)); box('buckle', 25.9, 26.5, 3.8, 4.15, 0.3, 0.7, P('#EF4B3F', rough=0.3), bevel=0.05)
    box('trunk', 32.6, 37, -1, 7.2, 0.1, 0.9, pl, bevel=0.05); box('shelf', 32.2, 37, 7.2, 7.55, 0.05, 0.95, pl2, bevel=0.06)
    box('tissue', 33.6, 35.2, 7.55, 8.3, 0.2, 0.8, P('#FFF4D6', rough=0.5), bevel=0.06); E((34.4, 0.5, 8.45), (0.35, 0.2, 0.28), P('#FFFFFF', rough=0.9, coat=0))
    cyl('cone', (35.9, 0.5, 8.15), 0.45, 1.2, P('#FF8A3D', rough=0.4), r2=0.08)

def far(x): return 5.6 + 0.7 * math.sin(x * 0.3) + 0.3 * math.sin(x * 0.8 + 1)
def bg_voiture():
    sky('#55B8F5', '#DDF4FF'); cloud(8, 9.4, 1.0); cloud(19, 8.8, 1.2); cloud(26, 9.6, 0.8)
    hill(-8, 44, far, speckle('farh', '#6CBF5A', '#4FA648', scale=3), y0=8.6, y1=9.6, round_front=False)
    for x in (7.5, 16.5, 22.5, 26.5): tree(x, 8.4, far(x) - 0.4, 0.8)
    box('road', -8, 44, 3.0, 4.9, 7.6, 8.6, P('#7C8192', rough=0.9, coat=0), bevel=0)
    for i in range(14): box('dash', -6 + i * 3.6, -4.4 + i * 3.6, 4.9, 4.95, 7.9, 8.1, P('#FFFFFF', rough=0.8), bevel=0)
    # intérieur de la portière, montants et pavillon
    door = speckle('door', '#8C94AB', '#7E869E', scale=18); trim = P('#6B7389', rough=0.6, coat=0.1); roof = speckle('roof', '#E3E6EE', '#D4D8E2', scale=18)
    box('doorp', -8, 44, -1.5, 4.7, 3.2, 3.6, door, bevel=0)
    box('sill', -8, 44, 4.55, 4.85, 3.0, 3.6, trim, bevel=0.05)
    for (a, b) in [(-8, 0.2), (12.2, 13.6), (36.0, 44)]: box('pillar', a, b, 4.7, 11.2, 3.1, 3.6, trim, bevel=0.1)
    prism('cpillar', [(28.6, 4.7), (31.0, 4.7), (33.4, 10.9), (31.6, 10.9)], 3.1, 3.6, trim, bevel=0.1)
    box('roof', -8, 44, 10.7, 14, 2.6, 3.6, roof, bevel=0.1)
    box('arm', 16.0, 24.5, 2.6, 3.3, 2.7, 3.2, trim, bevel=0.2, seg=5); cyl('speaker', (6.5, 3.15, 2.4), 1.0, 0.08, P('#555C74', rough=0.8), axis='Y')
    for x in (15.2, 22.4): box('grab', x, x + 2.4, 10.25, 10.5, 2.9, 3.1, trim, bevel=0.1, seg=4)

ZONES = {'magasin': (terrain_magasin, bg_magasin), 'voiture': (terrain_voiture, bg_voiture)}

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
