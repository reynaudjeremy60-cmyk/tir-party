"""Deuxième série : 30 jouets aux formes et tailles variées (ferme, dinosaures, militaires, poupées, figurines, briques)."""
import sys, math
sys.path.insert(0, '.')
from tp3d import *
import toys as T
from toys import P, F, E, dome, INK, SKIN, SKIN2
import bpy

OUT = 'out/'
DARK = lambda: P(INK, rough=0.1, coat=1)

def eyes_at(cx, cz, hr, spread=0.045, r=0.018, color=INK, fwd=None):
    d = P(color, rough=0.1, coat=1); w = P('#FFFFFF', rough=0.2)
    x = cx + (fwd if fwd is not None else math.sqrt(max(1e-4, hr * hr - spread * spread)) - 0.004)
    for s in (-1, 1):
        E((x, s * spread, cz + hr * 0.12), (r, r, r), d)
        E((x + r * 0.7, s * spread - r * 0.3, cz + hr * 0.12 + r * 0.4), (r * 0.32,) * 3, w)

# ---------------- Quadrupèdes ----------------
def quad(body, leg, L=0.46, rb=0.15, z=0.3, legr=0.05, hoof=None):
    E((0, 0, z), (L / 2, rb * 0.92, rb), body)
    for sx in (-1, 1):
        for sy in (-1, 1):
            x = sx * L * 0.3; y = sy * rb * 0.55
            stick('leg', (x, y, z - rb * 0.3), (x, y, 0.035), legr, leg, r2=legr * 0.85)
            E((x + 0.008, y, 0.028), (legr * 1.15, legr * 1.05, 0.03), hoof or leg)

def vache():
    w = P('#FFFFFF', rough=0.4); k = P('#2A2A3A', rough=0.4); pk = P('#FFB3C7', rough=0.4)
    quad(w, w, L=0.5, rb=0.16, z=0.32, hoof=k)
    for (x, y, z, r) in [(-0.08, -0.13, 0.36, (0.09, 0.03, 0.08)), (0.1, -0.12, 0.3, (0.06, 0.03, 0.06)), (-0.14, 0.1, 0.4, (0.08, 0.05, 0.06)), (0.02, 0, 0.47, (0.09, 0.09, 0.02))]: E((x, y, z), r, k)
    E((0.3, 0, 0.44), (0.12, 0.1, 0.1), w); E((0.39, 0, 0.4), (0.06, 0.075, 0.055), pk); eyes_at(0.3, 0.46, 0.1, spread=0.06, fwd=0.085)
    for s in (-1, 1):
        stick('horn', (0.27, s * 0.06, 0.52), (0.29, s * 0.1, 0.6), 0.018, P('#F2E6C8'), r2=0.004)
        E((0.25, s * 0.12, 0.47), (0.025, 0.05, 0.03), k)
        E((0.425, s * 0.025, 0.41), (0.008, 0.012, 0.014), P('#C24572'))
    E((-0.05, 0, 0.17), (0.07, 0.06, 0.04), pk)
    stick('tail', (-0.24, 0, 0.36), (-0.3, 0, 0.16), 0.012, w); E((-0.3, 0, 0.14), (0.025,) * 3, k)
def cochon():
    p = P('#FF9EBB', rough=0.4, coat=0.3); d = P('#E0708F', rough=0.4)
    quad(p, p, L=0.42, rb=0.17, z=0.25, legr=0.048, hoof=d)
    E((0.24, 0, 0.3), (0.12, 0.115, 0.11), p); cyl('snout', (0.36, 0, 0.28), 0.05, 0.04, d, axis='X', bevel=0.012); eyes_at(0.24, 0.32, 0.115, spread=0.055, fwd=0.095)
    for s in (-1, 1):
        stick('ear', (0.2, s * 0.07, 0.38), (0.25, s * 0.12, 0.46), 0.05, p, r2=0.006); E((0.382, s * 0.018, 0.28), (0.005, 0.01, 0.016), P('#A8385C'))
    for i in range(8):
        a = i * 0.9; E((-0.22 - 0.012 * i, 0.02 * math.cos(a), 0.3 + 0.02 * math.sin(a) + 0.005 * i), (0.012,) * 3, p)
