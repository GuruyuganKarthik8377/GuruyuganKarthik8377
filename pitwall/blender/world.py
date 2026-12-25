"""The circuit. x = along the track (the car drives toward +x), y = across it (grandstand side is +y), z = up. Metres."""
from lib import *
import lib, random
from mathutils import Matrix
HERO = dict(az=40, D=11.5, z=0.72, fov=17.4, ax=0.38, ay=0, az_=0.86, f=2.2)


def eye(az, D, z, ax, ay, az_, **k):
    r = math.radians(az)
    run = math.sqrt(max(0.01, D * D - (z - az_) ** 2))
    return Vector((ax + run * math.sin(r), ay - run * math.cos(r), z))


AZ = math.radians(HERO['az'])
CAM = eye(**HERO)
F = Vector((-math.sin(AZ), math.cos(AZ), 0))
R = Vector((math.cos(AZ), math.sin(AZ), 0))
# d metres into the closing view, l metres to its right
at = lambda d, l, z=0: Vector((CAM.x, CAM.y, 0)) + F * d + R * l + Vector((0, 0, z))


def flat(name, color, rough=0.8, **k):
    m = bpy.data.materials.get(name)
    if m:
        return m
    s = N(name)
    return s.p(color=(*color, 1), rough=rough, **k)


def glow(name, color, e):
    m = bpy.data.materials.get(name)
    if m:
        return m
    s = N(name)
    m = s.p(color=(0, 0, 0, 1), emit=(*color, 1), glow=e)
    m.cycles.emission_sampling = 'AUTO' if name.startswith('red') and name[3:].isdigit() else 'NONE'
    return m


def into(c):
    lib.CUR[0] = c
    coll(c)


def rbox(c, size, m, ang=AZ):
    o = box('b', c, size, m, 0)
    o.rotation_euler = (0, 0, ang)
    return o


rnd = random.Random(5)

# beyond the start line (x=SEAM) every texture and object repeats every LOOP metres
LOOP = 72.0
SEAM = 10.0


def around(s, P):
    """noise coordinates: plain before the start line, wrapped round a cylinder after it. returns f(sx,sy) -> vector"""
    X, Y, Z = s.n('SeparateXYZ', {'Vector': P}).outputs
    r = LOOP / (2 * math.pi)
    th = s.math('MULTIPLY', X, 1 / r)
    far = s.math('GREATER_THAN', X, SEAM)
    Q = s.n(
        'CombineXYZ', {'X': s.math('MULTIPLY', s.math('COSINE', th), r), 'Y': s.math('MULTIPLY', s.math('SINE', th), r), 'Z': Y}
    ).outputs[0]
    def f(sx=1.0, sy=1.0):
        a = P if sx == sy == 1 else s.n('Mapping', {'Vector': P, 'Scale': (sx, sy, 1)}).outputs[0]
        b = Q if sx == sy == 1 else s.n('Mapping', {'Vector': Q, 'Scale': (sx, sx, sy)}).outputs[0]
        return s.mix(far, a, b)
    return (f, far)


