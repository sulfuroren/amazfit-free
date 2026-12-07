import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.ndimage import distance_transform_edt, gaussian_filter

S = 304          # render size (4x)
OUT = 76         # final icon size on watch
LIGHT = np.array([-0.55, -0.65, 0.55]); LIGHT = LIGHT / np.linalg.norm(LIGHT)


def hexc(h):
    h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float) / 255


def shade(mask, color, bevel=40, spec=0.6, shin=30, amb=0.35):
    """Turn a flat mask into a lit 3D-looking RGBA layer."""
    m = mask.astype(bool)
    d = distance_transform_edt(m)
    t = np.clip(d / bevel, 0, 1)
    h = np.sqrt(1 - (1 - t) ** 2) * bevel          # dome profile
    h = gaussian_filter(h, 1.2)
    gy, gx = np.gradient(h)
    n = np.dstack([-gx, -gy, np.ones_like(h)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    diff = np.clip((n * LIGHT).sum(2), 0, 1)
    hv = LIGHT + np.array([0, 0, 1]); hv /= np.linalg.norm(hv)
    sp = np.clip((n * hv).sum(2), 0, 1) ** shin * spec
    c = hexc(color)
    rgb = c[None, None, :] * (amb + (1 - amb) * diff)[..., None] + sp[..., None]
    rgb = np.clip(rgb, 0, 1)
    a = m.astype(float)
    return np.dstack([rgb, a])


def comp(layers):
    out = np.zeros((S, S, 4))
    for L in layers:
        a = L[..., 3:4]
        out[..., :3] = L[..., :3] * a + out[..., :3] * (1 - a)
        out[..., 3:4] = a + out[..., 3:4] * (1 - a)
    return out


def M(draw_fn):
    im = Image.new('L', (S, S), 0); d = ImageDraw.Draw(im); draw_fn(d); return np.array(im) > 127


def to_img(arr):
    im = Image.fromarray((arr * 255).astype(np.uint8), 'RGBA')
    # soft drop shadow
    a = im.split()[3]
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
    sh.putalpha(a.filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * 0.45)))
    base = Image.new('RGBA', im.size, (0, 0, 0, 0))
    base.alpha_composite(sh, (8, 12)); base.alpha_composite(im)
    return base


C = S // 2

# ---------- icons ----------

def ball(col, stripe=None):
    def f():
        body = M(lambda d: d.ellipse([52, 78, 252, 278], 255))
        cap = M(lambda d: d.rounded_rectangle([128, 52, 176, 86], 6, 255))
        loop = M(lambda d: d.ellipse([138, 24, 166, 58], 0, outline=255, width=7))
        L = [shade(loop, '#c9c9c9', 4), shade(cap, '#e2b23c', 8, 0.8)]
        L.append(shade(body, col, 100, 0.9, 40))
        if stripe:
            st = M(lambda d: d.rectangle([52, 162, 252, 194], 255)) & body
            L.append(shade(st, stripe, 100, 0.9, 40))
        return comp(L)
    return f


def gift():
    box = M(lambda d: d.rounded_rectangle([60, 140, 244, 276], 10, 255))
    lid = M(lambda d: d.rounded_rectangle([46, 104, 258, 148], 10, 255))
    rv = M(lambda d: d.rectangle([136, 104, 168, 276], 255))
    bow = M(lambda d: (d.ellipse([80, 46, 154, 112], 255), d.ellipse([150, 46, 224, 112], 255)))
    knot = M(lambda d: d.ellipse([132, 84, 172, 118], 255))
    return comp([shade(box, '#d8343b', 18), shade(lid, '#e8444b', 16), shade(rv & (box | lid), '#f3c23e', 10, 0.9),
                 shade(bow, '#f3c23e', 22, 0.9), shade(knot, '#f7cf55', 14, 0.9)])


def bell():
    body = M(lambda d: d.polygon([(152, 40), (196, 60), (212, 120), (222, 196), (252, 236), (52, 236), (82, 196), (92, 120), (108, 60)], 255))
    rim = M(lambda d: d.rounded_rectangle([44, 228, 260, 252], 12, 255))
    cl = M(lambda d: d.ellipse([132, 238, 172, 278], 255))
    bow = M(lambda d: (d.ellipse([100, 18, 152, 58], 255), d.ellipse([152, 18, 204, 58], 255)))
    return comp([shade(cl, '#b07a1c', 16, 0.8), shade(body, '#f0b733', 50, 1.0, 50), shade(rim, '#e0a628', 12, 1.0),
                 shade(bow, '#d8343b', 18)])