def mouton():
    wl = F('#FFFDF5'); k = P('#3A3340', rough=0.5)
    quad(k, k, L=0.36, rb=0.1, z=0.27, legr=0.032)
    import random; random.seed(3)
    for i in range(34):
        a = random.uniform(0, 6.28); b = random.uniform(-1.2, 1.3); r = random.uniform(0.06, 0.085)
        E((0.2 * math.cos(b) * math.cos(a) * 1.05 - 0.02, 0.15 * math.cos(b) * math.sin(a), 0.33 + 0.14 * math.sin(b)), (r,) * 3, wl)
    E((0.24, 0, 0.36), (0.085, 0.07, 0.075), k); eyes_at(0.24, 0.37, 0.07, spread=0.04, fwd=0.065, color='#FFFFFF', r=0.016)
    for s in (-1, 1): E((0.2, s * 0.085, 0.37), (0.025, 0.045, 0.02), k)
    for a in range(5): E((0.2 + 0.02 * math.cos(a), 0.04 * math.sin(a * 2), 0.44), (0.045,) * 3, wl)
def cheval_base(c, mane, horn=False):
    b = P(c, rough=0.4); m = F(mane); h = P('#3A2A26', rough=0.4)
    quad(b, b, L=0.5, rb=0.13, z=0.43, legr=0.036, hoof=h)
    stick('neck', (0.2, 0, 0.46), (0.3, 0, 0.68), 0.085, b, r2=0.06)
    E((0.35, 0, 0.7), (0.11, 0.06, 0.065), b); E((0.43, 0, 0.68), (0.05, 0.05, 0.045), P('#F3DDB8', rough=0.5) if not horn else P('#FFD9E8')); eyes_at(0.33, 0.71, 0.06, spread=0.05, fwd=0.05)
    for s in (-1, 1): stick('ear', (0.27, s * 0.035, 0.75), (0.26, s * 0.05, 0.83), 0.025, b, r2=0.004)
    for i in range(6): E((0.2 + i * 0.012, 0, 0.5 + i * 0.05), (0.035, 0.025, 0.05), m if not horn else F(['#FF8FC7', '#B06BE8', '#4F8DF5', '#35C2A1', '#FFC533', '#FF8A3D'][i]))
    stick('tail', (-0.24, 0, 0.47), (-0.36, 0, 0.2), 0.045, m, r2=0.012)
    if horn: stick('horn', (0.33, 0, 0.76), (0.4, 0, 0.93), 0.022, P('#FFC533', rough=0.2, metal=0.5), r2=0.003)
def cheval(): cheval_base('#9A5A2E', '#3A2A26')
def licorne(): cheval_base('#FFFFFF', '#FF8FC7', horn=True)
def poule():
    w = P('#FFFDF5', rough=0.5); r = P('#EF4B3F', rough=0.4); y = P('#FFB020', rough=0.4)
    E((0, 0, 0.16), (0.13, 0.11, 0.11), w); E((0.1, 0, 0.3), (0.07, 0.065, 0.07), w); eyes_at(0.1, 0.31, 0.065, spread=0.04, r=0.014)
    stick('beak', (0.16, 0, 0.3), (0.21, 0, 0.29), 0.025, y, r2=0.003); E((0.15, 0, 0.26), (0.015, 0.015, 0.03), r)
    for i in range(3): E((0.09 - i * 0.03, 0, 0.375 - i * 0.008), (0.022, 0.015, 0.028), r)
    for i in range(3): stick('tf', (-0.1, (i - 1) * 0.04, 0.2), (-0.2, (i - 1) * 0.07, 0.32), 0.035, w, r2=0.008)
    for s in (-1, 1):
        stick('leg', (0.01, s * 0.045, 0.08), (0.01, s * 0.045, 0.015), 0.01, y); E((0.03, s * 0.045, 0.012), (0.035, 0.022, 0.01), y); E((-0.01, s * 0.105, 0.17), (0.08, 0.02, 0.06), w)

