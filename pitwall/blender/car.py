"""Car 44, modelled from scratch. An original design: no team or tyre-maker marks."""
from lib import *
import lib


def materials():
    M = {}
    root = bpy.data.objects.new('CarRoot', None)
    coll('Car').objects.link(root)
    # paint: metallic flake base, clear coat with faint orange peel, livery projected from the side and top
    s = N('Paint')
    tc = s.n('TexCoord', object=root)
    P = tc.outputs['Object']
    xyz = s.n('SeparateXYZ', {'Vector': P})
    X, Y, Z = xyz.outputs
    nrm = s.n('SeparateXYZ', {'Vector': s.n('NewGeometry').outputs['Normal']})
    u = s.math('DIVIDE', s.math('ADD', X, 2.5), 5.55)
    v = s.math('DIVIDE', s.math('SUBTRACT', Z, 0.04), 1.04)
    vs = s.n('CombineXYZ', {'X': u, 'Y': v})
    vt = s.n('CombineXYZ', {'X': u, 'Y': s.math('DIVIDE', s.math('ADD', Y, 0.8), 1.6)})
    left = s.math('GREATER_THAN', Y, 0)
    top = s.n('MapRange', {'Value': s.math('ABSOLUTE', nrm.outputs[2]), 'From Min': 0.66, 'From Max': 0.74})
    side = s.mix(left, s.img('side_R.png', vs), s.img('side_L.png', vs))
    col = s.mix(top.outputs[0], side, s.img('top.png', vt))
    h = s.mix(top.outputs[0], s.img('side_h.png', vs, True).outputs[0], s.img('top_h.png', vt, True).outputs[0])
    hv = s.n('RGBToBW', {'Color': h})
    groove = s.n('MapRange', {'Value': hv, 'From Min': 0.1, 'From Max': 0.46, 'To Min': 0.12, 'To Max': 1})
    white = s.n('MapRange', {'Value': s.n('SeparateColor', {'Color': col}).outputs[1], 'From Min': 0.25, 'From Max': 0.6})
    fl = s.n('TexVoronoi', {'Vector': P, 'Scale': 1500})
    fb = s.n('MixRGB') if False else None
    red = s.mix(1, col, s.ramp(s.n('LayerWeight', {'Blend': 0.35}).outputs['Facing'], [(0, 1.0), (1, 0.55)]), 'MULTIPLY')
    dirt = s.noise(3.2, 8, 0.62, P)
    low = s.n('MapRange', {'Value': Z, 'From Min': 0.05, 'From Max': 0.42, 'To Min': 0.55, 'To Max': 0.0})
    dm = s.math('MULTIPLY', low, s.n('MapRange', {'Value': dirt, 'From Min': 0.42, 'From Max': 0.72}), clamp=True)
    c = s.mix(1, red, s.ramp(groove, [(0, 0.0), (1, 1.0)]), 'MULTIPLY')
    c = s.mix(s.math('MULTIPLY', dm, 0.35), c, (0.035, 0.03, 0.028, 1))
    b1 = s.bump(hv, 0.9, 0.0022)
    b2 = s.bump(s.noise(420, 2, 0.5, P), 0.035, 0.0006, b1)
    fn = s.n('VectorMath', operation='ADD')
    s.set(fn.inputs[0], b1)
    sc = s.n('VectorMath', operation='SCALE')
    cv = s.n('VectorMath', operation='SUBTRACT')
    s.set(cv.inputs[0], fl.outputs['Color'])
    cv.inputs[1].default_value = (0.5, 0.5, 0.5)
    s.set(sc.inputs[0], cv)
    sc.inputs['Scale'].default_value = 0.1
    s.set(fn.inputs[1], sc)
    s.p(
        color=c, metal=s.math('SUBTRACT', 0.42, s.math('MULTIPLY', white, 0.42), clamp=True), rough=0.36, coat=1.0,
        coatr=s.math('ADD', 0.018, s.math('MULTIPLY', dm, 0.3)), normal=s.n('VectorMath', {0: fn}, operation='NORMALIZE'), cnormal=b2
    )
    M['paint'] = s.m
    def simple(name, color, rough, metal=0, coat=0, coatr=0.05, bumpy=None, **k):
        q = N(name)
        a = dict(color=(*color, 1), rough=rough, metal=metal, coat=coat, coatr=coatr, **k)
        if bumpy:
            a['normal'] = q.bump(q.noise(bumpy[0], 3, 0.6, q.n('TexCoord').outputs['Object']), bumpy[1], bumpy[2])
        M[name] = q.p(**a)
    simple('red', (0.5, 0.002, 0.006), 0.34, 0.42, 1, 0.02)
    simple('white', (0.86, 0.84, 0.8), 0.35, 0, 1, 0.03)
    simple('black', (0.006, 0.006, 0.007), 0.45, 0, 0.3, 0.2)
    simple('foam', (0.009, 0.009, 0.01), 0.92, bumpy=(260, 0.3, 0.001))
    simple('suit', (0.36, 0.006, 0.01), 0.85, bumpy=(90, 0.5, 0.004))
    simple('strap', (0.55, 0.02, 0.02), 0.8)
    simple('metal', (0.62, 0.63, 0.66), 0.22, 1)
    simple('gun', (0.075, 0.078, 0.085), 0.3, 1, 0.4, 0.12)
    simple('machined', (0.7, 0.71, 0.74), 0.16, 1)
    simple('redal', (0.62, 0.012, 0.02), 0.24, 1)
    simple('caliper', (0.5, 0.006, 0.012), 0.38, 0.2, 0.6, 0.1)
    simple('plank', (0.09, 0.055, 0.03), 0.8, bumpy=(40, 0.4, 0.003))
    simple('glass', (0.65, 0.7, 0.76), 0.02, 1)
    simple('visor', (0.01, 0.012, 0.018), 0.03, 0.55, 1, 0.01)
    # carbon: twill weave seen through a clear lacquer
    s = N('carbon')
    P = s.n('TexCoord', object=root).outputs['Object']
    q = s.n('SeparateXYZ', {'Vector': P})
    k = 2 * math.pi / 0.0085
    a = s.math('ADD', s.math('ADD', q.outputs[0], q.outputs[2]), s.math('MULTIPLY', q.outputs[1], 1.0))
    b = s.math('SUBTRACT', s.math('SUBTRACT', q.outputs[0], q.outputs[2]), q.outputs[1])
    w = s.math('MULTIPLY', s.math('SINE', s.math('MULTIPLY', a, k)), s.math('SINE', s.math('MULTIPLY', b, k * 0.5)))
    t = s.n('MapRange', {'Value': w, 'From Min': -0.4, 'From Max': 0.4})
    s.p(
        color=s.mix(t, (0.0045, 0.0045, 0.005, 1), (0.02, 0.02, 0.022, 1)),
        rough=s.n('MapRange', {'Value': t, 'To Min': 0.52, 'To Max': 0.32}), coat=0.55, coatr=0.22, spec=0.35
    )
    M['carbon'] = s.m
    simple('floorc', (0.011, 0.011, 0.012), 0.62, spec=0.22)
    # tyres
    def rubber(name, img):
        s = N(name)
        P = s.n('TexCoord').outputs['Object']
        gr = s.noise(900, 3, 0.6, P)
        wear = s.noise(26, 6, 0.65, P)
        if img:
            uv = s.n('TexCoord').outputs['UV']
            col = s.img('tyre.png', uv, ext='REPEAT')
            h = s.img('tyre_h.png', uv, True, ext='REPEAT')
            c = s.mix(s.n('MapRange', {'Value': wear, 'From Min': 0.5, 'From Max': 0.8, 'To Max': 0.3}), col, (0.045, 0.042, 0.04, 1))
            s.p(color=c, rough=0.62, normal=s.bump(gr, 0.12, 0.0006, s.bump(h, 0.8, 0.0012)), spec=0.35)
        else:
            c = s.ramp(wear, [(0.3, 0.011), (0.62, 0.022), (0.8, 0.042)])
            s.p(
                color=c, rough=s.n('MapRange', {'Value': wear, 'To Min': 0.5, 'To Max': 0.95}),
                normal=s.bump(s.noise(130, 8, 0.72, P), 0.55, 0.0022, s.bump(gr, 0.3, 0.0008)), spec=0.3
            )
        M[name] = s.m
    rubber('tread', False)
    rubber('wall', True)
    # brake disc, warm from the formation lap: hot at the outer band
    s = N('disc')
    q = s.n('SeparateXYZ', {'Vector': s.n('TexCoord').outputs['Object']})
    r = s.math('SQRT', s.math('ADD', s.math('POWER', q.outputs[0], 2), s.math('POWER', q.outputs[2], 2)))
    g = s.ramp(
        s.n('MapRange', {'Value': r, 'From Min': 0.09, 'From Max': 0.168}),
        [(0, (0, 0, 0)), (0.35, (0.25, 0.012, 0)), (0.7, (1, 0.13, 0.012)), (1, (0.55, 0.03, 0.0))]
    )
    s.p(color=(0.03, 0.028, 0.027, 1), rough=0.45, emit=g, glow=1.6)
    M['disc'] = s.m
    s = N('rain')
    s.p(color=(0.3, 0, 0, 1), emit=(1, 0.01, 0.015, 1), glow=9)
    M['rain'] = s.m
    for f in ('solidity', 'nextjs'):
        s = N(f)
        i = s.img(f + '.png', s.n('TexCoord').outputs['UV'])
        s.p(color=(0.86, 0.84, 0.8, 1), rough=0.35, coat=1, coatr=0.03, alpha=i.outputs[1])
        M[f] = s.m
    return (M, root)


