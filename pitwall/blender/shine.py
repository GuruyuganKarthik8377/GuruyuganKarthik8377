"""Light rolling over the car: the difference between each lit frame and the darkest one, as a see-through overlay. Runs in Blender's Python (numpy).
blender -b -P shine.py -- DIR first last width outDIR"""
import sys, os
L = sys.argv[sys.argv.index('--') + 1:]
sys.argv = ['x', '--', 'in=.', 'out=.']
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, finish as F, OpenImageIO as oiio
d, a0, a1, W, out = (L[0], int(L[1]), int(L[2]), int(L[3]), L[4])
os.makedirs(out, exist_ok=True)


def rd(f):
    i = oiio.ImageBuf(f)
    return np.asarray(i.get_pixels(oiio.FLOAT))


D = np.stack([rd(f'{d}/{k:03d}.rgb.png')[..., :3] for k in range(a0, a1 + 1)])
A = rd(f'{d}/{a0:03d}.a.png')[..., :1]
lum = (D * A).sum((1, 2, 3))
b = int(np.argmin(lum))
B = D[b]
print('darkest frame', a0 + b, 'brightest', a0 + int(np.argmax(lum)), 'ratio', round(float(lum.max() / lum.min()), 2))
s = D.shape[2] / W
for k in range(len(D)):
    d1 = np.maximum(F.blur(D[k] - B, 0.8 * s), 0)
    al = (d1 / np.maximum(1 - B, 0.08)).max(-1, keepdims=True)
    al = np.clip((al - 0.012) * 1.03, 0, 1)
    C = np.clip(B + d1 / np.maximum(al, 0.001), 0, 1)
    C = np.where(al > 0.004, C, np.array([0.9, 0.35, 0.3]))
    al = al * A
    im = np.concatenate([C * al, al], -1).astype(np.float32)
    H = round(im.shape[0] / s)
    buf = oiio.ImageBuf(oiio.ImageSpec(im.shape[1], im.shape[0], 4, 'float'))
    buf.set_pixels(oiio.ROI(), im.copy())
    small = oiio.ImageBufAlgo.resize(buf, roi=oiio.ROI(0, W, 0, H, 0, 1, 0, 4))
    small.write(f'{out}/{k:02d}.png', 'uint8')
open(out + '/base.txt', 'w').write(str(a0 + b))