# ---------------- Dinosaures ----------------
def trex():
    g = P('#4CA85A', rough=0.4); b = P('#D9E8A6', rough=0.4); d = P('#2E7D3A', rough=0.4)
    E((-0.02, 0, 0.42), (0.2, 0.14, 0.17), g); E((0.06, 0, 0.36), (0.12, 0.11, 0.12), b)
    stick('tail', (-0.12, 0, 0.4), (-0.5, 0, 0.3), 0.12, g, r2=0.012)
    stick('neck', (0.1, 0, 0.5), (0.2, 0, 0.66), 0.11, g, r2=0.1)
    box('head', 0.1, 0.42, 0.62, 0.82, -0.11, 0.11, g, bevel=0.06, seg=5)
    box('jaw', 0.14, 0.4, 0.55, 0.63, -0.09, 0.09, b, bevel=0.03)
    for i in range(5):
        for s in (-1, 1): stick('tooth', (0.2 + i * 0.045, s * 0.085, 0.635), (0.2 + i * 0.045, s * 0.085, 0.6), 0.012, P('#FFFFFF'), r2=0.002)
    eyes_at(0.26, 0.74, 0.11, spread=0.105, fwd=0.04, r=0.022, color='#FFC533'); E((0.2, 0, 0.83), (0.09, 0.08, 0.025), d)
    for s in (-1, 1):
        stick('thigh', (-0.02, s * 0.12, 0.38), (0.03, s * 0.13, 0.04), 0.085, g, r2=0.05); E((0.06, s * 0.13, 0.035), (0.1, 0.055, 0.035), g)
        stick('arm', (0.14, s * 0.1, 0.44), (0.24, s * 0.1, 0.38), 0.025, g, r2=0.015)
    for i in range(6): stick('sp', (-0.4 + i * 0.08, 0, 0.36 + i * 0.035), (-0.42 + i * 0.08, 0, 0.44 + i * 0.04), 0.03, d, r2=0.004)
def triceratops():
    o = P('#E08A3C', rough=0.4); b = P('#F6D9A8', rough=0.4); h = P('#FFF4D6', rough=0.3)
    quad(o, o, L=0.52, rb=0.19, z=0.3, legr=0.065)
    stick('tail', (-0.22, 0, 0.3), (-0.46, 0, 0.16), 0.1, o, r2=0.012)
    cyl('frill', (0.27, 0, 0.42), 0.21, 0.04, o, axis='X', bevel=0.018, rot=(0, math.radians(70), 0))
    for i in range(7):
        a = math.radians(-75 + i * 25); E((0.2, 0.2 * math.sin(a), 0.44 + 0.2 * math.cos(a)), (0.028,) * 3, b)
    E((0.36, 0, 0.33), (0.14, 0.1, 0.1), o); stick('beak', (0.46, 0, 0.3), (0.54, 0, 0.26), 0.05, b, r2=0.01)
    stick('h1', (0.46, 0, 0.37), (0.52, 0, 0.46), 0.025, h, r2=0.003)
    for s in (-1, 1): stick('h2', (0.34, s * 0.055, 0.4), (0.47, s * 0.07, 0.58), 0.028, h, r2=0.003)
    eyes_at(0.36, 0.34, 0.1, spread=0.085, fwd=0.07)
def stegosaure():
    t = P('#3FA7B8', rough=0.4); pl = P('#FF8A3D', rough=0.4)
    quad(t, t, L=0.5, rb=0.17, z=0.3, legr=0.055)
    E((0, 0, 0.36), (0.2, 0.13, 0.15), t)
    stick('tail', (-0.2, 0, 0.3), (-0.5, 0, 0.2), 0.09, t, r2=0.015)
    stick('neck', (0.2, 0, 0.3), (0.36, 0, 0.22), 0.07, t, r2=0.05); E((0.4, 0, 0.21), (0.07, 0.05, 0.045), t); eyes_at(0.4, 0.22, 0.05, spread=0.04, fwd=0.035, r=0.012)
    for i, (x, s) in enumerate([(-0.24, 0.07), (-0.14, 0.1), (-0.03, 0.13), (0.09, 0.11), (0.19, 0.08)]):
        z = 0.5 - abs(x + 0.02) * 0.45
        o = E((x, 0, z + s * 0.6), (s * 0.75, 0.018, s), pl)
    for s in (-1, 1):
        stick('spk', (-0.44, 0, 0.22), (-0.5, s * 0.08, 0.32), 0.016, P('#FFF4D6'), r2=0.002)
def diplodocus():
    v = P('#8C6BD9', rough=0.4); b = P('#D9CCF5', rough=0.4)
    quad(v, v, L=0.44, rb=0.16, z=0.32, legr=0.06)
    E((0.02, 0, 0.27), (0.17, 0.12, 0.1), b)
    stick('tail', (-0.18, 0, 0.32), (-0.52, 0, 0.1), 0.09, v, r2=0.01)
    pts = [(0.16, 0.38), (0.26, 0.56), (0.3, 0.76), (0.34, 0.92)]
    for a, c in zip(pts, pts[1:]): stick('neck', (a[0], 0, a[1]), (c[0], 0, c[1]), 0.075 - 0.012 * pts.index(a), v, r2=0.065 - 0.012 * pts.index(a)); E((c[0], 0, c[1]), (0.065 - 0.012 * pts.index(a),) * 3, v)
    E((0.39, 0, 0.95), (0.085, 0.055, 0.05), v); eyes_at(0.39, 0.96, 0.05, spread=0.045, fwd=0.03, r=0.014)