# sculpted body
CH = [
    [3.0, 0.205, 0.232, 0.04, 2.2, 0], [2.93, 0.187, 0.272, 0.078, 2.4, 0], [2.6, 0.198, 0.348, 0.112, 2.6, 0.03],
    [2.2, 0.232, 0.432, 0.145, 2.8, 0.08], [1.8, 0.255, 0.515, 0.18, 3.1, 0.12], [1.4, 0.255, 0.592, 0.216, 3.5, 0.16],
    [1.0, 0.12, 0.648, 0.254, 3.6, 0.2], [0.6, 0.04, 0.684, 0.292, 3.3, 0.16], [0.2, 0.035, 0.712, 0.318, 3.0, 0.05],
    [-0.2, 0.035, 0.712, 0.3, 2.8, 0], [-0.7, 0.035, 0.56, 0.25, 2.6, 0], [-1.3, 0.035, 0.4, 0.17, 2.4, 0]
]
CV = [
    [0.0, 0.67, 0.975, 0.082, 2.4, 0.1], [-0.08, 0.63, 0.995, 0.108, 2.4, 0.12], [-0.3, 0.5, 0.985, 0.136, 2.3, 0.26],
    [-0.7, 0.34, 0.915, 0.158, 2.2, 0.42], [-1.15, 0.24, 0.8, 0.152, 2.2, 0.52], [-1.6, 0.21, 0.672, 0.126, 2.2, 0.5],
    [-2.0, 0.22, 0.545, 0.092, 2.2, 0.36], [-2.4, 0.255, 0.425, 0.058, 2.2, 0.2]
]
SP = [
    [0.64, 0.425, 0.612, 0.5, 0.215, 3.6, 0], [0.5, 0.405, 0.632, 0.5, 0.228, 3.5, 0.06], [0.2, 0.33, 0.65, 0.497, 0.248, 3.2, 0.3],
    [-0.2, 0.235, 0.632, 0.48, 0.262, 2.9, 0.42], [-0.6, 0.165, 0.572, 0.445, 0.256, 2.7, 0.36],
    [-1.0, 0.125, 0.478, 0.39, 0.226, 2.5, 0.24], [-1.4, 0.105, 0.38, 0.325, 0.18, 2.4, 0.1], [-1.8, 0.1, 0.29, 0.262, 0.12, 2.3, 0],
    [-2.1, 0.11, 0.235, 0.215, 0.07, 2.2, 0]
]
smin = lambda a, b, k: (lambda h: b * (1 - h) + a * h - k * h * (1 - h))(np.clip(0.5 + 0.5 * (b - a) / k, 0, 1))
smax = lambda a, b, k: -smin(-a, -b, k)


