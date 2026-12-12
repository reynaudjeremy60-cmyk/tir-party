"""Les 30 jouets de Tir Party, modélisés par code puis rendus avec Cycles."""
import sys, math
sys.path.insert(0, '.')
from tp3d import *
import bpy, bmesh

OUT = 'out/'
SKIN, SKIN2 = '#F2C9A0', '#B9794F'
INK = '#1B1F3B'

def P(color, rough=0.32, coat=0.5, **k): return mat('m', color, rough=rough, coat=coat, **k)
def F(color): return mat('f', color, rough=0.9, coat=0, sheen=0.6)          # peluche
def E(c, r, m): return sphere('e', c, 1, m, scale=r)

def dome(c, r, m):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=24, radius=1)
    bmesh.ops.scale(bm, vec=r, verts=bm.verts)
    geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
    bmesh.ops.bisect_plane(bm, geom=geom, plane_co=(0, 0, 0), plane_no=(0, 0, 1), clear_inner=True)
    me = bpy.data.meshes.new('dome'); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(m)
    ob = bpy.data.objects.new('dome', me); bpy.context.scene.collection.objects.link(ob); ob.location = c
    s = ob.modifiers.new('s', 'SOLIDIFY'); s.thickness = 0.012
    return ob

HZ = 0.45
def fig(body, head, limb, belly=None, legs=True, arms=True, hr=0.17):
    E((0, 0, 0.2), (0.15, 0.15, 0.16), body)
    if belly: E((0.06, 0, 0.19), (0.11, 0.11, 0.12), belly)
    E((0, 0, HZ), (hr, hr, hr * 0.95), head)
    for s in (-1, 1):
        if legs: E((0.03, s * 0.08, 0.045), (0.075, 0.055, 0.045), limb)
        if arms: E((0.03, s * 0.17, 0.23), (0.045, 0.045, 0.075), limb)

def eyes(z=0.47, spread=0.065, r=0.026, hr=0.17, color=INK):
    dark = P(color, rough=0.1, coat=1.0); white = P('#FFFFFF', rough=0.2)
    x = math.sqrt(max(0.0001, hr * hr - spread * spread - (z - HZ) ** 2)) - 0.006
    for s in (-1, 1):
        E((x, s * spread, z), (r, r, r), dark)
        E((x + r * 0.75, s * spread - 0.008, z + r * 0.4), (r * 0.3,) * 3, white)

def snout(color, r=(0.06, 0.075, 0.052), z=0.415, nose=INK):
    E((0.14, 0, z), r, color)
    if nose: E((0.14 + r[0] * 0.9, 0, z + 0.02), (0.02, 0.026, 0.018), P(nose, rough=0.15, coat=1))
def beak(color, z=0.43, l=0.12, r=0.05): stick('beak', (0.13, 0, z), (0.13 + l, 0, z - 0.01), r, P(color), r2=0.008)
def ears_round(m, r=0.058, z=0.6, y=0.125):
    for s in (-1, 1): E((0, s * y, z), (r * 0.6, r, r), m)
def ears_pointy(m, inner=None):
    for s in (-1, 1):
        stick('ear', (0, s * 0.09, 0.56), (-0.01, s * 0.135, 0.71), 0.06, m, r2=0.006)
def ears_long(m):
    for s in (-1, 1): E((-0.02, s * 0.07, 0.7), (0.03, 0.042, 0.13), m)
def ears_floppy(m):
    for s in (-1, 1): E((0, s * 0.165, 0.45), (0.045, 0.03, 0.09), m)
def antennas(m, tip, y=0.07):
    for s in (-1, 1):
        stick('ant', (0, s * y, 0.6), (0.02, s * (y + 0.04), 0.74), 0.008, m)
        E((0.02, s * (y + 0.04), 0.75), (0.025,) * 3, tip)
def tail(m, kind='ball'):
    if kind == 'ball': E((-0.16, 0, 0.14), (0.05,) * 3, m)
    elif kind == 'long': stick('tail', (-0.12, 0, 0.12), (-0.3, 0, 0.3), 0.03, m, r2=0.018)
    elif kind == 'bushy': E((-0.22, 0, 0.2), (0.11, 0.06, 0.07), m)
    else: stick('tail', (-0.08, 0, 0.13), (-0.34, 0, 0.04), 0.09, m, r2=0.012)
