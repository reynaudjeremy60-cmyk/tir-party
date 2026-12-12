"""Zones d'extérieur : la plage, le bac à sable, le jardin (36 x 12 unités chacune)."""
import sys, math
sys.path.insert(0, '/home/claude/render')
from tp3d import *
import toys as T
import bpy, bmesh

OUT = '/home/claude/render/out/'
WU, HU = 36.0, 12.0
P = T.P; F = T.F; E = T.E

def speckle(name, c1, c2, scale=6.0, rough=0.9):
    m = mat(name, c1, rough=rough, coat=0)
    nt = m.node_tree; b = principled(m)
    tc = nt.nodes.new('ShaderNodeTexCoord'); nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = 6
    rp = nt.nodes.new('ShaderNodeValToRGB')
    rp.color_ramp.elements[0].position = 0.38; rp.color_ramp.elements[0].color = (*lin(c2), 1)
    rp.color_ramp.elements[1].position = 0.66; rp.color_ramp.elements[1].color = (*lin(c1), 1)
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector']); nt.links.new(nz.outputs[0], rp.inputs[0]); nt.links.new(rp.outputs[0], b.inputs['Base Color'])
    return m

def hill(x0, x1, f, m, bottom=-1.0, y0=0.0, y1=0.95, round_front=True):
    """Sol en relief : profil f(x) extrudé en profondeur, plein jusqu'en bas."""
    bm = bmesh.new()
    prof = [(y0, bottom, None), (y0, None, -0.14 if round_front else 0), (y0 + 0.06, None, -0.045 if round_front else 0), (y0 + 0.17, None, 0.0), (y1, None, 0.0), (y1, bottom, None)]
    rows = []; x = x0
    while x <= x1 + 0.001:
        rows.append([bm.verts.new((x, y, zabs if zabs is not None else f(x) + dz)) for (y, zabs, dz) in prof]); x += 0.08
    for a, b in zip(rows, rows[1:]):
        for i in range(len(prof) - 1): bm.faces.new([a[i], b[i], b[i + 1], a[i + 1]])
    for row in (rows[0], rows[-1]):
        try: bm.faces.new(row)
        except Exception: pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new('hill'); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(m)
    ob = bpy.data.objects.new('hill', me); bpy.context.scene.collection.objects.link(ob)
    return ob

def sky(top, bottom, y=10.0):
    m = mat('sky', top, emit=top, strength=0.82); nt = m.node_tree; b = principled(m)
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); rp = nt.nodes.new('ShaderNodeValToRGB')
    mp = nt.nodes.new('ShaderNodeMath'); mp.operation = 'MULTIPLY'; mp.inputs[1].default_value = 1 / 14.0
    rp.color_ramp.elements[0].color = (*lin(bottom), 1); rp.color_ramp.elements[1].color = (*lin(top), 1)
    nt.links.new(tc.outputs['Object'], sep.inputs[0]); nt.links.new(sep.outputs['Z'], mp.inputs[0]); nt.links.new(mp.outputs[0], rp.inputs[0])
    nt.links.new(rp.outputs[0], b.inputs['Emission Color']); nt.links.new(rp.outputs[0], b.inputs['Base Color'])
    o = box('sky', -10, 46, 0, 14, y, y + 0.1, m, bevel=0); o.location.z = 0
    # l'objet est centré : on décale les coordonnées pour que Z=0 soit en bas
    o.data.transform(__import__('mathutils').Matrix.Translation((0, 0, 7))); o.location = (18, y + 0.05, 0)
def cloud(x, z, s=1.0, y=9.6):
    m = mat('cloud', '#FFFFFF', emit='#FFFFFF', strength=0.9, rough=1)
    for dx, dz, r in [(0, 0, 0.9), (0.9, 0.1, 0.7), (-0.9, 0.05, 0.65), (0.3, 0.45, 0.6), (1.6, -0.05, 0.45), (-1.6, -0.05, 0.4)]: E((x + dx * s, y, z + dz * s), (r * s, 0.3, r * s * 0.7), m)