def se(T, x, y, z, yc=False):
    r = rows(T, x)
    sh = (-1, 1, 1)
    zb, zt = (r[:, 0].reshape(sh), r[:, 1].reshape(sh))
    o = 2
    c = r[:, o].reshape(sh) if yc else 0
    o += yc
    w = r[:, o].reshape(sh)
    n = r[:, o + 1].reshape(sh)
    k = r[:, o + 2].reshape(sh)
    h = np.clip((z - zb) / (zt - zb), 0, 1)
    ww = w * (1 - k * ((1 - h) ** 2 if yc else h ** 1.8))
    hh = (zt - zb) / 2
    if T is CH:
        ww = w * (1 - k * (1 - h) ** 1.6)
    q = ((np.abs(y - c) / ww) ** n + (np.abs(z - (zt + zb) / 2) / hh) ** n) ** (1 / n)
    return (q - 1) * np.minimum(ww, hh)


def field(x, y, z):
    """x: (n,), y: (1,m,1), z: (1,1,k)"""
    X = x.reshape(-1, 1, 1)
    a = smax(se(CH, x, y, z), X - 2.992, 0.02)
    a = smax(a, -1.25 - X, 0.06)
    b = smax(se(CV, x, y, z), X + 0.012, 0.012)
    b = smax(b, -2.36 - X, 0.006)
    c = smax(se(SP, x, y, z, True), X - 0.63, 0.022)
    c = smax(c, -2.08 - X, 0.03)
    f = smin(smin(a, b, 0.075), c, 0.06)
    # tail outlet, cockpit, air intake and side inlets are hollowed out
    ex = (
        ((np.abs(X - 0.37) / 0.415) ** 2.3 + (np.abs(y) / (0.232 - 0.05 * np.clip(X - 0.37, 0, 1) - 0.02)) ** 2.3) ** (1 / 2.3) - 1
    ) * 0.23
    ex = np.maximum(ex, 0.5 - z)
    q = ((np.abs(y) / (0.066 * (1 - 0.38 * (z - 0.82) / 0.13))) ** 2.8 + (np.abs(z - 0.835) / 0.112) ** 2.8) ** (1 / 2.8)
    ai = np.maximum((q - 1) * 0.066, -0.4 - X)
    q = ((np.abs(y - 0.502) / 0.176) ** 4 + (np.abs(z - 0.52) / 0.07) ** 4) ** 0.25
    inl = np.maximum((q - 1) * 0.07, 0.12 - X)
    tl = np.maximum(((np.abs(y) / 0.044) ** 2.2 + (np.abs(z - 0.342) / 0.066) ** 2.2) ** (1 / 2.2) * 0.044 - 0.044, X + 2.12)
    cut = np.minimum(np.minimum(ex, ai), np.minimum(inl, tl))
    return (smax(f, -cut, 0.007), cut)


def body(M, h=0.005):
    x = np.arange(-2.46, 3.05, h)
    y = np.arange(-h * 1.5, 0.8, h)
    z = np.arange(0.015, 1.03, h)
    out = []
    for i in range(0, len(x), 80):
        out.append(field(x[i:i + 80], y.reshape(1, -1, 1), z.reshape(1, 1, -1))[0].astype(np.float32))
    f = np.concatenate(out)
    f = np.concatenate([f[:, :1:-1], f[:, 1:2] * 0 + f[:, 1:2], f[:, 2:]], 1) if False else np.concatenate([f[:, :1:-1], f[:, 2:]], 1)
    V, F = nets(f, np.array([x[0], -y[-1], z[0]]), h)
    V = V.copy()
    o = bigmesh('Body', V, F, [M['paint'], M['black']], 10)
    c = V[F].mean(1)
    cut = np.empty(len(c))
    for i in range(0, len(c), 200000):
        k = c[i:i + 200000]
        cut[i:i + 200000] = [0] * len(k)
    X, Y, Z = c.T
    Y = abs(Y)
    # the openings, in order: cockpit, air intake above the driver, side pod inlet, exhaust
    inn = (
        (Z < 0.7) & (X > -0.05) & (X < 0.77) & ((abs(X - 0.37) / 0.412) ** 2.3 + (Y / 0.208) ** 2.3 < 1) & (Z > 0.45)
        | (X < -0.03) & (X > -0.45) & (Y < 0.0655) & (abs(Z - 0.835) < 0.108)
        & ((Y / (0.066 * (1 - 0.38 * (Z - 0.82) / 0.13))) ** 2.8 + (abs(Z - 0.835) / 0.112) ** 2.8 < 1.03)
        | (X > 0.1) & (X < 0.612) & ((abs(Y - 0.502) / 0.176) ** 4 + (abs(Z - 0.52) / 0.07) ** 4 < 1.03)
        | (X < -2.1) & ((Y / 0.044) ** 2.2 + (abs(Z - 0.342) / 0.066) ** 2.2 < 1.05)
    )
    o.data.polygons.foreach_set('material_index', inn.astype(np.int32))
    return o


def foil(name, secs, m, n=80, th=0.105, cam=0.085, mirror=False):
    """secs: (y, x leading edge, z, chord, angle in degrees). Upside-down aerofoil for downforce."""
    S = spline(np.array(secs, float), n)
    u = (1 - np.cos(np.linspace(0, np.pi, 30))) / 2
    P = []
    for y, x, z, c, a in S:
        t = th * (1.4845 * np.sqrt(u) - 0.63 * u - 1.758 * u ** 2 + 1.4215 * u ** 3 - 0.505 * u ** 4) * c + 0.0006
        cm = -cam * c * 4 * u * (1 - u)
        a = math.radians(a)
        ux = np.concatenate([u, u[::-1]]) * c
        uz = np.concatenate([cm + t, (cm - t)[::-1]])
        P.append(np.stack([x - ux * math.cos(a) - uz * math.sin(a), np.full(60, y), z + ux * math.sin(a) - 0 + uz * math.cos(a)], -1))
    P = np.array(P)
    o = grid(name, P, m, closev=True, angle=42)
    k = len(P)
    return (o, S)


