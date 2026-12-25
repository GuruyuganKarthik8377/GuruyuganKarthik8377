"""A shower of sparks from the plank, seen by the film's camera. Drawn as light (added up), then turned into colour + transparency.
blender -b -P sparks.py -- outDIR [frames=18]"""
import sys, os
L = sys.argv[sys.argv.index('--') + 1:]
sys.argv = ['x', '--', 'in=.', 'out=.']
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, math, finish as F, OpenImageIO as oiio

# SC: pixels per scene unit
out = L[0]
N = int(L[1]) if len(L) > 1 else 18
os.makedirs(out, exist_ok=True)
rn = np.random.default_rng(8)
FPS = 24
SH = 0.8 / FPS
SC = 2
az, D, z, fov, ax, aim = (math.radians(40), 11.5, 0.72, math.radians(17.4), 0.38, 0.86)
run = math.sqrt(D * D - (z - aim) ** 2)
C = np.array([ax + run * math.sin(az), -run * math.cos(az), z])
fw = np.array([ax, 0, aim]) - C
fw /= np.linalg.norm(fw)
rt = np.cross(fw, [0, 0, 1])
rt /= np.linalg.norm(rt)
up = np.cross(rt, fw)


def proj(p):
    q = p - C
    d = q @ fw
    k = 300 / math.tan(fov / 2)
    return (np.stack([500 + q @ rt / d * k, 300 - q @ up / d * k], -1), k / d)


X0, X1, Y0, Y1 = (0, 620, 170, 520)
W, H = ((X1 - X0) * SC, (Y1 - Y0) * SC)
V = 86.4
M = 2300
T = N / FPS
env = rn.beta(1.6, 2.6, M) * (T - 0.22)
born = np.sort(env)
side = rn.choice([-1, 1], M)
p0 = np.stack([rn.normal(-1.25, 0.25, M), side * rn.uniform(0.05, 0.42, M), np.full(M, 0.03)], -1)
lag = rn.uniform(0.1, 0.85, M) ** 1.3
vx = -V * lag * 0.75
vy = rn.normal(0, 2.0, M) + side * rn.uniform(0, 2.4, M)
vz = np.abs(rn.normal(0, 3.0, M)) + rn.uniform(0, 1.4, M)
life = rn.uniform(0.06, 0.34, M)
e = rn.lognormal(0, 0.8, M)


def pos(i, t):
    x = p0[i, 0] + vx[i] * t * (1 + 0.8 * t)
    y = p0[i, 1] + vy[i] * t
    zz = p0[i, 2] + vz[i] * t - 4.9 * t * t
    hit = zz < 0.02
    return np.stack([x, y, np.where(hit, 0.02 + np.abs(zz - 0.02) * 0.45, zz)], -1)


for f in range(N):
    I = np.zeros((H, W, 3), np.float32)
    t = f / FPS
    for s in np.linspace(0, 1, 150):
        tt = t + s * SH
        ag = tt - born
        ok = np.where((ag > 0) & (ag < life))[0]
        if not len(ok):
            continue
        for mir in (1, -1):
            P = pos(ok, ag[ok])
            if mir < 0:
                P = P * np.array([1, 1, -1.0])
            q, k = proj(P)
            hot = 1 - ag[ok] / life[ok]
            g = e[ok] * hot ** 0.7 * (1 if mir > 0 else 0.16)
            col = np.stack([np.ones_like(hot), 0.13 + 0.27 * hot, 0.01 + 0.085 * hot ** 2], -1) * g[:, None] * 0.42
            x = (q[:, 0] - X0) * SC
            y = (q[:, 1] - Y0) * SC
            xi = np.floor(x).astype(int)
            yi = np.floor(y).astype(int)
            fx = x - xi
            fy = y - yi
            for dx, dy, w in ((0, 0, (1 - fx) * (1 - fy)), (1, 0, fx * (1 - fy)), (0, 1, (1 - fx) * fy), (1, 1, fx * fy)):
                a, b = (xi + dx, yi + dy)
                m = (a >= 0) & (a < W) & (b >= 0) & (b < H)
                np.add.at(I, (b[m], a[m]), col[m] * w[m, None])
    I = I * 1.15
    I = np.maximum(F.blur(I, 0.75), 0) * 1.5 + np.maximum(F.blur(I, 5), 0) * 1.1 + np.maximum(F.blur(I, 26), 0) * 1.5
    I = 1 - np.exp(-I * 1.5)
    al = I.max(-1, keepdims=True)
    al = np.where(al < 0.012, 0, al)
    c = I / np.maximum(al, 0.001)
    im = np.concatenate([np.clip(c, 0, 1) * al, al], -1).astype(np.float32)
    b = oiio.ImageBuf(oiio.ImageSpec(W, H, 4, 'float'))
    b.set_pixels(oiio.ROI(), im.copy())
    b.write(f'{out}/{f:02d}.png', 'uint8')
