import sys
from PIL import Image, ImageFilter, ImageEnhance
A = '/home/claude/tir-party/assets/'; O = '/home/claude/render/out/'
DIM = {'magasin': (2.6, 0.66, 0.62), 'voiture': (1.8, 0.78, 0.9), 'grenier': (2.4, 0.6, 0.8), 'cuisine': (2.0, 0.8, 0.8), 'bain': (2.0, 0.84, 0.85), 'cabane': (2.2, 0.8, 0.9)}   # flou, luminosité, saturation du fond
for w in sys.argv[1:]:
    bl, br, sa = DIM.get(w, (1.6, 0.82, 1.0))
    b = Image.open(O + 'bg-' + w + '.png').convert('RGB').filter(ImageFilter.GaussianBlur(bl))
    b = ImageEnhance.Color(ImageEnhance.Brightness(b).enhance(br)).enhance(sa)
    b.save(A + 'bg-' + w + '.jpg', quality=86)
    t = Image.open(O + 'terrain-' + w + '.png'); t.save(A + 'terrain-' + w + '.png')
    c = b.resize(t.size).convert('RGBA'); c.alpha_composite(t); c.convert('RGB').resize((1800, 600)).save(O + 'comp-' + w + '.jpg', quality=88)
    c.convert('RGB').resize((900, 300)).save(A + 'thumb-' + w + '.jpg', quality=80)