def wings(M):
    span = np.array([-0.945, -0.86, -0.72, -0.55, -0.38, -0.24, -0.13, 0, 0.13, 0.24, 0.38, 0.55, 0.72, 0.86, 0.945])
    A = abs(span)
    le = 3.0 - 0.34 * A ** 1.55
    z = 0.098 + 0.07 * np.exp(-(A / 0.17) ** 2) + 0.028 * np.clip((A - 0.55) / 0.4, 0, 1) ** 2
    cs = [0.235 - 0.05 * A, 0.15 + 0.02 * A - 0.03 * A ** 2, 0.128 - 0.012 * A, 0.112 - 0.028 * A]
    an = [4 + 3 * A, 15 + 0 * A, 27 - 4 * A, 37 - 9 * A]
    ms = ['carbon', 'paintw', 'paintw', 'whitew']
    for i in range(4):
        foil(f'FW{i}', np.stack([span, le, z, cs[i], an[i]], 1), M[{'carbon': 'carbon', 'paintw': 'red', 'whitew': 'white'}[ms[i]]], n=130)
        a = np.radians(an[i])
        le = le - cs[i] * np.cos(a) + 0.02
        z = z + cs[i] * np.sin(a) + 0.013
    for s in (1, -1):
        def warp(x, y, z, s=s):
            k = np.clip((2.72 - x) / 0.62, 0, 1)
            return (x, y + s * (0.045 * k ** 1.7 + 0.03 * max(0, z - 0.2) * k), z)
        sheet(
            'FWend',
            rpoly(
                [(2.76, 0.058, 0.02), (2.74, 0.15, 0.06), (2.55, 0.292, 0.09), (2.3, 0.318, 0.05), (2.13, 0.3, 0.04), (2.12, 0.062, 0.02)]
            ),
            0.011, M['red'], at=s * 0.95, warp=warp
        )
        sheet(
            'FWfoot', rpoly([(2.72, 0.0, 0.02), (2.62, 0.075, 0.04), (2.14, 0.115, 0.03), (2.12, 0.0, 0.01)]), 0.007, M['carbon'],
            plane='xy', at=0.062
        ).location.y = s * 0.95
        if s < 0:
            bpy.data.objects['FWfoot' + ('' if s > 0 else '.001')].scale.y = -1
        foil(
            'FWcanard', [(s * 0.955, 2.52, 0.205, 0.17, 12), (s * 1.0, 2.5, 0.215, 0.13, 16), (s * 1.03, 2.47, 0.235, 0.09, 20)],
            M['carbon'], n=16
        )
        for y in (0.33, 0.58, 0.8):
            sheet(
                'FWbracket',
                rpoly(
                    [
                        (2.8 - 0.2 * y, 0.125, 0.01), (2.7 - 0.2 * y, 0.185, 0.02), (2.52 - 0.2 * y, 0.255, 0.02),
                        (2.5 - 0.2 * y, 0.235, 0.01), (2.66 - 0.2 * y, 0.15, 0.02)
                    ]
                ),
                0.005, M['carbon'], at=s * y, bev=0.001
            )
    # rear wing
    R = np.array([-0.488, -0.4, -0.25, 0, 0.25, 0.4, 0.488])
    a = abs(R)
    foil('RWmain', np.stack([R, -2.06 + 0 * a, 0.8 + 0.035 * (a / 0.488) ** 2, 0.31 + 0 * a, 9 + 0 * a], 1), M['carbon'], n=60, cam=0.12)
    foil('RWflap', np.stack([R, -2.335 + 0 * a, 0.878 + 0.03 * (a / 0.488) ** 2, 0.175 + 0 * a, 33 + 0 * a], 1), M['red'], n=60)
    sheet('Gurney', [(-2.478, 0.965), (-2.482, 0.965), (-2.482, 0.99), (-2.478, 0.99)], 0.9, M['carbon'], at=0, bev=0)
    foil('Beam1', np.stack([R * 0.98, -2.1 + 0 * a, 0.405 + 0.03 * a, 0.17 + 0 * a, 14 + 0 * a], 1), M['carbon'], n=40)
    foil('Beam2', np.stack([R * 0.98, -2.235 + 0 * a, 0.47 + 0.03 * a, 0.14 + 0 * a, 30 + 0 * a], 1), M['carbon'], n=40)
    for s in (1, -1):
        wp = lambda x, y, z, s=s: (
            x, y - s * (0.03 * np.clip((0.62 - z) / 0.35, 0, 1) ** 1.4 + 0.035 * np.clip((z - 0.9) / 0.12, 0, 1) ** 2), z
        )
        sheet(
            'RWend',
            rpoly(
                [
                    (-1.985, 0.74, 0.05), (-1.99, 0.965, 0.09), (-2.4, 1.005, 0.03), (-2.56, 0.955, 0.05), (-2.545, 0.62, 0.1),
                    (-2.46, 0.34, 0.05), (-2.2, 0.315, 0.05), (-2.19, 0.55, 0.12), (-2.05, 0.66, 0.08)
                ]
            ),
            0.013, M['red'], at=s * 0.497, warp=wp
        )
        for i in range(4):
            box('RWslot', (-2.12 - 0.004 * i, s * 0.5045, 0.905 - 0.026 * i), (0.115 - 0.01 * i, 0.0045, 0.0075), M['black'], 0.002)
        sheet(
            'Pylon',
            rpoly(
                [
                    (-1.98, 0.42, 0.02), (-1.93, 0.66, 0.12), (-1.985, 0.9, 0.05), (-2.1, 0.955, 0.04), (-2.18, 0.945, 0.02),
                    (-2.17, 0.915, 0.02), (-2.06, 0.875, 0.04), (-2.035, 0.7, 0.1), (-2.07, 0.42, 0.02)
                ]
            ),
            0.011, M['carbon'], at=s * 0.062
        )
        # lettering plates, a hair above the surface
        def dec(name, m, x, z, w, y):
            h = w / 4
            q = [(x - w / 2, y, z - h / 2), (x + w / 2, y, z - h / 2), (x + w / 2, y, z + h / 2), (x - w / 2, y, z + h / 2)]
            uv = [(0, 0), (1, 0), (1, 1), (0, 1)]
            if s > 0:
                uv = [(1, 0), (0, 0), (0, 1), (1, 1)]
            obj(name, q, [(0, 1, 2, 3)], M[m], False, uv=np.array(uv), fix=False)
        dec('t1', 'solidity', -2.335, 0.785, 0.33, s * 0.5055)
        o = [(2.19, 0.955), (2.52, 0.955)]
        k = lambda x: np.clip((2.72 - x) / 0.62, 0, 1)
        y = lambda x: s * (0.9562 + 0.045 * k(x) ** 1.7 + 0.0008)
        q = [(2.2, y(2.2), 0.15), (2.52, y(2.52), 0.15), (2.52, y(2.52), 0.23), (2.2, y(2.2), 0.23)]
        xs = np.linspace(2.19, 2.53, 13)
        V = [(x, y(x) + s * 0.0012, z) for x in xs for z in (0.082, 0.162)]
        uv = [(i / 12 if s < 0 else 1 - i / 12, j) for i in range(13) for j in (0, 1)]
        obj('t2', V, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(12)], M['nextjs'], uv=np.array(uv), fix=False)
    box('DRS', (-2.27, 0, 0.955), (0.2, 0.045, 0.04), M['carbon'], 0.014)
    cyl('DRSrod', (-2.38, 0, 0.955), 0.006, 0.12, M['metal'], (1, 0, 0))
    box('Crash', (-2.44, 0, 0.325), (0.16, 0.085, 0.1), M['carbon'], 0.02)
    box('Rain', (-2.525, 0, 0.325), (0.012, 0.06, 0.085), M['rain'], 0.004)
    tube('Exhaust', [(-2.1, 0, 0.42), (-2.3, 0, 0.432), (-2.46, 0, 0.445)], 0.036, M['metal'], 20)


