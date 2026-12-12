import sys, math
sys.path.insert(0, '/home/claude/render')
from tp3d import *
import toys as T
OUT = '/home/claude/render/out/'
def launcher():
    reset(); setup(150, 75, 64, True, amb_strength=0.6); camera(0.15, 0, 0.6, elev=8); T.lights()
    w = mat('w', '#FFFFFF', rough=0.3, coat=0.6); d = mat('d', '#2B3050', rough=0.4, coat=0.3); g = mat('g', '#C9D0EA', rough=0.2, metal=0.7)
    cyl('tube', (0.17, 0, 0), 0.05, 0.34, w, axis='X', bevel=0.012)
    stick('flare', (0.32, 0, 0), (0.41, 0, 0), 0.052, w, verts=48, r2=0.085)
    cyl('lip', (0.41, 0, 0), 0.088, 0.02, d, axis='X', bevel=0.006)
    cyl('hole', (0.421, 0, 0), 0.066, 0.004, mat('k', '#0E1128', rough=0.8), axis='X')
    for x in (0.06, 0.26): cyl('ring', (x, 0, 0), 0.056, 0.035, d, axis='X', bevel=0.008)
    cyl('cap', (-0.01, 0, 0), 0.058, 0.04, g, axis='X', bevel=0.012)
    sphere('joint', (0.0, 0, -0.005), 0.062, g)
    box('sight', 0.14, 0.18, 0.05, 0.085, -0.012, 0.012, d, bevel=0.006)
    render(OUT + 'launcher.png')
def mount():
    reset(); setup(80, 50, 64, True, amb_strength=0.6); camera(0, 0.04, 0.32, elev=10); T.lights()
    d = mat('d', '#2B3050', rough=0.4, coat=0.3); g = mat('g', '#C9D0EA', rough=0.2, metal=0.7)
    cyl('base', (0, 0, 0.012), 0.12, 0.03, d, bevel=0.01)
    T.dome((0, 0, 0.025), (0.085, 0.085, 0.07), g)
    box('strap', -0.03, 0.03, -0.06, 0.02, -0.13, 0.13, mat('s', '#7A4A26', rough=0.7), bevel=0.008)
    render(OUT + 'mount.png')
launcher(); mount()
