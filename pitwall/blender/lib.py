"""Geometry and material helpers for Blender. x = forward, y = left, z = up, metres. The camera looks from -y."""
import bpy, bmesh, math, numpy as np
from mathutils import Vector
import os
TEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tex') + '/'


def coll(name):
    c = bpy.data.collections.get(name)
    if not c:
        c = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
    return c


CUR = ['Car']


def obj(name, V, F, m, smooth=True, angle=None, uv=None, fix=True):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(map(float, v)) for v in V], [], [tuple(map(int, f)) for f in F])
    me.update()
    if uv is not None:
        l = me.uv_layers.new(name='UV')
        idx = np.empty(len(me.loops), np.int32)
        me.loops.foreach_get('vertex_index', idx)
        l.data.foreach_set('uv', np.asarray(uv, np.float32)[idx].ravel())
    if fix:
        b = bmesh.new()
        b.from_mesh(me)
        bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-06)
        bmesh.ops.recalc_face_normals(b, faces=b.faces)
        b.to_mesh(me)
        b.free()
    me.materials.append(m)
    if smooth:
        me.shade_smooth()
        if angle:
            me.set_sharp_from_angle(angle=math.radians(angle))
    o = bpy.data.objects.new(name, me)
    coll(CUR[0]).objects.link(o)
    return o


def spline(P, n, closed=False):
    P = np.asarray(P, float)
    k = len(P)
    out = []
    seg = k if closed else k - 1
    for i in range(n if closed else n + 1):
        f = i / n * seg
        j = min(int(f), seg - 1)
        t = f - j
        g = (lambda a: P[a % k]) if closed else lambda a: P[max(0, min(k - 1, a))]
        a, b, c, d = (g(j - 1), g(j), g(j + 1), g(j + 2))
        out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.array(out)


def rows(tab, x):
    """monotone cubic (pchip) interpolation of table rows [x, ...] at x"""
    T = np.asarray(tab, float)
    T = T[np.argsort(T[:, 0])]
    X = T[:, 0]
    Y = T[:, 1:]
    h = np.diff(X)[:, None]
    dl = np.diff(Y, axis=0) / h
    m = np.zeros_like(Y)
    m[1:-1] = np.where(dl[:-1] * dl[1:] > 0, 2 * dl[:-1] * dl[1:] / np.where(dl[:-1] + dl[1:] == 0, 1, dl[:-1] + dl[1:]), 0)
    m[0] = dl[0]
    m[-1] = dl[-1]
    x = np.clip(x, X[0], X[-1])
    i = np.clip(np.searchsorted(X, x) - 1, 0, len(X) - 2)
    t = ((x - X[i]) / h[i, 0])[:, None]
    H = h[i]
    return (
        (2 * t ** 3 - 3 * t ** 2 + 1) * Y[i] + (t ** 3 - 2 * t ** 2 + t) * H * m[i]
        + (-2 * t ** 3 + 3 * t ** 2) * Y[i + 1] + (t ** 3 - t ** 2) * H * m[i + 1]
    )


def grid(name, P, m, closeu=False, closev=False, uv=None, **k):
    P = np.asarray(P)
    a, b = P.shape[:2]
    F = []
    for i in range(a if closeu else a - 1):
        for j in range(b if closev else b - 1):
            q = (i + 1) % a
            r = (j + 1) % b
            F.append((i * b + j, i * b + r, q * b + r, q * b + j))
    return obj(name, P.reshape(-1, 3), F, m, uv=uv, **k)