def tree():
    t1 = M(lambda d: d.polygon([(152, 24), (214, 120), (90, 120)], 255))
    t2 = M(lambda d: d.polygon([(152, 70), (236, 190), (68, 190)], 255))
    t3 = M(lambda d: d.polygon([(152, 130), (262, 256), (42, 256)], 255))
    tr = M(lambda d: d.rectangle([132, 250, 172, 290], 255))
    L = [shade(tr, '#7a4a24', 10), shade(t3, '#1f8a4c', 28), shade(t2, '#25a057', 26), shade(t1, '#2cb362', 22)]
    for (x, y, c) in [(110, 228, '#e0443e'), (196, 232, '#3a8ee6'), (150, 200, '#f3c23e'), (118, 160, '#f3c23e'),
                      (186, 166, '#e0443e'), (150, 104, '#3a8ee6')]:
        L.append(shade(M(lambda d: d.ellipse([x - 12, y - 12, x + 12, y + 12], 255)), c, 12, 1.0))
    star = M(lambda d: d.polygon(star_pts(152, 30, 26, 11), 255))
    L.append(shade(star, '#f6c83e', 10, 1.0))
    return comp(L)


def star_pts(cx, cy, R, r, n=5):
    p = []
    for i in range(n * 2):
        a = -math.pi / 2 + i * math.pi / n; rr = R if i % 2 == 0 else r
        p.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    return p


def star():
    s = M(lambda d: d.polygon(star_pts(C, C + 8, 132, 56), 255))
    return comp([shade(s, '#f3bd30', 40, 1.0, 50)])


def snowman():
    b = M(lambda d: d.ellipse([62, 140, 242, 290], 255))
    h = M(lambda d: d.ellipse([92, 62, 212, 170], 255))
    hat = M(lambda d: (d.rectangle([112, 14, 192, 74], 255), d.rectangle([92, 66, 212, 82], 255)))
    scarf = M(lambda d: d.rounded_rectangle([90, 150, 214, 174], 10, 255))
    nose = M(lambda d: d.polygon([(152, 112), (204, 124), (152, 132)], 255))
    L = [shade(b, '#f2f5fb', 70, 0.5), shade(h, '#f6f8fc', 55, 0.5), shade(scarf, '#d8343b', 10),
         shade(hat, '#2a2d38', 12, 0.7), shade(nose, '#f28a22', 8)]
    for x, y in [(132, 100), (172, 100), (152, 204), (152, 240)]:
        L.append(shade(M(lambda d: d.ellipse([x - 7, y - 7, x + 7, y + 7], 255)), '#22252e', 6))
    return comp(L)


def mitten():
    m = M(lambda d: (d.rounded_rectangle([86, 50, 216, 230], 62, 255),
                     d.rounded_rectangle([196, 104, 254, 178], 28, 255)))
    cuff = M(lambda d: d.rounded_rectangle([74, 214, 228, 276], 20, 255))
    L = [shade(m, '#d8343b', 40), shade(cuff, '#f4f6fb', 20, 0.4)]
    for x, y in [(130, 120), (170, 150), (130, 180)]:
        L.append(shade(M(lambda d: d.polygon(star_pts(x, y, 16, 7, 6), 255)), '#f4f6fb', 5, 0.4))
    return comp(L)


def candle():
    body = M(lambda d: d.rounded_rectangle([114, 116, 190, 280], 12, 255))
    L = [shade(body, '#f4f0e6', 30, 0.5)]
    for y in (150, 200, 250):
        L.append(shade(M(lambda d: d.rectangle([114, y, 190, y + 16], 255)) & body, '#d8343b', 30, 0.5))
    fl = M(lambda d: d.ellipse([128, 30, 176, 112], 255))
    core = M(lambda d: d.ellipse([140, 64, 164, 106], 255))
    L += [shade(fl, '#ff9d2a', 20, 0.2, amb=0.8), shade(core, '#ffe680', 10, 0.2, amb=0.9)]
    return comp(L)


def tangerine():
    b = M(lambda d: d.ellipse([46, 76, 258, 270], 255))
    leaf = M(lambda d: d.polygon([(150, 80), (190, 30), (240, 34), (204, 76)], 255))
    st = M(lambda d: d.ellipse([140, 70, 164, 94], 255))
    return comp([shade(b, '#f78a1d', 90, 0.6, 20), shade(leaf, '#2f9a4a', 12), shade(st, '#5d7a2a', 6)])


def cap():
    body = M(lambda d: d.polygon([(64, 236), (240, 236), (210, 110), (150, 50), (228, 70)], 255))
    rim = M(lambda d: d.rounded_rectangle([44, 216, 260, 270], 26, 255))
    pom = M(lambda d: d.ellipse([206, 40, 266, 100], 255))
    return comp([shade(body, '#d8343b', 34), shade(rim, '#f4f6fb', 26, 0.4), shade(pom, '#f6f8fc', 30, 0.4)])


