import sys, math
sys.path.insert(0, '.')
import sprites
from sprites import proj
from tp3d import *
def p_fusee():
    cyl('b', (-0.02, 0, 0), 0.055, 0.2, mat('r', '#EF4B3F', rough=0.3, coat=0.6), axis='X', bevel=0.01)
    stick('nose', (0.08, 0, 0), (0.18, 0, 0), 0.055, mat('y', '#FFC533', rough=0.25, coat=0.6), r2=0.006)
    cyl('band', (-0.02, 0, 0), 0.057, 0.04, mat('w', '#FFFFFF', rough=0.3), axis='X')
    blue = mat('b', '#4F8DF5', rough=0.3)
    for a in (0, 90):
        o = box('fin', -0.16, -0.08, -0.1, 0.1, -0.008, 0.008, blue, bevel=0.004); o.rotation_euler = (math.radians(a + 20), 0, 0)
    stick('stick', (-0.12, 0, 0), (-0.2, 0, 0), 0.008, mat('s', '#C9A26B', rough=0.8))
def p_confettis():
    sphere('b', (0, 0, 0), 0.12, mat('p', '#FF8FC7', rough=0.2, coat=0.8))
    cols = ['#FFC533', '#35C2A1', '#4F8DF5', '#FFFFFF', '#EF4B3F']
    k = 0
    for i in range(6):
        for j in range(3):
            a = i * math.pi / 3 + j * 0.5; b = (j - 1) * 0.8
            sphere('d', (0.118 * math.cos(a) * math.cos(b), -abs(0.118 * math.sin(a) * math.cos(b)) * (1 if i % 2 else -1), 0.118 * math.sin(b)), 0.024, mat('c', cols[k % 5], rough=0.3)); k += 1
    stick('f', (0, 0, 0.11), (0.05, 0, 0.17), 0.01, mat('f', '#3A3F63', rough=0.8))
    sphere('sp', (0.055, 0, 0.175), 0.022, mat('s', '#FFC533', emit='#FFB020', strength=12))
def p_ressort():
    m = mat('m', '#C9D0EA', rough=0.15, metal=0.9)
    n = 60
    prev = None
    for i in range(n + 1):
        t = i / n; a = t * math.pi * 2 * 4.5
        pt = (0.09 * math.cos(a), 0.09 * math.sin(a), -0.11 + 0.2 * t)
        if prev: stick('c', prev, pt, 0.016, m, verts=10)
        prev = pt
    sphere('ball', (0, 0, 0.13), 0.06, mat('r', '#EF4B3F', rough=0.2, coat=0.8))
def p_reveil():
    o = mat('o', '#FF8A3D', rough=0.3, coat=0.6); g = mat('g', '#FFC533', rough=0.2, metal=0.6); k = mat('k', '#1B1F3B', rough=0.4)
    cyl('b', (0, 0, -0.01), 0.115, 0.08, o, axis='Y', bevel=0.025)
    cyl('f', (0, -0.042, -0.01), 0.09, 0.01, mat('w', '#FFF4D6', rough=0.5), axis='Y')
    stick('h1', (0, -0.05, -0.01), (0, -0.05, 0.05), 0.008, k); stick('h2', (0, -0.05, -0.01), (0.04, -0.05, -0.01), 0.008, k)
    for s in (-1, 1):
        sphere('bell', (s * 0.075, 0, 0.115), 0.045, g, scale=(1, 1, 0.75)); stick('leg', (s * 0.06, 0, -0.1), (s * 0.085, 0, -0.14), 0.014, k)
    stick('ham', (0, 0, 0.1), (0, 0, 0.155), 0.01, k)
def p_de():
    w = mat('w', '#FFFFFF', rough=0.3, coat=0.6); ink = mat('i', '#171C3A', rough=0.4)
    o = box('d', -0.1, 0.1, -0.1, 0.1, -0.1, 0.1, w, bevel=0.03, seg=5)
    for dx, dz in [(-0.05, 0.05), (0.05, 0.05), (0, 0), (-0.05, -0.05), (0.05, -0.05)]:
        cyl('pip', (dx, -0.101, dz), 0.018, 0.006, ink, axis='Y')
    for dx, dy in [(-0.045, -0.045), (0.045, 0.045)]:
        cyl('pip', (dx, dy, 0.101), 0.018, 0.006, ink)
def p_teleport():
    import bpy, bmesh
    for r, c in ((0.13, '#4F8DF5'), (0.09, '#B06BE8'), (0.05, '#FF8FC7')):
        bm = bmesh.new(); 
        me = bpy.data.meshes.new('t'); bm.to_mesh(me); bm.free()
        bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=0.016, rotation=(math.radians(90), 0, 0))
        ob = bpy.context.active_object; ob.data.materials.append(mat('t', c, emit=c, strength=4)); bpy.ops.object.shade_smooth()
    sphere('c', (0, 0, 0), 0.025, mat('w', '#FFFFFF', emit='#FFFFFF', strength=8))
for n, f in [('fusee', p_fusee), ('confettis', p_confettis), ('ressort', p_ressort), ('reveil', p_reveil), ('de', p_de), ('teleport', p_teleport)]:
    try: proj(n, f)
    except Exception as e: print('ERR', n, e)