def sun_lights(warm=1.0):
    area((4, -10, 22), (14, 1, 4), 15000 * warm, (1.0, 0.93, 0.8), size=10)
    area((40, -9, 10), (24, 1, 4), 2800, (0.75, 0.85, 1.0), size=16)
    area((18, -13, 4), (18, 0, 5), 1000, (1, 1, 1), size=22)
def tree(x, y, z, s=1.0, col='#3E9A4A'):
    stick('trunk', (x, y, z), (x, y, z + 2.2 * s), 0.28 * s, P('#7A4A26', rough=0.8))
    g = speckle('leaf', col, '#2C7A3A', scale=3)
    for dx, dz, r in [(0, 3.2, 1.5), (-1.0, 2.6, 1.1), (1.0, 2.7, 1.15), (0.2, 4.2, 1.0)]: E((x + dx * s, y, z + dz * s), (r * s, r * s * 0.8, r * s), g)

# =============================== LA PLAGE ===============================
def dune(x): return 3.9 + 0.55 * math.sin(x * 0.55 + 0.4) + 0.2 * math.sin(x * 1.7)
def bank(x): return 3.5 + 0.5 * math.sin((x - 17) * 0.45) + 0.15 * math.sin(x * 2.1)
def terrain_plage():
    sand = speckle('sand', '#F4D8A0', '#E2BD7C', scale=9)
    wet = speckle('wet', '#E9C98C', '#D2AC6B', scale=9)
    hill(-1.0, 14.3, dune, sand)
    hill(17.2, 24.0, bank, wet)
    # château de sable
    cs = speckle('castle', '#EBC98A', '#D9B26E', scale=14)
    box('wall', 5.2, 9.2, 3.4, 5.6, 0.1, 0.9, cs, bevel=0.05)
    for i in range(6): box('cren', 5.3 + i * 0.68, 5.3 + i * 0.68 + 0.36, 5.6, 5.9, 0.1, 0.9, cs, bevel=0.03)
    for (x, h, r) in [(5.2, 6.9, 0.62), (9.2, 6.9, 0.62), (7.2, 8.0, 0.75)]:
        cyl('tower', (x, 0.5, (3.3 + h) / 2), r, h - 3.3, cs, bevel=0.04); stick('roof', (x, 0.5, h), (x, 0.5, h + 0.9), r * 1.15, cs, verts=48, r2=0.03)
    stick('pole', (7.2, 0.5, 8.9), (7.2, 0.5, 9.7), 0.03, P('#7A4A26')); prism('flag', [(7.23, 9.65), (7.95, 9.45), (7.23, 9.25)], 0.48, 0.52, P('#EF4B3F'), bevel=0)
    box('door', 6.9, 7.5, 3.5, 4.6, 0.07, 0.12, P('#8A6A3A', rough=0.8), bevel=0.2, seg=4)
    # parasol : une plateforme en hauteur
    stick('pp', (2.6, 0.5, 3.6), (2.6, 0.5, 8.6), 0.07, P('#FFFFFF'))
    for i in range(8):
        a0 = math.pi * i / 8; a1 = math.pi * (i + 1) / 8
        prism('can', [(2.6 + 2.3 * math.cos(a0), 8.2 + 0.9 * math.sin(a0)), (2.6 + 2.3 * math.cos(a1), 8.2 + 0.9 * math.sin(a1)), (2.6, 8.2)], 0.05, 0.95, P('#EF4B3F' if i % 2 else '#FFFFFF', rough=0.5, coat=0.1), bevel=0)
    box('canbase', 0.3, 4.9, 8.05, 8.25, 0.05, 0.95, P('#EF4B3F', rough=0.5), bevel=0.05)
    # seau retourné et pelle
    stick('bucket', (11.6, 0.5, 3.5), (11.6, 0.5, 5.0), 0.85, P('#35A8E0', rough=0.3, coat=0.6), verts=48, r2=0.62)
    cyl('brim', (11.6, 0.5, 3.6), 0.9, 0.12, P('#35A8E0', rough=0.3, coat=0.6), bevel=0.03)
    stick('shovel', (13.2, 0.5, 3.2), (13.9, 0.5, 5.6), 0.07, P('#FFC533', rough=0.3, coat=0.6)); box('grip', 13.65, 14.2, 5.55, 5.72, 0.4, 0.6, P('#FFC533', rough=0.3, coat=0.6), bevel=0.05)
    # bouée entre les deux bancs de sable
    r = P('#FF8A3D', rough=0.2, coat=0.9); w = P('#FFFFFF', rough=0.2, coat=0.9)
    box('ring', 14.9, 16.7, 2.75, 3.3, 0.1, 0.9, r, bevel=0.26, seg=6)
    for x in (15.25, 16.15): box('rw', x, x + 0.32, 2.74, 3.31, 0.09, 0.91, w, bevel=0.02)
    # ballon de plage et étoile de mer sur le banc
    sphere('ball', (19.6, 0.5, bank(19.6) + 0.7), 0.78, P('#FFFFFF', rough=0.15, coat=0.9))
    for i, c in enumerate(['#EF4B3F', '#FFC533', '#35C2A1']):
        o = cyl('seg', (19.6, 0.5, bank(19.6) + 0.7), 0.785, 0.28, P(c, rough=0.15, coat=0.9), axis='X', rot=(0, math.radians(90), math.radians(60 * i)))
    pts = []
    for i in range(10):
        a = math.pi / 2 + i * math.pi / 5; rr = 0.2 if i % 2 else 0.5; pts.append((22.4 + rr * math.cos(a), bank(22.4) + 0.42 + rr * math.sin(a)))
    prism('star', pts, 0.3, 0.55, P('#FF6F61', rough=0.6), bevel=0.05)
    # ponton en bois, sur pilotis
    wd = wood('pier', '#B98A5A', '#8A5E34')
    box('deck', 24.6, 37.0, 4.9, 5.25, 0.0, 0.95, wd, bevel=0.04)
    for x in (25.0, 28.6, 32.2, 35.6): box('post', x, x + 0.4, -1, 4.9, 0.1, 0.5, wd, bevel=0.04)
    for i in range(12): box('gap', 25.6 + i * 1.0, 25.63 + i * 1.0, 5.2, 5.26, -0.01, 0.96, P('#5E3E20'), bevel=0)
    box('plank', 23.3, 25.0, 4.2, 4.36, 0.15, 0.75, wd, bevel=0.02).rotation_euler = (0, math.radians(-24), 0)
    # glacière, caisses et bouée de sauvetage sur le ponton
    box('cooler', 27.2, 29.0, 5.25, 6.3, 0.1, 0.85, P('#35C2A1', rough=0.3, coat=0.6), bevel=0.08); box('lid', 27.15, 29.05, 6.3, 6.6, 0.07, 0.88, P('#FFFFFF', rough=0.3, coat=0.6), bevel=0.08)
    for (x, z, s) in [(31.2, 5.25, 0.9), (32.15, 5.25, 0.9), (31.65, 6.15, 0.9)]:
        box('crate', x, x + s, z, z + s, 0.1, 0.1 + s, wood('cr', '#D9A566', '#A87438'), bevel=0.03); box('cx', x + 0.08, x + s - 0.08, z + 0.38, z + 0.52, 0.07, 0.12, P('#8A5E34'), bevel=0.01)
    box('buoy', 34.2, 35.5, 5.25, 6.55, 0.3, 0.6, P('#EF4B3F', rough=0.2, coat=0.9), bevel=0.14, seg=5)
    box('hole', 34.55, 35.15, 5.6, 6.2, 0.28, 0.62, P('#FFFFFF', rough=0.2, coat=0.9), bevel=0.1, seg=4)