def floor(M):
    edge = [
        [1.1, 0.3], [1.04, 0.56], [0.92, 0.7], [0.7, 0.775], [0.3, 0.8], [-0.4, 0.805], [-0.95, 0.8], [-1.18, 0.72], [-1.32, 0.56],
        [-1.45, 0.5], [-2.0, 0.5]
    ]
    xs = np.linspace(1.1, -1.42, 90)
    e = rows(edge, xs)[:, 0]
    t = np.linspace(-1, 1, 71)
    P = []
    for x, w in zip(xs, e):
        y = t * w
        a = abs(y)
        z = 0.05 + 0.115 * np.clip((x - 0.62) / 0.48, 0, 1) ** 1.8 * np.clip((a - 0.2) / 0.15, 0, 1) + 0.022 * np.clip((a - (w - 0.06)) / 0.06, 0, 1) ** 2
        P.append(np.stack([np.full(71, x), y, z], -1))
    o = grid('Floor', P, M['floorc'])
    s = o.modifiers.new('t', 'SOLIDIFY')
    s.thickness = 0.01
    s.offset = 0
    xs = np.linspace(-1.4, -2.3, 30)
    P = [np.stack([np.full(41, x), np.linspace(-0.5, 0.5, 41), np.full(41, 0.052 + 0.3 * ((-1.4 - x) / 0.9) ** 1.55)], -1) for x in xs]
    o = grid('Diffuser', P, M['floorc'])
    s = o.modifiers.new('t', 'SOLIDIFY')
    s.thickness = 0.01
    box('Plank', (-0.25, 0, 0.036), (2.6, 0.3, 0.012), M['plank'], 0.003)
    for s in (1, -1):
        for i, y in enumerate((0.32, 0.43, 0.54, 0.65)):
            sheet(
                'Fence',
                rpoly(
                    [
                        (1.17 - 0.03 * i, 0.055, 0.01), (1.2 - 0.04 * i, 0.17, 0.04), (1.1 - 0.04 * i, 0.235 - 0.012 * i, 0.04),
                        (0.74, 0.165, 0.05), (0.62, 0.055, 0.01)
                    ]
                ),
                0.0055, M['carbon'], bev=0.0015, warp=lambda x, yy, z, s=s, y=y,
                i=i: (x, yy + s * (y + (0.03 + 0.035 * i) * np.clip((1.2 - x) / 0.55, 0, 1) ** 1.3 + 0.02 * (z - 0.05) / 0.2), z)
            )
        tube(
            'EdgeWing', [(0.5, s * 0.822, 0.088), (0.1, s * 0.842, 0.1), (-0.4, s * 0.846, 0.1), (-0.86, s * 0.835, 0.09)],
            [0.01, 0.022, 0.022, 0.012], M['carbon'], 60, 16, flat=0.22
        )
        for x in np.linspace(0.42, -0.8, 9):
            sheet(
                'EdgeStay', rpoly([(x, 0.052, 0.004), (x - 0.012, 0.1, 0.004), (x - 0.05, 0.1, 0.004), (x - 0.055, 0.052, 0.004)]), 0.003,
                M['carbon'], at=s * 0.822, bev=0.001
            )
        sheet(
            'DiffWall',
            rpoly(
                [
                    (-1.55, 0.045, 0.02), (-1.62, 0.13, 0.05), (-2.1, 0.255, 0.08), (-2.33, 0.355, 0.03), (-2.34, 0.075, 0.05),
                    (-2.2, 0.045, 0.03)
                ]
            ),
            0.008, M['carbon'], at=s * 0.503
        )
        for y in (0.15, 0.32):
            sheet('Strake', rpoly([(-1.6, 0.05, 0.01), (-2.28, 0.3, 0.02), (-2.28, 0.07, 0.03)]), 0.005, M['carbon'], at=s * y, bev=0.001)
        arm('FloorStay', (0.38, s * 0.75, 0.06), (0.28, s * 0.66, 0.33), 0.02, 0.007, M['carbon'])


