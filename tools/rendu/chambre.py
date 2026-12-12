"""Grande carte « La chambre » : bureau, chaise, coffre à jouets, table de nuit et lit, d'un seul tenant (36 x 12 unités)."""
import sys, math
sys.path.insert(0, '/home/claude/render')
from tp3d import *
import bureau as B
import toys as T
import bpy, bmesh

OUT = '/home/claude/render/out/'
WU, HU = 36.0, 12.0
P = T.P; F = T.F; E = T.E

def lights():
    area((6, -9, 20), (12, 1, 5), 11000, (1.0, 0.9, 0.74), size=14)     # plafonnier, côté bureau
    area((40, -8, 14), (26, 1, 4), 3600, (0.72, 0.82, 1.0), size=14)    # fenêtre, côté lit
    area((18, -12, 4), (18, 0, 5), 1500, (1, 1, 1), size=20)            # débouchage de face

def duvet(x0, x1, base, m, front=3.4):
    f = lambda x: base + 0.32 * math.sin(x * 0.75 + 0.6) + 0.13 * math.sin(x * 2.3)
    bm = bmesh.new()
    prof = [(0.0, front, None), (0.0, None, -0.16), (0.06, None, -0.05), (0.18, None, 0.0), (1.0, None, 0.0)]
    rows = []; x = x0
    while x <= x1 + 0.001:
        rows.append([bm.verts.new((x, y, zabs if zabs is not None else f(x) + dz)) for (y, zabs, dz) in prof]); x += 0.08
    for a, b in zip(rows, rows[1:]):
        for i in range(len(prof) - 1): bm.faces.new([a[i], b[i], b[i + 1], a[i + 1]])
    for row in (rows[0], rows[-1]):                      # bouts fermés
        try: bm.faces.new(row)
        except Exception: pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new('duvet'); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(m)
    ob = bpy.data.objects.new('duvet', me); bpy.context.scene.collection.objects.link(ob)
    return f

def cube(x, z, s, color, y0=0.1):
    box('cube', x, x + s, z, z + s, y0, y0 + s, P(color, rough=0.3, coat=0.6), bevel=0.05, seg=4)
    box('face', x + 0.14, x + s - 0.14, z + 0.14, z + s - 0.14, y0 - 0.012, y0 + 0.02, P('#FFF4D6', rough=0.5), bevel=0.03)