def bg_plage():
    sky('#3FA9F5', '#CFEFFF')
    E((27, 9.8, 9.6), (1.2, 0.2, 1.2), mat('sun', '#FFF2B0', emit='#FFE680', strength=5))
    cloud(6, 9.8, 1.2); cloud(16, 10.6, 0.9); cloud(31, 8.4, 1.0)
    sea = mat('sea', '#1E9BD8', rough=0.08, coat=1.0)
    box('sea', -8, 44, -1.2, 2.5, 0.3, 9.9, sea, bevel=0)
    box('far', -8, 44, 2.5, 2.9, 9.0, 9.9, mat('far', '#2A7FC4', rough=0.4), bevel=0)
    sand = speckle('sand2', '#EFD096', '#DDB877', scale=9)
    hill(-3.0, 14.3, dune, sand, y0=0.6, y1=6.5, round_front=False)
    hill(17.2, 24.0, bank, sand, y0=0.6, y1=3.2, round_front=False)
    wd = wood('pier2', '#B98A5A', '#8A5E34'); box('deck', 24.6, 40, 4.9, 5.24, 0.6, 3.0, wd, bevel=0.03)
    for x in (25.0, 28.6, 32.2, 35.6): box('post', x, x + 0.4, -1, 4.9, 2.4, 2.8, wd, bevel=0.04)
    # voilier, île et palmier au loin
    E((12, 9.2, 3.0), (2.6, 0.4, 0.5), speckle('isl', '#E9C98C', '#D2AC6B')); stick('palm', (12, 9.2, 3.2), (12.5, 9.2, 5.6), 0.14, P('#8A5E34'))
    for a in range(6): stick('leaf', (12.5, 9.2, 5.6), (12.5 + 1.3 * math.cos(a * 1.05), 9.2, 5.5 + 0.8 * math.sin(a * 1.05) - 0.3), 0.16, P('#3E9A4A'), r2=0.02)
    prism('sail', [(21.2, 3.2), (21.2, 6.0), (23.0, 3.3)], 8.9, 8.95, P('#FFFFFF', rough=0.6), bevel=0); box('hull', 20.4, 23.3, 2.6, 3.1, 8.7, 9.1, P('#EF4B3F'), bevel=0.15)
    # serviette et sac de plage (grands, flous)
    box('towel', 0.5, 4.5, 4.05, 4.15, 2.5, 5.5, F('#FF8FC7'), bevel=0.03)