def cockpit(M):
    # driver
    h = 0.0028
    x = np.arange(-0.19, 0.22, h)
    y = np.arange(-0.16, 0.16, h)
    z = np.arange(-0.19, 0.17, h)
    X, Y, Z = np.meshgrid(x, y, z, indexing='ij')
    el = lambda a, b, c, x0=0, z0=0: (np.sqrt(((X - x0) / a) ** 2 + (Y / b) ** 2 + ((Z - z0) / c) ** 2) - 1) * min(a, b, c)
    f = smin(el(0.142, 0.12, 0.136), el(0.095, 0.088, 0.07, 0.068, -0.068), 0.05)
    f = smax(f, -(Z + 0.15), 0.012)
    f = smin(f, smax(el(0.15, 0.03, 0.144, -0.012, 0.004), X - 0.02, 0.01), 0.02)
    V, F = nets(f, np.array([x[0], y[0], z[0]]), h)
    c = V[F].mean(1)
    ang = np.degrees(np.arctan2(abs(c[:, 1]), c[:, 0]))
    lim = lambda g: (ang < 78 - g) & (c[:, 2] > -0.03 + g * 0.0006 + 0.012 * np.cos(np.radians(ang))) & (c[:, 2] < 0.052 - g * 0.0006)
    s = N('helmet')
    q = s.n('SeparateXYZ', {'Vector': s.n('TexCoord').outputs['Object']})
    col = s.ramp(
        s.n('MapRange', {'Value': q.outputs[2], 'From Min': -0.15, 'From Max': 0.15}),
        [
            (0, (0.01, 0.01, 0.012)), (0.16, (0.01, 0.01, 0.012)), (0.165, (0.5, 0.004, 0.01)), (0.3, (0.5, 0.004, 0.01)),
            (0.305, (0.85, 0.83, 0.8)), (0.33, (0.85, 0.83, 0.8)), (0.335, (0.9, 0.5, 0.004)), (0.86, (0.9, 0.5, 0.004)),
            (0.865, (0.5, 0.004, 0.01))
        ]
    )
    for e in [n for n in s.t.nodes if n.type == 'VALTORGB']:
        e.color_ramp.interpolation = 'CONSTANT'
    s.p(color=col, rough=0.3, coat=1, coatr=0.015)
    o = bigmesh('Helmet', V, F, [s.m, M['black'], M['visor']], 4)
    mi = np.where(lim(3), 2, np.where(lim(0), 1, 0))
    o.data.polygons.foreach_set('material_index', mi.astype(np.int32))
    o.location = (0.215, 0, 0.795)
    o.rotation_euler = (0, math.radians(7), 0)
    for s in (1, -1):
        cyl('VisorPivot', (0.2, s * 0.119, 0.805), 0.014, 0.008, M['gun'], (0, 1, 0))
    tube(
        'HANS', [(0.1, -0.12, 0.66), (0.06, -0.1, 0.7), (0.03, 0, 0.715), (0.06, 0.1, 0.7), (0.1, 0.12, 0.66)], 0.024, M['carbon'], 30,
        flat=0.6
    )
    grid(
        'Torso',
        [
            [
                (
                    0.1 + 0.17 * math.cos(a) * r, 0.205 * math.sin(a) * r, 0.655 - 0.1 * r ** 3 - 0.05 * r
                ) for a in np.linspace(0, 2 * np.pi, 48, endpoint=False)
            ] for r in np.linspace(0.01, 1.1, 14)
        ],
        M['suit'], closev=True
    )
    for s in (1, -1):
        tube('Strap', [(0.0, s * 0.075, 0.665), (0.12, s * 0.08, 0.655), (0.25, s * 0.06, 0.6)], 0.024, M['strap'], 20, flat=0.12)
        tube('Arm', [(0.16, s * 0.18, 0.6), (0.36, s * 0.2, 0.575), (0.53, s * 0.12, 0.64)], [0.055, 0.045, 0.034], M['suit'], 24)
        box('Glove', (0.555, s * 0.112, 0.655), (0.055, 0.045, 0.085), M['black'], 0.02)
    box('Wheel', (0.585, 0, 0.655), (0.03, 0.235, 0.105), M['carbon'], 0.013, (0, math.radians(-18), 0))
    box('WheelScreen', (0.566, 0, 0.668), (0.006, 0.1, 0.05), M['visor'], 0.003, (0, math.radians(-18), 0))
    c = []
    for a in np.linspace(math.radians(68), math.radians(292), 14):
        c.append((0.33 + 0.375 * math.cos(a), 0.196 * math.sin(a) * 1.02, 0.715 - 0.012 * math.cos(a)))
    tube('Headrest', c, 0.036, M['foam'], 70, 16, flat=1.25)
    tube(
        'Rim',
        [
            (
                0.37 + 0.418 * math.cos(a), 0.222 * math.sin(a) * (1 - 0.1 * math.cos(a)), 0.712 - 0.03 * max(0, math.cos(a))
            ) for a in np.linspace(0, 2 * np.pi, 26, endpoint=False)
        ],
        0.009, M['carbon'], 140, 12, closed=True
    )
    box('Headpad', (0.055, 0, 0.79), (0.05, 0.19, 0.12), M['foam'], 0.022, (0, math.radians(-12), 0))
    scr = []  # small wind deflector
    # halo
    for s in (1, -1):
        tube(
            'Halo',
            [
                (-0.23, s * 0.205, 0.69), (-0.12, s * 0.232, 0.775), (0.04, s * 0.246, 0.862), (0.27, s * 0.246, 0.918),
                (0.48, s * 0.2, 0.932), (0.62, s * 0.11, 0.93), (0.685, 0, 0.926)
            ],
            [0.03, 0.027, 0.026, 0.026, 0.027, 0.028], M['red'], 110, 28, flat=0.86
        )
    tube(
        'HaloPost', [(0.67, 0, 0.93), (0.735, 0, 0.895), (0.83, 0, 0.8), (0.915, 0, 0.705), (0.965, 0, 0.64)],
        [0.026, 0.024, 0.019, 0.019, 0.026], M['red'], 60, 28, flat=1.5
    )
    for s in (1, -1):
        foil(
            'HaloFin', [(s * 0.02, 0.735, 0.953, 0.075, 4), (s * 0.13, 0.68, 0.958, 0.07, 4), (s * 0.225, 0.52, 0.957, 0.065, 4)],
            M['carbon'], n=24
        )
    # T-camera, aerials, mirrors
    sheet(
        'TcamStalk', rpoly([(-0.1, 0.985, 0.005), (-0.115, 1.028, 0.005), (-0.185, 1.028, 0.005), (-0.2, 0.985, 0.005)]), 0.014,
        M['carbon'], at=0
    )
    box('Tcam', (-0.15, 0, 1.042), (0.135, 0.056, 0.04), M['white'], 0.014)
    cyl('TcamL', (-0.082, 0, 1.042), 0.012, 0.006, M['visor'], (1, 0, 0))
    for s in (1, -1):
        foil('TcamWing', [(s * 0.025, -0.1, 1.04, 0.085, 0), (s * 0.115, -0.115, 1.044, 0.06, 0)], M['carbon'], n=10)
    for x, z, r in ((1.62, 0.552, 0.0035), (1.52, 0.572, 0.003), (-0.62, 0.93, 0.004)):
        cyl('Aerial', (x, 0, z + 0.055), r, 0.11, M['black'], (-0.12, 0, 1), 12, 0)
    tube('Pitot', [(1.3, 0, 0.615), (1.3, 0, 0.7), (1.36, 0, 0.706)], 0.0045, M['metal'], 20, 10)
    for s in (1, -1):
        box('Mirror', (0.7, s * 0.545, 0.765), (0.085, 0.215, 0.066), M['red'], 0.026, (0, 0, s * math.radians(-7)))
        box('MirrorGlass', (0.66, s * 0.548, 0.765), (0.006, 0.185, 0.048), M['glass'], 0.003, (0, 0, s * math.radians(-7)))
        arm('MStay', (0.69, s * 0.46, 0.745), (0.8, s * 0.262, 0.64), 0.03, 0.008, M['carbon'])
        arm('MStay', (0.7, s * 0.6, 0.735), (0.52, s * 0.6, 0.625), 0.024, 0.007, M['carbon'])
        arm('AirStrut', (-0.02, s * 0.0, 0.725), (-0.02, s * 0.0, 0.945), 0.02, 0.008, M['carbon'])
        for i in range(3):
            sheet(
                'PodVane', rpoly([(0.585, 0.445, 0.004), (0.585, 0.592, 0.004), (0.42, 0.592, 0.004), (0.42, 0.445, 0.004)]), 0.004,
                M['gun'], at=s * (0.41 + 0.092 * i), bev=0.001
            )
        foil(
            'PodWing', [(s * 0.3, 0.75, 0.655, 0.1, 6), (s * 0.52, 0.735, 0.672, 0.095, 8), (s * 0.735, 0.7, 0.64, 0.08, 8)], M['carbon'],
            n=30
        )
        arm('PodWingStay', (0.7, s * 0.735, 0.64), (0.6, s * 0.715, 0.55), 0.05, 0.006, M['carbon'])


