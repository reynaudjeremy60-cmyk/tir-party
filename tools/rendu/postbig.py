import sys
from PIL import Image, ImageFilter, ImageEnhance
A = '/home/claude/tir-party/assets/'; O = '/home/claude/render/out/'
for w in sys.argv[1:]:
    b = Image.open(O + 'bg-' + w + '.png').convert('RGB').filter(ImageFilter.GaussianBlur(1.6))
    b = ImageEnhance.Brightness(b).enhance(0.82)
    b.save(A + 'bg-' + w + '.jpg', quality=86)
    t = Image.open(O + 'terrain-' + w + '.png'); t.save(A + 'terrain-' + w + '.png')
    c = b.resize(t.size).convert('RGBA'); c.alpha_composite(t); c.convert('RGB').resize((1800, 600)).save(O + 'comp-' + w + '.jpg', quality=88)
    c.convert('RGB').resize((900, 300)).save(A + 'thumb-' + w + '.jpg', quality=80)
