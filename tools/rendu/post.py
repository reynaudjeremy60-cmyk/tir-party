from PIL import Image, ImageFilter, ImageEnhance
import glob, os, shutil
A = '/home/claude/tir-party/assets/'; O = 'out/'
os.makedirs(A, exist_ok=True)
for w, dark in (('bureau', 0.8), ('lit', 0.86)):
    b = Image.open(O + 'bg-' + w + '.png').convert('RGB').filter(ImageFilter.GaussianBlur(2.6))
    b = ImageEnhance.Brightness(b).enhance(dark)
    b.save(A + 'bg-' + w + '.jpg', quality=88)
    shutil.copy(O + 'terrain-' + w + '.png', A)
    c = b.convert('RGBA'); c.alpha_composite(Image.open(O + 'terrain-' + w + '.png')); c.convert('RGB').save(A + 'menu-' + w + '.jpg', quality=80)
for f in glob.glob(O + 'tank-*.png') + glob.glob(O + 'barrel-*.png') + glob.glob(O + 'p-*.png') + glob.glob(O + 'hero-*.png'):
    shutil.copy(f, A)
print(len(os.listdir(A)), 'fichiers'); os.system('du -sh ' + A)
