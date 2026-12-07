#!/usr/bin/env python3
"""Картинки циферблата «Новогодний» (Active 2, 466×466).
Запуск из корня репо:  python3 novogodniy/src/gen_assets.py
Пишет novogodniy/assets/*.png и novogodniy/build/names.json"""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from PIL import Image, ImageDraw, ImageEnhance
import icons as I
import nyhands as N
import posoh as PZ
from garland import GARL

ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, 'assets')
W, C = 466, 233
BG = (11, 24, 48)
os.makedirs(OUT, exist_ok=True)
for f in os.listdir(OUT):
    os.remove(os.path.join(OUT, f))


def save(im, name):
    im.save(os.path.join(OUT, name))


# ---------- фон: тёмно-синий круг, без прозрачности ----------
bg = Image.new('RGB', (W, W), (0, 0, 0))
ImageDraw.Draw(bg).ellipse([0, 0, W - 1, W - 1], BG)
save(bg, 'bg.png')

# ---------- гирлянда: 4 состояния (бегущие огни) ----------
for i, g in enumerate(GARL):
    save(g, f'garl_{i}.png')


# ---------- стрелки: 9 стилей, стрелка вверх, ось в центре ----------
def dauph(L, w, tail):
    lay = Image.new('RGBA', (W * 4, W * 4), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.polygon([N.P(0, tail), N.P(-w, 0), N.P(0, -L)], (246, 215, 122))
    d.polygon([N.P(0, tail), N.P(w, 0), N.P(0, -L)], (176, 128, 40))
    return lay


STYLES = [
    ('silver', 'Посох: серебро', lambda: PZ.build('silver')),
    ('gold', 'Посох: золото', lambda: PZ.build('gold')),
    ('icep', 'Посох: лёд', lambda: PZ.build('ice')),
    ('red', 'Посох: красный', lambda: PZ.build('red')),
    ('candy', 'Леденцы', lambda: N.build('candy')),
    ('tree', 'Ёлочки', lambda: N.build('tree')),
    ('ice', 'Снежинки', lambda: N.build('ice')),
    ('star', 'Звёзды', lambda: N.build('star')),
    ('dauph', 'Классика', lambda: (N.finish(dauph(120, 13, 18)), N.finish(dauph(188, 10, 22)), (214, 170, 70))),
]
hand_names = []
for key, name, fn in STYLES:
    h, m, cap = fn()
    d = ImageDraw.Draw(m)                      # колпачок оси — на минутной стрелке
    d.ellipse([C - 9, C - 9, C + 9, C + 9], cap); d.ellipse([C - 3, C - 3, C + 3, C + 3], BG)
    save(h, f'h_{key}.png'); save(m, f'm_{key}.png')
    hand_names.append(name)

# ---------- иконки: кадры вспышки 96×96 ----------
FR, CAN, BASE = 12, 96, 80
ICONS = I.render_all()


def frames(name):
    im, an = ICONS[name]
    out = []
    scales = [0.35, 0.85, 1.15] + [1.0] * 7 + [0.6, 0.25]
    for i in range(FR):
        t = i / (FR - 1)
        ph = math.sin(t * math.pi * 4)
        sc = scales[i]
        s = im
        if an == 'swing': s = im.rotate(14 * ph, Image.BICUBIC, center=(152, 30))
        elif an == 'wiggle': s = im.rotate(10 * ph, Image.BICUBIC, center=(152, 280))
        elif an == 'spin': s = im.rotate(-200 * t, Image.BICUBIC)
        elif an == 'spin_small': s = im.rotate(15 * ph, Image.BICUBIC); sc *= 1 + 0.08 * abs(ph)
        elif an == 'twinkle': s = ImageEnhance.Brightness(im).enhance(1 + 0.25 * abs(ph))
        elif an == 'flicker': s = im.resize((304, int(304 * (1 + 0.04 * ph))), Image.BICUBIC).crop((0, 0, 304, 304))
        dy = -abs(ph) * 7 if an == 'bounce' else 0
        sz = max(2, int(BASE * sc))
        t_im = s.resize((sz, sz), Image.LANCZOS)
        fr = Image.new('RGBA', (CAN, CAN), (0, 0, 0, 0))
        fr.alpha_composite(t_im, ((CAN - sz) // 2, int((CAN - sz) // 2 + dy)))
        out.append(fr)
    return out


icon_names = list(ICONS)
for n in icon_names:
    for k, f in enumerate(frames(n)):
        save(f, f'i_{n}_{k}.png')

# ---------- подпись при смене стрелок, прозрачная кнопка, превью ----------
pill = Image.new('RGBA', (220, 36), (0, 0, 0, 0))
ImageDraw.Draw(pill).rounded_rectangle([0, 0, 219, 35], 18, (24, 42, 80, 255))
save(pill, 'toast.png')
save(Image.new('RGBA', (8, 8), (0, 0, 0, 0)), 'transparent.png')

prev = bg.convert('RGBA'); prev.alpha_composite(GARL[1])
d = ImageDraw.Draw(prev)
from PIL import ImageFont
f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 26)
for k in range(12):
    n = (k + 1) * 5; a = math.radians(n * 6)
    d.text((C + math.sin(a) * 178, C - math.cos(a) * 178), str(n), font=f, fill=(207, 216, 232), anchor='mm')
h = Image.open(os.path.join(OUT, 'h_silver.png')); m = Image.open(os.path.join(OUT, 'm_silver.png'))
prev.alpha_composite(h.rotate(-(10 + 8 / 60) * 30, Image.BICUBIC, center=(C, C)))
prev.alpha_composite(m.rotate(-8 * 6, Image.BICUBIC, center=(C, C)))
ic = Image.open(os.path.join(OUT, f'i_{icon_names[0]}_5.png'))
a = math.radians(15 * 6); prev.alpha_composite(ic, (int(C + math.sin(a) * 178 - 48), int(C - math.cos(a) * 178 - 48)))
prev.convert('RGB').resize((314, 314), Image.LANCZOS).save(os.path.join(OUT, 'preview.png'))
prev.convert('RGB').save(os.path.join(ROOT, 'build_preview_full.png'))

os.makedirs(os.path.join(ROOT, 'build'), exist_ok=True)
json.dump({'hands': [k for k, _, _ in STYLES], 'hand_names': hand_names, 'icons': icon_names, 'frames': FR},
          open(os.path.join(ROOT, 'build', 'names.json'), 'w'), ensure_ascii=False)
print(len(os.listdir(OUT)), 'картинок')
