import sys, math
sys.path.insert(0, '/home/claude/render')
from sprites import proj
from tp3d import *
import bureau as B
import bpy
M = lambda c, **k: mat('m', c, **({'rough': 0.3, 'coat': 0.6} | k))
def p_aimant():
    red = M('#EF4B3F'); grey = M('#D8DEF5', metal=0.9, rough=0.15)
    n = 14; R = 0.09; prev = None
    for i in range(n + 1):
        a = math.pi + math.pi * i / n; pt = (R * math.cos(a) * -1 - 0.02, 0, R * math.sin(a) * -1 * -1 + 0.0)
        pt = (-0.02 + R * math.cos(math.pi / 2 + math.pi * i / n), 0, R * math.sin(math.pi / 2 + math.pi * i / n))
        if prev: stick('c', prev, pt, 0.04, red, verts=20)
        prev = pt
    for z in (R, -R):
        stick('arm', (-0.02, 0, z), (0.09, 0, z), 0.04, red, verts=20); stick('tip', (0.09, 0, z), (0.16, 0, z), 0.041, grey, verts=20)
def p_seche():
    b = M('#FF5FA2'); d = M('#2B3050', rough=0.4)
    cyl('body', (0.0, 0, 0.04), 0.085, 0.2, b, axis='X', bevel=0.03); stick('nozzle', (0.1, 0, 0.04), (0.17, 0, 0.04), 0.065, d, r2=0.075)
    stick('handle', (-0.03, 0, 0.0), (-0.08, 0, -0.15), 0.04, b); cyl('back', (-0.1, 0, 0.04), 0.07, 0.02, d, axis='X')
    cyl('btn', (-0.03, -0.04, -0.05), 0.018, 0.02, M('#FFC533'), axis='Y')
def p_bowling():
    sphere('b', (0, 0, 0), 0.13, M('#27409A', rough=0.08, coat=1.0))
    for (x, z) in [(0.03, 0.06), (0.08, 0.03), (0.05, -0.0)]: sphere('h', (x * 0.9, -0.115 + abs(x) * 0.15, z), 0.018, M('#0E1128', rough=0.6))
    cyl('band', (0, 0, -0.03), 0.132, 0.02, M('#FFC533'))
def p_feu():
    cyl('b', (-0.02, 0, 0), 0.05, 0.2, M('#7B4AD9'), axis='X', bevel=0.01); stick('nose', (0.08, 0, 0), (0.18, 0, 0), 0.06, M('#FF5FA2'), r2=0.006)
    for x in (-0.07, 0.02): cyl('band', (x, 0, 0), 0.052, 0.03, M('#FFC533'), axis='X')
    stick('stick', (-0.12, 0, -0.01), (-0.2, 0, -0.06), 0.008, M('#C9A26B', rough=0.8))
    sphere('sp', (-0.13, 0, 0.0), 0.03, mat('s', '#FFC533', emit='#FFB020', strength=10))
def p_dico():
    for o in B.book(-0.15, 0.15, -0.09, 0.09, -0.1, 0.1, '#A8261D'): pass
    box('lab', -0.08, 0.1, 0.091, 0.097, -0.06, 0.06, M('#FFC533', metal=0.4), bevel=0.004)
def p_pistolet():
    g = M('#35C2A1'); o = M('#FF8A3D'); 
    box('body', -0.12, 0.1, 0.0, 0.09, -0.035, 0.035, g, bevel=0.025); stick('barrel', (0.1, 0, 0.055), (0.18, 0, 0.055), 0.022, o)
    box('grip', -0.1, -0.03, -0.12, 0.02, -0.03, 0.03, o, bevel=0.02); sphere('tank', (-0.04, 0, 0.12), 0.06, M('#9CD8FF', rough=0.05, coat=1), scale=(1.3, 0.8, 0.8))
    box('trig', 0.0, 0.02, -0.05, 0.0, -0.012, 0.012, M('#2B3050'), bevel=0.006)
def p_puante():
    sphere('b', (0, 0, -0.02), 0.11, M('#7BE06A', rough=0.08, coat=1.0)); cyl('neck', (0, 0, 0.1), 0.04, 0.07, M('#7BE06A', rough=0.08, coat=1.0)); cyl('cork', (0, 0, 0.15), 0.045, 0.05, M('#C9A26B', rough=0.8), bevel=0.01)
    sphere('bub', (0.03, -0.09, 0.0), 0.025, M('#D7F2A8')); sphere('bub2', (-0.03, -0.1, -0.05), 0.016, M('#D7F2A8'))
def p_goutte():
    sphere('d', (0, 0, 0), 0.07, M('#4F8DF5', rough=0.05, coat=1), scale=(1.5, 1, 1)); stick('t', (-0.06, 0, 0), (-0.16, 0, 0), 0.05, M('#4F8DF5', rough=0.05, coat=1), r2=0.005)
def p_etincelle():
    sphere('s', (0, 0, 0), 0.06, mat('s', '#FFE27A', emit='#FFC533', strength=14))
    for i in range(6):
        a = i * math.pi / 3; stick('r', (0, 0, 0), (0.13 * math.cos(a), 0, 0.13 * math.sin(a)), 0.02, mat('r', '#FF8FC7', emit='#FF5FA2', strength=8), r2=0.002)
for n, f in [('aimant', p_aimant), ('seche', p_seche), ('bowling', p_bowling), ('feu', p_feu), ('dico', p_dico), ('pistolet', p_pistolet), ('puante', p_puante), ('goutte', p_goutte), ('etincelle', p_etincelle)]:
    try: proj(n, f)
    except Exception as e:
        import traceback; print('ERR', n); traceback.print_exc()
