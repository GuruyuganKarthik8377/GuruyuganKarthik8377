"""Pack the rendered film into film.json (computer) and film-phone.json (phone).
Usage: python3 pitwall/film.py <folder>   (needs Pillow; only for re-filming)

The folder holds the pictures rendered in Blender (scripts in pitwall/blender):
  sweep/   100 frames, the camera swings round the car while the five lights come on
  run/     75 frames of launch, then 21 of a loop at full speed; the car is left out, so it can stay perfectly sharp on its own layer
  car/     the car alone: standing (grid) and at speed (speed), each as colour + transparency
  wheels/  the car at speed once more, close round its wheels: five steps of an eighth of a turn, which then repeats
  shine/   passing floodlights rolling over the bodywork, one picture per loop frame
  sparks/  one shower of sparks
Frames are kept apart because Safari does not play an animated image that sits inside an SVG."""
import base64, glob, io, json, math, os, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).parent
FPS, LAUNCH, LOOP = 24, 75, 20
WHEEL_AT = (170, 561)       # corner of the wheel pictures inside the full 1700 x 1020 one (crop= in render.sh)
HERO = dict(az=40, dist=11.5, z=.72, fov=17.4, x=.38, aim=.86)      # the film's closing camera, the same numbers as in pitwall/blender/world.py


def b64(im, kind='AVIF', **k):
    out = io.BytesIO()
    im.save(out, kind, **k)
    return base64.b64encode(out.getvalue()).decode()