def dragon():
    r = P('#D9372B', rough=0.35); y = P('#FFC533', rough=0.4); h = P('#FFF4D6', rough=0.3)
    quad(r, r, L=0.44, rb=0.15, z=0.3, legr=0.055); E((0.02, 0, 0.25), (0.16, 0.11, 0.09), y)
    stick('tail', (-0.18, 0, 0.3), (-0.48, 0, 0.36), 0.08, r, r2=0.015); stick('spade', (-0.46, 0, 0.36), (-0.56, 0, 0.4), 0.05, y, r2=0.003)
    stick('neck', (0.16, 0, 0.36), (0.27, 0, 0.58), 0.085, r, r2=0.065)
    E((0.32, 0, 0.62), (0.12, 0.085, 0.08), r); E((0.4, 0, 0.59), (0.06, 0.06, 0.045), r); eyes_at(0.3, 0.64, 0.08, spread=0.07, fwd=0.05, color='#FFC533', r=0.02)
    for s in (-1, 1):
        stick('horn', (0.25, s * 0.05, 0.68), (0.18, s * 0.08, 0.8), 0.022, h, r2=0.003)
        o = prism('wing', [(-0.02, 0.42), (-0.3, 0.78), (-0.22, 0.56), (-0.36, 0.56), (-0.22, 0.44)], s * 0.1 - 0.006, s * 0.1 + 0.006, y, bevel=0)
        o.rotation_euler = (math.radians(-s * 28), 0, 0)
    for i in range(4): stick('sp', (-0.12 + i * 0.07, 0, 0.44), (-0.14 + i * 0.07, 0, 0.5), 0.022, y, r2=0.003)

# ---------------- Grandes figurines ----------------
def figure(skin, top, bottom, shoes, limb=None, slim=False, legs=True, arms=True, head=True, hand=None, sleeve=True):
    sk = P(skin, rough=0.45, coat=0.2); tp = P(top, rough=0.45, coat=0.2); bt = P(bottom, rough=0.45, coat=0.2); sh = P(shoes, rough=0.4)
    w = 0.085 if slim else 0.105
    if legs:
        for s in (-1, 1):
            stick('leg', (0, s * 0.05, 0.4), (0, s * 0.055, 0.06), 0.05 if not slim else 0.04, bt, r2=0.042 if not slim else 0.032)
            E((0.025, s * 0.055, 0.035), (0.065, 0.042, 0.035), sh)
    stick('torso', (0, 0, 0.38), (0, 0, 0.62), w, tp, verts=40, r2=w * 1.12); E((0, 0, 0.62), (w * 1.12, w * 1.25, 0.05), tp)
    if arms:
        for s in (-1, 1):
            stick('arm', (0, s * (w + 0.04), 0.62), (0.03, s * (w + 0.075), 0.4), 0.036 if not slim else 0.028, tp if sleeve else sk, r2=0.03 if not slim else 0.024)
            E((0.035, s * (w + 0.078), 0.385), (0.034 if not slim else 0.028,) * 3, P(hand, rough=0.4) if hand else sk)
    stick('neck', (0, 0, 0.64), (0, 0, 0.7), 0.035, sk)
    if head: E((0, 0, 0.77), (0.1, 0.1, 0.105), sk); eyes_at(0, 0.77, 0.1)
HEADZ = 0.77
def hair_long(color, length=0.3):
    h = P(color, rough=0.5, coat=0.3)
    dome((-0.005, 0, HEADZ - 0.005), (0.108, 0.108, 0.115), h); E((-0.07, 0, HEADZ - length / 2), (0.06, 0.1, length / 2 + 0.06), h)
def spiky(color, n=9, l=0.13):
    h = P(color, rough=0.4, coat=0.4); dome((-0.005, 0, HEADZ), (0.106, 0.106, 0.11), h)
    for i in range(n):
        a = math.radians(-110 + i * 220 / (n - 1)); b = (i % 3 - 1) * 0.5
        d = (math.sin(b) * 0.5 - 0.15, math.sin(a) * math.cos(b), math.cos(a) * math.cos(b) + 0.25)
        stick('spk', (d[0] * 0.06, d[1] * 0.07, HEADZ + d[2] * 0.06), (d[0] * (0.06 + l), d[1] * (0.07 + l), HEADZ + d[2] * (0.06 + l)), 0.045, h, verts=12, r2=0.003)