def wheel(M, x, yc, w, s, front):
    before = set(bpy.data.objects)
    R = 0.36
    h = w / 2
    c = [
        (0.231, -h * 0.79), (0.234, -h * 0.85), (0.246, -h * 0.915), (0.27, -h * 0.968), (0.298, -h * 0.985), (0.322, -h * 0.958),
        (0.339, -h * 0.9), (0.3505, -h * 0.82), (0.357, -h * 0.715)
    ]
    P = spline(c, 64)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    t = np.linspace(0, d[-1], 60)
    P = np.stack([np.interp(t, d, P[:, 0]), np.interp(t, d, P[:, 1])], 1)
    o = lathe('Wall', P, M['wall'], 240, uv=True)
    uv = o.data.uv_layers[0].data
    a = np.empty(len(uv) * 2, np.float32)
    uv.foreach_get('uv', a)
    a[0::2] = 1 - a[0::2]
    uv.foreach_set('uv', a)
    y = np.linspace(-h * 0.715, h * 0.715, 40)
    lathe('Tread', [(0.357 + 0.0035 * (1 - (q / (h * 0.715)) ** 4), q) for q in y], M['tread'], 240)
    lathe('WallIn', [(r, -q) for r, q in P[::-1]], M['tread'], 180)
    lathe(
        'Rim',
        [
            (0.216, -h * 0.775), (0.222, -h * 0.8), (0.231, -h * 0.812), (0.236, -h * 0.8), (0.236, -h * 0.785), (0.23, -h * 0.775),
            (0.227, -h * 0.7), (0.222, -h * 0.45), (0.214, -h * 0.1), (0.214, h * 0.6), (0.228, h * 0.8)
        ],
        M['gun'], 180
    )
    lathe('RimEdge', [(0.2175, -h * 0.783), (0.2225, -h * 0.803), (0.2305, -h * 0.8155), (0.2345, -h * 0.806)], M['machined'], 200)
    def spoke(a0, a1, m='gun'):
        pts = []
        q = np.linspace(0, 2 * np.pi, 20, endpoint=False)
        G = []
        for t in np.linspace(0, 1, 26):
            r = 0.04 + 0.182 * t
            a = a0 + (a1 - a0) * np.clip((t - 0.12) / 0.8, 0, 1) ** 1.2
            dep = -h * 0.8 + 0.04 * (1 - t) ** 1.4 - 0.004
            wd = 0.0125 - 0.005 * np.sin(np.pi * t) ** 0.8 + 0.006 * t ** 6
            tk = 0.011 + 0.01 * (1 - t)
            sy = np.sign(np.sin(q)) * abs(np.sin(q)) ** 0.55
            cx = np.sign(np.cos(q)) * abs(np.cos(q)) ** 0.55
            rd = np.array([np.cos(a), 0, np.sin(a)])
            tg = np.array([-np.sin(a), 0, np.cos(a)])
            G.append(rd * r + np.outer(cx * wd, tg) + np.outer(dep + tk + sy * tk, [0, 1, 0]))
        return grid('Spoke', np.array(G), M[m], closev=True, angle=60)
    k = 8
    for i in range(k):
        a = 2 * np.pi * i / k + 0.2
        spoke(a - 0.03, a - 0.2)
        spoke(a + 0.03, a + 0.2)
    hy = -h * 0.8 + 0.036
    cyl('Hub', (0, hy + 0.012, 0), 0.056, 0.04, M['gun'], (0, -1, 0), 60, 0.006, 0.05)
    cyl('NutBase', (0, hy - 0.012, 0), 0.036, 0.02, M['machined'], (0, -1, 0), 48, 0.002)
    cyl('Nut', (0, hy - 0.028, 0), 0.027, 0.03, M['redal'], (0, -1, 0), 6, 0.003)
    cyl('NutTip', (0, hy - 0.046, 0), 0.015, 0.012, M['machined'], (0, -1, 0), 32, 0.002)
    for i in range(k):
        a = 2 * np.pi * (i + 0.5) / k + 0.2
        cyl('Stud', (0.046 * math.cos(a), hy - 0.01, 0.046 * math.sin(a)), 0.0045, 0.008, M['machined'], (0, -1, 0), 12, 0.001)
    # brake: drilled carbon disc, caliper and drum
    dy = -h * 0.8 + 0.092
    b = []
    n = 150
    for r0, r1, y0, m in ((0.088, 0.168, dy - 0.016, 'disc'),):
        lathe('Disc', [(r0, y0), (r1, y0), (r1, y0 + 0.032), (r0, y0 + 0.032)], M['disc'], 180, close=True)
    for i in range(48):
        a = 2 * np.pi * i / 48
        for j, rr in enumerate((0.108, 0.128, 0.148)):
            a2 = a + j * 0.045
            cyl('Hole', (rr * math.cos(a2), dy - 0.0163, rr * math.sin(a2)), 0.0032, 0.0012, M['black'], (0, 1, 0), 10, 0)
    lathe('Bell', [(0.04, dy - 0.022), (0.086, dy - 0.018), (0.09, dy - 0.01)], M['gun'], 90)
    G = []
    q = np.linspace(0, 2 * np.pi, 24, endpoint=False)
    for t in np.linspace(math.radians(148), math.radians(216), 20):
        e = min(1, (t - math.radians(146)) / 0.1, (math.radians(218) - t) / 0.1) ** 0.5
        G.append(
            [
                (
                    (0.134 + 0.046 * e * np.sign(np.cos(p)) * abs(np.cos(p)) ** 0.5) * math.cos(t),
                    dy - 0.002 + 0.034 * e * np.sign(np.sin(p)) * abs(np.sin(p)) ** 0.5,
                    (0.134 + 0.046 * e * np.sign(np.cos(p)) * abs(np.cos(p)) ** 0.5) * math.sin(t)
                ) for p in q
            ]
        )
    cal = grid('Caliper', G, M['caliper'], closev=True)
    fixed = [cal]
    dr = lathe(
        'Drum', [(0.05, dy + 0.03), (0.196, dy + 0.03), (0.204, dy + 0.045), (0.204, h * 0.9), (0.12, h * 1.02), (0.03, h * 1.02)],
        M['carbon'], 120
    )
    fixed.append(dr)
    parts = [o for o in bpy.data.objects if o not in before]
    hub = bpy.data.objects.new(f"Hub_{('F' if front else 'R')}{('R' if s < 0 else 'L')}", None)
    coll('Car').objects.link(hub)
    hub.location = (x, s * yc, R - 0.004)
    hub.rotation_euler = (0, 0, math.pi if s > 0 else 0)
    if front:
        hub.rotation_euler[2] += math.radians(0)
    sp = bpy.data.objects.new('Spin', None)
    coll('Car').objects.link(sp)
    sp.parent = hub
    for o in parts:
        o.parent = hub if o in fixed else sp
    return hub