def cape(m): E((-0.15, 0, 0.2), (0.035, 0.16, 0.18), m)
def helmet(m, brim=True, z=0.5):
    dome((0, 0, z), (0.185, 0.185, 0.15), m)
    if brim: cyl('brim', (0.01, 0, z), 0.205, 0.022, m, bevel=0.008)
def human(body, limb, skin=SKIN, **k): fig(P(body), P(skin, rough=0.45, coat=0.2), P(limb), **k); eyes()

# ---------------- Les 30 jouets ----------------
def robot():
    steel = P('#9FB4D8', rough=0.25, metal=0.6); dark = P('#3C4A78', rough=0.3, metal=0.5)
    box('b', -0.14, 0.14, 0.1, 0.36, -0.15, 0.15, steel, bevel=0.03)
    box('h', -0.14, 0.14, 0.37, 0.6, -0.16, 0.16, steel, bevel=0.04)
    box('visor', 0.12, 0.15, 0.44, 0.54, -0.12, 0.12, P('#16203F', rough=0.1, coat=1), bevel=0.01)
    for s in (-1, 1):
        E((0.15, s * 0.06, 0.49), (0.012, 0.03, 0.03), P('#35E0FF', emit='#35E0FF', strength=6))
        box('leg', -0.05, 0.09, 0, 0.1, s * 0.09 - 0.045, s * 0.09 + 0.045, dark, bevel=0.02)
        box('arm', -0.04, 0.05, 0.14, 0.34, s * 0.2 - 0.035, s * 0.2 + 0.035, dark, bevel=0.02)
    stick('ant', (0, 0, 0.6), (0, 0, 0.72), 0.01, dark); E((0, 0, 0.73), (0.03,) * 3, P('#EF4B3F', emit='#EF4B3F', strength=2))
    box('chest', 0.13, 0.15, 0.2, 0.3, -0.07, 0.07, P('#FFC533'), bevel=0.01)
def nounours():
    f = F('#B97A45'); p = F('#E7C08D')
    fig(f, f, f, belly=p); eyes(); snout(p); ears_round(f); tail(f)
def dino():
    g = P('#4CB86A'); p = P('#C9EBA6')
    fig(g, g, g, belly=p); eyes(z=0.5); E((0.15, 0, 0.42), (0.1, 0.1, 0.065), g); tail(g, 'dino')
    for s in (-1, 1): E((0.23, s * 0.04, 0.45), (0.012,) * 3, P(INK))
    o = P('#FF8A3D')
    for i, (x, z) in enumerate([(0.0, 0.62), (-0.09, 0.57), (-0.15, 0.46), (-0.16, 0.32), (-0.2, 0.17)]):
        stick('sp', (x, 0, z - 0.03), (x - 0.03, 0, z + 0.05), 0.035, o, r2=0.004)
def soldat():
    human('#4F7A3A', '#2F4A22'); helmet(P('#3E6B2E', rough=0.45, coat=0.2))
    box('belt', -0.155, 0.155, 0.15, 0.18, -0.155, 0.155, P('#5A3A22'), bevel=0.01)
def canard():
    y = P('#FFD23F', rough=0.25, coat=0.7)
    E((-0.02, 0, 0.16), (0.2, 0.16, 0.15), y); E((0.05, 0, 0.42), (0.14, 0.14, 0.135), y)
    stick('tail', (-0.15, 0, 0.2), (-0.26, 0, 0.3), 0.07, y, r2=0.01)
    for s in (-1, 1): E((-0.03, s * 0.15, 0.19), (0.1, 0.03, 0.07), y)
    E((0.19, 0, 0.4), (0.07, 0.065, 0.03), P('#FF8A3D'))
    dark = P(INK, rough=0.1, coat=1)
    for s in (-1, 1): E((0.15, s * 0.07, 0.46), (0.022,) * 3, dark)
def astronaute():
    w = '#F4F6FF'
    fig(P(w), P(w), P('#C9D0EA'))
    E((0.07, 0, 0.455), (0.115, 0.13, 0.1), P('#2B3A8C', rough=0.05, coat=1, metal=0.6))
    E((0.13, -0.05, 0.5), (0.02, 0.03, 0.02), P('#FFFFFF', rough=0.1))
    box('pack', -0.2, -0.12, 0.12, 0.36, -0.1, 0.1, P('#C9D0EA'), bevel=0.03)
    cyl('ring', (0, 0, 0.33), 0.12, 0.03, P('#EF4B3F'), bevel=0.01)
    box('badge', 0.14, 0.155, 0.2, 0.26, -0.03, 0.03, P('#4F8DF5'), bevel=0.005)