def terrain():
    wd = wood('wood'); wd2 = wood('wood2', '#B97A45', '#7A4A22')
    # ---- Bureau ----
    box('top', -1, 11.0, 5.9, 6.5, 0.0, 0.95, wd, bevel=0.06)
    box('legL', 0.3, 0.9, -1, 5.9, 0.05, 0.9, wd, bevel=0.04)
    box('drawers', 0.9, 4.6, 3.4, 5.9, 0.05, 0.9, wd2, bevel=0.05)
    for z in (4.05, 5.2): box('dr', 1.15, 4.35, z - 0.42, z + 0.42, 0.02, 0.08, wd, bevel=0.03); E((2.75, 0.0, z), (0.12, 0.07, 0.12), P('#FFC533', rough=0.2, metal=0.6))
    box('legR', 9.9, 10.4, -1, 5.9, 0.05, 0.9, wd, bevel=0.04)
    prism('binder', [(0.8, 6.48), (0.8, 7.05), (3.5, 6.75), (3.5, 6.48)], 0.06, 0.85, P('#EF4B3F', rough=0.4, coat=0.35), bevel=0.035)
    box('label', 1.05, 1.7, 6.6, 6.8, 0.045, 0.07, P('#FFF4D6', rough=0.7), bevel=0.01)
    B.book(4.2, 6.7, 6.49, 7.05, 0.06, 0.88, '#FFC533'); B.book(4.5, 6.4, 7.05, 7.55, 0.1, 0.84, '#4F8DF5'); B.book(4.85, 6.0, 7.55, 7.98, 0.14, 0.8, '#35C2A1')
    mug = P('#FF8A3D', rough=0.25, coat=0.7)
    cyl('mug', (7.75, 0.5, 7.1), 0.48, 1.2, mug, bevel=0.05); stick('h1', (8.2, 0.5, 7.4), (8.55, 0.5, 7.25), 0.07, mug); stick('h2', (8.55, 0.5, 7.25), (8.55, 0.5, 6.95), 0.07, mug); stick('h3', (8.55, 0.5, 6.95), (8.2, 0.5, 6.8), 0.07, mug)
    box('er1', 9.0, 9.35, 6.48, 6.82, 0.1, 0.62, P('#4F8DF5', rough=0.6, coat=0.05), bevel=0.06, seg=4); box('er2', 9.3, 9.85, 6.48, 6.82, 0.1, 0.62, P('#FF8FC7', rough=0.6, coat=0.05), bevel=0.06, seg=4)
    # règle : pont du bureau vers la chaise
    prism('ruler', [(10.3, 6.5), (10.42, 6.64), (13.25, 4.9), (13.1, 4.78)], 0.15, 0.7, P('#FFD23F', rough=0.3, coat=0.6), bevel=0.02)
    # ---- Chaise ----
    box('seat', 12.6, 16.0, 4.15, 4.6, 0.0, 0.95, wd2, bevel=0.06)
    box('cush', 12.9, 15.4, 4.55, 4.9, 0.05, 0.9, F('#EF4B3F'), bevel=0.14, seg=5)
    box('back', 15.55, 16.0, 4.6, 8.7, 0.05, 0.9, wd2, bevel=0.08); box('backpad', 15.4, 15.6, 6.6, 8.3, 0.1, 0.85, F('#EF4B3F'), bevel=0.08)
    box('cl1', 12.7, 13.05, -1, 4.15, 0.1, 0.45, wd2, bevel=0.04); box('cl2', 15.6, 15.95, -1, 4.15, 0.1, 0.45, wd2, bevel=0.04)
    # ---- Coffre à jouets ----
    box('chest', 17.4, 21.7, 0.9, 5.2, 0.0, 0.95, P('#3D6FE0', rough=0.35, coat=0.5), bevel=0.1, seg=4)
    box('lid', 17.3, 21.8, 4.75, 5.22, -0.03, 0.98, P('#FFC533', rough=0.3, coat=0.6), bevel=0.08, seg=4)
    pts = []
    for i in range(10):
        a = math.pi / 2 + i * math.pi / 5; r = 0.32 if i % 2 else 0.75; pts.append((19.55 + r * math.cos(a), 2.9 + r * math.sin(a)))
    prism('star', pts, -0.03, 0.03, P('#FFC533', rough=0.3, coat=0.6), bevel=0.01)
    s = 0.72
    for i, c in enumerate(['#EF4B3F', '#35C2A1', '#FFC533']): cube(17.8 + i * 0.76, 5.22, s, c)
    for i, c in enumerate(['#4F8DF5', '#FF8FC7']): cube(18.18 + i * 0.76, 5.94, s, c)
    cube(18.56, 6.66, s, '#B06BE8')
    sphere('ball', (20.9, 0.5, 5.72), 0.5, P('#FFFFFF', rough=0.2, coat=0.8)); cyl('band', (20.9, 0.5, 5.72), 0.505, 0.3, P('#EF4B3F', rough=0.2, coat=0.8)); E((20.9, 0.5, 6.12), (0.3, 0.3, 0.12), P('#4F8DF5', rough=0.2, coat=0.8))
    # planche : pont du coffre vers la table de nuit
    prism('plank', [(21.5, 5.2), (21.5, 5.34), (22.95, 6.02), (22.95, 5.88)], 0.15, 0.75, wd, bevel=0.02)
    # ---- Table de nuit ----
    box('night', 22.8, 25.1, 1.6, 6.0, 0.0, 0.95, wd, bevel=0.07)
    box('ndr', 23.05, 24.85, 4.5, 5.7, -0.03, 0.05, wd2, bevel=0.04); E((23.95, -0.05, 5.1), (0.13, 0.08, 0.13), P('#FFC533', rough=0.2, metal=0.6))
    box('ndr2', 23.05, 24.85, 2.0, 4.2, -0.03, 0.05, wd2, bevel=0.04); E((24.6, -0.05, 3.1), (0.1, 0.08, 0.1), P('#FFC533', rough=0.2, metal=0.6))
    B.book(22.95, 23.9, 5.99, 6.3, 0.1, 0.8, '#B06BE8')
    ck = P('#35C2A1', rough=0.3, coat=0.6)
    cyl('clock', (24.35, 0.45, 6.62), 0.55, 0.4, ck, axis='Y', bevel=0.08); cyl('face', (24.35, 0.24, 6.62), 0.43, 0.02, P('#FFF4D6', rough=0.5), axis='Y')
    stick('hh', (24.35, 0.22, 6.62), (24.35, 0.22, 6.92), 0.025, P('#171C3A')); stick('mh', (24.35, 0.22, 6.62), (24.6, 0.22, 6.55), 0.02, P('#171C3A'))
    for sx in (-0.38, 0.38): sphere('bell', (24.35 + sx, 0.45, 7.2), 0.18, P('#FFC533', rough=0.2, metal=0.6), scale=(1, 1, 0.75)); stick('ft', (24.35 + sx * 0.8, 0.45, 6.15), (24.35 + sx, 0.45, 6.0), 0.04, ck)
    # ---- Lit ----
    box('frame', 25.1, 37.5, 2.0, 2.7, 0.0, 0.98, wd2, bevel=0.08)
    box('bleg', 25.25, 25.75, -1, 2.0, 0.1, 0.6, wd2, bevel=0.05)
    box('matt', 25.2, 37.5, 2.65, 4.5, 0.02, 0.96, P('#F4F1E6', rough=0.8, coat=0), bevel=0.16, seg=5)
    fab = dotted('duvet', '#1FAE8E', '#FFF4D6', scale=1.7, radius=0.11, sheen=0.15)
    duvet(26.3, 37.6, 4.75, fab, front=3.5)
    box('cushion', 27.0, 28.5, 4.4, 5.6, 0.05, 1.0, F('#FFC533'), bevel=0, subsurf=3)
    sphere('sock', (29.4, 0.5, 5.1), 0.47, F('#EF4B3F'), scale=(1.05, 0.9, 0.88)); cyl('stripe', (29.4, 0.5, 5.1), 0.475, 0.12, F('#FFF4D6'), axis='X', rot=(0, math.radians(70), 0))
    box('pillow', 33.0, 36.4, 4.4, 6.35, 0.05, 1.1, F('#FFF4D6'), bevel=0, subsurf=3)
    # gros nounours assis sur le lit
    before = set(bpy.context.scene.objects)
    T.nounours()
    piv = bpy.data.objects.new('piv', None); bpy.context.scene.collection.objects.link(piv)
    for o in set(bpy.context.scene.objects) - before:
        if o.type == 'MESH': o.parent = piv
    piv.scale = (3.6, 3.6, 3.6); piv.rotation_euler = (0, 0, math.radians(180 + 35)); piv.location = (31.2, 0.55, 4.72)