# =============================== LE BAC À SABLE ===============================
def pile(x): return 3.6 + 0.7 * math.exp(-((x - 9) / 2.2) ** 2) + 0.9 * math.exp(-((x - 16.5) / 1.8) ** 2) + 0.18 * math.sin(x * 1.9)
def lawn(x): return 2.2 + 0.12 * math.sin(x * 0.9)
def terrain_bac():
    sand = speckle('sand', '#F4D8A0', '#E2BD7C', scale=9); wd = wood('frame', '#C98B4B', '#8E5A2B'); grass = speckle('grass', '#5DBB4E', '#3E9A3A', scale=7)
    hill(2.6, 21.4, pile, sand)
    box('edgeL', 2.0, 2.9, -1, 4.7, 0.0, 0.95, wd, bevel=0.07); box('edgeR', 21.1, 22.0, -1, 4.7, 0.0, 0.95, wd, bevel=0.07)
    box('seatL', 1.6, 3.3, 4.7, 4.95, 0.0, 0.95, wd, bevel=0.05); box('seatR', 20.7, 22.4, 4.7, 4.95, 0.0, 0.95, wd, bevel=0.05)
    hill(-1.0, 2.0, lawn, grass)
    # camion-benne
    y = P('#FFC533', rough=0.3, coat=0.6); k = P('#262B45', rough=0.6); r = P('#EF4B3F', rough=0.3, coat=0.6)
    z0 = pile(6.4) + 0.05
    box('chassis', 3.9, 7.2, z0 + 0.35, z0 + 0.7, 0.15, 0.85, k, bevel=0.05)
    box('cab', 6.1, 7.2, z0 + 0.7, z0 + 1.75, 0.15, 0.85, r, bevel=0.12, seg=4); box('win', 6.45, 7.0, z0 + 1.15, z0 + 1.6, 0.13, 0.17, P('#BFE6FF', rough=0.1, coat=1), bevel=0.05)
    prism('bed', [(3.8, z0 + 0.7), (3.6, z0 + 1.7), (3.85, z0 + 1.7), (4.05, z0 + 0.95), (5.8, z0 + 0.95), (5.8, z0 + 1.7), (6.0, z0 + 1.7), (6.0, z0 + 0.7)], 0.15, 0.85, y, bevel=0.03)
    for x in (4.5, 6.6): cyl('wheel', (x, 0.14, z0 + 0.36), 0.4, 0.16, k, axis='Y', bevel=0.05); cyl('hub', (x, 0.05, z0 + 0.36), 0.16, 0.04, y, axis='Y')
    # tour de seaux
    for i, (c, rr) in enumerate([('#35A8E0', 0.8), ('#EF4B3F', 0.66), ('#35C2A1', 0.52)]):
        zb = pile(12.6) + 0.1 + i * 1.15
        stick('pail', (12.6, 0.5, zb), (12.6, 0.5, zb + 1.15), rr, P(c, rough=0.3, coat=0.6), verts=48, r2=rr * 0.74)
    # moules et râteau
    for (x, c) in [(10.2, '#FF8FC7'), (18.9, '#B06BE8')]:
        box('mold', x, x + 0.9, pile(x + 0.45) - 0.05, pile(x + 0.45) + 0.42, 0.2, 0.8, P(c, rough=0.3, coat=0.6), bevel=0.12, seg=4)
    stick('rake', (14.0, 0.5, pile(14) + 0.05), (15.2, 0.5, pile(16) + 1.3), 0.07, P('#35C2A1', rough=0.3, coat=0.6))
    # arrosoir sur le rebord
    box('can', 20.9, 22.1, 4.95, 6.0, 0.15, 0.85, P('#4F8DF5', rough=0.3, coat=0.6), bevel=0.14, seg=4); stick('spout', (22.0, 0.5, 5.3), (23.0, 0.5, 6.1), 0.09, P('#4F8DF5', rough=0.3, coat=0.6)); cyl('rose', (23.05, 0.5, 6.15), 0.2, 0.1, P('#FFC533'), rot=(0, math.radians(50), 0))
    # planche vers le toboggan
    box('plank', 22.2, 25.2, 4.95, 5.12, 0.15, 0.8, wd, bevel=0.02).rotation_euler = (0, math.radians(-9), 0)
    # toboggan : plateforme haute, échelle, glissière
    b = P('#4F8DF5', rough=0.3, coat=0.6); rd = P('#EF4B3F', rough=0.25, coat=0.7)
    for x in (25.0, 28.0): box('leg', x, x + 0.32, -1, 7.6, 0.1, 0.42, b, bevel=0.05)
    box('plat', 24.8, 28.5, 5.3, 5.6, 0.0, 0.95, wd, bevel=0.04); box('top', 24.8, 28.5, 7.6, 7.85, 0.0, 0.95, b, bevel=0.05)
    for i in range(5): box('rung', 24.4, 24.9, 0.6 + i * 1.05, 0.72 + i * 1.05, 0.15, 0.8, wd, bevel=0.02)
    box('rail', 24.3, 24.5, -1, 5.6, 0.2, 0.4, b, bevel=0.04)
    prism('slide', [(28.4, 5.6), (28.4, 5.32), (33.6, 2.05), (35.2, 2.05), (35.2, 2.3), (33.7, 2.3)], 0.1, 0.85, rd, bevel=0.03)
    hill(32.6, 37.0, lambda x: 2.05 + 0.1 * math.sin(x * 1.3), grass)
    sphere('ballon', (35.9, 0.5, 2.75), 0.62, P('#FFC533', rough=0.2, coat=0.8))