def poupee():
    figure(SKIN, '#FF5FA2', '#FF5FA2', '#FF2D7E', slim=True, sleeve=False)
    stick('skirt', (0, 0, 0.45), (0, 0, 0.22), 0.09, P('#FF8FC7', rough=0.5), verts=48, r2=0.2); hair_long('#FFD766', 0.34)
    cyl('belt', (0, 0, 0.45), 0.092, 0.025, P('#FFFFFF'))
def rockeuse():
    figure(SKIN2, '#23284D', '#23284D', '#12162E', slim=True)
    stick('skirt', (0, 0, 0.42), (0, 0, 0.3), 0.09, P('#FF2D7E', rough=0.5), verts=48, r2=0.15); hair_long('#9A5BE0', 0.2); spiky('#9A5BE0', n=5, l=0.06)
    box('guitar', 0.09, 0.12, 0.34, 0.5, -0.09, 0.03, P('#EF4B3F', rough=0.2, coat=0.8), bevel=0.012); stick('neckg', (0.105, -0.03, 0.5), (0.105, -0.16, 0.66), 0.012, P('#F2E6C8'))
def princesse():
    figure(SKIN, '#4F8DF5', '#4F8DF5', '#4F8DF5', slim=True, legs=False)
    stick('gown', (0, 0, 0.46), (0, 0, 0.0), 0.085, P('#6FA5FF', rough=0.45, coat=0.3), verts=48, r2=0.27); stick('gown2', (0, 0, 0.3), (0, 0, 0.0), 0.2, P('#BFD8FF', rough=0.5), verts=48, r2=0.275)
    h = P('#7A4A26', rough=0.5); dome((-0.005, 0, HEADZ), (0.108, 0.108, 0.115), h); E((-0.03, 0, 0.9), (0.06, 0.06, 0.055), h)
    g = P('#FFC533', rough=0.2, metal=0.6); cyl('crown', (0.01, 0, 0.865), 0.06, 0.03, g)
    for i in range(5): a = i * 1.257; stick('cp', (0.01 + 0.055 * math.cos(a), 0.055 * math.sin(a), 0.875), (0.01 + 0.06 * math.cos(a), 0.06 * math.sin(a), 0.92), 0.014, g, r2=0.002)
def sirene():
    figure(SKIN2, '#B06BE8', '#B06BE8', '#B06BE8', slim=True, legs=False, sleeve=False)
    t = P('#FF5FA2', rough=0.25, coat=0.8)
    for a, b, r1, r2 in [((0, 0, 0.42), (0.1, 0, 0.2), 0.095, 0.085), ((0.1, 0, 0.2), (0.26, 0, 0.08), 0.085, 0.055), ((0.26, 0, 0.08), (0.38, 0, 0.1), 0.055, 0.03)]:
        stick('tail', a, b, r1, t, r2=r2); E(b, (r2,) * 3, t)
    for s in (-1, 1): E((0.44, s * 0.06, 0.14), (0.07, 0.05, 0.025), P('#FF8FC7', rough=0.25, coat=0.8))
    hair_long('#35C2A1', 0.36)
def combattant():
    figure(SKIN, '#7B4AD9', '#7B4AD9', '#23284D', sleeve=False); spiky('#27409A', n=9, l=0.15)
    cyl('belt', (0, 0, 0.42), 0.112, 0.04, P('#FFC533', rough=0.5)); stick('knot', (0.1, 0.02, 0.42), (0.13, 0.04, 0.32), 0.022, P('#FFC533', rough=0.5), r2=0.012)
    for s in (-1, 1): cyl('wrist', (0.03, s * 0.178, 0.42), 0.036, 0.05, P('#FFC533', rough=0.5))
    E((0.06, 0, 0.56), (0.05, 0.1, 0.06), P(SKIN, rough=0.45, coat=0.2))
def ninja():
    figure('#23284D', '#23284D', '#23284D', '#12162E', hand='#12162E')
    E((0.045, 0, 0.785), (0.065, 0.085, 0.032), P(SKIN, rough=0.5)); eyes_at(0, 0.775, 0.1, r=0.014)
    cyl('band', (0, 0, 0.83), 0.099, 0.03, P('#EF4B3F', rough=0.6)); stick('k', (-0.09, 0, 0.83), (-0.2, 0.04, 0.76), 0.018, P('#EF4B3F', rough=0.6), r2=0.01)
    cyl('belt', (0, 0, 0.42), 0.112, 0.035, P('#EF4B3F', rough=0.6))
    stick('katana', (-0.1, 0.1, 0.38), (-0.1, -0.12, 0.86), 0.014, P('#C9D0EA', rough=0.2, metal=0.9)); stick('handle', (-0.1, -0.12, 0.86), (-0.1, -0.15, 0.93), 0.018, P('#12162E'))
