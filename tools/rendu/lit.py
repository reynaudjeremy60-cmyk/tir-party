import sys, math
sys.path.insert(0, '.')
from tp3d import *
import bpy, bmesh
OUT = 'out/'
Z = lambda py: (720 - py) / 100
def duvet_z(x):
    px = x * 100
    return Z(548 + 34 * math.sin(px / 150 + 0.6) + 14 * math.sin(px / 47))

def lights():
    area((-3, -6, 9), (5, 1, 2), 1500, (0.62, 0.74, 1.0), size=7)      # lune
    area((15, -5, 6), (8, 1, 2), 1000, (1.0, 0.78, 0.5), size=5)       # veilleuse

def duvet(m):
    bm = bmesh.new()
    prof = [(0.0, -1.0, None), (0.0, None, -0.14), (0.05, None, -0.05), (0.16, None, 0.0), (1.0, None, 0.0)]
    rows = []
    x = -1.0
    while x <= 13.85:
        f = duvet_z(x)
        rows.append([bm.verts.new((x, y, zabs if zabs is not None else f + dz)) for (y, zabs, dz) in prof])
        x += 0.08
    for a, b in zip(rows, rows[1:]):
        for i in range(len(prof) - 1):
            bm.faces.new([a[i], b[i], b[i + 1], a[i + 1]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new('duvet'); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    me.materials.append(m)
    ob = bpy.data.objects.new('duvet', me); bpy.context.scene.collection.objects.link(ob)
    return ob

def terrain():
    o = []
    fab = dotted('duvet', '#1FAE8E', '#FFF4D6', scale=1.7, radius=0.11, sheen=0.15)
    o.append(duvet(fab))
    cream = mat('pillow', '#FFF4D6', rough=0.9, coat=0, sheen=0.5)
    o.append(box('pillow', 4.7, 8.1, 0.9, 3.12, 0.05, 1.15, cream, bevel=0, subsurf=3))
    o.append(box('cushion', 2.75, 4.25, 0.95, 2.18, 0.05, 1.0, mat('cush', '#FFC533', rough=0.85, coat=0, sheen=0.5), bevel=0, subsurf=3))
    o.append(sphere('sock', (9.3, 0.5, 1.5), 0.47, mat('sock', '#EF4B3F', rough=0.9, coat=0, sheen=0.6), scale=(1.05, 0.9, 0.88)))
    o.append(cyl('stripe', (9.3, 0.5, 1.5), 0.475, 0.12, mat('st', '#FFF4D6', rough=0.9, coat=0), axis='X', rot=(0, math.radians(70), 0)))
    return o

def bear(x, y, z):
    o = []
    fur = mat('fur', '#B97A45', rough=0.95, coat=0, sheen=0.9)
    pale = mat('pale', '#E7C08D', rough=0.95, coat=0, sheen=0.8)
    ink = mat('ink', '#171C3A', rough=0.2, coat=0.8)
    o.append(sphere('body', (x, y, z + 1.0), 1.0, fur, scale=(1, 0.9, 1.05)))
    o.append(sphere('belly', (x, y - 0.55, z + 0.95), 0.65, pale, scale=(1, 0.6, 1)))
    o.append(sphere('head', (x, y - 0.1, z + 2.45), 0.78, fur))
    for sx in (-1, 1):
        o.append(sphere('ear', (x + sx * 0.62, y, z + 3.05), 0.3, fur))
        o.append(sphere('arm', (x + sx * 1.0, y - 0.3, z + 1.25), 0.38, fur, scale=(0.9, 1, 1.5)))
        o.append(sphere('leg', (x + sx * 0.65, y - 0.85, z + 0.3), 0.45, fur, scale=(1, 1.4, 0.9)))
        o.append(sphere('eye', (x + sx * 0.28, y - 0.8, z + 2.6), 0.075, ink))
    o.append(sphere('muzzle', (x, y - 0.72, z + 2.3), 0.32, pale, scale=(1, 0.7, 0.8)))
    o.append(sphere('nose', (x, y - 0.95, z + 2.38), 0.09, ink))
    return o

def background():
    o = []
    o.append(box('bed', -8, 21, -1.0, 1.55, 0.9, 6.0, dotted('duvet2', '#1FAE8E', '#FFF4D6', scale=1.7, radius=0.11, sheen=0.15), bevel=0.1))
    o.append(box('head', -2, 15, 0, 4.2, 6.0, 6.5, wood('hw', '#7A4A26', '#4E2D14'), bevel=0.25, seg=5))
    o.append(box('wall', -10, 23, 0, 14, 9.0, 9.2, mat('wall', '#27358F', rough=0.9, coat=0), bevel=0))
    # oreillers du lit
    cream = mat('pil', '#5F6DC4', rough=0.9, coat=0, sheen=0.5)
    o.append(box('bp1', 0.3, 4.6, 1.3, 3.6, 4.3, 5.9, cream, bevel=0, subsurf=3))
    o.append(box('bp2', 4.2, 8.3, 1.3, 3.4, 4.5, 5.9, mat('pil2', '#7C89DA', rough=0.9, coat=0, sheen=0.5), bevel=0, subsurf=3))
    o += bear(10.6, 4.4, 1.5)
    # fenêtre et lune
    o.append(box('pane', 1.2, 4.4, 4.3, 6.6, 8.95, 9.0, mat('night', '#0D1238', emit='#16205E', strength=1.0), bevel=0))
    o.append(cyl('moon', (3.4, 8.93, 5.6), 0.5, 0.02, mat('moon', '#FFF1B8', emit='#FFF1B8', strength=6), axis='Y'))
    fr = mat('frame', '#3A4AA8', rough=0.5)
    for a in [(1.0, 1.25, 4.1, 6.8), (4.35, 4.6, 4.1, 6.8), (1.0, 4.6, 4.1, 4.35), (2.7, 2.9, 4.1, 6.8)]:
        o.append(box('fr', a[0], a[1], a[2], a[3], 8.8, 9.0, fr, bevel=0.03))
    # guirlande lumineuse
    cols = ['#FFC533', '#EF4B3F', '#35C2A1', '#FF8FC7', '#4F8DF5']
    prev = None
    wire = mat('wire', '#0E1338', rough=0.8)
    for i in range(18):
        x = 5.0 + i * 0.55
        z = 5.75 - 0.4 * math.sin((i / 17) * math.pi * 2) ** 2
        c = cols[i % 5]
        o.append(sphere('bulb', (x, 8.7, z - 0.12), 0.11, mat('b' + str(i), c, emit=c, strength=14), scale=(0.85, 0.85, 1.2)))
        if prev: o.append(stick('w', prev, (x, 8.7, z), 0.012, wire, verts=8))
        prev = (x, 8.7, z)
    return o

if __name__ == '__main__':
    res = (640, 360, 24) if 'test' in sys.argv else (1280, 720, 96)
    which = [a for a in sys.argv if a in ('terrain', 'bg')] or ['terrain', 'bg']
    amb = dict(ambient=(0.3, 0.38, 0.9), amb_strength=0.35)
    if 'terrain' in which:
        reset(); setup(res[0], res[1], res[2], True, **amb); camera(6.4, 3.6, 12.8); lights(); terrain()
        render(OUT + 'terrain-lit.png')
    if 'bg' in which:
        reset(); setup(res[0], res[1], res[2], False, **amb); camera(6.4, 3.6, 12.8); lights()
        hide_from_camera(terrain()); background()
        render(OUT + 'bg-lit.png')