def running(M):
    for s in (1, -1):
        wheel(M, 1.75, 0.8, 0.305, s, True)
        wheel(M, -1.75, 0.765, 0.4, s, False)
        C = M['carbon']
        o = s * 0.665
        for a, b, w, t in [
            ((2.03, 0.13, 0.455), (1.79, 0.665, 0.505), 0.052, 0.014), ((1.36, 0.205, 0.555), (1.73, 0.665, 0.505), 0.052, 0.014),
            ((2.02, 0.125, 0.265), (1.8, 0.665, 0.205), 0.058, 0.015), ((1.34, 0.2, 0.265), (1.72, 0.665, 0.205), 0.058, 0.015),
            ((1.6, 0.185, 0.545), (1.77, 0.64, 0.235), 0.034, 0.016), ((1.94, 0.14, 0.375), (1.9, 0.655, 0.375), 0.04, 0.013),
            ((-1.36, 0.12, 0.455), (-1.72, 0.585, 0.505), 0.052, 0.014), ((-2.02, 0.085, 0.44), (-1.78, 0.585, 0.505), 0.052, 0.014),
            ((-1.32, 0.16, 0.235), (-1.71, 0.585, 0.205), 0.06, 0.016), ((-2.04, 0.1, 0.245), (-1.79, 0.585, 0.205), 0.06, 0.016),
            ((-1.98, 0.09, 0.35), (-1.9, 0.585, 0.345), 0.036, 0.012)
        ]:
            arm('Arm', (a[0], s * a[1], a[2]), (b[0], s * b[1], b[2]), w, t, C)
        cyl('Shaft', (-1.75, s * 0.35, 0.355), 0.02, 0.52, M['gun'], (0, 1, 0))
        # brake duct, and the curved winglets that arch over the front tyres
        for x, y, w in ((1.75, 0.632, 0.0), (-1.75, 0.548, 0.0)):
            sheet(
                'Duct',
                rpoly(
                    [
                        (x + 0.215, 0.215, 0.07), (x + 0.2, 0.5, 0.1), (x + 0.02, 0.585, 0.1), (x - 0.19, 0.5, 0.1), (x - 0.205, 0.2, 0.08),
                        (x, 0.135, 0.1)
                    ]
                ),
                0.016, C, at=s * y
            )
            box('DuctMouth', (x + 0.185, s * (y - 0.03), 0.37), (0.1, 0.055, 0.2), M['black'], 0.018)
            box('DuctLip', (x + 0.225, s * (y - 0.03), 0.37), (0.02, 0.064, 0.21), C, 0.008)
        G = []
        for a in np.linspace(math.radians(38), math.radians(128), 40):
            f = (a - math.radians(38)) / math.radians(90)
            wd = 0.062 * math.sin(math.pi * (0.12 + 0.8 * f)) ** 0.6
            r = 0.38 + 0.008 * f
            G.append([(1.75 + r * math.cos(a), s * (0.625 + wd * t), 0.36 + (r + 0.01 * t) * math.sin(a)) for t in np.linspace(0, 1, 8)])
        o = grid('Brow', G, C)
        m = o.modifiers.new('t', 'SOLIDIFY')
        m.thickness = 0.006
        arm('BrowStay', (1.74, s * 0.635, 0.56), (1.74, s * 0.64, 0.748), 0.045, 0.006, C)


def build(h=0.005):
    lib.CUR[0] = 'Car'
    M, root = materials()
    body(M, h)
    wings(M)
    floor(M)
    cockpit(M)
    running(M)
    for o in list(coll('Car').objects):
        if o.parent is None and o is not root:
            o.parent = root
    return (M, root)