def chevalier():
    met = P('#B8C0D8', rough=0.2, metal=0.9)
    fig(met, met, P('#7A84A8', rough=0.25, metal=0.8))
    box('slit', 0.12, 0.175, 0.45, 0.485, -0.11, 0.11, P('#12162E', rough=0.6), bevel=0.006)
    box('nose', 0.14, 0.18, 0.38, 0.5, -0.012, 0.012, met, bevel=0.005)
    E((-0.03, 0, 0.66), (0.09, 0.03, 0.08), F('#EF4B3F'))
    E((0.15, -0.0, 0.22), (0.02, 0.09, 0.1), P('#4F8DF5', rough=0.25, metal=0.4))
def pirate():
    human('#F4F6FF', '#27409A'); dome((0, 0, 0.47), (0.178, 0.178, 0.165), P('#EF4B3F', rough=0.6, coat=0.1))
    E((-0.17, 0.05, 0.5), (0.04,) * 3, P('#EF4B3F', rough=0.6))
    E((0.145, -0.065, 0.47), (0.03, 0.04, 0.04), P('#12162E'))
    cyl('strap', (0, 0, 0.485), 0.174, 0.016, P('#12162E'), rot=(math.radians(18), 0, 0))
    for z in (0.14, 0.21, 0.28): cyl('st', (0, 0, z), 0.152 - abs(z - 0.2) * 0.25, 0.028, P('#EF4B3F'))
def ninja():
    d = '#23284D'
    fig(P(d, rough=0.6, coat=0.1), P(d, rough=0.6, coat=0.1), P('#12162E', rough=0.6))
    E((0.09, 0, 0.47), (0.085, 0.13, 0.045), P(SKIN, rough=0.5, coat=0.1))
    dark = P(INK, rough=0.1, coat=1)
    for s in (-1, 1): E((0.165, s * 0.06, 0.47), (0.02, 0.024, 0.018), dark)
    cyl('band', (0, 0, 0.535), 0.168, 0.03, P('#EF4B3F', rough=0.6))
    stick('knot', (-0.16, 0, 0.53), (-0.27, 0.03, 0.47), 0.02, P('#EF4B3F', rough=0.6), r2=0.012)
    cyl('belt', (0, 0, 0.19), 0.153, 0.03, P('#EF4B3F', rough=0.6))
def licorne():
    w = F('#FFFFFF'); pk = F('#FF8FC7')
    fig(w, w, w); eyes(); E((0.14, 0, 0.42), (0.075, 0.075, 0.06), w); ears_pointy(w)
    stick('horn', (0.06, 0, 0.6), (0.13, 0, 0.8), 0.03, P('#FFC533', rough=0.2, metal=0.5), r2=0.004)
    for i, (x, z) in enumerate([(-0.02, 0.63), (-0.1, 0.58), (-0.15, 0.49), (-0.16, 0.39)]):
        E((x, 0, z), (0.055, 0.04, 0.055), F(['#FF8FC7', '#B06BE8', '#4F8DF5', '#35C2A1'][i]))
    tail(pk, 'bushy')
def lapin():
    w = F('#FFE3EE'); fig(w, w, w, belly=F('#FFFFFF')); eyes(); snout(F('#FFFFFF'), nose='#FF6FA8'); ears_long(w); tail(F('#FFFFFF'))
def chat():
    o = F('#F59A3C'); fig(o, o, o, belly=F('#FFE2B8')); eyes(r=0.03); snout(F('#FFE2B8'), r=(0.045, 0.06, 0.04), nose='#FF6FA8'); ears_pointy(o); tail(o, 'long')
def chien():
    t = F('#D9A066'); b = F('#7A4A26'); fig(t, t, t, belly=F('#F3DDB8')); eyes(); snout(F('#F3DDB8')); ears_floppy(b); tail(b, 'long')
    E((0.05, -0.1, 0.56), (0.06, 0.05, 0.05), b)
def pingouin():
    k = P('#1F2547', rough=0.3); w = P('#FFFFFF'); o = P('#FF8A3D')
    fig(k, k, o, belly=w, arms=False); eyes(); E((0.09, 0, 0.43), (0.09, 0.12, 0.09), w); eyes(z=0.475, spread=0.06)
    beak('#FF8A3D', z=0.43, l=0.09, r=0.04)
    for s in (-1, 1): E((-0.01, s * 0.165, 0.22), (0.04, 0.025, 0.1), k)
