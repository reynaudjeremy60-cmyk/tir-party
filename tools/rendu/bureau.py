import sys, math
sys.path.insert(0, '.')
from tp3d import *
OUT = 'out/'
Z = lambda py: (720 - py) / 100
TOP = Z(545)

def lights():
    area((1.5, -6, 11), (5, 1, 2), 3000, (1.0, 0.88, 0.7), size=6)      # lampe de bureau
    area((15, -5, 8), (7, 1, 2), 800, (0.7, 0.82, 1.0), size=8)        # lumière de la fenêtre

def book(x0, x1, z0, z1, y0, y1, color):
    cover = mat('cover', color, rough=0.45, coat=0.25)
    pages = mat('pages', '#FBF1D8', rough=0.85, coat=0)
    t = 0.045
    out = [box('cb', x0, x1, z0, z0 + t, y0, y1, cover, bevel=0.012),
           box('ct', x0, x1, z1 - t, z1, y0, y1, cover, bevel=0.012),
           box('spine', x0, x0 + 0.07, z0, z1, y0, y1, cover, bevel=0.03),
           box('pg', x0 + 0.05, x1 - 0.05, z0 + t, z1 - t, y0 + 0.04, y1 - 0.04, pages, bevel=0.008)]
    n = 5
    line = mat('line', '#E2D3AE', rough=0.9, coat=0)
    for i in range(1, n):
        zz = z0 + t + (z1 - z0 - 2 * t) * i / n
        out.append(box('ln', x0 + 0.08, x1 - 0.05, zz - 0.004, zz + 0.004, y0 + 0.036, y0 + 0.05, line, bevel=0))
    return out

def terrain():
    o = []
    o.append(box('desk', -6, 19, -1.0, TOP, 0.0, 0.9, wood('wood'), bevel=0.05))
    # classeur incliné
    red = mat('red', '#EF4B3F', rough=0.4, coat=0.35)
    o.append(prism('binder', [(0.36, TOP - 0.02), (0.36, Z(496)), (3.30, Z(520)), (3.30, TOP - 0.02)], 0.06, 0.85, red, bevel=0.035))
    o.append(box('label', 0.62, 1.25, 1.86, 2.04, 0.045, 0.07, mat('lab', '#FFF4D6', rough=0.7), bevel=0.01))
    o.append(cyl('ring', (2.6, 0.05, 1.92), 0.07, 0.03, mat('met', '#C9CEE4', rough=0.2, metal=0.9), axis='Y', bevel=0.01))
    # gomme
    o.append(box('er1', 3.88, 4.22, TOP - 0.02, Z(512), 0.1, 0.62, mat('eb', '#4F8DF5', rough=0.6, coat=0.05), bevel=0.06, seg=4))
    o.append(box('er2', 4.18, 4.72, TOP - 0.02, Z(512), 0.1, 0.62, mat('ep', '#FF8FC7', rough=0.6, coat=0.05), bevel=0.06, seg=4))
    # livres
    o += book(5.20, 7.60, TOP - 0.01, Z(490), 0.06, 0.88, '#FFC533')
    o += book(5.50, 7.30, Z(490), Z(440), 0.1, 0.84, '#4F8DF5')
    o += book(5.85, 6.95, Z(440), Z(398), 0.14, 0.8, '#35C2A1')
    # dé
    white = mat('white', '#FFFFFF', rough=0.3, coat=0.6)
    ink = mat('ink', '#171C3A', rough=0.4)
    o.append(box('die', 8.30, 8.79, TOP - 0.01, Z(497), 0.12, 0.61, white, bevel=0.075, seg=5))
    for dx, dz in [(-0.13, 0.13), (0.13, 0.13), (0, 0), (-0.13, -0.13), (0.13, -0.13)]:
        o.append(cyl('pip', (8.545 + dx, 0.118, 1.99 + dz), 0.042, 0.012, ink, axis='Y'))
    for dx, dy in [(-0.12, -0.12), (0, 0), (0.12, 0.12)]:
        o.append(cyl('pip', (8.545 + dx, 0.365 + dy, Z(497) - 0.002), 0.042, 0.012, ink))
    # trousse
    purple = mat('case', '#A45BE0', rough=0.75, coat=0.05, sheen=0.5)
    o.append(box('case', 9.58, 12.34, TOP - 0.02, Z(504), 0.08, 0.84, purple, bevel=0.17, seg=6))
    o.append(cyl('zip', (10.96, 0.2, Z(504) - 0.03), 0.022, 2.3, mat('zip', '#FFF4D6', rough=0.5), axis='X'))
    o.append(box('pull', 11.85, 12.02, Z(504) - 0.16, Z(504) - 0.02, 0.12, 0.16, mat('gold', '#FFC533', rough=0.25, metal=0.5), bevel=0.015))
    return o