def frames(C, closed=False):
    T = np.gradient(C, axis=0)
    if closed:
        T = np.roll(C, -1, 0) - np.roll(C, 1, 0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    N = []
    up = np.array([0, 0, 1.0]) if abs(T[0][2]) < 0.9 else np.array([0, 1.0, 0])
    v = up - T[0] * up.dot(T[0])
    for t in T:
        v = v - t * v.dot(t)
        v = v / np.linalg.norm(v)
        N.append(v)
    N = np.array(N)
    return (T, N, np.cross(T, N))


def tube(name, pts, r, m, n=60, seg=20, closed=False, flat=1, caps=True):
    """r: radius or list of radii; flat squashes across the up direction"""
    C = spline(pts, n, closed)
    T, N, B = frames(C, closed)
    R = np.interp(np.linspace(0, 1, len(C)), np.linspace(0, 1, len(np.atleast_1d(r))), np.atleast_1d(r))
    a = np.linspace(0, 2 * np.pi, seg, endpoint=False)
    P = C[:, None] + R[:, None, None] * (np.cos(a)[None, :, None] * B[:, None] + flat * np.sin(a)[None, :, None] * N[:, None])
    if closed:
        return grid(name, P, m, closeu=True, closev=True)
    k = len(C)
    V = P.reshape(-1, 3)
    F = [
        (i * seg + j, i * seg + (j + 1) % seg, (i + 1) * seg + (j + 1) % seg, (i + 1) * seg + j) for i in range(k - 1) for j in range(seg)
    ] + [tuple(range(seg))[::-1], tuple(range((k - 1) * seg, k * seg))]
    return obj(name, V, F, m, angle=50)


def arm(name, a, b, w, t, m, tip=0.82):
    """streamlined suspension arm: aerofoil section, chord along x"""
    a, b = (np.array(a, float), np.array(b, float))
    q = np.linspace(0, 2 * np.pi, 28, endpoint=False)
    P = []
    d = (b - a) / np.linalg.norm(b - a)
    ch = np.array([1.0, 0, 0])
    ch -= d * ch.dot(d)
    ch /= np.linalg.norm(ch)
    th = np.cross(d, ch)
    for s in np.linspace(0, 1, 14):
        k = (1 - (1 - tip) * s) * (1 + 0.35 * np.exp(-s / 0.06) + 0.25 * np.exp(-(1 - s) / 0.06))
        x = np.cos(q)
        y = np.sin(q) * (0.62 + 0.38 * x)
        P.append(a + (b - a) * s + np.outer(x * w * k / 2, ch) + np.outer(y * t * k * 0.75, th))
    return grid(name, np.array(P), m, closev=True)


def sheet(name, pts, th, m, plane='xz', at=0, bev=0.003, seg=3, curve=True, n=14, warp=None):
    """flat panel from an outline, with thickness and rounded edges; warp(V) bends it afterwards"""
    pts = np.asarray(pts, float)
    b = bmesh.new()
    vs = [b.verts.new((p[0], 0, p[1]) if plane == 'xz' else (p[0], p[1], 0)) for p in pts]
    f = b.faces.new(vs)
    e = bmesh.ops.extrude_face_region(b, geom=[f])
    nv = [v for v in e['geom'] if isinstance(v, bmesh.types.BMVert)]
    off = Vector((0, th, 0)) if plane == 'xz' else Vector((0, 0, th))
    for v in nv:
        v.co += off
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    if bev:
        ed = [
            x for x in b.edges if x.calc_face_angle(0) > 0.9 and abs((x.verts[0].co - x.verts[1].co).normalized().dot(off.normalized())) < 0.5
        ]
        bmesh.ops.bevel(b, geom=ed, offset=min(bev, th * 0.45), segments=seg, affect='EDGES', profile=0.5)
    if warp:
        bmesh.ops.triangulate(b, faces=b.faces)
        for _ in range(5):
            long = [x for x in b.edges if x.calc_length() > 0.05]
            if not long:
                break
            bmesh.ops.subdivide_edges(b, edges=long, cuts=1)
            bmesh.ops.triangulate(b, faces=b.faces)
        for v in b.verts:
            v.co = Vector(warp(*v.co))
    me = bpy.data.meshes.new(name)
    b.to_mesh(me)
    b.free()
    me.materials.append(m)
    me.shade_smooth()
    me.set_sharp_from_angle(angle=math.radians(35))
    o = bpy.data.objects.new(name, me)
    coll(CUR[0]).objects.link(o)
    if plane == 'xz':
        o.location.y = at - th / 2
    else:
        o.location.z = at - th / 2
    return o


def rpoly(pts, r=0.03, n=8):
    """round the corners of a polygon"""
    P = [np.array(p[:2], float) for p in pts]
    o = []
    for i, p in enumerate(P):
        a, b = (P[i - 1], P[(i + 1) % len(P)])
        rr = pts[i][2] if len(pts[i]) > 2 else r
        u = (a - p) / np.linalg.norm(a - p)
        v = (b - p) / np.linalg.norm(b - p)
        q = min(rr, np.linalg.norm(a - p) * 0.48, np.linalg.norm(b - p) * 0.48)
        if q < 0.0001:
            o.append(p)
            continue
        s, e = (p + u * q, p + v * q)
        o += [(1 - t) ** 2 * s + 2 * t * (1 - t) * p + t * t * e for t in np.linspace(0, 1, n)]
    return np.array(o)


def lathe(name, prof, m, n=180, uv=False, axis='y', angle=38, close=False):
    P = np.array(prof, float)
    a = np.linspace(0, 2 * np.pi, n + 1 if uv else n, endpoint=bool(uv))
    V = np.stack([np.outer(np.cos(a), P[:, 0]), np.outer(np.ones(len(a)), P[:, 1]), np.outer(np.sin(a), P[:, 0])], -1)
    U = None
    if uv:
        s = np.linspace(0, 1, len(P))
        U = np.stack(np.meshgrid(a / (2 * np.pi), s, indexing='ij'), -1).reshape(-1, 2)
    return grid(name, V, m, closeu=not uv, closev=close, uv=U, angle=angle, fix=not uv)


def cyl(name, c, r, h, m, axis=(0, 1, 0), n=48, bev=0.002, r2=None):
    b = bmesh.new()
    bmesh.ops.create_cone(b, cap_ends=True, segments=n, radius1=r, radius2=r if r2 is None else r2, depth=h)
    if bev:
        bmesh.ops.bevel(b, geom=[e for e in b.edges if e.calc_face_angle(0) > 0.6], offset=bev, segments=2, affect='EDGES')
    me = bpy.data.meshes.new(name)
    b.to_mesh(me)
    b.free()
    me.materials.append(m)
    me.shade_smooth()
    me.set_sharp_from_angle(angle=math.radians(40))
    o = bpy.data.objects.new(name, me)
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(Vector(axis))
    o.location = c
    coll(CUR[0]).objects.link(o)
    return o


def box(name, c, s, m, bev=0.006, rot=(0, 0, 0), seg=3):
    b = bmesh.new()
    bmesh.ops.create_cube(b, size=1)
    for v in b.verts:
        v.co = Vector((v.co.x * s[0], v.co.y * s[1], v.co.z * s[2]))
    if bev:
        bmesh.ops.bevel(b, geom=list(b.edges), offset=min(bev, min(s) * 0.45), segments=seg, affect='EDGES', profile=0.5)
    me = bpy.data.meshes.new(name)
    b.to_mesh(me)
    b.free()
    me.materials.append(m)
    me.shade_smooth()
    me.set_sharp_from_angle(angle=math.radians(40))
    o = bpy.data.objects.new(name, me)
    o.location = c
    o.rotation_euler = rot
    coll(CUR[0]).objects.link(o)
    return o


def nets(f, o, h):
    """surface nets: turns a sampled distance field into clean quads"""
    s = f < 0
    nx, ny, nz = f.shape
    acc = np.zeros((nx - 1, ny - 1, nz - 1), np.uint8)
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                acc += s[a:nx - 1 + a, b:ny - 1 + b, c:nz - 1 + c]
    act = (acc > 0) & (acc < 8)
    I = np.argwhere(act)
    idx = np.full(act.shape, -1, np.int32)
    idx[act] = np.arange(len(I))
    P = np.zeros((len(I), 3))
    C = np.zeros(len(I))
    cor = [(a, b, c) for a in (0, 1) for b in (0, 1) for c in (0, 1)]
    for p in cor:
        for ax in range(3):
            if p[ax]:
                continue
            q = list(p)
            q[ax] = 1
            fa = f[tuple((I + p).T)]
            fb = f[tuple((I + q).T)]
            x = (fa < 0) != (fb < 0)
            t = np.where(x, fa / np.where(x, fa - fb, 1), 0)
            v = np.tile(np.array(p, float), (len(I), 1))
            v[:, ax] += t
            P += v * x[:, None]
            C += x
    V = (I + P / C[:, None]) * h + o
    F = []
    for ax in range(3):
        sl = [slice(None)] * 3
        sh = [slice(None)] * 3
        sl[ax] = slice(0, -1)
        sh[ax] = slice(1, None)
        e = np.argwhere(s[tuple(sl)] != s[tuple(sh)])
        u, w = [(1, 2), (2, 0), (0, 1)][ax]
        e = e[(e[:, u] > 0) & (e[:, w] > 0) & (e[:, u] < f.shape[u] - 1) & (e[:, w] < f.shape[w] - 1)]
        q = []
        for du, dw in ((0, 0), (-1, 0), (-1, -1), (0, -1)):
            k = e.copy()
            k[:, u] += du
            k[:, w] += dw
            q.append(idx[tuple(k.T)])
        q = np.stack(q, 1)
        fl = s[tuple(e.T)]
        q[~fl] = q[~fl][:, ::-1]
        F.append(q)
    return (V, np.concatenate(F))


def bigmesh(name, V, F, m, smooth=8):
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(V))
    me.vertices.foreach_set('co', V.astype(np.float32).ravel())
    me.loops.add(F.size)
    me.loops.foreach_set('vertex_index', F.astype(np.int32).ravel())
    me.polygons.add(len(F))
    me.polygons.foreach_set('loop_start', np.arange(0, F.size, 4, dtype=np.int32))
    me.update(calc_edges=True)
    me.validate()
    for x in m if isinstance(m, list) else [m]:
        me.materials.append(x)
    me.shade_smooth()
    o = bpy.data.objects.new(name, me)
    coll(CUR[0]).objects.link(o)
    if smooth:
        s = o.modifiers.new('s', 'LAPLACIANSMOOTH') if False else o.modifiers.new('s', 'SMOOTH')
        s.factor = 0.5
        s.iterations = smooth
    return o