def grenouille():
    g = P('#5CC44A'); fig(g, g, g, belly=P('#D7F2A8'))
    for s in (-1, 1):
        E((0.06, s * 0.085, 0.6), (0.055,) * 3, g); E((0.1, s * 0.085, 0.615), (0.028,) * 3, P('#FFFFFF')); E((0.123, s * 0.085, 0.62), (0.014,) * 3, P(INK, rough=0.1))
    E((0.13, 0, 0.42), (0.05, 0.11, 0.02), P('#2E7D32'))
def singe():
    b = F('#8A5A33'); p = F('#EBC79A'); fig(b, b, b, belly=p); E((0.08, 0, 0.45), (0.1, 0.12, 0.11), p); eyes(z=0.48, spread=0.055); snout(p, nose='#5A3A22')
    for s in (-1, 1): E((0, s * 0.17, 0.47), (0.03, 0.045, 0.055), p)
    tail(b, 'long')
def panda():
    w = F('#FFFFFF'); k = F('#23284D'); fig(w, w, k)
    for s in (-1, 1): E((0.13, s * 0.065, 0.47), (0.035, 0.042, 0.05), k)
    eyes(z=0.47, spread=0.065, r=0.02, color='#FFFFFF'); snout(w); ears_round(k)
def renard():
    o = F('#F2702F'); w = F('#FFFFFF'); fig(o, o, F('#3A2A26'), belly=w); eyes(); snout(w, r=(0.075, 0.06, 0.045)); ears_pointy(o); tail(o, 'bushy'); E((-0.31, 0, 0.21), (0.04, 0.045, 0.05), w)
def lion():
    y = F('#F2B33D'); br = F('#9A5A1E'); fig(y, y, y, belly=F('#FBE3A6'))
    for i in range(12):
        a = i * math.pi / 6; E((-0.03, 0.17 * math.cos(a), HZ + 0.17 * math.sin(a)), (0.06, 0.065, 0.065), br)
    eyes(); snout(F('#FBE3A6'), nose='#5A3A22'); tail(y, 'long'); E((-0.3, 0, 0.31), (0.035,) * 3, br)
def cochon():
    p = P('#FF9EBB', rough=0.4, coat=0.3); fig(p, p, p); eyes()
    cyl('snout', (0.165, 0, 0.42), 0.055, 0.05, P('#FF7FA6', rough=0.4), axis='X', bevel=0.012)
    for s in (-1, 1):
        E((0.192, s * 0.02, 0.42), (0.006, 0.012, 0.018), P('#C24572'))
        stick('ear', (0.02, s * 0.1, 0.57), (0.07, s * 0.15, 0.66), 0.055, p, r2=0.008)
    stick('tail', (-0.14, 0, 0.16), (-0.2, 0.02, 0.24), 0.015, p)
def alien():
    g = P('#7BE06A', rough=0.2, coat=0.8); fig(g, g, g, hr=0.19)
    k = P('#12162E', rough=0.05, coat=1)
    for s in (-1, 1): E((0.14, s * 0.075, 0.47), (0.035, 0.05, 0.065), k); E((0.165, s * 0.075 - 0.012, 0.5), (0.01,) * 3, P('#FFFFFF'))
    antennas(g, P('#FFC533', emit='#FFC533', strength=3))
    cyl('collar', (0, 0, 0.34), 0.11, 0.03, P('#B06BE8'), bevel=0.01)
def magicien():
    pu = P('#7B4AD9', rough=0.5, coat=0.15)
    stick('robe', (0, 0, 0.0), (0, 0, 0.36), 0.2, pu, verts=48, r2=0.1)
    E((0, 0, HZ), (0.17, 0.17, 0.16), P(SKIN, rough=0.45, coat=0.2)); eyes()
    E((0.1, 0, 0.36), (0.09, 0.12, 0.1), F('#FFFFFF'))
    for s in (-1, 1): E((0.03, s * 0.18, 0.24), (0.05, 0.045, 0.08), pu)
    cyl('brim', (0, 0, 0.57), 0.21, 0.02, pu, bevel=0.008)
    stick('hat', (0, 0, 0.57), (-0.05, 0, 0.86), 0.13, pu, verts=48, r2=0.006)
    cyl('band', (0, 0, 0.6), 0.125, 0.035, P('#FFC533', rough=0.2, metal=0.5))