def bg_bac():
    sky('#55B8F5', '#D8F2FF'); cloud(5, 10.2, 1.1); cloud(20, 9.4, 1.3); cloud(33, 10.4, 0.9)
    grass = speckle('grass2', '#56B047', '#3A9036', scale=7)
    hill(-6, 42, lambda x: 2.15 + 0.1 * math.sin(x * 0.9), grass, y0=0.5, y1=9.6, round_front=False)
    sand = speckle('sand2', '#EFD096', '#DDB877', scale=9); wd = wood('f2', '#C98B4B', '#8E5A2B')
    hill(1.9, 22.1, pile, sand, y0=0.6, y1=5.0, round_front=False); box('back', 2.0, 22.0, 2.0, 4.7, 5.0, 5.6, wd, bevel=0.06)
    for x in (4, 11, 19.5, 30, 34.5): tree(x, 8.4, 2.2, 1.25 if x != 19.5 else 1.6)
    # clôture et balançoire au loin
    for i in range(40): box('pk', -1 + i * 1.0, -0.55 + i * 1.0, 2.2, 4.3, 9.3, 9.4, P('#FFF4D6', rough=0.6), bevel=0.04)
    box('rail', -2, 40, 3.3, 3.5, 9.25, 9.32, P('#FFF4D6', rough=0.6), bevel=0.02)
    b = P('#EF4B3F', rough=0.4)
    stick('s1', (24.6, 6.5, 2.2), (26.0, 6.5, 8.2), 0.12, b); stick('s2', (27.4, 6.5, 2.2), (26.0, 6.5, 8.2), 0.12, b); stick('s3', (30.6, 6.5, 2.2), (32.0, 6.5, 8.2), 0.12, b); stick('s4', (33.4, 6.5, 2.2), (32.0, 6.5, 8.2), 0.12, b); stick('bar', (26.0, 6.5, 8.2), (32.0, 6.5, 8.2), 0.12, b)
    for x in (28.0, 30.0): stick('rope', (x, 6.5, 8.2), (x, 6.5, 4.2), 0.03, P('#FFFFFF')); box('seat', x - 0.5, x + 0.5, 4.05, 4.2, 6.3, 6.7, P('#FFC533'), bevel=0.04)