# ground
def asphalt():
    s = N('asphalt')
    P = s.pos()
    X, Y, _ = s.n('SeparateXYZ', {'Vector': P}).outputs
    V, past = around(s, P)
    W1 = V()
    stone = s.n('TexVoronoi', {'Vector': P, 'Scale': 105}, feature='F1')
    st2 = s.n('TexVoronoi', {'Vector': P, 'Scale': 240})
    tone = s.n('SeparateColor', {'Color': stone.outputs['Color']}).outputs[0]
    base = s.ramp(tone, [(0, (0.02, 0.02, 0.022)), (0.55, (0.04, 0.039, 0.041)), (0.86, (0.078, 0.075, 0.073)), (1, (0.15, 0.145, 0.14))])
    base = s.mix(1, base, s.ramp(s.noise(0.35, 6, 0.6, W1), [(0.3, 0.62), (0.7, 1.2)]), 'MULTIPLY')
    streak = s.noise(2.2, 7, 0.65, V(0.05, 2.6))
    band = lambda c, w, a: s.math(
        'MULTIPLY', s.math('EXPONENT', s.math('MULTIPLY', s.math('POWER', s.math('DIVIDE', s.math('SUBTRACT', Y, c), w), 2), -1)), a
    )
    rub = s.math(
        'ADD', s.math('ADD', band(-0.82, 0.26, 0.95), band(0.82, 0.26, 0.95)),
        s.math('ADD', s.math('ADD', band(3.4, 0.26, 0.8), band(5.0, 0.26, 0.8)), s.math('ADD', band(4.2, 1.7, 0.45), band(0, 1.9, 0.3))),
        clamp=True
    )
    rub = s.math('MULTIPLY', rub, s.n('MapRange', {'Value': streak, 'From Min': 0.3, 'From Max': 0.62, 'To Min': 0.15}), clamp=True)
    base = s.mix(s.math('MULTIPLY', rub, 0.8), base, (0.0075, 0.0075, 0.0082, 1))
    # painted edge lines and staggered grid slots, worn by traffic
    stripe = lambda v, c, hw: s.math('LESS_THAN', s.math('ABSOLUTE', s.math('SUBTRACT', v, c)), hw)
    AND = lambda a, b: s.math('MULTIPLY', a, b)
    MAX = lambda a, b: s.math('MAXIMUM', a, b)
    wrap = lambda c: s.math(
        'MULTIPLY', s.math('SUBTRACT', s.math('FRACT', s.math('ADD', s.math('DIVIDE', s.math('SUBTRACT', X, c), 16), 0.5)), 0.5), 16
    )
    slot = None
    for x0, y0 in ((0, 0), (-8, 4.2)):
        q = AND(stripe(wrap(x0 + 3.42), 0, 0.075), stripe(Y, y0, 1.32))
        for k in (1, -1):
            q = MAX(q, AND(stripe(wrap(x0 + 2.95), 0, 0.47), stripe(Y, y0 + k * 1.255, 0.065)))
        slot = q if slot is None else MAX(slot, q)
    # grid slots, then the start line
    slot = AND(slot, AND(s.math('LESS_THAN', X, 4.2), s.math('GREATER_THAN', X, -172)))
    slot = MAX(slot, stripe(X, SEAM + 0.25, 0.3))
    line = MAX(MAX(stripe(Y, -3.45, 0.1), stripe(Y, 7.8, 0.1)), slot)
    wear = s.math('ADD', s.math('MULTIPLY', s.noise(5, 9, 0.72, W1), 0.6), s.math('MULTIPLY', tone, 0.35))
    keep = s.n('MapRange', {'Value': wear, 'From Min': 0.62, 'From Max': 0.5, 'To Min': 0.12})
    base = s.mix(AND(line, keep), base, s.mix(rub, (0.6, 0.58, 0.55, 1), (0.16, 0.155, 0.15, 1)))
    cr = s.n(
        'TexVoronoi',
        {
            'Vector': s.n(
                'VectorMath',
                {0: V(0.16, 0.3), 1: s.n('VectorMath', {0: s.noise(1.1, 5, 0.6, W1).outputs[1], 1: (0.22, 0.22, 0)}, operation='MULTIPLY')},
                operation='ADD'
            ),
            'Scale': 1
        },
        feature='DISTANCE_TO_EDGE'
    )
    base = s.mix(s.math('MULTIPLY', s.math('LESS_THAN', cr.outputs[0], 0.0045), 0.85), base, (0.006, 0.006, 0.007, 1))
    # damp patches; down the road they stretch into drying lines, which blur into streaks at speed
    dampf = lambda V, a, b: s.math(
        'ADD', s.math('MULTIPLY', s.noise(a, 7, 0.58, V, distortion=0.4), 0.8), s.math('MULTIPLY', s.noise(b, 6, 0.6, V), 0.2)
    )
    far = past
    d1 = dampf(P, 0.42, 3.4)
    d2 = dampf(V(0.045, 1.15), 1.0, 5.0)
    dv = s.math('ADD', s.math('MULTIPLY', d1, s.math('SUBTRACT', 1, far)), s.math('MULTIPLY', d2, far))
    damp = s.n('MapRange', {'Value': dv, 'From Min': 0.445, 'From Max': 0.555})
    base = s.mix(damp, base, s.mix(1, base, (0.42, 0.42, 0.44, 1), 'MULTIPLY'))
    rough = s.math(
        'MAXIMUM', s.math('SUBTRACT', s.math('ADD', 0.6, s.math('MULTIPLY', tone, 0.25)), s.math('MULTIPLY', damp, 0.47)),
        s.math('ADD', 0.07, s.math('MULTIPLY', past, 0.33))
    )
    hh = s.math('ADD', s.math('SUBTRACT', 1, stone.outputs['Distance']), s.math('MULTIPLY', st2.outputs['Distance'], -0.35))
    amp = s.math('SUBTRACT', 1, s.math('MULTIPLY', damp, 0.8))
    b = s.n('Bump', {'Height': hh, 'Strength': s.math('MULTIPLY', amp, 0.75), 'Distance': 0.0045})
    s.p(color=base, rough=rough, normal=s.bump(s.noise(1.6, 5, 0.55, W1), 0.25, 0.02, b), spec=0.5)
    obj('Asphalt', [(-460, -3.72, 0), (460, -3.72, 0), (460, 8.05, 0), (-460, 8.05, 0)], [(0, 1, 2, 3)], s.m, False)


def marbles():
    b = bmesh.new()
    for i in range(1500):
        x = rnd.uniform(-9, 7)
        y = rnd.choice([rnd.gauss(-2.75, 0.45), rnd.gauss(2.2, 0.7), rnd.uniform(-3.6, 4)])
        r = rnd.choice([0.0025, 0.0035, 0.0045, 0.007]) * rnd.uniform(0.6, 1.3)
        bmesh.ops.create_icosphere(
            b, subdivisions=1, radius=r,
            matrix=Matrix.Translation((x, y, r * 0.4)) @ Matrix.Rotation(rnd.uniform(0, 6), 4, 'Z') @ Matrix.Diagonal((rnd.uniform(1, 3), 1, 0.6, 1))
        )
    me = bpy.data.meshes.new('Marbles')
    b.to_mesh(me)
    b.free()
    me.materials.append(flat('marble', (0.012, 0.012, 0.013), 0.85))
    coll('Track').objects.link(bpy.data.objects.new('Marbles', me))


KERBS = [(-3.72, -4.85, -30, 15, 0.02), (-3.72, -4.85, -460, -30, 1.0), (8.05, 9.2, -110, 15, 0.04), (8.05, 9.2, -460, -110, 1.0), (8.05, 9.2, 126, 460, 1.0)]


def kerbs(spans=KERBS):
    """spans: inner edge, outer edge, from, to, step along the track. A step under 0.1 m shows the ribs"""
    s = N('kerb')
    P = s.pos()
    X, Y, Z = s.n('SeparateXYZ', {'Vector': P}).outputs
    blk = s.math('GREATER_THAN', s.math('FRACT', s.math('DIVIDE', s.math('ADD', X, 600.9), 3.0)), 0.5)
    V, _f = around(s, P)
    w = s.noise(4, 9, 0.7, V())
    sc = s.noise(3, 7, 0.65, V(0.12, 2.4))
    c = s.mix(blk, (0.36, 0.0055, 0.01, 1), (0.56, 0.54, 0.5, 1))
    c = s.mix(s.n('MapRange', {'Value': w, 'From Min': 0.5, 'From Max': 0.7, 'To Max': 0.85}), c, (0.095, 0.088, 0.082, 1))
    c = s.mix(s.n('MapRange', {'Value': sc, 'From Min': 0.44, 'From Max': 0.64, 'To Max': 0.85}), c, (0.013, 0.012, 0.012, 1))
    s.p(color=c, rough=0.45, normal=s.bump(s.noise(110, 4, 0.6, P), 0.3, 0.0014), coat=0.2, coatr=0.25)
    def kerb(y0, y1, x0, x1, dx):
        xs = np.arange(x0, x1, dx)
        t = np.linspace(0, 1, 13)
        up = np.array([0, 0.012, 0.022, 0.032, 0.04, 0.047, 0.053, 0.058, 0.06, 0.06, 0.056, 0.04, 0.0])
        G = np.zeros((len(xs), 13, 3))
        rib = np.clip(np.sin(xs * 2 * np.pi / 0.2) * 2.2, -1, 1) * 0.5 + 0.5 if dx < 0.1 else xs * 0 + 0.6
        G[..., 0] = xs[:, None]
        G[..., 1] = y0 + (y1 - y0) * t
        G[..., 2] = 0.004 + up * (0.62 + 0.38 * rib[:, None])
        grid('Kerb', G, s.m, angle=50)
    for q in spans:
        kerb(*q)