def frame(job):
    """One film frame, compressed. Finished ones are kept next to the source, so running this again only does what changed."""
    path, w, q, chroma = job
    kept = Path(path).resolve().parent / '.packed' / f'{Path(path).stem}-{w}-{q}-{chroma[2:].replace(":", "")}'
    if kept.exists() and kept.stat().st_mtime > os.stat(path).st_mtime:
        return kept.read_text()
    im = Image.open(path).convert('RGB')
    data = b64(im if im.width == w else im.resize((w, w * 3 // 5), Image.LANCZOS), quality=q, speed=2, subsampling=chroma)
    kept.parent.mkdir(exist_ok=True)
    kept.write_text(data)
    return data


def layer(im, w, q, kind='AVIF', k=None, x=0, y=0):
    """Cut a see-through picture to what is visible: its place in the 1000 x 600 scene, and the data.
    k: pixels per scene unit, x and y: where the picture's corner sits. w: pixels per 1000 units in the result."""
    k = k or im.width / 1000
    a = im.getchannel('A').point(lambda v: 255 if v > 5 else 0).getbbox()
    if not a:
        return None
    a = [max(0, int(a[0] / k) - 2), max(0, int(a[1] / k) - 2), min(int(im.width / k), int(a[2] / k) + 3), min(int(im.height / k), int(a[3] / k) + 3)]
    cut = im.crop([round(v * k) for v in a]).resize((round((a[2] - a[0]) * w / 1000), round((a[3] - a[1]) * w / 1000)), Image.LANCZOS)
    extra = dict(quality=q, method=6, exact=True) if kind == 'WEBP' else dict(quality=q, speed=4, subsampling='4:4:4')
    return dict(x=a[0] + x, y=a[1] + y, w=a[2] - a[0], h=a[3] - a[1], data=b64(cut, kind, **extra))


def car(folder, name):
    im = Image.open(f'{folder}/car/{name}.rgb.png').convert('RGB')
    im.putalpha(Image.open(f'{folder}/car/{name}.a.png').convert('L'))
    return im


def surge(f):
    """How far the car runs ahead of the camera after lights out, in metres. Same curve as in pitwall/blender/film.py."""
    t = max(0, f / FPS)
    ease = lambda q: q * q * (3 - 2 * q)
    return .34 * ease(t / .42) if t < .42 else .34 * (1 - ease(min(1, (t - .42) / 1.7)))


def camera():
    """Where a point on the car (forward, left, up, in metres) lands in the 1000 x 600 scene."""
    az, d, z, k = math.radians(HERO['az']), HERO['dist'], HERO['z'], 300 / math.tan(math.radians(HERO['fov'] / 2))
    run = math.sqrt(d * d - (z - HERO['aim']) ** 2)
    eye = (HERO['x'] + run * math.sin(az), -run * math.cos(az), z)
    fw = [(a - b) / d for a, b in zip((HERO['x'], 0, HERO['aim']), eye)]
    rt = (fw[1] / math.hypot(*fw[:2]), -fw[0] / math.hypot(*fw[:2]), 0)
    up = (rt[1] * fw[2], -rt[0] * fw[2], rt[0] * fw[1] - rt[1] * fw[0])
    dot = lambda a, b: sum(p * q for p, q in zip(a, b))

    def see(p):
        q = [a - b for a, b in zip(p, eye)]
        return 500 + dot(q, rt) / dot(q, fw) * k, 300 - dot(q, up) / dot(q, fw) * k
    return see


def lead():
    """The same surge as seen by the camera: scale and shift of the car picture for every launch frame."""
    see = camera()
    pts = [(1.75, -.95, 0), (-1.75, -.95, 0), (1.75, -.95, .72), (-1.75, -.95, .72), (-.1, 0, .97), (2.9, 0, .25), (-2.3, -.49, .95), (.3, -.7, .3)]
    out = []
    for f in range(LAUNCH):
        a, b = [see(p) for p in pts], [see((p[0] + surge(f), *p[1:])) for p in pts]
        n = len(a)
        mx, my, nx, ny = (sum(p[i] for p in s) / n for s, i in ((a, 0), (a, 1), (b, 0), (b, 1)))
        s = sum((p[0] - mx) * (q[0] - nx) + (p[1] - my) * (q[1] - ny) for p, q in zip(a, b)) / sum((p[0] - mx) ** 2 + (p[1] - my) ** 2 for p in a)
        out.append((round(s, 5), round(nx - s * mx, 2), round(ny - s * my, 2)))
    return out


def wheel(path, w):
    """One step of the turning wheels: only what is inside the two near rims, so the tyres around them stay as they are."""
    see, full, k = camera(), Image.new('RGB', (1700, 1020)), 1.7
    full.paste(Image.open(path).convert('RGB'), WHEEL_AT)
    mask = Image.new('L', (6800, 4080), 0)
    for x, y in ((1.75, -.924), (-1.75, -.927)):        # centre of each rim's outer face
        rim = [see((x + .233 * math.cos(q / 30 * math.pi), y, .356 + .233 * math.sin(q / 30 * math.pi))) for q in range(60)]
        ImageDraw.Draw(mask).polygon([(u * k * 4, v * k * 4) for u, v in rim], fill=255)
    full.putalpha(mask.resize(full.size, Image.LANCZOS).filter(ImageFilter.GaussianBlur(.8)))
    return layer(full, w, 80, kind='WEBP')


def sweep_size(u, phone=False):
    """Width, quality and colour detail for the camera move; u runs from 0 to 1. Sharper towards the end, where the camera settles."""
    if phone:
        return (720, 36, '4:2:0') if u < .70 else (720, 40, '4:2:0') if u < .955 else (900, 44, '4:2:0')
    return (1040, 36, '4:2:0') if u < .70 else (1300, 39, '4:2:0') if u < .955 else (1640, 44, '4:2:0') if u < .995 else (1640, 50, '4:4:4')


def run_size(i, phone=False):
    """The same for the launch and the loop. The first half second is sharper, because the car still stands almost still; the loop gets a little more than the rush before it, because it stays on screen."""
    w = 720 if phone else 1000
    return (w * 13 // 10, 40, '4:2:0') if i < 12 else (w, 36 if i < LAUNCH else 40, '4:2:0')


if __name__ == '__main__':
    D = sys.argv[1]
    files = lambda d: sorted(glob.glob(f'{D}/{d}/*.png'))
    sweep, run = files('sweep'), files('run')
    run = run[:LAUNCH] + [run[LAUNCH + LOOP]] + run[LAUNCH + 1:LAUNCH + LOOP]      # a sliver of the start grandstand is still in the loop's first frame; one round later it is the same picture without it
    with ProcessPoolExecutor(4) as pool:
        for name, phone, car_w, shine_w, spark_w in (('film.json', False, 1700, 560, 1100), ('film-phone.json', True, 1100, 400, 720)):
            still = run_size(LAUNCH, phone)[0]
            film = dict(fps=FPS, launch=LAUNCH, lead=lead(),
                        sweep=list(pool.map(frame, [(f, *sweep_size(i / (len(sweep) - 1), phone)) for i, f in enumerate(sweep)])),
                        run=list(pool.map(frame, [(f, *run_size(i, phone)) for i, f in enumerate(run)])),
                        still=b64(Image.open(run[LAUNCH]).convert('RGB').resize((still, still * 3 // 5), Image.LANCZOS), 'WEBP', quality=80, method=6),
                        speed=layer(car(D, 'speed'), car_w, 84, kind='WEBP'), grid=layer(car(D, 'grid'), car_w, 56),
                        wheels=[wheel(f, car_w) for f in files('wheels') if f.endswith('.rgb.png')],
                        shine=[layer(Image.open(f).convert('RGBA'), shine_w, 30) for f in files('shine')],
                        sparks=[layer(Image.open(f).convert('RGBA'), spark_w, 36, k=2, y=170) for f in files('sparks')])
            (HERE / name).write_text(json.dumps(film))
            kb = lambda v: sum(len(x['data'] if isinstance(x, dict) else x) for x in v if x) // 1024
            print(name, (HERE / name).stat().st_size // 1024, 'KB:', *(f'{k} {kb(film[k])},' for k in ('sweep', 'run', 'wheels', 'shine', 'sparks')), 'still', len(film['still']) // 1024, 'speed', len(film['speed']['data']) // 1024, 'grid', len(film['grid']['data']) // 1024)
