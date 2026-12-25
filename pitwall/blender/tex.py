"""Livery, panel lines, tyre and board textures. Run with the system Python (needs Pillow)."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import random, math
import os
O = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tex') + '/'
os.makedirs(O, exist_ok=True)
HN = '/System/Library/Fonts/HelveticaNeue.ttc'


def font(sz, italic=True):
    best = None
    for i in range(16):
        try:
            f = ImageFont.truetype(HN, sz, index=i)
        except OSError:
            break
        n = f.getname()
        if n[1] == ('Bold Italic' if italic else 'Bold'):
            best = f
    return best


S = 1600
X0, X1, Z0, Z1 = (-2.5, 3.05, 0.04, 1.08)
W, H = (int((X1 - X0) * S), int((Z1 - Z0) * S))


def word(im, t, x, z, h, fill, rot=0, sx=1, flip=False, italic=True, mode='side', track=0):
    """h = cap height in metres."""
    f = font(int(h * S / 0.72), italic)
    b = f.getbbox(t)
    w = b[2] - b[0] + track * len(t)
    l = Image.new('L', (w + 40, b[3] - b[1] + 40), 0)
    d = ImageDraw.Draw(l)
    if track:
        cx = 20
        for c in t:
            d.text((cx - b[0], 20 - b[1]), c, font=f, fill=255)
            cx += f.getlength(c) + track
    else:
        d.text((20 - b[0], 20 - b[1]), t, font=f, fill=255)
    l = l.resize((int(l.width * sx), l.height), Image.LANCZOS)
    if flip:
        l = l.transpose(Image.FLIP_LEFT_RIGHT)
    l = l.rotate(-rot if flip and mode == 'side' else rot, expand=True, resample=Image.BICUBIC)
    if mode == 'side':
        px, pz = ((x - X0) * S, (Z1 - z) * S)
    else:
        px, pz = ((x - X0) * S, (0.8 - z) * S)
    im.paste(Image.new(im.mode, l.size, fill), (int(px - l.width / 2), int(pz - l.height / 2)), l)


RED = (196, 6, 16)
WHT = (240, 238, 234)
BLK = (9, 9, 11)
P = lambda x, z: ((x - X0) * S, (Z1 - z) * S)


def curve(pts, n=40):
    o = []
    q = [pts[0]] + pts + [pts[-1]]
    for i in range(1, len(q) - 2):
        for k in range(n):
            t = k / n
            a, b, c, d = q[i - 1:i + 3]
            o.append(
                tuple(
                    (
                        0.5 * (
                            2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3
                        ) for j in (0, 1)
                    )
                )
            )
    return o + [pts[-1]]


for side in ('R', 'L'):
    fl = side == 'L'
    im = Image.new('RGB', (W, H), RED)
    d = ImageDraw.Draw(im)
    # black lower body, rising toward the rear, with a thin white keyline
    low = [(3.05, 0.16), (2.2, 0.235), (1.4, 0.262), (0.7, 0.235), (0.1, 0.205), (-0.6, 0.2), (-1.2, 0.235), (-1.8, 0.3), (-2.5, 0.4)]
    c = curve(low)
    d.polygon([P(*p) for p in c] + [P(-2.5, 0), P(3.05, 0)], fill=BLK)
    d.line([P(*p) for p in c], fill=WHT, width=int(0.007 * S))
    # twin white slashes on the engine cover, white band on the nose
    for a, b in ((-1.1, 0.055), (-1.185, 0.016)):
        d.polygon([P(a, 1.08), P(a + b, 1.08), P(a + b - 0.24, 0.42), P(a - 0.24, 0.42)], fill=WHT)
    for a, b in ((2.66, 0.045), (2.735, 0.014)):
        d.polygon([P(a, 0.6), P(a + b, 0.6), P(a + b, 0.0), P(a, 0.0)], fill=WHT)
    word(im, 'AI / ML', -0.33, 0.415, 0.135, WHT, flip=fl, italic=False)
    word(im, 'BLOCKCHAIN', -0.6, 0.765, 0.072, WHT, rot=7, flip=fl)
    word(im, 'AGENTS', 0.275, 0.548, 0.058, WHT, flip=fl, rot=-1)
    word(im, 'PYTHON', 2.2, 0.372, 0.046, WHT, flip=fl, rot=-11)
    word(im, '44', -1.47, 0.575, 0.105, WHT, flip=fl, rot=5)
    im.save(O + f'side_{side}.png')

# height map shared by both sides: 128 = flush, darker = groove
hm = Image.new('L', (W, H), 128)
d = ImageDraw.Draw(hm)


def seam(pts, w=0.0032, dots=True):
    c = [P(*p) for p in curve(pts, 60)]
    d.line(c, fill=40, width=max(2, int(w * S)), joint='curve')
    if dots:
        acc = 0
        for a, b in zip(c, c[1:]):
            acc += math.dist(a, b)
            if acc > 0.062 * S:
                acc = 0
                r = 0.0042 * S
                q = (b[0] + 0.013 * S, b[1])
                d.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=70)
                r *= 0.45
                d.ellipse([q[0] - r, q[1] - r, q[0] + r, q[1] + r], fill=20)


seam([(1.36, 0.75), (1.35, 0.45), (1.33, 0.2)])
seam([(0.6, 0.72), (0.585, 0.45), (0.57, 0.1)])
seam([(-0.09, 1.05), (-0.13, 0.85), (-0.17, 0.6)])
seam([(0.3, 0.66), (0.27, 0.42), (0.2, 0.12)], dots=False)
seam([(-0.86, 1.02), (-0.93, 0.7), (-1.02, 0.45), (-1.08, 0.1)])
seam([(-1.62, 0.9), (-1.68, 0.6), (-1.74, 0.2)])
seam([(0.55, 0.3), (0, 0.255), (-0.6, 0.25), (-1.05, 0.29)], dots=False)
seam([(-0.15, 0.655), (-0.6, 0.645), (-1.05, 0.58), (-1.6, 0.47)])
seam([(2.6, 0.5), (2.6, 0.1)], dots=False)

# access hatches
for x, z in ((1.12, 0.56), (-1.38, 0.62)):
    d.rounded_rectangle([*P(x - 0.05, z + 0.03), *P(x + 0.05, z - 0.03)], radius=18, outline=40, width=4)
    for sx in (-0.04, 0.04):
        for sz in (-0.02, 0.02):
            q = P(x + sx, z + sz)
            d.ellipse([q[0] - 5, q[1] - 5, q[0] + 5, q[1] + 5], fill=40)
hm.filter(ImageFilter.GaussianBlur(1.1)).save(O + 'side_h.png')

# top projection (x, y), y from -.8 to .8
TH = int(1.6 * S)
T = lambda x, y: ((x - X0) * S, (0.8 - y) * S)
tp = Image.new('RGB', (W, TH), RED)
d = ImageDraw.Draw(tp)
for a, b in ((-1.1, 0.055), (-1.185, 0.016)):
    d.rectangle([*T(a, 0.8), *T(a + b, -0.8)], fill=RED)
for a, b in ((2.66, 0.045), (2.735, 0.014)):
    d.rectangle([*T(a, 0.8), *T(a + b, -0.8)], fill=WHT)
l = Image.new('L', (700, 420), 0)
f = font(int(0.17 * S / 0.72))
ImageDraw.Draw(l).text((350, 210), '44', font=f, fill=255, anchor='mm')
l = l.rotate(90, expand=True)
q = T(1.62, 0)
tp.paste(Image.new('RGB', l.size, WHT), (int(q[0] - l.width / 2), int(q[1] - l.height / 2)), l)
tp.save(O + 'top.png')
th = Image.new('L', (W, TH), 128)
d = ImageDraw.Draw(th)
for x in (1.36,):
    d.line([T(x, 0.3), T(x, -0.3)], fill=40, width=5)
d.line([T(-0.86, 0.12), T(-0.86, -0.12)], fill=40, width=5)
for s in (1, -1):
    for x in (0.27, -1.0):
        d.line([T(x, s * 0.2), T(x - 0.03, s * 0.8)], fill=40, width=5)
    # louvres
    for i in range(10):
        x = -0.36 - i * 0.062
        y = s * (0.5 - i * 0.012)
        a = 0.075 - 0.0022 * i
        d.line([T(x, y - s * a), T(x - 0.022, y + s * a)], fill=0, width=int(0.017 * S))
        d.line([T(x + 0.013, y - s * a), T(x - 0.009, y + s * a)], fill=190, width=int(0.006 * S))
th.filter(ImageFilter.GaussianBlur(1.3)).save(O + 'top_h.png')


# endplates and stand-alone words
def plate(name, t, h, w=1024, hh=1024):
    i = Image.new('RGBA', (w, hh), (*WHT, 0))
    f = font(int(h))
    ImageDraw.Draw(i).text((w / 2, hh / 2), t, font=f, fill=(*WHT, 255), anchor='mm')
    i.save(O + name)


plate('solidity.png', 'SOLIDITY', 190, 1024, 256)
plate('nextjs.png', 'NEXT.JS', 210, 1024, 256)

# tyre side wall strip: u = angle, v = radius (bottom = rim)
TW, TT = (8192, 640)
ty = Image.new('RGB', (TW, TT), (21, 21, 23))
d = ImageDraw.Draw(ty)
tz = Image.new('L', (TW, TT), 128)
dz = ImageDraw.Draw(tz)
R = (226, 14, 28)
for k in (0, 1):
    c = TW * (0.25 + 0.5 * k)
    g = TW * 0.085
    d.rounded_rectangle([c - TW * 0.25 + g * 1.0, TT * 0.3, c - g, TT * 0.4], radius=26, fill=R)
    d.rounded_rectangle([c + g, TT * 0.3, c + TW * 0.25 - g * 1.0, TT * 0.4], radius=26, fill=R)
    f = font(210)
    d.text((c, TT * 0.36), 'SOFT', font=f, fill=R, anchor='mm')
    f2 = font(120)
    e = (c + TW * 0.25) % TW
    d.text((e, TT * 0.36), '44 GP', font=f2, fill=(200, 198, 194), anchor='mm')
for v in (0.12, 0.16, 0.62, 0.66, 0.7):
    dz.line([(0, TT * v), (TW, TT * v)], fill=205, width=5)
random.seed(3)
f3 = font(38, False)
for i in range(16):
    dz.text(
        (TW * (i + 0.5) / 16, TT * 0.8), random.choice(['305/720-18', 'ROTATION >', 'DRY  C4', 'FOR RACING USE ONLY']), font=f3, fill=215,
        anchor='mm'
    )
ty.save(O + 'tyre.png')
tz.filter(ImageFilter.GaussianBlur(1)).save(O + 'tyre_h.png')

# trackside boards
names = ['YONDER', 'DROPWISE', 'KAVRIX', 'SAKSHYAM', 'DUSK', 'LEVEE', 'TREADLE', 'VANTAGE']
st = [
    ((14, 14, 16), WHT), ((150, 8, 18), WHT), ((226, 224, 220), (160, 8, 18)), ((14, 14, 16), WHT), ((150, 8, 18), WHT),
    ((14, 14, 16), WHT), ((226, 224, 220), (160, 8, 18)), ((158, 8, 18), WHT)
]
b = Image.new('RGB', (8192, 256))
d = ImageDraw.Draw(b)
f = font(168)
for i, nm in enumerate(names):
    bg, fg = st[i]
    d.rectangle([i * 1024, 0, i * 1024 + 1024, 256], fill=bg)
    d.text((i * 1024 + 512, 132), nm, font=f, fill=fg, anchor='mm')
b.save(O + 'boards.png')
print('ok', W, H)