def pirate():
    figure(SKIN, '#A8261D', '#23284D', '#3A2A26')
    stick('coat', (0, 0, 0.5), (0, 0, 0.26), 0.115, P('#A8261D', rough=0.5), verts=48, r2=0.17); cyl('belt', (0, 0, 0.45), 0.12, 0.035, P('#FFC533', rough=0.3, metal=0.4))
    E((0.06, 0, 0.71), (0.06, 0.08, 0.07), P('#3A2A26', rough=0.8)); E((0.085, -0.045, 0.79), (0.02, 0.03, 0.028), P('#12162E'))
    k = P('#1B1F3B', rough=0.5); cyl('hatb', (0, 0, 0.85), 0.17, 0.02, k, bevel=0.008, verts=3); dome((0, 0, 0.85), (0.095, 0.095, 0.09), k)
    E((0.09, 0, 0.9), (0.012, 0.03, 0.03), P('#FFFFFF'))
    stick('sword', (0.04, -0.2, 0.4), (0.26, -0.22, 0.66), 0.014, P('#D8DEF5', rough=0.15, metal=0.9), r2=0.004); E((0.05, -0.2, 0.41), (0.03,) * 3, P('#FFC533', metal=0.6, rough=0.2))
def heros():
    figure(SKIN2, '#2F62E0', '#2F62E0', '#EF4B3F', hand='#EF4B3F')
    o = prism('cape', [(-0.09, 0.64), (-0.2, 0.14), (-0.16, 0.12), (-0.1, 0.5)], -0.13, 0.13, P('#EF4B3F', rough=0.5, coat=0.1), bevel=0.01)
    E((0.045, 0, 0.785), (0.065, 0.088, 0.03), P('#2F62E0')); eyes_at(0, 0.775, 0.1, r=0.014, color='#FFFFFF')
    cyl('belt', (0, 0, 0.41), 0.112, 0.03, P('#FFC533')); E((0.105, 0, 0.55), (0.012, 0.045, 0.045), P('#FFC533', rough=0.2, metal=0.4))
    dome((-0.005, 0, HEADZ + 0.005), (0.105, 0.105, 0.105), P('#1B1F3B', rough=0.5))
def chevalier():
    m = '#B8C0D8'; met = P(m, rough=0.2, metal=0.9)
    figure(m, m, '#7A84A8', '#5A6187', head=False, hand='#7A84A8')
    for o in [o for o in bpy.context.scene.objects if o.type == 'MESH']:
        o.data.materials.clear(); o.data.materials.append(met)
    E((0, 0, 0.77), (0.105, 0.105, 0.115), met); box('slit', 0.07, 0.11, 0.765, 0.79, -0.07, 0.07, P('#12162E', rough=0.6), bevel=0.005)
    E((-0.02, 0, 0.91), (0.07, 0.02, 0.06), F('#EF4B3F'))
    cyl('shield', (0.07, 0.19, 0.45), 0.11, 0.025, P('#2F62E0', rough=0.25, metal=0.3), axis='X', bevel=0.01); E((0.085, 0.19, 0.45), (0.008, 0.035, 0.035), P('#FFC533', metal=0.5))
    stick('sword', (0.04, -0.2, 0.4), (0.12, -0.2, 0.78), 0.016, P('#E6EAF8', rough=0.1, metal=1), r2=0.004); cyl('guard', (0.045, -0.2, 0.43), 0.012, 0.1, P('#FFC533', metal=0.6), axis='X')
def astronaute():
    w = '#F4F6FF'
    figure(w, w, w, '#C9D0EA', hand='#C9D0EA', head=False)
    E((0, 0, 0.78), (0.13, 0.13, 0.13), P(w)); E((0.05, 0, 0.785), (0.095, 0.105, 0.085), P('#2B3A8C', rough=0.05, coat=1, metal=0.6)); E((0.1, -0.04, 0.82), (0.018, 0.025, 0.018), P('#FFFFFF', rough=0.1))
    box('pack', -0.19, -0.09, 0.4, 0.68, -0.1, 0.1, P('#C9D0EA'), bevel=0.03); cyl('ring', (0, 0, 0.67), 0.085, 0.03, P('#EF4B3F'), bevel=0.01)
    box('badge', 0.1, 0.115, 0.52, 0.58, -0.035, 0.035, P('#4F8DF5'), bevel=0.005)