def verges():
    s = N('runoff')
    P = s.pos()
    V, _f = around(s, P)
    Y = s.n('SeparateXYZ', {'Vector': P}).outputs[1]
    g = s.n('TexVoronoi', {'Vector': P, 'Scale': 120})
    t = s.n('SeparateColor', {'Color': g.outputs['Color']}).outputs[0]
    ST = lambda c, hw: s.math('LESS_THAN', s.math('ABSOLUTE', s.math('SUBTRACT', Y, c)), hw)
    tar = s.ramp(
        s.math('ADD', s.math('MULTIPLY', s.noise(1.0, 7, 0.65, V(0.05, 3.2)), 0.75), s.math('MULTIPLY', t, 0.25)),
        [(0.3, (0.012, 0.012, 0.013)), (0.52, (0.03, 0.029, 0.03)), (0.74, (0.075, 0.072, 0.07))]
    )
    scuff = s.n(
        'MapRange',
        {
            'Value': s.math(
                'ADD', s.math('MULTIPLY', s.noise(1.0, 8, 0.7, V(0.045, 4.5)), 0.75), s.math('MULTIPLY', s.noise(3, 8, 0.7, V()), 0.25)
            ),
            'From Min': 0.42, 'From Max': 0.6, 'To Min': 0.95, 'To Max': 0.12
        }
    )
    c = s.mix(s.math('MULTIPLY', s.math('MAXIMUM', ST(-5.02, 0.62), ST(10.2, 0.6)), scuff), tar, (0.13, 0.0035, 0.0065, 1))
    c = s.mix(s.math('MULTIPLY', s.math('MAXIMUM', ST(-4.34, 0.045), ST(-5.7, 0.045)), scuff), c, (0.42, 0.4, 0.38, 1))
    dampr = s.n('MapRange', {'Value': s.noise(1.0, 6, 0.6, V(0.04, 1.4)), 'From Min': 0.45, 'From Max': 0.58, 'To Min': 0.7, 'To Max': 0.3})
    s.p(color=c, rough=dampr, normal=s.bump(g.outputs['Distance'], 0.6, 0.004))
    obj('Runoff', [(-460, -3.72, -0.002), (460, -3.72, -0.002), (460, -12.5, -0.002), (-460, -12.5, -0.002)], [(0, 1, 2, 3)], s.m, False)
    obj('Runoff2', [(-460, 8.05, -0.002), (460, 8.05, -0.002), (460, 12.2, -0.002), (-460, 12.2, -0.002)], [(0, 1, 2, 3)], s.m, False)
    s = N('pitlane')
    P = s.pos()
    s.p(
        color=s.ramp(s.noise(30, 8, 0.7, P), [(0.3, (0.03, 0.03, 0.032)), (0.7, (0.06, 0.058, 0.058))]),
        rough=s.n('MapRange', {'Value': s.noise(0.3, 6, 0.6, P), 'From Min': 0.45, 'From Max': 0.6, 'To Min': 0.18, 'To Max': 0.7}),
        normal=s.bump(s.noise(90, 4, 0.7, P), 0.4, 0.004)
    )
    obj('Pitlane', [(-460, -12.5, -0.004), (460, -12.5, -0.004), (460, -60, -0.004), (-460, -60, -0.004)], [(0, 1, 2, 3)], s.m, False)
    s = N('grass')
    P = s.pos()
    V, _f = around(s, P)
    c = s.ramp(
        s.math('ADD', s.math('MULTIPLY', s.noise(0.08, 6, 0.6, V()), 0.5), s.math('MULTIPLY', s.noise(7, 8, 0.7, V()), 0.5)),
        [(0.3, (0.01, 0.013, 0.007)), (0.7, (0.04, 0.044, 0.022))]
    )
    s.p(color=c, rough=0.95, normal=s.bump(s.noise(22, 8, 0.75, P), 1, 0.05))
    V = []
    nx, ny = (180, 90)
    for j in range(ny + 1):
        for i in range(nx + 1):
            x = -900 + i * 1500 / nx
            y = 12.2 + 560 * (j / ny) ** 1.8
            V.append(
                (
                    x, y,
                    -0.01 + max(0, y - 150) * 0.006
                    + 1.2 * math.sin(x * 2 * math.pi / LOOP / 2 * (1 if x < SEAM else 2)) * math.sin(y * 0.017) * min(1, max(0, y - 60) / 80)
                )
            )
    obj(
        'Grass', V,
        [
            (
                j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i
            ) for j in range(ny) for i in range(nx)
        ],
        s.m
    )
    obj('Grass2', [(-2500, -900, -0.35), (-455, -900, -0.35), (-455, 900, -0.35), (-2500, 900, -0.35)], [(0, 1, 2, 3)], s.m, False)
    obj('Grass3', [(-460, -60, -0.05), (460, -60, -0.05), (460, -600, -0.05), (-460, -600, -0.05)], [(0, 1, 2, 3)], s.m, False)


# barrier, project boards, fence
def boards_mat(glow_=0.1):
    m = bpy.data.materials.get('boards')
    if m:
        return m
    s = N('boards')
    i = s.img('boards.png', s.n('TexCoord').outputs['UV'], ext='REPEAT')
    d = s.noise(6, 8, 0.7, s.pos())
    return s.p(
        color=s.mix(s.n('MapRange', {'Value': d, 'From Min': 0.5, 'From Max': 0.8, 'To Max': 0.4}), i, (0.05, 0.045, 0.04, 1)), rough=0.4,
        emit=i, glow=glow_
    )


