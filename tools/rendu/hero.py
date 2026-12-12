import sys, math
sys.path.insert(0, '.')
import tp3d, sprites, bpy
from tp3d import *
def hero(color, key):
    sprites.setup = lambda *a, **k: tp3d.setup(720, 560, 72, True, amb_strength=0.6)
    sprites.camera = lambda *a, **k: tp3d.camera(0.0, 0.48, 1.75, elev=14)
    def fin(path):
        m = mat('b', sprites.shade(color, -0.12), rough=0.28, coat=0.6)
        tip = mat('t', sprites.shade(color, 0.3), rough=0.25, coat=0.7)
        dark = mat('d', '#262B45', rough=0.5)
        parts = [cyl('b', (0.32, 0, 0), 0.048, 0.56, m, axis='X', bevel=0.01), cyl('base', (0.1, 0, 0), 0.062, 0.12, tip, axis='X', bevel=0.015),
                 cyl('tip', (0.6, 0, 0), 0.066, 0.1, tip, axis='X', bevel=0.02), cyl('hole', (0.651, 0, 0), 0.036, 0.004, dark, axis='X')]
        e = bpy.data.objects.new('pivot', None); bpy.context.scene.collection.objects.link(e)
        e.location = (0, 0, 0.36); e.rotation_euler = (0, math.radians(-32), 0)
        for p in parts: p.parent = e
        # ombre au sol
        sh = box('floor', -3, 3, -0.02, 0, -3, 3, None, bevel=0)
        sh.is_shadow_catcher = True
        tp3d.render('out/hero-' + key + '.png')
    sprites.render = fin
    sprites.tank(color, key)
for k in ['35C2A1', 'FFC533', 'EF4B3F', '4F8DF5', 'B06BE8', 'FF8A3D']:
    hero('#' + k, k)