def cane():
    sh = M(lambda d: (d.arc([96, 26, 220, 150], 180, 360, 255, width=34), d.rectangle([186, 86, 220, 284], 255)))
    L = [shade(sh, '#f6f6f6', 17, 0.8)]
    st = Image.new('L', (S, S), 0); d = ImageDraw.Draw(st)
    for k in range(-10, 14):
        y = k * 28
        d.polygon([(0, y), (S, y - S * 0.6), (S, y - S * 0.6 + 13), (0, y + 13)], 255)
    L.append(shade(sh & (np.array(st) > 127), '#d8343b', 17, 0.8))
    return comp(L)


def ginger():
    g = M(lambda d: (d.ellipse([110, 26, 194, 110], 255), d.rounded_rectangle([96, 96, 208, 220], 40, 255),
                     d.rounded_rectangle([40, 112, 264, 160], 24, 255),
                     d.polygon([(100, 190), (152, 196), (110, 286), (66, 272)], 255),
                     d.polygon([(204, 190), (152, 196), (194, 286), (238, 272)], 255)))
    L = [shade(g, '#b96a2e', 26, 0.4)]
    for x, y in [(136, 62), (168, 62), (152, 136), (152, 172)]:
        L.append(shade(M(lambda d: d.ellipse([x - 8, y - 8, x + 8, y + 8], 255)), '#f6f4ee', 6, 0.5))
    smile = M(lambda d: d.arc([132, 66, 172, 96], 20, 160, 255, width=6))
    L.append(shade(smile, '#f6f4ee', 3, 0.3))
    return comp(L)


def sock():
    s = M(lambda d: (d.rounded_rectangle([110, 60, 196, 230], 20, 255), d.rounded_rectangle([72, 182, 196, 270], 44, 255)))
    cuff = M(lambda d: d.rounded_rectangle([98, 34, 208, 92], 14, 255))
    heel = M(lambda d: d.ellipse([150, 190, 200, 240], 255)) & s
    toe = M(lambda d: d.ellipse([64, 200, 118, 272], 255)) & s
    return comp([shade(s, '#d8343b', 34), shade(heel, '#f4f6fb', 34, 0.4), shade(toe, '#f4f6fb', 34, 0.4),
                 shade(cuff, '#f4f6fb', 22, 0.4)])


def snowflake():
    def f(d):
        for a in range(0, 360, 60):
            r = math.radians(a)
            x2, y2 = C + 128 * math.sin(r), C - 128 * math.cos(r)
            d.line([(C, C), (x2, y2)], 255, 20)
            for t, ln in [(0.55, 44), (0.8, 30)]:
                bx, by = C + 128 * t * math.sin(r), C - 128 * t * math.cos(r)
                for s in (-1, 1):
                    rr = r + s * math.radians(42)
                    d.line([(bx, by), (bx + ln * math.sin(rr), by - ln * math.cos(rr))], 255, 14)
        d.ellipse([C - 22, C - 22, C + 22, C + 22], 255)
    return comp([shade(M(f), '#bfe3ff', 10, 1.0, 40, amb=0.55)])


def glasses():
    def g(x0, tilt):
        def f(d):
            d.polygon([(x0, 40), (x0 + 70, 40), (x0 + 62, 140), (x0 + 8, 140)], 255)
            d.rectangle([x0 + 29, 136, x0 + 41, 240], 255)
            d.rounded_rectangle([x0 + 4, 232, x0 + 66, 252], 8, 255)
        return M(f)
    a, b = g(70, 0), g(164, 0)
    wa = M(lambda d: d.polygon([(74, 70), (136, 70), (132, 136), (78, 136)], 255))
    wb = M(lambda d: d.polygon([(168, 70), (230, 70), (226, 136), (172, 136)], 255))
    return comp([shade(a, '#cfe3ee', 10, 1.0, amb=0.6), shade(b, '#cfe3ee', 10, 1.0, amb=0.6),
                 shade(wa, '#f3c23e', 20, 0.9), shade(wb, '#f3c23e', 20, 0.9)])


ICONS = {  # name: (builder, animation)
    'shar_red': (ball('#d8262f'), 'swing'), 'shar_blue': (ball('#2a6fdc', '#f3c23e'), 'swing'),
    'shar_gold': (ball('#e9b12f', '#d8262f'), 'swing'), 'podarok': (gift, 'bounce'), 'kolokol': (bell, 'swing'),
    'elka': (tree, 'twinkle'), 'zvezda': (star, 'spin_small'), 'snegovik': (snowman, 'bounce'),
    'varezhka': (mitten, 'wiggle'), 'svecha': (candle, 'flicker'), 'mandarin': (tangerine, 'bounce'),
    'kolpak': (cap, 'wiggle'), 'ledenec': (cane, 'wiggle'), 'pryanik': (ginger, 'bounce'),
    'nosok': (sock, 'swing'), 'snezhinka': (snowflake, 'spin'), 'bokaly': (glasses, 'wiggle'),
}


def render_all():
    out = {}
    for k, (fn, anim) in ICONS.items():
        out[k] = (to_img(fn()), anim)
    return out
