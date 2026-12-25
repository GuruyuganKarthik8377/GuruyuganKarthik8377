"""Packs the two indoor scenes into the folder above. Takes the car out of the garage picture together with its shadow and reflection:
wherever the garage looks different with the car in it, the car layer gets just enough colour and opacity to make up the difference.
Needs Pillow."""
import os, sys
from PIL import Image, ImageChops, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
IN, OUT = HERE + '/out/rooms/', (sys.argv[1] if len(sys.argv) > 1 else HERE + '/..') + '/'
CAR = (180, 120, 700, 221)                          # x, y, width, height of the car layer on the card
WHEELS = ((222, 191, 90, 84), (576, 208, 100, 92))  # the two near wheels
get = lambda n, mode='RGB': Image.open(IN + n + '.png').convert(mode)
for n, q in (('winner', 84), ('winner-phone', 84), ('bg', 82)):
    im = get(n)
    im.thumbnail((2000, 2000), Image.LANCZOS)
    im.save(OUT + {'bg': 'pit'}.get(n, n) + '.webp', quality=q, method=6)

bg, full, spin = get('bg'), get('all'), get('spin')
k = bg.width / 1000
crop = lambda r: tuple(round(v * k) for v in (r[0], r[1], r[0] + r[2], r[1] + r[3]))
box = crop(CAR)
mask = get('mask.a', 'L').crop(box)
B, F = bg.crop(box), full.crop(box)
w, h = B.size
b, f, m = B.tobytes(), F.tobytes(), mask.tobytes()
fade = 10 * k                                       # nothing may end in a hard line at the layer's own edge
rgb, alpha = bytearray(w * h * 3), bytearray(w * h)
for y in range(h):
    for x in range(w):
        i = y * w + x
        a = m[i] / 255
        P, Q = b[i * 3:i * 3 + 3], f[i * 3:i * 3 + 3]
        if a < 1:
            need = max(((p - q) / p if q < p else (q - p) / (255 - p)) if p != q else 0 for p, q in zip(P, Q))
            need = max(0, need - 0.035) / 0.965     # leaves out what is only noise
            lane = 222 + 0.045 * (CAR[0] + x / k)       # the pit lane starts here; behind it nothing changes
            need *= max(0, min(1, x / fade, (w - 1 - x) / fade, (h - 1 - y) / fade / 2, (CAR[1] + y / k - lane) / 14))
            a = max(a, need)
        if a > 0:
            alpha[i] = round(a * 255)
            for c in range(3):
                rgb[i * 3 + c] = max(0, min(255, round((Q[c] - (1 - a) * P[c]) / a)))
car = Image.merge('RGBA', (*Image.frombytes('RGB', (w, h), bytes(rgb)).split(), Image.frombytes('L', (w, h), bytes(alpha))))
car.save(OUT + 'pit-car.webp', quality=84, alpha_quality=90, method=6)

# the same two wheels, turning: shown while the car moves
sheet = Image.new('RGBA', (w, h), (0, 0, 0, 0))
soft = Image.new('L', (w, h), 0)
for r in WHEELS:
    x0, y0, x1, y1 = crop(r)
    ImageDraw.Draw(soft).ellipse((x0 - box[0], y0 - box[1], x1 - box[0], y1 - box[1]), fill=255)
soft = ImageChops.multiply(soft.filter(ImageFilter.GaussianBlur(1.5 * k)), mask)
sheet.paste(spin.crop(box), (0, 0))
sheet.putalpha(soft)
sheet.save(OUT + 'pit-wheels.webp', quality=82, alpha_quality=85, method=6)
for n in ('winner', 'winner-phone', 'pit', 'pit-car', 'pit-wheels'):
    print(n, Image.open(OUT + n + '.webp').size, round(os.path.getsize(OUT + n + '.webp') / 1024), 'KB')
