"""Car on a clear background: EXR with alpha -> tone-mapped colour (.rgb.png, colour spread past the edge so it packs well) and alpha (.a.png).
blender -b -P carlayer.py -- in.exr outbase [in2.exr outbase2 ...]"""
import sys, os
L = sys.argv[sys.argv.index('--') + 1:]
sys.argv = ['x', '--', 'in=.', 'out=.']
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, finish as F, OpenImageIO as oiio


def split(f):
    p, _ = F.load(f)
    a = np.clip(p[..., 3:4], 0, 1)
    c = np.maximum(p[..., :3], 0)
    k = c.shape[1] / 1000
    full = c.copy()
    w = a.copy()
    out = c / np.maximum(a, 0.001)
    solid = np.clip((a - 0.25) / 0.35, 0, 1)
    fill = out * solid
    ws = solid.copy()
    for s in (1.5, 4, 12, 40):
        n = np.maximum(F.blur(solid, s * k), 0)
        q = np.maximum(F.blur(out * solid, s * k), 0) / np.maximum(n, 0.0001)
        t = np.clip(ws / 0.98, 0, 1)
        new = np.clip(n / 0.02, 0, 1) * (1 - t)
        fill = fill + q * new
        ws = ws + new
    return (fill / np.maximum(ws, 0.0001), a)


def gray(a, f):
    q = (np.clip(a[::-1, :, 0], 0, 1) * 255 + 0.5).astype(np.uint8)
    o = oiio.ImageOutput.create(f)
    o.open(f, oiio.ImageSpec(q.shape[1], q.shape[0], 1, 'uint8'))
    o.write_image(q[..., None].copy())
    o.close()


if __name__ == '__main__':
    for f, b in zip(L[::2], L[1::2]):
        c, a = split(f)
        c = np.minimum(c, 60)
        g = F.glow(c * a)
        F.save((c + g) * F.vig(*c.shape[:2]), b + '.rgb.png')
        gray(a, b + '.a.png')