def herisson():
    b = F('#6B4A2E'); p = F('#EBC79A'); fig(p, p, p)
    sp = P('#5A3A22', rough=0.5)
    for i in range(7):
        for j in range(-3, 4):
            a = math.radians(20 + i * 22); bb = math.radians(j * 24)
            d = (-math.sin(a) * math.cos(bb) * 0.9 - 0.1, math.sin(bb), math.cos(a) * math.cos(bb))
            c = (-0.02, 0, 0.33); r0 = 0.16
            p0 = (c[0] + d[0] * r0, c[1] + d[1] * r0 * 0.95, c[2] + d[2] * r0 * 1.5)
            p1 = (c[0] + d[0] * (r0 + 0.09), c[1] + d[1] * (r0 + 0.09) * 0.95, c[2] + d[2] * (r0 + 0.07) * 1.5)
            stick('sp', p0, p1, 0.035, sp, verts=8, r2=0.003)
    E((-0.04, 0, 0.33), (0.16, 0.165, 0.27), b)
    eyes(); snout(p, r=(0.07, 0.06, 0.045))
def bonhomme_neige():
    w = P('#FFFFFF', rough=0.6, coat=0.1)
    E((0, 0, 0.17), (0.18, 0.18, 0.17), w); E((0, 0, HZ), (0.15, 0.15, 0.145), w); eyes(hr=0.15, z=0.48, spread=0.055)
    stick('carrot', (0.13, 0, 0.44), (0.27, 0, 0.43), 0.03, P('#FF8A3D'), r2=0.004)
    k = P('#23284D', rough=0.4)
    cyl('brim', (0, 0, 0.575), 0.16, 0.018, k, bevel=0.006); cyl('top', (0, 0, 0.65), 0.1, 0.14, k, bevel=0.01); cyl('band', (0, 0, 0.6), 0.103, 0.03, P('#EF4B3F'))
    cyl('scarf', (0, 0, 0.33), 0.12, 0.045, F('#EF4B3F'), bevel=0.015)
    for z in (0.15, 0.23): E((0.17, 0, z), (0.02,) * 3, k)
    for s in (-1, 1): stick('arm', (0, s * 0.15, 0.22), (0.06, s * 0.3, 0.32), 0.012, P('#5A3A22', rough=0.8))
def fantome():
    w = P('#F4F6FF', rough=0.35, coat=0.4)
    stick('b', (0, 0, 0.03), (0, 0, 0.42), 0.19, w, verts=48, r2=0.17); E((0, 0, 0.42), (0.17, 0.17, 0.17), w)
    for i in range(8):
        a = i * math.pi / 4; E((0.15 * math.cos(a), 0.15 * math.sin(a), 0.04), (0.06, 0.06, 0.045), w)
    k = P('#12162E', rough=0.1, coat=1)
    for s in (-1, 1): E((0.15, s * 0.06, 0.44), (0.02, 0.03, 0.042), k); E((0.03, s * 0.2, 0.26), (0.05, 0.045, 0.06), w)
    E((0.165, 0, 0.34), (0.015, 0.035, 0.03), k)
def pieuvre():
    pu = P('#9A5BE0', rough=0.25, coat=0.7)
    E((0, 0, 0.36), (0.2, 0.2, 0.22), pu); eyes(z=0.37, spread=0.08, hr=0.2, r=0.03)
    for i in range(8):
        a = i * math.pi / 4 + 0.2
        stick('t', (0.1 * math.cos(a), 0.1 * math.sin(a), 0.2), (0.24 * math.cos(a), 0.24 * math.sin(a), 0.03), 0.055, pu, r2=0.025)
        E((0.25 * math.cos(a), 0.25 * math.sin(a), 0.03), (0.03,) * 3, P('#FF8FC7'))
    E((0.19, 0, 0.3), (0.012, 0.04, 0.012), P('#5A2E99'))
