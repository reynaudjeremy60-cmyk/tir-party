import sys, math
sys.path.insert(0, '.')
from tp3d import *

OUT = 'out/'
def lights():
    area((-3, -5, 6), (0, 0, 0.3), 720, (1.0, 0.9, 0.75), size=4)     # lampe, en haut à gauche
    area((4, -4, 3), (0, 0, 0.3), 160, (0.7, 0.8, 1.0), size=5)       # fenêtre, plus froide
    area((0, 4, 3), (0, 0, 0.4), 300, (1, 1, 1), size=3)              # contre-jour

def shade(hexcol, k):
    h = hexcol.lstrip('#'); rgb = [int(h[i:i+2], 16) for i in (0, 2, 4)]
    f = lambda v: max(0, min(255, round(v * (1 + k) if k < 0 else v + (255 - v) * k)))
    return '#%02X%02X%02X' % tuple(f(v) for v in rgb)

def tank(color, key):
    reset(); setup(400, 300, 48, True, amb_strength=0.6); camera(0, 0.45, 1.6); lights()
    body = mat('body', color, rough=0.28, coat=0.6)
    light = mat('light', shade(color, 0.22), rough=0.25, coat=0.7)
    dark = mat('dark', shade(color, -0.3), rough=0.35, coat=0.4)
    rubber = mat('rubber', '#262B45', rough=0.6, coat=0.1)
    wheel = mat('wheel', '#B9BFDD', rough=0.3, coat=0.5, metal=0.3)
    gold = mat('gold', '#FFC533', rough=0.25, coat=0.6, metal=0.2)
    cream = mat('cream', '#FFF4D6', rough=0.4)
    red = mat('red', '#EF4B3F', rough=0.3, coat=0.5)
    for y in (-0.21, 0.21):
        box('track', -0.5, 0.5, 0.0, 0.2, y - 0.09, y + 0.09, rubber, bevel=0.095, seg=6)
        for x in (-0.33, -0.11, 0.11, 0.33):
            cyl('wh', (x, y - 0.092 if y < 0 else y + 0.092, 0.1), 0.062, 0.03, wheel, axis='Y', bevel=0.008)
            cyl('hub', (x, y - 0.11 if y < 0 else y + 0.11, 0.1), 0.022, 0.02, gold, axis='Y')
    prism('hull', [(-0.42, 0.13), (-0.36, 0.36), (0.3, 0.36), (0.44, 0.13)], -0.17, 0.17, body, bevel=0.035)
    box('skirt', -0.4, 0.4, 0.17, 0.215, -0.185, 0.185, dark, bevel=0.015)
    sphere('dome', (0, 0, 0.35), 0.2, light, scale=(1, 0.82, 0.95))
    cyl('ring', (0, 0, 0.365), 0.215, 0.03, dark, bevel=0.01)
    cyl('hatch', (-0.02, 0, 0.535), 0.07, 0.025, dark, bevel=0.008)
    # clé de remontoir
    cyl('shaft', (-0.5, 0, 0.26), 0.022, 0.2, wheel, axis='X')
    cyl('key', (-0.63, 0, 0.26), 0.085, 0.03, gold, axis='Y', bevel=0.012)
    cyl('keyhole', (-0.63, -0.016, 0.26), 0.035, 0.012, dark, axis='Y')
    # antenne
    stick('ant', (-0.2, 0.08, 0.36), (-0.27, 0.08, 0.62), 0.008, wheel)
    sphere('antball', (-0.27, 0.08, 0.63), 0.026, red)
    # étoile sur le flanc
    pts = []
    for i in range(10):
        a = math.pi / 2 + i * math.pi / 5; r = 0.028 if i % 2 else 0.066
        pts.append((0.02 + r * math.cos(a), 0.255 + r * math.sin(a)))
    prism('star', pts, -0.176, -0.16, cream, bevel=0.0)
    # phare
    cyl('lamp', (0.39, -0.1, 0.27), 0.03, 0.03, cream, axis='X', bevel=0.008)
    render(OUT + 'tank-' + key + '.png')

def barrel(color, key):
    reset(); setup(225, 75, 48, True, amb_strength=0.6); camera(0.15, 0, 0.9); lights()
    m = mat('b', shade(color, -0.12), rough=0.28, coat=0.6)
    tip = mat('t', shade(color, 0.3), rough=0.25, coat=0.7)
    dark = mat('d', '#262B45', rough=0.5)
    cyl('b', (0.02, 0, 0), 0.048, 0.56, m, axis='X', bevel=0.01)
    cyl('base', (-0.2, 0, 0), 0.062, 0.12, tip, axis='X', bevel=0.015)
    cyl('tip', (0.3, 0, 0), 0.066, 0.1, tip, axis='X', bevel=0.02)
    cyl('hole', (0.351, 0, 0), 0.036, 0.004, dark, axis='X')
    render(OUT + 'barrel-' + key + '.png')