def barrier(pts, n, u_at=None, z=(0.22, 1.24), each=4.0, fence=None, flip=False):
    """u_at: (x, name index) puts the middle of that name at that x"""
    p = spline(pts, n)
    L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    span = each * 8
    off = 0
    if u_at:
        off = np.interp(u_at[0], p[:, 0], L) - (u_at[1] + 0.5) * each
    V = []
    U = []
    for q, l in zip(p, L):
        for h, v in ((z[0], 0), (z[1], 1)):
            V.append((*q, h))
            U.append(((l - off) / span * (-1 if flip else 1), v))
    obj('Boards', V, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(len(p) - 1)], boards_mat(), False, uv=np.array(U), fix=False)
    dark = flat('darksteel', (0.03, 0.03, 0.033), 0.5, metal=0.6)
    redm = flat('redrail', (0.45, 0.006, 0.012), 0.4)
    st = max(1, n // 160)
    tube('Rail', [(*q, z[1] + 0.05) for q in p[::st]], 0.045, redm, min(500, n), 8)
    tube('Rail', [(*q, z[0] * 0.5) for q in p[::st]], z[0] * 0.55, flat('concrete', (0.22, 0.215, 0.205), 0.85), min(500, n), 8)
    if fence:
        gun = flat('steel', (0.3, 0.3, 0.31), 0.38, metal=0.9)
        for l in np.arange(2, L[-1], 4.0):
            x, y = (np.interp(l, L, p[:, 0]), np.interp(l, L, p[:, 1]))
            if fence[0] < x < fence[1]:
                cyl('Post', (x, y + 0.38, 1.7), 0.045, 3.4, gun, (0, 0, 1), 10, 0)
        for h in (2.0, 2.7, 3.35):
            tube('Wire', [(q[0], q[1] + 0.38, h) for q in p[::st] if fence[0] < q[0] < fence[1]], 0.012, gun, min(400, n), 6)


# crowd
def people():
    cols = [
        ((0.4, 0.01, 0.016), 4), ((0.24, 0.006, 0.012), 3), ((0.55, 0.035, 0.03), 1), ((0.42, 0.4, 0.37), 2), ((0.2, 0.19, 0.18), 2),
        ((0.018, 0.018, 0.022), 4), ((0.045, 0.05, 0.075), 2), ((0.09, 0.065, 0.045), 1), ((0.28, 0.2, 0.06), 1)
    ]
    skin = [flat('skin%d' % i, c, 0.6) for i, c in enumerate([(0.34, 0.19, 0.12), (0.2, 0.1, 0.055), (0.09, 0.045, 0.027)])]
    hair = flat('hair', (0.012, 0.01, 0.009), 0.7)
    out = []
    T, D_, Ro = (Matrix.Translation, Matrix.Diagonal, Matrix.Rotation)
    k = 0
    for c, wt in cols:
        for v in range(2):
            b = bmesh.new()
            bmesh.ops.create_uvsphere(b, u_segments=12, v_segments=8, radius=1, matrix=T((0, 0, 0.32)) @ D_((0.195, 0.125, 0.33, 1)))
            bmesh.ops.create_uvsphere(b, u_segments=10, v_segments=6, radius=1, matrix=T((0, -0.12, 0.05)) @ D_((0.17, 0.24, 0.1, 1)))
            up = k % 7 == 0
            for q in (1, -1):
                bmesh.ops.create_uvsphere(
                    b, u_segments=8, v_segments=6, radius=1,
                    matrix=T((
                        q * 0.21, -0.04, 0.7 if up and (q > 0 or k % 2) else 0.34
                    )) @ Ro(q * (0.3 if up else -0.1), 4, 'Y') @ D_((0.045, 0.055, 0.27, 1))
                )
            n = len(b.faces)
            bmesh.ops.create_uvsphere(b, u_segments=12, v_segments=8, radius=0.1, matrix=T((0, -0.01, 0.77)) @ D_((0.9, 1, 1.12, 1)))
            m = len(b.faces)
            bmesh.ops.create_uvsphere(b, u_segments=10, v_segments=6, radius=0.106, matrix=T((0, 0.018, 0.795)) @ D_((0.94, 1, 1.0, 1)))
            b.faces.ensure_lookup_table()
            for i, f in enumerate(b.faces):
                if i >= m:
                    f.material_index = 2
                elif i >= n:
                    f.material_index = 1
            me = bpy.data.meshes.new('person')
            b.to_mesh(me)
            b.free()
            me.materials.append(flat('shirt%d%d' % (cols.index((c, wt)), v), tuple((x * (1, 0.72)[v] for x in c)), 0.85))
            me.materials.append(skin[k % 3])
            me.materials.append(hair if k % 4 else flat('cap', (0.36, 0.008, 0.014), 0.7))
            me.shade_smooth()
            out += [me] * wt
            k += 1
    return out


def stand():
    """the grandstand in the closing view"""
    d0, l0, l1 = (122, 6.5, 62)
    rows_ = 15
    th = 0.52
    mid = (l0 + l1) / 2
    W = l1 - l0
    conc = flat('concrete', (0.22, 0.215, 0.205), 0.85)
    redm = flat('redrail', (0.45, 0.006, 0.012), 0.4)
    dark = flat('darksteel', (0.03, 0.03, 0.033), 0.5, metal=0.6)
    gun = flat('steel', (0.3, 0.3, 0.31), 0.38, metal=0.9)
    roofl = glow('strip', (1, 0.9, 0.8), 7)
    redl = glow('redstrip', (1, 0.02, 0.03), 3)
    white = flat('wht', (0.6, 0.58, 0.55), 0.5)
    rbox(at(d0 - 0.8, mid, 1.1), (W, 0.3, 2.2), redm)
    rbox(at(d0 - 0.97, mid, 2.12), (W, 0.06, 0.16), white)
    for r in range(rows_):
        rbox(at(d0 + r * 0.95 + 0.4, mid, 1.0 + r * th / 2), (W, 0.95, 2.0 + r * th), flat('tread_', (0.1, 0.098, 0.095), 0.9))
    P = people()
    for r in range(rows_):
        l = l0 + 0.4
        while l < l1 - 0.3:
            l += rnd.uniform(0.42, 0.6)
            if abs((l - l0) % 13.9 - 6.9) < 0.6 or rnd.random() < 0.05:
                continue
            o = bpy.data.objects.new('p', rnd.choice(P))
            o.location = at(d0 + r * 0.95 + rnd.uniform(-0.12, 0.12), l, 2.0 + r * th - (0.02 if rnd.random() < 0.35 else 0.26))
            o.rotation_euler = (rnd.uniform(-0.06, 0.06), rnd.uniform(-0.06, 0.06), AZ + rnd.uniform(-0.5, 0.5))
            k = rnd.uniform(0.9, 1.1)
            o.scale = (k, k, k * rnd.uniform(0.94, 1.05))
            coll('Track').objects.link(o)
    rbox(at(d0 + 15.5, mid, 6.5), (W, 0.4, 13), dark)
    rbox(at(d0 + 4.5, mid, 12.2), (W + 3, 24, 0.35), dark)
    rbox(at(d0 - 7.6, mid, 12.1), (W + 3, 0.35, 0.75), redm)
    rbox(at(d0 - 7.85, mid, 11.62), (W + 2, 0.1, 0.1), redl)
    for k in range(9):
        rbox(at(d0 + 1.5, l0 + 3 + k * (W - 6) / 8, 11.9), (4.2, 0.35, 0.1), roofl)
    for k in range(6):
        rbox(at(d0 - 1.5, l0 + 0.5 + k * (W - 1) / 5, 6), (0.26, 0.26, 12), gun)
    for k in range(4):
        l = bpy.data.lights.new('stand', 'AREA')
        l.shape = 'RECTANGLE'
        l.size = W / 4
        l.size_y = 3
        l.energy = 2300
        l.color = (1, 0.9, 0.8)
        o = bpy.data.objects.new('stand', l)
        o.location = at(d0 - 3.5, l0 + W * (k + 0.5) / 4, 11.4)
        o.rotation_euler = (at(d0 + 7, l0 + W * (k + 0.5) / 4, 4) - o.location).to_track_quat('-Z', 'Y').to_euler()
        o.visible_camera = False
        coll('Track').objects.link(o)


def crowd_mat():
    """far-away crowd as a pattern of heads and shirts; only used where it is small and out of focus"""
    m = bpy.data.materials.get('crowd')
    if m:
        return m
    s = N('crowd')
    uv = s.n('TexCoord').outputs['UV']
    v = s.n('TexVoronoi', {'Vector': uv, 'Scale': 1.0}, feature='F1')
    t = s.n('SeparateColor', {'Color': v.outputs['Color']}).outputs
    c = s.ramp(
        t[0],
        [
            (0, (0.3, 0.008, 0.013)), (0.3, (0.16, 0.005, 0.01)), (0.42, (0.02, 0.02, 0.024)), (0.62, (0.34, 0.32, 0.3)),
            (0.74, (0.05, 0.055, 0.08)), (0.84, (0.24, 0.14, 0.09)), (0.95, (0.45, 0.02, 0.02))
        ]
    )
    next((n for n in s.t.nodes if n.type == 'VALTORGB')).color_ramp.interpolation = 'CONSTANT'
    c = s.mix(s.n('MapRange', {'Value': v.outputs['Distance'], 'From Min': 0.3, 'From Max': 0.62}), c, (0.006, 0.006, 0.007, 1))
    return s.p(color=c, rough=0.85, emit=c, glow=0.16)


def tribune(x0, x1, y, rise=7.0, deep=13, base=2.2, roof=10.5, lit=True):
    """a long stand beside the straight, parallel to the track"""
    redm = flat('redrail', (0.45, 0.006, 0.012), 0.4)
    dark = flat('darksteel', (0.03, 0.03, 0.033), 0.5, metal=0.6)
    m = (x0 + x1) / 2
    W = x1 - x0
    gun = flat('steel', (0.3, 0.3, 0.31), 0.38, metal=0.9)
    obj(
        'Crowd', [(x0, y, base), (x1, y, base), (x1, y + deep, base + rise), (x0, y + deep, base + rise)], [(0, 1, 2, 3)], crowd_mat(),
        False, uv=np.array([(0, 0), (W * 1.9, 0), (W * 1.9, deep / 0.85), (0, deep / 0.85)]), fix=False
    )
    box('TW', (m, y - 0.2, base / 2), (W, 0.3, base), redm, 0)
    box('TB', (m, y + deep + 0.4, roof / 2), (W, 0.3, roof), dark, 0)
    box('TR', (m, y + deep * 0.42, roof + 0.2), (W + 2, deep * 1.25, 0.35), dark, 0)
    box('TF', (m, y - deep * 0.22, roof + 0.1), (W + 2, 0.3, 0.8), redm, 0)
    box('TN', (m, y - deep * 0.22 - 0.2, roof - 0.42), (W + 1, 0.1, 0.12), glow('redstrip', (1, 0.02, 0.03), 3), 0)
    for x in np.arange(x0 + 3, x1 - 2, 7.0):
        box('TL', (x, y + 1.0, roof - 0.05), (4.0, 0.35, 0.1), glow('strip', (1, 0.9, 0.8), 7), 0)
    for x in np.arange(x0, x1 + 0.1, 14.0):
        box('TP', (x, y - 0.6, roof / 2), (0.25, 0.25, roof), gun, 0)
    if lit:
        for x in np.arange(x0 + 20, x1, 40):
            l = bpy.data.lights.new('trib', 'AREA')
            l.shape = 'RECTANGLE'
            l.size = 38
            l.size_y = 2
            l.energy = 2600
            l.color = (1, 0.9, 0.8)
            o = bpy.data.objects.new('trib', l)
            o.location = (x, y - 1, roof - 0.5)
            o.rotation_euler = (Vector((x, y + deep * 0.6, base + rise * 0.5)) - o.location).to_track_quat('-Z', 'Y').to_euler()
            o.visible_camera = False
            coll(lib.CUR[0]).objects.link(o)


# floodlights: real lamps shining through haze
ML = 0.012


def spot(loc, to, e, ang, blend=0.35, size=0.25, col=(1, 0.93, 0.85)):
    l = bpy.data.lights.new('spot', 'SPOT')
    l.energy = e
    l.spot_size = math.radians(ang)
    l.spot_blend = blend
    l.shadow_soft_size = size
    l.color = col
    o = bpy.data.objects.new('spot', l)
    o.location = loc
    o.rotation_euler = (Vector(to) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    coll(lib.CUR[0]).objects.link(o)
    return o


def mast(p, h, face, aim, e, n=(4, 2), ang=30, g=1.0, beams=(), be=9.0, lampe=45):
    """p: foot. face: direction the lamps look (unit, horizontal). beams: points that narrow shafts are aimed at."""
    p = Vector(p)
    face = Vector(face).normalized()
    r = Vector((-face.y, face.x, 0))
    a = math.atan2(r.y, r.x)
    dark = flat('darksteel', (0.03, 0.03, 0.033), 0.5, metal=0.6)
    lamp = glow('lamp', (1, 0.94, 0.86), lampe)
    cyl('Mast', (p.x, p.y, h / 2), 0.22, h, dark, (0, 0, 1), 14, 0, 0.13)
    rbox(p - face * 0.2 + Vector((0, 0, h + 0.35 * n[1] * g)), (n[0] * 0.95 * g + 0.3, 0.2, n[1] * 0.9 * g), dark, a)
    for i in range(n[0]):
        for j in range(n[1]):
            cyl(
                'Lamp', p + r * ((i - (n[0] - 1) / 2) * 0.95 * g) + face * 0.05 + Vector((0, 0, h + 0.35 + j * 0.8 * g)), 0.3 * g, 0.06,
                lamp, tuple(face), 18, 0
            )
    if e:
        spot(p + face * 0.6 + Vector((0, 0, h + 0.6)), aim, e * ML, ang)
    for k, b in enumerate(beams):
        spot(
            p + face * 0.6 + r * ((k - (len(beams) - 1) / 2) * 0.9) + Vector((0, 0, h + 0.8)), b, (e or 2000000.0) * ML * be,
            rnd.uniform(3.5, 6), 0.35, 0.1
        )


def hero_masts():
    """the three floodlights in the closing view"""
    def hm(d, l, h, aim, e, n, ang, g, bm, fan=9):
        mast(at(d, l), h, -F, aim, e, n, ang, g, [at(d * 0.42 + k * 5, l * 0.42 + (k - 2) * fan, 1.0) for k in range(5)], 9.0 * bm)
    hm(225, -50, 11.0, at(30, 2, 0), 3400000.0, (4, 2), 30, 1.45, 2.6, 13)
    hm(295, -10, 14.4, at(60, -3, 0), 4200000.0, (4, 2), 30, 1.8, 2.2, 15)
    hm(118, 3.4, 10.4, at(14, -2, 0), 1500000.0, (3, 2), 26, 1.0, 3.4, 11)


def trees(lo=300, hi=430, n=900, arc=(-0.42, 0.42), name='t'):
    tm = flat('leaf', (0.01, 0.012, 0.008), 0.95)
    ms = []
    for k in range(5):
        b = bmesh.new()
        r2 = random.Random(k)
        for _ in range(9):
            bmesh.ops.create_icosphere(
                b, subdivisions=3, radius=r2.uniform(0.9, 1.7),
                matrix=Matrix.Translation((r2.gauss(0, 1.2), r2.gauss(0, 1.2), r2.uniform(1.4, 4.2)))
            )
        for v in b.verts:
            v.co += v.normal * (0.35 * math.sin(v.co.x * 5 + k) * math.sin(v.co.y * 6) * math.sin(v.co.z * 5) + r2.uniform(-0.1, 0.16))
        me = bpy.data.meshes.new('tree')
        b.to_mesh(me)
        b.free()
        me.materials.append(tm)
        ms.append(me)
    for i in range(n):
        d = rnd.uniform(lo, hi)
        p = at(d, rnd.uniform(*arc) * d)
        o = bpy.data.objects.new(name, rnd.choice(ms))
        k = rnd.uniform(0.8, 1.45)
        o.location = (p.x, p.y, max(0, p.y - 150) * 0.006 - 2.6)
        o.scale = (k * 1.5, k * 1.5, k * rnd.uniform(0.7, 1.05))
        o.rotation_euler = (0, 0, rnd.uniform(0, 6))
        coll(lib.CUR[0]).objects.link(o)
    return ms


def straight():
    """what the camera sees behind the car while it is in front: pit wall and garages on one side, stands and boards on the other"""
    into('Straight')
    conc = flat('concrete', (0.22, 0.215, 0.205), 0.85)
    dark = flat('darksteel', (0.03, 0.03, 0.033), 0.5, metal=0.6)
    redm = flat('redrail', (0.45, 0.006, 0.012), 0.4)
    white = flat('wht', (0.6, 0.58, 0.55), 0.5)
    gun = flat('steel', (0.3, 0.3, 0.31), 0.38, metal=0.9)
    glass = flat('glazing', (0.012, 0.013, 0.016), 0.08, metal=0.2)
    barrier([(-420, -12.5), (-200, -12.5), (-9, -12.5)], 300, (-22, 7), flip=False)
    # pit wall perches with screens
    for i, x in enumerate(np.arange(-20, -300, -13.0)):
        box('Perch', (x, -13.6, 2.0), (4.2, 1.3, 0.12), dark, 0.02)
        box('PerchR', (x, -13.6, 3.5), (4.8, 1.9, 0.14), redm if i % 3 else white, 0.03)
        for k in (-2, 2):
            box('PerchP', (x + k, -13.9, 1.8), (0.09, 0.09, 3.5), gun, 0)
        box('Screens', (x, -13.15, 2.55), (3.4, 0.06, 0.55), glow('screen', (0.55, 0.75, 1), 1.1), 0)
    W = 300
    x1 = -14
    m = x1 - W / 2
    y = -25
    box('PitTop', (m, y - 6, 8.8), (W, 12, 0.5), dark, 0)
    box('PitFascia', (m, y + 0.7, 5.35), (W, 0.4, 1.1), redm, 0)
    box('PitGlass', (m, y - 0.2, 7.2), (W, 0.2, 2.7), glass, 0)
    box('PitRoofLine', (m, y + 1.2, 8.95), (W, 0.15, 0.12), glow('redstrip', (1, 0.02, 0.03), 3), 0)
    box('PitBack', (m, y - 9, 4), (W, 0.3, 8), dark, 0)
    box('PitSlab', (m, y - 4, 4.85), (W, 8, 0.3), dark, 0)
    for i, x in enumerate(np.arange(x1 - 4, x1 - W, -8.0)):
        box('GDiv', (x - 4, y - 3.5, 2.4), (0.7, 7.5, 4.8), flat('white2', (0.42, 0.41, 0.39), 0.6), 0)
        box(
            'GBack', (x, y - 7.2, 2.4), (7.3, 0.2, 4.8),
            flat('gback%d' % (i % 3), [(0.3, 0.01, 0.016), (0.25, 0.24, 0.23), (0.03, 0.03, 0.035)][i % 3], 0.5), 0
        )
        box('GLight', (x, y - 3.2, 4.55), (6.4, 0.5, 0.08), glow('garage', (1, 0.95, 0.88), 16), 0)
        box('GLight2', (x, y - 5.6, 4.55), (6.4, 0.5, 0.08), glow('garage', (1, 0.95, 0.88), 16), 0)
        for k in range(3):
            box(
                'Suite', (x - 2.4 + k * 2.6, y - 0.32, 7.1), (2.1, 0.05, 1.9),
                glow('suite%d' % (rnd.random() < 0.65), (1, 0.8, 0.58), 1.6 if rnd.random() < 0.65 else 0.25), 0
            )
        box('GKit', (x + rnd.uniform(-2.4, 2.4), y - 6.3, 0.6), (1.6, 0.8, 1.2), redm if i % 2 else dark, 0.03)
    tribune(-330, -100, 30, 6.6, 13, 2.2, 10.2)
    for i, x in enumerate(np.arange(-74, -420, -46.0)):
        hm = min(15.5, 0.115 * (6 - x) - 1.2)
        mast(
            (x, 19.5, 0), hm, (0, -1, 0), (x + 12, 1, 0), 1300000.0, (4, 2), 64, 1.0, [(x + 16, 3, 0), (x + 3, -6, 0)] if i < 4 else (), 7.0
        )
        mast(
            (x - 16, -19.5, 0), min(15.5, 0.115 * (22 - x) - 1.2), (0, 1, 0), (x - 4, 1, 0), 1300000.0, (4, 2), 64, 1.0,
            [(x + 2, 0, 0), (x - 9, 8, 0)] if i < 4 else (), 7.0
        )
    # overhead gantry far down the straight
    for k in (11.5, -6.5):
        box('GL', (-190, k, 3.8), (0.5, 0.5, 7.6), dark, 0)
    box('GT', (-190, 2.5, 7.4), (0.7, 18.6, 1.5), dark, 0)
    box('GTb', (-189.6, 2.5, 7.4), (0.06, 17.5, 1.1), redm, 0)


def drive_zone(x1=460):
    """scenery beyond the start line: everything repeats every LOOP metres, so the last frame of the speed loop runs into the first"""
    into('Drive')
    dark = flat('darksteel', (0.03, 0.03, 0.033), 0.5, metal=0.6)
    s = N('drivewall')
    q = s.n('SeparateXYZ', {'Vector': s.pos()})
    s.p(
        color=s.ramp(
            s.n('MapRange', {'Value': q.outputs[2], 'From Min': 0, 'From Max': 1.3}),
            [
                (0, (0.05, 0.049, 0.047)), (0.17, (0.05, 0.049, 0.047)), (0.18, (0.26, 0.006, 0.011)), (0.8, (0.26, 0.006, 0.011)),
                (0.81, (0.5, 0.48, 0.45)), (0.93, (0.5, 0.48, 0.45)), (0.94, (0.02, 0.02, 0.022))
            ]
        ),
        rough=0.4
    )
    next((n for n in s.t.nodes if n.type == 'VALTORGB')).color_ramp.interpolation = 'CONSTANT'
    P = [(x, 27.0) for x in np.linspace(60, x1, 9)]
    obj(
        'DW', [v for p in P for v in ((*p, 0), (*p, 1.3))], [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(len(P) - 1)], s.m,
        False
    )
    r2 = random.Random(3)
    ms = [bpy.data.meshes[n] for n in bpy.data.meshes.keys() if n.startswith('tree')]
    tile = [
        (
            r2.uniform(0, LOOP), r2.uniform(214, 330), r2.choice(ms), r2.uniform(0.8, 1.45), r2.uniform(0.7, 1.05), r2.uniform(0, 6)
        ) for _ in range(300)
    ]
    for k in range(-1, int(x1 / LOOP) + 1):
        X = k * LOOP
        rnd.seed(7)
        mast(
            (X + 38, 176, 0), 13.0, -F, (X + 38 + 75, 30, 0), 3200000.0, (4, 2), 32, 1.6,
            [(X + 38 + 66 + j * 12, 52 + j * 7, 0) for j in range(-2, 3)], 11.0
        )
        if X >= 0:
            tribune(X + 6, X + 42, 128, 4.6, 10, 1.6, 7.4)
        if X >= 0:
            mast((X + 30, -15.0, 0), 12.0, (0, 1, 0), (X + 31, 0.2, 0.3), 1700000.0, (3, 2), 62, 1.0)
        for u, y, m, kk, h, a in tile:
            if X + u < -70:
                continue
            o = bpy.data.objects.new('t', m)
            o.location = (X + u, y, max(0, y - 150) * 0.006 - 2.6)
            o.scale = (kk * 1.5, kk * 1.5, kk * h)
            o.rotation_euler = (0, 0, a)
            coll('Drive').objects.link(o)


def soften_drive(car=False):
    """What the passing floodlights may light. On the car everything; on the road no hard glints, no narrow shafts
    and no beam edges, because those would flash."""
    for o in coll('Drive').objects:
        if o.type == 'LIGHT' and o.data.type == 'SPOT':
            l = o.data
            near = o.location.y < 0
            shaft = l.spot_size < 0.2
            if near:
                l.spot_size = math.radians(74)
            if not shaft:
                l.spot_blend = 1.0
            if not car:
                o.visible_glossy = not (near or shaft)
                o.visible_diffuse = not shaft
        elif o.name.startswith('Lamp'):
            o.visible_glossy = False


def sky():
    sc = bpy.context.scene
    w = bpy.data.worlds.new('sky')
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    class WN(N):
        def __init__(s, t):
            s.t = t
    s = WN(nt)
    D = s.n('TexCoord').outputs['Generated']
    q = s.n('SeparateXYZ', {'Vector': D})
    el = s.math('ARCSINE', q.outputs[2])
    sd = (F + R * -0.02).normalized()
    dt = s.n('VectorMath', {0: D, 1: (sd.x, sd.y, 0.035)}, operation='DOT_PRODUCT').outputs['Value']
    e = s.math('DIVIDE', el, 1.5708)
    gr = s.ramp(
        e,
        [
            (0, (0.95, 0.14, 0.045)), (0.012, (0.6, 0.05, 0.026)), (0.03, (0.22, 0.018, 0.018)), (0.055, (0.075, 0.01, 0.016)),
            (0.13, (0.026, 0.007, 0.014)), (0.35, (0.01, 0.007, 0.014)), (1, (0.005, 0.005, 0.01))
        ]
    )
    away = s.n('MapRange', {'Value': dt, 'From Min': -0.3, 'From Max': 1, 'To Min': 0.1, 'To Max': 1})
    gr = s.mix(1, gr, away, 'MULTIPLY')
    sun = s.math('MULTIPLY', s.math('POWER', s.math('MAXIMUM', dt, 0), 1100), 0.8)
    sung = s.math('MULTIPLY', s.math('POWER', s.math('MAXIMUM', dt, 0), 130), 0.24)
    gr = s.mix(1, gr, s.mix(1, (1, 0.34, 0.085, 1), s.math('ADD', sun, sung), 'MULTIPLY'), 'ADD')
    dv = s.math('ADD', s.math('MAXIMUM', q.outputs[2], 0), 0.055)
    pv = s.n('CombineXYZ', {'X': s.math('DIVIDE', q.outputs[0], dv), 'Y': s.math('DIVIDE', q.outputs[1], dv)})
    cl = s.noise(0.36, 11, 0.62, pv, distortion=0.35)
    cm = s.n('MapRange', {'Value': cl, 'From Min': 0.44, 'From Max': 0.58})
    ed = s.n('MapRange', {'Value': cl, 'From Min': 0.46, 'From Max': 0.64})
    lit = s.mix(ed, (0.8, 0.105, 0.05, 1), (0.018, 0.007, 0.011, 1))
    lit = s.mix(1, lit, s.ramp(e, [(0, 1.0), (0.02, 0.9), (0.06, 0.66), (0.12, 0.4), (0.25, 0.13), (0.6, 0.04)]), 'MULTIPLY')
    lit = s.mix(1, lit, away, 'MULTIPLY')
    c = s.mix(s.math('MULTIPLY', cm, 0.9), gr, lit)
    bg = next((n for n in nt.nodes if n.type == 'BACKGROUND'))
    s.set(bg.inputs[0], c)
    bg.inputs[1].default_value = 0.72


def haze(k=0.62):
    into('Haze')
    s = N('haze')
    s.t.nodes.remove(s.b)
    v = s.n('VolumePrincipled')
    v.inputs['Density'].default_value = 0.0011 * k
    v.inputs['Anisotropy'].default_value = 0.55
    v.inputs['Color'].default_value = (0.95, 0.9, 0.88, 1)
    s.t.links.new(v.outputs[0], s.out.inputs['Volume'])
    box('Haze', (-60, 130, 24), (960, 440, 50), s.m, 0)


def car_lights():
    into('Lights')
    def area(loc, to, sx, sy, e, col=(1, 0.95, 0.9)):
        l = bpy.data.lights.new('area', 'AREA')
        l.shape = 'RECTANGLE'
        l.size = sx
        l.size_y = sy
        l.energy = e
        l.color = col
        o = bpy.data.objects.new('area', l)
        o.location = loc
        o.rotation_euler = (Vector(to) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
        o.visible_camera = False
        coll('Lights').objects.link(o)
        return o
    area((0.5, -7.4, 5.4), (0.2, 0, 0.3), 12, 2.6, 800)
    area((7.5, -6, 3.4), (1.2, 0, 0.4), 2.2, 2.2, 330)
    area((-8, -4, 4), (-1, 0, 0.5), 0.22, 3.4, 60)
    area((0, 7, 5), (0, 0, 0.6), 12, 1.0, 900, (1, 0.8, 0.7))
    area((-9, 9, 2.2), (0, 0, 0.5), 4, 2, 700, (1, 0.16, 0.07))
    area((9, 10, 2.4), (1, 0, 0.5), 4, 2, 420, (1, 0.2, 0.1))


def gantry(x=15.5):
    """five red start lights ahead of the car: never in shot, but they glow in the paint, the visor and the wet road"""
    into('Lights')
    out = []
    for i in range(5):
        y = -1.2 + (i - 2) * 1.15
        m = glow(f'red{i}', (1, 0.012, 0.016), 40)
        for z in (4.6, 5.2):
            cyl(f'Red{i}', (x, y, z), 0.26, 0.05, m, (-1, 0, -0.15), 20, 0)
        l = bpy.data.lights.new('redl', 'AREA')
        l.shape = 'RECTANGLE'
        l.size = 0.9
        l.size_y = 1.2
        l.energy = 0
        l.color = (1, 0.01, 0.014)
        o = bpy.data.objects.new('redl', l)
        o.location = (8.6, -1.0 + (i - 2) * 1.3, 4.6)
        o.rotation_euler = (Vector((4.6, -1.6 + (i - 2) * 0.5, 0)) - o.location).to_track_quat('-Z', 'Y').to_euler()
        o.visible_camera = False
        coll('Lights').objects.link(o)
        out.append((next((n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')).inputs['Emission Strength'], l))
    return out


def grid_world():
    into('Track')
    asphalt()
    marbles()
    kerbs()
    verges()
    # the barrier runs close to the straight, then opens out beside the pole slot; VANTAGE sits in the clear, right of the car
    barrier(
        [(-460, 13.4), (-230, 13.4), (-110, 14.2), (-74, 17.5), (-46, 24), (-22, 29), (4, 30.5), (34, 29), (60, 27)], 900, (VX, 7),
        fence=(-460, 60)
    )
    stand()
    hero_masts()
    trees()


VX = -12.8
