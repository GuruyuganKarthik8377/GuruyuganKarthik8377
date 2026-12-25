"""Pack the filmed sweep into sweep.json: one AVIF per frame, sharper as the camera slows down.
Usage: python3 pitwall/sweep.py <folder of PNG frames from sweep3d.html>   (needs Pillow; only for re-filming)

Frames are kept apart because Safari does not play an animated image that sits inside an SVG."""
import base64, glob, io, json, os, sys
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageChops, ImageFilter


def frame(job):
    i, n, path = job
    u = i / (n - 1)
    w = 1000 if u < .7 else 1300 if u < .955 else 1600
    q = 43 if u < .7 else 47 if u < .955 else 54
    h, k = w * 3 // 5, w / 2000
    t = Image.open(path).convert('RGB').resize((w, h), Image.LANCZOS)
    glow = lambda a, m, r, s: t.point(lambda v: max(0, v - a) * m).filter(ImageFilter.GaussianBlur(r * k)).point(lambda v: int(v * s))
    lit = ImageChops.screen(ImageChops.screen(t, glow(215, 5, 14, .55)), glow(225, 6, 46, .5))
    sky = Image.new('L', t.size, 0)
    sky.paste(255, (0, 0, w, int(h * (.40 - .067 * u))))
    t = Image.composite(lit, t, sky.filter(ImageFilter.GaussianBlur(40 * k)))
    out = io.BytesIO()
    t.save(out, 'AVIF', quality=q, speed=4)
    return base64.b64encode(out.getvalue()).decode()


if __name__ == '__main__':
    files = sorted(glob.glob(sys.argv[1] + '/*.png'))
    with ProcessPoolExecutor(6) as pool:
        frames = list(pool.map(frame, [(i, len(files), f) for i, f in enumerate(files)]))
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sweep.json')
    json.dump({'fps': 24, 'frames': frames}, open(path, 'w'))
    print(len(frames), 'frames', os.path.getsize(path) // 1024, 'KB')
