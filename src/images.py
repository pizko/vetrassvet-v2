"""Готовит изображения в site/assets/img. Запуск: /tmp/oavenv/bin/python src/images.py"""
import os, sys, shutil
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
from content import PHOTOS
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(R, 'site/assets/img'); os.makedirs(OUT, exist_ok=True)
G = os.path.join(R, 'gen'); A = os.path.join(R, 'orig-img/all')
OLD = os.path.join(R, '../vetrassvet-cinematic/site/assets/img')
def save(im, name, w=None, q=80):
    im = im.convert('RGB') if im.mode not in ('RGB',) else im
    if w and im.width > w: im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    p = os.path.join(OUT, name)
    if name.endswith('.webp'): im.save(p, 'WEBP', quality=q, method=6)
    else: im.save(p, 'JPEG', quality=q, optimize=True, progressive=True)
    return im.size
# hero frames
for i, f in enumerate(['f1', 'f2', 'f3b'], 1):
    im = Image.open(f'{G}/{f}.png'); print('hero', i, save(im, f'hero-{i}.webp', 1920, 82))
for i, f in enumerate(['v1', 'v2', 'v3'], 1):
    p = f'{G}/{f}.png'
    if os.path.exists(p): print('hero-m', i, save(Image.open(p), f'hero-m-{i}.webp', 1080, 80))
eye = Image.open(f'{G}/eye.png'); save(eye, 'eye.webp', 1920, 80)
f2 = Image.open(f'{G}/f2.png'); W, H = f2.size
save(f2.crop((0, int(H*.18), int(W*.72), H)), 'contact.webp', 1600, 78)
f3 = Image.open(f'{G}/f3b.png'); W, H = f3.size
og = f3.crop((0, int(H*.1), W, int(H*.1) + int(W*630/1200))).resize((1200, 630), Image.LANCZOS); save(og, 'og-cover.jpg', q=84)
# real photos
for k, (fn, alt) in PHOTOS.items():
    im = Image.open(os.path.join(A, fn))
    if im.mode in ('RGBA', 'P', 'LA'):
        im = im.convert('RGBA'); bg = Image.new('RGBA', im.size, (246, 244, 238, 255)); bg.alpha_composite(im); im = bg
    print(k, save(im, f'p-{k}.webp', 1400, 78), save(im, f'p-{k}-s.webp', 720, 74))
# team: transparent cut-outs from the previous preview
for i in range(8):
    im = Image.open(f'{OLD}/vr{i}.webp').convert('RGBA'); bg = Image.new('RGBA', im.size, (238, 234, 225, 255)); bg.alpha_composite(im)
    save(bg, f'team-{i}.webp', 700, 82)
# icons
logo = Image.open(os.path.join(R, 'orig-img/3036-313_VetRassVet_270270.png')).convert('RGBA')
bg = Image.new('RGBA', logo.size, (255, 255, 255, 255)); bg.alpha_composite(logo)
bg.resize((180, 180), Image.LANCZOS).convert('RGB').save(os.path.join(OUT, 'apple-touch-icon.png'))
print('done')
