"""Camera finish for whole folders: lens glow, vignette, film-like tone curve. No grain: it costs file size and flickers.
blender -b -P finish.py -- in=DIR out=DIR [steady=75]     picks up every .exr that has no .png yet
steady=N: the camera does not turn in these frames, so the open sky is averaged over neighbouring frames and cannot shimmer; from frame N on they are a loop"""
import bpy, sys, os, glob, numpy as np
A = dict(ev=1.0, grain=0.0, look='AgX - High Contrast', part='0/1', steady='')
for q in sys.argv[sys.argv.index('--') + 1:]:
    k, v = q.split('=', 1)
    A[k] = float(v) if k in ('ev', 'grain') else v
sc = bpy.context.scene
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = A['look']
sc.render.image_settings.file_format = 'PNG'
os.makedirs(A['out'], exist_ok=True)
import OpenImageIO as oiio


def load(f):
    """returns picture (rows bottom-up) and the sky mask, if the file has one"""
    i = oiio.ImageInput.open(f)
    pic = mask = None
    k = 0
    while i.seek_subimage(k, 0):
        sp = i.spec()
        n = [x.split('.')[-1] for x in sp.channelnames]
        a = np.asarray(i.read_image(k, 0, 0, sp.nchannels, 'float')).reshape(sp.height, sp.width, -1)[::-1]
        nm = sp.channelnames[0]
        if 'Mist' in nm:
            mask = a[..., 0]
        elif pic is None and 'R' in n:
            pic = a[..., [n.index(q) for q in 'RGBA' if q in n]]
        k += 1
    i.close()
    return (pic, mask)


def blur(a, s):
    h, w = a.shape[:2]
    q = max(1, int(s * 4))
    a = np.pad(a, ((q, q), (q, q)) + ((0, 0),) * (a.ndim - 2), mode='edge')
    H, W = a.shape[:2]
    G = np.exp(-2 * (np.pi * s) ** 2 * (np.fft.fftfreq(H)[:, None] ** 2 + np.fft.rfftfreq(W)[None] ** 2))
    G = G[..., None] if a.ndim > 2 else G
    return np.fft.irfft2(np.fft.rfft2(a, axes=(0, 1)) * G, s=(H, W), axes=(0, 1))[q:-q, q:-q]


def st(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def calm(p, m):
    """the thin haze leaves faint blotches in the empty sky; average them out there and nowhere else"""
    k = p.shape[1] / 1000
    w = st(0.93, 1, m)
    p = p.copy()
    for s, lim in ((5 * k, 0.5), (13 * k, 0.16)):
        n = np.maximum(blur(w, s), 0)
        S = np.maximum(blur(p * w[..., None], s), 0) / np.maximum(n, 0.001)[..., None]
        d = np.abs(np.log((S.sum(-1) + 0.0001) / (p.sum(-1) + 0.0001)))
        q = w * st(0.05, 0.4, n) * (1 - st(lim * 0.5, lim, blur(d, 2 * k)))
        p += (S - p) * q[..., None]
    return p


def open_sky(m):
    """1 in the sky well away from anything solid, 0 near it"""
    return (1 - st(0.002, 0.03, np.maximum(blur((m < 0.98).astype(np.float32), 20 * m.shape[1] / 1000), 0)))[..., None]


def steady(files, first, todo=None):
    """yields every frame with its open sky averaged: over the whole loop from frame `first` on, over four frames either side before that"""
    kept = {}
    def get(f):
        if f not in kept:
            p, m = load(f)
            kept[f] = (calm(np.minimum(p[..., :3], 60), m).astype(np.float32), open_sky(m))
            for old in list(kept)[:-10]:
                kept.pop(old)
        return kept[f]
    num = lambda f: int(os.path.basename(f)[:3])
    loop = [f for f in files if first <= num(f) < first + 20]
    def mean(fs):
        P = W = None
        n = 0
        for f in fs:
            p, w = get(f)
            if P is None:
                P, W = (np.zeros_like(p), w)
            if p.shape == P.shape:
                P += p
                W = np.minimum(W, w)
                n += 1
        return (P / n, st(0.3, 1, blur(W, 22 * W.shape[1] / 1000)))  # fade over gently, so no edge shows
    L = None
    for f in todo or files:
        if num(f) >= first:
            L = L or mean(loop)
            P, W = L
        else:
            P, W = mean([f] + [g for g in files if 0 < abs(num(g) - num(f)) < 5 and num(g) < first + 20])
        p, _ = get(f)
        yield (f, p * (1 - W) + P * W)


def glow(p):
    h, w = p.shape[:2]
    fy = np.fft.fftfreq(h * 2)[:, None]
    fx = np.fft.rfftfreq(w * 2)[None]
    g = lambda s: np.exp(-2 * (np.pi * s) ** 2 * (fx ** 2 + fy ** 2))
    k = w / 2000
    hot = np.minimum(np.maximum(p - 1.1, 0), 24)
    pad = np.zeros((h * 2, w * 2, 3), np.float32)
    pad[:h, :w] = hot
    T = np.fft.rfft2(pad, axes=(0, 1))
    G = 0.05 * g(5 * k) + 0.03 * g(18 * k) + 0.018 * g(60 * k) + 0.01 * g(170 * k)
    return np.fft.irfft2(T * G[..., None], axes=(0, 1))[:h, :w]


def vig(h, w):
    y, x = np.mgrid[0:h, 0:w]
    return (1 - 0.75 * ((x / w - 0.5) ** 2 + (y / h - 0.5) ** 2 * 0.8))[..., None]


def save(p, f, a=None):
    h, w = p.shape[:2]
    o = bpy.data.images.new('o', w, h, float_buffer=True, alpha=a is not None)
    q = np.ones((h, w, 4), np.float32)
    q[..., :3] = np.maximum(p, 0)
    if a is not None:
        q[..., 3] = 1
    o.pixels.foreach_set(q.ravel())
    o.update()
    sc.render.image_settings.color_mode = 'RGB'
    o.save_render(f, scene=sc)
    bpy.data.images.remove(o)


if __name__ == '__main__':
    part, of = map(int, A['part'].split('/'))
    files = sorted(glob.glob(A['in'] + '/*.exr'))
    png = lambda f: A['out'] + '/' + os.path.basename(f)[:-4] + '.png'
    if A['steady']:
        n = -(-len(files) // of)
        todo = files[part * n:(part + 1) * n]
        for f, p in steady(files, int(A['steady']), todo):
            save((p * A['ev'] + glow(p * A['ev'])) * vig(*p.shape[:2]), png(f))
        sys.exit()
    for i, f in enumerate(files):
        o = png(f)
        if i % of != part or (os.path.exists(o) and os.path.getmtime(o) > os.path.getmtime(f)):
            continue
        p, m = load(f)
        p = np.minimum(p[..., :3] * A['ev'], 60)
        p = p if m is None else calm(p, m)
        p = (p + glow(p)) * vig(*p.shape[:2])
        if A['grain']:
            rn = np.random.default_rng(1).normal(0, 1, (*p.shape[:2], 1))
            p = p * (1 + rn * 0.018 * A['grain']) + rn * 0.0006 * A['grain']
        save(p, o)