# =============================== LE JARDIN ===============================
def gl(x): return 3.7 + 0.5 * math.sin(x * 0.42 + 1.0) + 0.14 * math.sin(x * 1.9)
def gr(x): return 3.4 + 0.6 * math.sin((x - 21) * 0.38) + 0.14 * math.sin(x * 2.2)
def terrain_jardin():
    grass = speckle('grass', '#5DBB4E', '#3E9A3A', scale=7); soil = speckle('soil', '#8A5E34', '#6B4424', scale=10)
    hill(-1.0, 13.2, gl, grass); hill(20.8, 37.0, gr, grass)
    # pots de fleurs empilés
    tc = speckle('terra', '#D9764A', '#B85A33', scale=12)
    for (x, z, s) in [(1.9, gl(1.9) - 0.05, 1.0), (3.6, gl(3.6) - 0.05, 1.0), (2.75, gl(2.75) + 1.25, 0.85)]:
        stick('pot', (x, 0.5, z), (x, 0.5, z + 1.3 * s), 0.55 * s, tc, verts=48, r2=0.78 * s); cyl('rim', (x, 0.5, z + 1.3 * s), 0.84 * s, 0.2 * s, tc, bevel=0.04)
    for i, c in enumerate(['#FF8FC7', '#FFC533', '#B06BE8']):
        fx = 2.45 + i * 0.3; stick('stem', (fx, 0.5, gl(2.75) + 2.4), (fx + (i - 1) * 0.25, 0.5, gl(2.75) + 3.3), 0.035, P('#3E9A4A')); E((fx + (i - 1) * 0.25, 0.5, gl(2.75) + 3.4), (0.24, 0.12, 0.24), P(c, rough=0.4))
    # nain de jardin (gros, destructible)
    gz = gl(7.6) - 0.05
    E((7.6, 0.5, gz + 0.9), (0.85, 0.45, 0.95), P('#3D6FE0', rough=0.4)); E((7.6, 0.5, gz + 2.1), (0.62, 0.42, 0.6), P('#F2C9A0', rough=0.5))
    E((7.75, 0.3, gz + 1.6), (0.55, 0.3, 0.6), P('#FFFFFF', rough=0.8)); stick('hat', (7.6, 0.5, gz + 2.45), (7.45, 0.5, gz + 4.0), 0.6, P('#EF4B3F', rough=0.4), verts=48, r2=0.03)
    for s in (-1, 1): E((7.6 + s * 0.4, 0.4, gz + 0.12), (0.4, 0.3, 0.16), P('#3A2A26')); E((7.95, 0.12, gz + 2.2 + s * 0.0), (0.05, 0.05, 0.05), P('#171C3A'))
    # champignons (plateformes)
    for (x, h, r, c) in [(10.6, 1.4, 0.95, '#EF4B3F'), (12.1, 2.3, 1.15, '#EF4B3F')]:
        z = gl(x) - 0.05; stick('foot', (x, 0.5, z), (x, 0.5, z + h), 0.3, P('#FFF4D6', rough=0.6), r2=0.22)
        o = dome((x, 0.5, z + h), (r, 0.48, r * 0.62), P(c, rough=0.3, coat=0.6)); cyl('under', (x, 0.5, z + h), r * 0.97, 0.08, P('#FFF4D6', rough=0.6), verts=48).scale = (1, 0.5, 1)
        for (dx, dz) in [(-0.45, 0.3), (0.3, 0.42), (0.0, 0.18)]: E((x + dx * r, 0.08, z + h + dz * r), (0.13 * r, 0.05, 0.11 * r), P('#FFFFFF'))
    # mare : nénuphars et pont arrondi
    for (x, w) in [(14.4, 1.3), (16.9, 1.1)]: box('lily', x, x + w, 2.55, 2.82, 0.15, 0.85, P('#3E9A4A', rough=0.4, coat=0.3), bevel=0.12, seg=4); E((x + w * 0.6, 0.5, 2.95), (0.2, 0.2, 0.16), P('#FF8FC7', rough=0.4))
    wd = wood('bridge', '#B97A45', '#7A4A22'); n = 16
    for i in range(n):
        t0 = i / n; t1 = (i + 1) / n; f = lambda t: (12.7 + 8.6 * t, 4.0 + 1.9 * math.sin(math.pi * t))
        (xa, za), (xb, zb) = f(t0), f(t1); prism('arc', [(xa, za), (xa, za + 0.24), (xb, zb + 0.24), (xb, zb)], 0.1, 0.9, wd, bevel=0.01)
    # brouette
    bz = gr(24.6) - 0.05; g = P('#35C2A1', rough=0.3, coat=0.6)
    prism('tub', [(23.2, bz + 1.9), (23.6, bz + 0.9), (25.6, bz + 0.9), (26.3, bz + 1.9), (26.05, bz + 1.9), (25.45, bz + 1.12), (23.75, bz + 1.12), (23.45, bz + 1.9)], 0.1, 0.9, g, bevel=0.03)
    cyl('wheel', (23.5, 0.5, bz + 0.42), 0.44, 0.22, P('#262B45', rough=0.6), axis='Y', bevel=0.06); stick('leg', (25.5, 0.5, bz + 0.9), (25.7, 0.5, bz), 0.06, P('#8A8FA3', metal=0.8, rough=0.3)); stick('handle', (26.2, 0.5, bz + 1.6), (27.5, 0.5, bz + 1.9), 0.06, wd)
    # souche, arrosoir, cabane à oiseaux
    sz = gr(29.2) - 0.05; cyl('stump', (29.2, 0.5, sz + 0.55), 0.8, 1.1, wood('st', '#9A6A3A', '#6B4424'), bevel=0.06)
    box('can', 31.2, 32.5, gr(31.8) - 0.05, gr(31.8) + 1.05, 0.15, 0.85, P('#FFC533', rough=0.3, coat=0.6), bevel=0.14, seg=4); stick('spout', (31.25, 0.5, gr(31.8) + 0.4), (30.4, 0.5, gr(31.8) + 1.2), 0.09, P('#FFC533', rough=0.3, coat=0.6))
    hz = gr(34.4) - 0.05; stick('hp', (34.4, 0.5, hz), (34.4, 0.5, hz + 4.2), 0.11, wd)
    box('house', 33.6, 35.2, hz + 4.2, hz + 5.5, 0.1, 0.9, P('#FFF4D6', rough=0.5), bevel=0.05); prism('hroof', [(33.3, hz + 5.5), (34.4, hz + 6.5), (35.5, hz + 5.5)], 0.02, 0.98, P('#EF4B3F', rough=0.4), bevel=0.03)
    cyl('hhole', (34.4, 0.08, hz + 4.9), 0.24, 0.05, P('#3A2A26'), axis='Y'); box('perch', 33.0, 35.8, hz + 4.05, hz + 4.2, 0.1, 0.9, wd, bevel=0.03)