def commando():
    figure(SKIN2, '#6B7A45', '#8A7A50', '#2A2A2A')
    box('vest', -0.09, 0.115, 0.44, 0.62, -0.115, 0.115, P('#3E4A2A', rough=0.7), bevel=0.03)
    for y in (-0.06, 0.02): box('pouch', 0.1, 0.135, 0.46, 0.53, y, y + 0.05, P('#5A5030', rough=0.7), bevel=0.01)
    b = P('#8A2E2E', rough=0.7); dome((0, 0, 0.82), (0.105, 0.11, 0.06), b); E((-0.02, 0.07, 0.85), (0.07, 0.07, 0.03), b)
    stick('gun', (0.02, -0.19, 0.42), (0.3, -0.19, 0.5), 0.022, P('#2A2A2A', rough=0.5)); box('stock', -0.02, 0.1, 0.36, 0.46, -0.205, -0.175, P('#2A2A2A', rough=0.5), bevel=0.01)
def soldat_vert():
    g = P('#3E8F3E', rough=0.35, coat=0.5)
    figure('#3E8F3E', '#3E8F3E', '#3E8F3E', '#3E8F3E')
    dome((0, 0, 0.8), (0.115, 0.115, 0.09), g); cyl('brim', (0.005, 0, 0.8), 0.125, 0.015, g)
    stick('gun', (0.02, -0.19, 0.42), (0.32, -0.16, 0.6), 0.018, g); cyl('base', (0.01, 0, 0.012), 0.2, 0.024, g, bevel=0.008)
    for o in bpy.context.scene.objects:
        if o.type == 'MESH': o.data.materials.clear(); o.data.materials.append(g)

# ---------------- Briques ----------------
def studs(x0, x1, y0, y1, z, m, nx, ny):
    for i in range(nx):
        for j in range(ny):
            cyl('stud', (x0 + (x1 - x0) * (i + 0.5) / nx, y0 + (y1 - y0) * (j + 0.5) / ny, z + 0.012), 0.032, 0.03, m, bevel=0.006)
def brick(x0, x1, z0, z1, y0, y1, color, nx=0, ny=0):
    m = P(color, rough=0.25, coat=0.7); box('brick', x0, x1, z0, z1, y0, y1, m, bevel=0.012)
    if nx: studs(x0, x1, y0, y1, z1, m, nx, ny)
def bonhomme_briques():
    for s in (-1, 1): brick(-0.07, 0.07, 0.0, 0.2, s * 0.085 - 0.065, s * 0.085 + 0.065, '#2F62E0')
    brick(-0.08, 0.08, 0.2, 0.26, -0.155, 0.155, '#FFC533')
    brick(-0.08, 0.08, 0.26, 0.5, -0.155, 0.155, '#EF4B3F')
    for s in (-1, 1): brick(-0.055, 0.055, 0.28, 0.5, s * 0.21 - 0.05, s * 0.21 + 0.05, '#EF4B3F'); brick(-0.045, 0.065, 0.2, 0.28, s * 0.21 - 0.045, s * 0.21 + 0.045, '#FFFFFF')
    brick(-0.09, 0.09, 0.5, 0.7, -0.12, 0.12, '#35C2A1', 2, 3)
    for s in (-1, 1): E((0.092, s * 0.05, 0.62), (0.008, 0.022, 0.022), DARK())
    box('smile', 0.088, 0.096, 0.55, 0.565, -0.05, 0.05, P(INK), bevel=0.003)
def robot_briques():
    brick(-0.14, 0.14, 0.06, 0.18, -0.17, 0.17, '#5A6187')
    for s in (-1, 1):
        for x in (-0.09, 0.09): cyl('wheel', (x, s * 0.19, 0.07), 0.07, 0.05, P('#23284D', rough=0.6), axis='Y', bevel=0.012)
    brick(-0.1, 0.1, 0.18, 0.42, -0.13, 0.13, '#FF8A3D'); brick(-0.11, 0.11, 0.42, 0.48, -0.15, 0.15, '#FFC533')
    brick(-0.09, 0.09, 0.48, 0.66, -0.11, 0.11, '#C9D0EA', 2, 2)
    box('eye', 0.085, 0.098, 0.54, 0.62, -0.08, 0.08, P('#16203F', rough=0.1, coat=1), bevel=0.008)
    for s in (-1, 1): E((0.1, s * 0.04, 0.58), (0.008, 0.02, 0.02), P('#35E0FF', emit='#35E0FF', strength=6)); brick(0.0, 0.2, 0.28, 0.36, s * 0.17 - 0.035, s * 0.17 + 0.035, '#5A6187'); brick(0.16, 0.24, 0.25, 0.39, s * 0.17 - 0.045, s * 0.17 + 0.045, '#EF4B3F')