def abeille():
    y = P('#FFC533'); k = P('#23284D')
    fig(y, y, k)
    for z in (0.13, 0.23): cyl('stripe', (0, 0, z), 0.152 - abs(z - 0.2) * 0.3, 0.04, k)
    eyes(); antennas(k, k)
    w = P('#EAF4FF', rough=0.1, coat=1)
    for s in (-1, 1): E((-0.1, s * 0.13, 0.36), (0.03, 0.09, 0.12), w)
    stick('dard', (-0.13, 0, 0.14), (-0.22, 0, 0.1), 0.03, k, r2=0.003)
def super_heros():
    human('#2F62E0', '#EF4B3F', skin=SKIN2); cape(P('#EF4B3F', rough=0.5, coat=0.1))
    E((0.085, 0, 0.475), (0.09, 0.135, 0.04), P('#2F62E0'))
    eyes(color='#FFFFFF', r=0.022)
    pts = []
    for i in range(10):
        a = math.pi / 2 + i * math.pi / 5; r = 0.022 if i % 2 else 0.055
        pts.append((r * math.cos(a), 0.22 + r * math.sin(a)))
    o = prism('star', pts, -0.008, 0.008, P('#FFC533', rough=0.2, metal=0.4), bevel=0)
    o.rotation_euler = (0, 0, math.radians(90)); o.location = (0.152, 0, 0)
    cyl('belt', (0, 0, 0.13), 0.14, 0.03, P('#FFC533'))
def cowboy():
    human('#2FA8A0', '#6B4A2E', skin=SKIN)
    br = P('#8A5A2B', rough=0.6, coat=0.1)
    cyl('brim', (0, 0, 0.585), 0.24, 0.018, br, bevel=0.007); dome((0, 0, 0.585), (0.125, 0.125, 0.13), br); cyl('band', (0, 0, 0.61), 0.128, 0.025, P('#FFC533'))
    cyl('scarf', (0, 0, 0.33), 0.12, 0.04, F('#EF4B3F'), bevel=0.012); stick('sc', (0.1, 0, 0.33), (0.15, 0.02, 0.24), 0.04, F('#EF4B3F'), r2=0.006)
    E((0.14, -0.06, 0.26), (0.012, 0.03, 0.03), P('#FFC533', rough=0.2, metal=0.6))
def pompier():
    human('#F2B33D', '#23284D', skin=SKIN2); r = P('#E0352B', rough=0.25, coat=0.7)
    helmet(r); E((0.17, 0, 0.56), (0.02, 0.045, 0.05), P('#FFC533', rough=0.2, metal=0.6)); E((-0.14, 0, 0.5), (0.1, 0.15, 0.02), r)
    for z in (0.12, 0.27): cyl('refl', (0, 0, z), 0.153 - abs(z - 0.2) * 0.3, 0.025, P('#DDE3F5', rough=0.2, metal=0.6))

TOYS = {'robot': robot, 'nounours': nounours, 'dino': dino, 'soldat': soldat, 'canard': canard, 'astronaute': astronaute,
        'chevalier': chevalier, 'pirate': pirate, 'ninja': ninja, 'licorne': licorne, 'lapin': lapin, 'chat': chat, 'chien': chien,
        'pingouin': pingouin, 'grenouille': grenouille, 'singe': singe, 'panda': panda, 'renard': renard, 'lion': lion,
        'cochon': cochon, 'alien': alien, 'magicien': magicien, 'herisson': herisson, 'bonhomme': bonhomme_neige, 'fantome': fantome,
        'pieuvre': pieuvre, 'abeille': abeille, 'heros': super_heros, 'cowboy': cowboy, 'pompier': pompier}

def lights():
    area((-3, -5, 6), (0, 0, 0.3), 620, (1.0, 0.9, 0.78), size=4)
    area((4, -4, 3), (0, 0, 0.3), 170, (0.7, 0.8, 1.0), size=5)
    area((0, 4, 3), (0, 0, 0.4), 320, (1, 1, 1), size=3)

def render_toy(name, size=250, samples=48):
    reset(); setup(size, size, samples, True, amb_strength=0.6); camera(0, 0.42, 1.0, elev=10); lights()
    TOYS[name]()
    piv = bpy.data.objects.new('piv', None); bpy.context.scene.collection.objects.link(piv)
    for o in list(bpy.context.scene.objects):
        if o.type == 'MESH': o.parent = piv
    piv.rotation_euler = (0, 0, math.radians(-38))
    render(OUT + 'toy-' + name + '.png')

if __name__ == '__main__':
    names = [a for a in sys.argv[1:] if a in TOYS] or list(TOYS)
    for n in names:
        render_toy(n)