dome = T.dome

def bg_jardin():
    sky('#55B8F5', '#DDF4FF'); cloud(8, 10.3, 1.2); cloud(22, 9.6, 1.0); cloud(32, 10.6, 0.9)
    grass = speckle('grass2', '#56B047', '#3A9036', scale=7)
    hill(-6, 13.2, gl, grass, y0=0.6, y1=9.5, round_front=False); hill(20.8, 42, gr, grass, y0=0.6, y1=9.5, round_front=False)
    box('farlawn', -8, 44, -1.2, 2.9, 4.5, 9.6, grass, bevel=0)
    box('pond', -8, 44, -1.2, 2.5, 0.3, 4.6, mat('pond', '#2A9BC8', rough=0.08, coat=1.0), bevel=0)
    # haie, maison et arbres
    hedge = speckle('hedge', '#2F8A3C', '#1F6B2C', scale=4)
    box('hedge', -8, 44, 2.5, 5.4, 9.2, 9.8, hedge, bevel=0.3, seg=4)
    box('house', 2, 11, 2.5, 9.0, 9.0, 9.6, P('#FFF4D6', rough=0.7), bevel=0.05); prism('roof', [(1.2, 9.0), (6.5, 12.2), (11.8, 9.0)], 8.9, 9.7, P('#C8553D', rough=0.6), bevel=0.05)
    box('door', 5.5, 7.3, 2.5, 6.0, 8.92, 9.0, P('#4F8DF5', rough=0.5), bevel=0.05); box('win', 8.2, 10.2, 5.2, 7.2, 8.92, 9.0, mat('gl', '#BFE6FF', emit='#CFEAFF', strength=0.8), bevel=0.05)
    for x in (15.5, 22, 29, 35): tree(x, 8.2, 2.9, 1.35)
    # tuyau d'arrosage et fleurs
    for i in range(14):
        x = 13.5 + i * 1.6; c = ['#FF8FC7', '#FFC533', '#FFFFFF', '#B06BE8'][i % 4]
        stick('stem', (x, 7.4, 2.9), (x, 7.4, 3.7), 0.04, P('#3E9A4A')); E((x, 7.4, 3.8), (0.26, 0.12, 0.26), P(c, rough=0.4))

ZONES = {'plage': (terrain_plage, bg_plage), 'bac': (terrain_bac, bg_bac), 'jardin': (terrain_jardin, bg_jardin)}

if __name__ == '__main__':
    test = 'test' in sys.argv
    for name in [a for a in sys.argv[1:] if a in ZONES]:
        ter, bg = ZONES[name]
        res = (900, 300, 16) if test else (3600, 1200, 56)
        reset(); setup(res[0], res[1], res[2], True, ambient=(0.6, 0.75, 1.0), amb_strength=0.33); camera(WU / 2, HU / 2, WU); sun_lights(); ter()
        if ('skipter-' + name) not in sys.argv: render(OUT + 'terrain-' + name + '.png')
        res = (900, 300, 16) if test else (1800, 600, 72)
        reset(); setup(res[0], res[1], res[2], False, ambient=(0.6, 0.75, 1.0), amb_strength=0.33); camera(WU / 2, HU / 2, WU); sun_lights()
        before = set(bpy.context.scene.objects); ter()
        hide_from_camera([o for o in set(bpy.context.scene.objects) - before if o.type == 'MESH'])
        bg()
        render(OUT + 'bg-' + name + '.png')