# ---------------- Véhicule ----------------
def char():
    body = P('#5E8C3A', rough=0.3, coat=0.5); light = P('#7FAE55', rough=0.3, coat=0.6); dark = P('#3E6B2E', rough=0.35)
    rubber = P('#262B45', rough=0.6, coat=0.1); wheel = P('#B9BFDD', rough=0.3, metal=0.3); gold = P('#FFC533', rough=0.25, metal=0.2)
    for y in (-0.21, 0.21):
        box('track', -0.5, 0.5, 0.0, 0.2, y - 0.09, y + 0.09, rubber, bevel=0.095, seg=6)
        for x in (-0.33, -0.11, 0.11, 0.33): cyl('wh', (x, y - 0.092 if y < 0 else y + 0.092, 0.1), 0.062, 0.03, wheel, axis='Y', bevel=0.008)
    prism('hull', [(-0.42, 0.13), (-0.36, 0.36), (0.3, 0.36), (0.44, 0.13)], -0.17, 0.17, body, bevel=0.035)
    sphere('dome', (0, 0, 0.35), 0.2, light, scale=(1, 0.82, 0.95)); cyl('ring', (0, 0, 0.365), 0.215, 0.03, dark, bevel=0.01)
    stick('barrel', (0.1, 0, 0.42), (0.52, 0, 0.6), 0.045, dark); stick('tip', (0.48, 0, 0.583), (0.56, 0, 0.617), 0.06, light)
    cyl('shaft', (-0.5, 0, 0.26), 0.022, 0.2, wheel, axis='X'); cyl('key', (-0.63, 0, 0.26), 0.085, 0.03, gold, axis='Y', bevel=0.012)
    pts = []
    for i in range(10):
        a = math.pi / 2 + i * math.pi / 5; r = 0.028 if i % 2 else 0.066; pts.append((0.02 + r * math.cos(a), 0.255 + r * math.sin(a)))
    prism('star', pts, -0.176, -0.16, P('#FFF4D6'), bevel=0.0)

# id : (fonction, échelle du modèle, angle de présentation)
TOYS = {
    'vache': (vache, 1.0, -28), 'cochon': (cochon, 0.9, -28), 'mouton': (mouton, 0.95, -28), 'cheval': (cheval, 1.0, -28), 'poule': (poule, 0.95, -32),
    'trex': (trex, 1.05, -26), 'triceratops': (triceratops, 0.95, -28), 'stegosaure': (stegosaure, 0.95, -26), 'diplodocus': (diplodocus, 1.0, -26),
    'soldatvert': (soldat_vert, 0.82, -36), 'commando': (commando, 0.9, -36), 'char': (char, 0.72, -24),
    'poupee': (poupee, 1.0, -36), 'rockeuse': (rockeuse, 1.0, -36), 'princesse': (princesse, 0.98, -36), 'sirene': (sirene, 0.95, -30),
    'combattant': (combattant, 0.92, -36), 'ninja': (ninja, 0.9, -36), 'pirate': (pirate, 0.95, -36), 'heros': (heros, 0.98, -36), 'chevalier': (chevalier, 0.95, -36),
    'briques': (bonhomme_briques, 0.95, -38), 'robotbriques': (robot_briques, 0.95, -38),
    'nounours': (T.nounours, 0.95, -38), 'canard': (T.canard, 0.8, -32), 'robot': (T.robot, 1.0, -38), 'astronaute': (astronaute, 0.95, -36),
    'licorne': (licorne, 0.95, -28), 'dragon': (dragon, 1.05, -26), 'lapin': (T.lapin, 0.8, -38),
}

def render_toy(name, size=300, samples=48):
    fn, k, ang = TOYS[name]
    reset(); setup(size, size, samples, True, amb_strength=0.6); camera(0, 0.5, 1.2, elev=10); T.lights()
    fn()
    piv = bpy.data.objects.new('piv', None); bpy.context.scene.collection.objects.link(piv)
    for o in list(bpy.context.scene.objects):
        if o.type == 'MESH': o.parent = piv
    piv.rotation_euler = (0, 0, math.radians(ang)); piv.scale = (k, k, k)
    render(OUT + 'toy-' + name + '.png')

if __name__ == '__main__':
    names = [a for a in sys.argv[1:] if a in TOYS] or list(TOYS)
    for n in names:
        try: render_toy(n)
        except Exception as e:
            import traceback; print('ERR', n); traceback.print_exc()