def background():
    o = []
    o.append(box('desktop', -8, 21, -1.0, TOP - 0.003, 0.5, 9.0, wood('wood2'), bevel=0.02))
    # mur
    wall = mat('wall', '#2F4DB5', rough=0.9, coat=0)
    o.append(box('wall', -10, 23, 0, 14, 9.0, 9.2, wall, bevel=0))
    # fenêtre
    frame = mat('frame', '#FFF4D6', rough=0.5)
    sky = mat('sky', '#BFE6FF', emit='#CFEAFF', strength=1.6)
    o.append(box('pane', 8.9, 12.4, 3.4, 7.2, 8.95, 9.0, sky, bevel=0))
    for a in [(8.7, 8.95, 3.2, 7.4), (12.35, 12.6, 3.2, 7.4), (8.7, 12.6, 3.2, 3.45), (10.55, 10.75, 3.2, 7.4), (8.7, 12.6, 5.15, 5.32)]:
        o.append(box('fr', a[0], a[1], a[2], a[3], 8.8, 9.0, frame, bevel=0.03))
    # lampe de bureau
    navy = mat('navy', '#22306F', rough=0.3, coat=0.5, metal=0.4)
    yel = mat('yel', '#FFC533', rough=0.3, coat=0.6)
    o.append(cyl('lbase', (1.3, 5.0, TOP + 0.1), 1.0, 0.2, navy, bevel=0.06))
    o.append(stick('arm1', (1.3, 5.0, TOP + 0.2), (2.0, 5.0, 4.6), 0.09, navy))
    o.append(sphere('joint', (2.0, 5.0, 4.6), 0.16, yel))
    o.append(stick('arm2', (2.0, 5.0, 4.6), (3.3, 5.0, 5.7), 0.09, navy))
    o.append(stick('shade', (3.0, 5.0, 5.95), (3.9, 5.0, 5.2), 0.35, yel, verts=48, r2=0.95))
    point((3.9, 4.9, 4.9), 700, (1.0, 0.85, 0.6), radius=0.5)
    # pot à crayons
    o.append(cyl('pot', (7.2, 5.6, TOP + 1.1), 0.85, 2.2, mat('pot', '#2A3E99', rough=0.35, coat=0.5), bevel=0.06))
    for (dx, col, lean) in [(-0.4, '#EF4B3F', -0.12), (0.05, '#FFC533', 0.05), (0.42, '#35C2A1', 0.16), (-0.1, '#FF8FC7', -0.03)]:
        b0 = (7.2 + dx, 5.6, TOP + 1.2); b1 = (7.2 + dx + lean * 3, 5.6, TOP + 4.0)
        o.append(stick('pencil', b0, b1, 0.13, mat('pc', col, rough=0.35, coat=0.5), verts=6))
        tipb = (b1[0] + lean * 0.35, 5.6, b1[2] + 0.35)
        o.append(stick('tip', b1, tipb, 0.13, mat('tipw', '#F2D9A6', rough=0.7), verts=24, r2=0.02))
    # livres géants et réveil
    o += book(10.4, 13.6, TOP, TOP + 0.55, 4.6, 6.8, '#EF4B3F')
    o += book(10.7, 13.4, TOP + 0.55, TOP + 1.0, 4.7, 6.7, '#35C2A1')
    o.append(cyl('clock', (11.9, 5.4, TOP + 1.85), 0.8, 0.45, mat('clk', '#FF8A3D', rough=0.3, coat=0.6), axis='Y', bevel=0.08))
    o.append(cyl('face', (11.9, 5.16, TOP + 1.85), 0.64, 0.03, mat('cf', '#FFF4D6', rough=0.5), axis='Y'))
    for sx in (-0.5, 0.5):
        o.append(sphere('bell', (11.9 + sx, 5.4, TOP + 2.65), 0.26, mat('bell', '#FFC533', rough=0.2, metal=0.6), scale=(1, 1, 0.7)))
    # tableau de liège
    o.append(box('cork', 3.7, 6.9, 4.9, 7.0, 8.85, 9.0, mat('cork', '#C99A5B', rough=0.9, coat=0), bevel=0.04))
    for (x, z, w, h, col) in [(4.0, 5.5, 0.9, 1.1, '#FFF4D6'), (5.2, 5.7, 0.8, 0.8, '#FFC533'), (6.0, 5.2, 0.7, 0.9, '#FF8FC7')]:
        o.append(box('note', x, x + w, z, z + h, 8.8, 8.85, mat('n', col, rough=0.8, coat=0), bevel=0))
    return o

if __name__ == '__main__':
    res = (640, 360, 24) if 'test' in sys.argv else (1280, 720, 96)
    which = [a for a in sys.argv if a in ('terrain', 'bg')] or ['terrain', 'bg']
    if 'terrain' in which:
        reset(); setup(res[0], res[1], res[2], True, amb_strength=0.3); camera(6.4, 3.6, 12.8); lights(); terrain()
        render(OUT + 'terrain-bureau.png')
    if 'bg' in which:
        reset(); setup(res[0], res[1], res[2], False, amb_strength=0.3); camera(6.4, 3.6, 12.8); lights()
        hide_from_camera(terrain()); background()
        render(OUT + 'bg-bureau.png')