def proj(name, build, width=0.42):
    reset(); setup(120, 120, 64, True, amb_strength=0.7); camera(0, 0, width); lights(); build()
    render(OUT + 'p-' + name + '.png')

def p_bille():
    sphere('m', (0, 0, 0), 0.11, mat('g', '#2FD4B0', rough=0.05, coat=1.0))
    sphere('s', (0.02, -0.06, 0.02), 0.06, mat('s', '#EF4B3F', rough=0.2), scale=(1.2, 0.5, 0.5))
def p_flechette():
    cyl('rod', (-0.02, 0, 0), 0.022, 0.24, mat('y', '#FFC533', rough=0.3, coat=0.5), axis='X')
    cyl('cup', (0.13, 0, 0), 0.03, 0.07, mat('r', '#EF4B3F', rough=0.35, coat=0.4), axis='X', r2=0.085, rot=(0, math.radians(90), 0))
    blue = mat('b', '#4F8DF5', rough=0.4)
    for a in (0, 60, 120):
        o = box('fin', -0.17, -0.09, -0.075, 0.075, -0.006, 0.006, blue, bevel=0.004); o.rotation_euler = (math.radians(a), 0, 0)
def p_ballon():
    sphere('b', (0.02, 0, 0), 0.13, mat('b', '#3D7DF0', rough=0.08, coat=1.0), scale=(1.12, 0.95, 0.95))
    cyl('k', (-0.15, 0, 0), 0.03, 0.04, mat('k', '#2A5BC0', rough=0.2), axis='X', r2=0.012, rot=(0, math.radians(-90), 0))
def p_petard():
    cyl('c', (-0.02, 0, 0), 0.062, 0.24, mat('r', '#EF4B3F', rough=0.45, coat=0.2), axis='X', bevel=0.012)
    cyl('band', (-0.02, 0, 0), 0.064, 0.05, mat('y', '#FFC533', rough=0.4), axis='X')
    stick('fuse', (0.1, 0, 0), (0.17, 0, 0.07), 0.008, mat('f', '#3A3F63', rough=0.8))
    sphere('spark', (0.175, 0, 0.078), 0.022, mat('sp', '#FFC533', emit='#FFB020', strength=12))
def p_lego():
    y = mat('y', '#FFC533', rough=0.25, coat=0.7)
    box('b', -0.13, 0.13, -0.075, 0.06, -0.07, 0.07, y, bevel=0.01)
    for x in (-0.065, 0.065):
        for d in (-0.035, 0.035):
            cyl('stud', (x, d, 0.075), 0.03, 0.035, y, bevel=0.006)
def p_avion():
    import bmesh, bpy
    w = mat('w', '#FFFFFF', rough=0.7, coat=0)
    bm = bmesh.new()
    v = [bm.verts.new(p) for p in [(0.17, 0, 0.0), (-0.16, 0, 0.0), (-0.16, -0.13, 0.05), (-0.16, 0.13, 0.05), (-0.16, 0, -0.07)]]
    bm.faces.new([v[0], v[1], v[2]]); bm.faces.new([v[0], v[3], v[1]]); bm.faces.new([v[0], v[4], v[1]])
    me = bpy.data.meshes.new('pl'); bm.to_mesh(me); bm.free(); me.materials.append(w)
    ob = bpy.data.objects.new('pl', me); bpy.context.scene.collection.objects.link(ob)
    sol = ob.modifiers.new('s', 'SOLIDIFY'); sol.thickness = 0.008

if __name__ == '__main__':
    what = sys.argv[-1]
    if what == 'test':
        tank('#35C2A1', 'test'); barrel('#35C2A1', 'test')
    else:
        cols = {'35C2A1': '#35C2A1', 'FFC533': '#FFC533', 'EF4B3F': '#EF4B3F', '4F8DF5': '#4F8DF5', 'B06BE8': '#B06BE8', 'FF8A3D': '#FF8A3D',
                '7FA35B': '#7FA35B', 'B8743C': '#B8743C', '5DAA4A': '#5DAA4A', '8A8FA3': '#8A8FA3', 'C28B5A': '#C28B5A', 'E9E4F5': '#E9E4F5', 'FF8FC7': '#FF8FC7', 'FFF4D6': '#FFF4D6'}
        for k, c in cols.items():
            tank(c, k); barrel(c, k)
        for n, f in [('bille', p_bille), ('flechette', p_flechette), ('ballon', p_ballon), ('petard', p_petard), ('lego', p_lego), ('avion', p_avion)]:
            proj(n, f)