# materials
class N:
    """tiny node-graph helper"""
    def __init__(s, name):
        s.m = bpy.data.materials.new(name)
        s.m.use_nodes = True
        s.t = s.m.node_tree
        s.b = next((n for n in s.t.nodes if n.type == 'BSDF_PRINCIPLED'))
        s.out = next((n for n in s.t.nodes if n.type == 'OUTPUT_MATERIAL'))
    def n(s, t, inp={}, **a):
        x = s.t.nodes.new('ShaderNode' + t)
        for k, v in a.items():
            setattr(x, k, v)
        for k, v in inp.items():
            s.set(x.inputs[k], v)
        return x
    def set(s, i, v):
        if hasattr(v, 'is_output'):
            s.t.links.new(v, i)
        elif hasattr(v, 'outputs'):
            s.t.links.new(v.outputs[0], i)
        else:
            i.default_value = v
    def p(s, **k):
        for a, v in k.items():
            s.set(
                s.b.inputs[
                    {
                        'color': 'Base Color', 'rough': 'Roughness', 'metal': 'Metallic', 'coat': 'Coat Weight', 'coatr': 'Coat Roughness',
                        'spec': 'Specular IOR Level', 'normal': 'Normal', 'cnormal': 'Coat Normal', 'emit': 'Emission Color',
                        'glow': 'Emission Strength', 'alpha': 'Alpha', 'trans': 'Transmission Weight', 'aniso': 'Anisotropic',
                        'sheen': 'Sheen Weight'
                    }[a]
                ],
                v
            )
        return s.m
    # moves with the object, so motion blur is right
    def pos(s):
        return s.n('TexCoord').outputs['Object']
    def math(s, op, a, b=0, c=0, clamp=False):
        x = s.n('Math', operation=op, use_clamp=clamp)
        s.set(x.inputs[0], a)
        s.set(x.inputs[1], b)
        s.set(x.inputs[2], c)
        return x
    def mix(s, f, a, b, blend='MIX'):
        x = s.n('Mix', data_type='RGBA', blend_type=blend)
        s.set(x.inputs['Factor'], f)
        s.set(x.inputs[6], a)
        s.set(x.inputs[7], b)
        return x.outputs[2]
    def noise(s, scale, detail=4, rough=0.5, vec=None, distortion=0):
        x = s.n('TexNoise', {'Scale': scale, 'Detail': detail, 'Roughness': rough, 'Distortion': distortion})
        if vec is not None:
            s.set(x.inputs['Vector'], vec)
        return x
    def ramp(s, f, stops):
        x = s.n('ValToRGB')
        s.set(x.inputs[0], f)
        e = x.color_ramp.elements
        while len(e) < len(stops):
            e.new(0.5)
        for q, (p, c) in zip(e, stops):
            q.position = p
            q.color = (*(c if hasattr(c, '__len__') else (c,) * 3), 1)
        return x.outputs[0]
    def bump(s, h, st=0.1, d=0.001, nrm=None):
        x = s.n('Bump', {'Height': h, 'Strength': st, 'Distance': d})
        if nrm is not None:
            s.set(x.inputs['Normal'], nrm)
        return x.outputs[0]
    def img(s, f, vec=None, data=False, ext='EXTEND', interp='Cubic'):
        i = bpy.data.images.load(TEX + f, check_existing=True)
        if data:
            i.colorspace_settings.name = 'Non-Color'
        x = s.n('TexImage', image=i, extension=ext, interpolation=interp)
        if vec is not None:
            s.set(x.inputs[0], vec)
        return x
