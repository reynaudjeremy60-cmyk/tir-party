import sys, math
sys.path.insert(0, '/home/claude/render')
from sprites import proj
from tp3d import *
def p_marteau():
    stick('h', (-0.13, 0, -0.1), (0.05, 0, 0.06), 0.022, mat('w', '#C9A26B', rough=0.6))
    o = cyl('head', (0.07, 0, 0.08), 0.075, 0.2, mat('r', '#EF4B3F', rough=0.5, coat=0.2), axis='X', bevel=0.03)
    o.rotation_euler = (0, math.radians(90 - 40), 0)
    for s in (-1, 1):
        c = cyl('cap', (0.07 + s * 0.075 * math.cos(math.radians(40)), 0, 0.08 + s * 0.075 * math.sin(math.radians(40)) * -1 * -1), 0.078, 0.03, mat('y', '#FFC533', rough=0.4), axis='X', bevel=0.01)
        c.rotation_euler = (0, math.radians(90 - 40), 0)
def crate(color, sym):
    def f():
        box('b', -0.12, 0.12, -0.12, 0.12, -0.12, 0.12, mat('b', color, rough=0.35, coat=0.5), bevel=0.03, seg=4)
        w = mat('w', '#FFFFFF', rough=0.4)
        if sym == 'plus':
            box('p1', -0.03, 0.03, -0.08, 0.08, -0.125, -0.11, mat('r', '#EF4B3F', rough=0.3), bevel=0.004); box('p2', -0.08, 0.08, -0.03, 0.03, -0.128, -0.113, mat('r', '#EF4B3F', rough=0.3), bevel=0.004)
            box('t1', -0.03, 0.03, 0.11, 0.125, -0.08, 0.08, mat('r', '#EF4B3F', rough=0.3), bevel=0.004); box('t2', -0.08, 0.08, 0.113, 0.128, -0.03, 0.03, mat('r', '#EF4B3F', rough=0.3), bevel=0.004)
        else:
            box('r1', -0.125, 0.125, -0.025, 0.025, -0.125, 0.125, w, bevel=0.006); box('r2', -0.025, 0.025, -0.128, 0.128, -0.128, 0.128, w, bevel=0.006)
            for s in (-1, 1): sphere('bow', (s * 0.045, 0, 0.15), 0.045, w, scale=(1, 0.5, 0.7))
    return f
proj('marteau', p_marteau); proj('caisse-soin', crate('#FFFFFF', 'plus')); proj('caisse-armes', crate('#FFC533', 'gift'))