def background():
    wd = wood('bwood'); wd2 = wood('bwood2', '#B97A45', '#7A4A22')
    box('floor', -6, 42, -1.2, 0.0, 0.8, 10.2, wood('floor', '#D9B27C', '#B58A54', scale=0.5), bevel=0)
    box('rug', 8, 30, 0.0, 0.05, 1.5, 7.5, F('#C8553D'), bevel=0.02)
    box('wall', -8, 44, 0, 18, 10.0, 10.2, mat('wall', '#3559C2', rough=0.9, coat=0), bevel=0)
    box('skirt', -8, 44, 0, 0.5, 9.9, 10.0, P('#FFF4D6', rough=0.5), bevel=0.03)
    # prolongement des meubles vers le fond
    box('desktop', -3, 11.0, 5.9, 6.49, 0.5, 4.5, wd, bevel=0.03); box('deskback', -3, 11.0, -1, 5.9, 4.3, 4.5, wd, bevel=0)
    box('seat', 12.6, 16.0, 4.15, 4.59, 0.5, 3.4, wd2, bevel=0.03); box('cl', 12.7, 13.05, -1, 4.15, 3.0, 3.35, wd2, bevel=0.03); box('cl2', 15.6, 15.95, -1, 4.15, 3.0, 3.35, wd2, bevel=0.03)
    box('chest', 17.4, 21.7, 0.9, 5.19, 0.5, 3.6, P('#3D6FE0', rough=0.35, coat=0.5), bevel=0.06)
    box('night', 22.8, 25.1, 1.6, 5.99, 0.5, 3.2, wd, bevel=0.05)
    box('bed', 25.1, 40, 2.0, 4.6, 0.5, 6.5, dotted('d2', '#1FAE8E', '#FFF4D6', scale=1.7, radius=0.11, sheen=0.15), bevel=0.12)
    box('bedleg', 25.25, 25.75, -1, 2.0, 5.8, 6.3, wd2, bevel=0.04)
    # fenêtre
    frame = P('#FFF4D6', rough=0.5); sky = mat('sky', '#BFE6FF', emit='#CFEAFF', strength=1.4)
    box('pane', 13.5, 20.5, 5.2, 10.6, 9.95, 10.0, sky, bevel=0)
    for a in [(13.2, 13.6, 5.0, 10.8), (20.4, 20.8, 5.0, 10.8), (13.2, 20.8, 5.0, 5.35), (13.2, 20.8, 10.5, 10.85), (16.85, 17.15, 5.0, 10.8), (13.2, 20.8, 7.8, 8.05)]:
        box('fr', a[0], a[1], a[2], a[3], 9.8, 10.0, frame, bevel=0.04)
    for x0, x1 in ((11.6, 13.3), (20.7, 22.4)): box('curtain', x0, x1, 4.6, 11.3, 9.5, 9.8, F('#FFC533'), bevel=0.2, seg=4)
    # lampe de bureau géante
    navy = P('#22306F', rough=0.3, metal=0.4); yel = P('#FFC533', rough=0.3, coat=0.6)
    cyl('lbase', (2.2, 2.9, 6.6), 0.9, 0.2, navy, bevel=0.06); stick('a1', (2.2, 2.9, 6.7), (2.9, 2.9, 9.0), 0.09, navy); sphere('j', (2.9, 2.9, 9.0), 0.16, yel)
    stick('a2', (2.9, 2.9, 9.0), (4.3, 2.9, 10.0), 0.09, navy); stick('shade', (4.0, 2.9, 10.25), (4.9, 2.9, 9.5), 0.35, yel, verts=48, r2=0.95)
    point((4.9, 2.8, 9.2), 500, (1.0, 0.85, 0.6), radius=0.5)
    # pot à crayons
    cyl('pot', (8.2, 3.2, 7.4), 0.75, 1.8, P('#2A3E99', rough=0.35, coat=0.5), bevel=0.06)
    for (dx, col, lean) in [(-0.35, '#EF4B3F', -0.12), (0.05, '#FFC533', 0.05), (0.4, '#35C2A1', 0.16)]:
        b0 = (8.2 + dx, 3.2, 7.5); b1 = (8.2 + dx + lean * 3, 3.2, 10.0)
        stick('pencil', b0, b1, 0.12, P(col, rough=0.35, coat=0.5), verts=6); stick('tip', b1, (b1[0] + lean * 0.35, 3.2, b1[2] + 0.35), 0.12, P('#F2D9A6', rough=0.7), verts=24, r2=0.02)
    # étagère murale avec livres, affiches
    box('shelf', 26.5, 34.5, 9.0, 9.25, 8.8, 10.0, wd2, bevel=0.03)
    for i, (w, h, c) in enumerate([(0.5, 1.7, '#EF4B3F'), (0.4, 1.4, '#FFC533'), (0.6, 1.9, '#4F8DF5'), (0.45, 1.5, '#35C2A1'), (0.5, 1.75, '#B06BE8'), (0.4, 1.3, '#FF8FC7')]):
        box('bk', 27.0 + i * 0.62, 27.0 + i * 0.62 + w, 9.25, 9.25 + h, 9.0, 9.9, P(c, rough=0.5), bevel=0.03)
    sphere('globe', (32.6, 9.4, 10.2), 0.85, P('#4F8DF5', rough=0.3, coat=0.6)); cyl('gb', (32.6, 9.4, 9.33), 0.5, 0.12, navy)
    for (x, z, w, h, c) in [(5.5, 8.3, 2.6, 3.0, '#FF8A3D'), (23.5, 8.0, 2.2, 2.9, '#35C2A1'), (36.0, 6.8, 2.4, 3.2, '#FFC533')]:
        box('poster', x, x + w, z, z + h, 9.93, 10.0, P(c, rough=0.7, coat=0), bevel=0); box('pin', x + 0.3, x + w - 0.3, z + 0.4, z + h - 0.4, 9.9, 9.94, P('#FFF4D6', rough=0.7, coat=0), bevel=0)
    # guirlande lumineuse au-dessus du lit
    cols = ['#FFC533', '#EF4B3F', '#35C2A1', '#FF8FC7', '#4F8DF5']
    for i in range(22):
        x = 24.0 + i * 0.6; z = 11.2 - 0.5 * math.sin((i / 21) * math.pi * 2) ** 2; c = cols[i % 5]
        sphere('bulb', (x, 9.7, z), 0.12, mat('b' + str(i), c, emit=c, strength=10), scale=(0.85, 0.85, 1.2))

if __name__ == '__main__':
    test = 'test' in sys.argv
    which = [a for a in sys.argv if a in ('terrain', 'bg')] or ['terrain', 'bg']
    if 'terrain' in which:
        res = (900, 300, 16) if test else (3600, 1200, 56)
        reset(); setup(res[0], res[1], res[2], True, amb_strength=0.26); camera(WU / 2, HU / 2, WU); lights(); terrain()
        render(OUT + 'terrain-chambre.png')
    if 'bg' in which:
        res = (900, 300, 16) if test else (1800, 600, 72)
        reset(); setup(res[0], res[1], res[2], False, amb_strength=0.26); camera(WU / 2, HU / 2, WU); lights()
        before = set(bpy.context.scene.objects); terrain()
        hide_from_camera([o for o in set(bpy.context.scene.objects) - before if o.type == 'MESH'])
        background()
        render(OUT + 'bg-chambre.png')
