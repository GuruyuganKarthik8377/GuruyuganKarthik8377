"""Packs the podium, the garage and the track-limits replay into the folder above. Takes the car out of a picture together with its shadow and reflection:
wherever the scene looks different with the car in it, the car layer gets just enough colour and opacity to make up the difference.
Needs Pillow."""
import json, os, sys
from PIL import Image, ImageChops, ImageDraw, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
IN, OUT = HERE + '/out/rooms/', (sys.argv[1] if len(sys.argv) > 1 else HERE + '/..') + '/'
CAR = (180, 120, 700, 221)                          # x, y, width, height of the car layer on the card
REPLAY = (505, 120, 495, 260)                       # the same for the replay
RIMS = (540, 190, 325, 140)                         # the part of it that holds the two near rims
WHEELS = ((222, 191, 90, 84), (576, 208, 100, 92))  # the two near wheels
get = lambda n, mode='RGB': Image.open(IN + n + '.png').convert(mode)
for n, q in (('winner', 84), ('winner-phone', 84), ('bg', 82)):
    im = get(n)
    im.thumbnail((2000, 2000), Image.LANCZOS)
    im.save(OUT + {'bg': 'pit'}.get(n, n) + '.webp', quality=q, method=6)



def lift(bg, full, mask, area, floor, noise=0.035):
    """The car with its shadow and reflection, from the picture without it, the picture with it, and its outline.
    area: x, y, width, height of the layer on the card. floor(x, y): how far a point lies on the ground, 0 to 1."""
    k = bg.width / 1000
    box = tuple(round(v * k) for v in (area[0], area[1], area[0] + area[2], area[1] + area[3]))
    B, F, mask = bg.crop(box), full.crop(box), mask.crop(box)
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
                need = max(0, need - noise) / (1 - noise)     # leaves out what is only grain
                need *= max(0, min(1, x / fade, (w - 1 - x) / fade, y / fade, (h - 1 - y) / fade / 2, floor(area[0] + x / k, area[1] + y / k)))
                a = max(a, need)
            if a > 0:
                alpha[i] = round(a * 255)
                for c in range(3):
                    rgb[i * 3 + c] = max(0, min(255, round((Q[c] - (1 - a) * P[c]) / a)))
    return Image.merge('RGBA', (*Image.frombytes('RGB', (w, h), bytes(rgb)).split(), Image.frombytes('L', (w, h), bytes(alpha)))), box, mask


bg, spin = get('bg'), get('spin')
k = bg.width / 1000
crop = lambda r: tuple(round(v * k) for v in (r[0], r[1], r[0] + r[2], r[1] + r[3]))
# the pit lane starts at a slanted line; behind it nothing changes
car, box, mask = lift(bg, get('all'), get('mask.a', 'L'), CAR, lambda x, y: (y - 222 - 0.045 * x) / 14)
w, h = car.size
car.save(OUT + 'pit-car.webp', quality=84, alpha_quality=90, method=6)

# the replay: car 44 over the white line, and the track's edge for the cards
get('edge').save(OUT + 'limits-line.webp', quality=52, method=6)
get('wide-bg').save(OUT + 'limits-track.webp', quality=66, method=6)
shape = get('wide-mask.a', 'L')
close = shape.resize((1000, 380), Image.BOX).filter(ImageFilter.GaussianBlur(13)).load()        # shadows only close to the car
over, _, _ = lift(get('wide-bg'), get('wide-all'), shape, REPLAY, lambda x, y: (close[min(999, int(x)), min(379, int(y))] - 6) / 40, 0.09)
over.save(OUT + 'limits-car.webp', quality=84, alpha_quality=90, method=6)

rims = Image.new('L', (4000, 1520), 0)
for q in json.loads(open(IN + 'rims.json').read()):
    ImageDraw.Draw(rims).polygon([(x * 4, y * 4) for x, y in q], fill=255)
for i in range(1, 5):        # the rims in the next four steps, for as long as the car moves
    step = get(f'wide-turn{i}').convert('RGBA')
    step.putalpha(rims.resize(step.size, Image.LANCZOS).filter(ImageFilter.GaussianBlur(0.8)))
    step.crop(crop(RIMS)).save(OUT + f'limits-turn{i}.webp', quality=78, method=6)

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
for n in ('winner', 'winner-phone', 'pit', 'pit-car', 'pit-wheels', 'limits-track', 'limits-car', 'limits-line', 'limits-turn1', 'limits-turn4'):
    print(n, Image.open(OUT + n + '.webp').size, round(os.path.getsize(OUT + n + '.webp') / 1024), 'KB')
