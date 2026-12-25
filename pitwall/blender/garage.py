"""The pit garage behind the team radio, and car 44 on its own layer so that it can drive in and out.
blender -b -P garage.py -- out=FILE.exr layer=bg|all|mask spin=0|1 scale=1 s=200
bg is the empty garage, all is the garage with the car in it, mask is the car's outline. cutout.py turns the three into one picture of
the car that also carries its shadow and its reflection in the wet floor. spin=1 turns the wheels."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from studio import *
from studio import sc
A = args(out='garage.exr', layer='bg', spin=0, scale=1.0, s=200)
U, V = 1000, 341
BAY, OPEN, DEEP, Y = 5.2, 2.62, 5.4, 3.6        # garage width, door height, depth, distance of the front from the car
rnd = random.Random(4)
M, root = car.build(0.006)
into('Garage')

# floor: dark painted concrete, wet from the wash, with the painted box
s = N('floor')
P = s.pos()
worn, fine = s.noise(0.55, 6, 0.6, P), s.noise(20, 5, 0.65, P)
wet = s.ramp(worn, [(0.36, 0.05), (0.70, 0.22)])
s.p(color=s.ramp(worn, [(0.3, (0.014, 0.014, 0.015)), (0.7, (0.032, 0.031, 0.032))]), rough=s.math('ADD', wet, s.math('MULTIPLY', fine, 0.06)), spec=0.6,
    normal=s.bump(fine, 0.05, 0.0015))
obj('Floor', [(-40, -14, 0), (40, -14, 0), (40, 14, 0), (-40, 14, 0)], [(0, 1, 2, 3)], s.m, False)


def paint(name, c):
    s = N(name)
    w = s.noise(26, 6, 0.7, s.pos())
    s.p(color=(*c, 1), rough=0.28, alpha=s.ramp(w, [(0.34, 0.25), (0.46, 0.95)]))
    return s.m


wl, rl = paint('whiteline', (0.62, 0.61, 0.59)), paint('redline', (0.55, 0.012, 0.02))


def line(x, y, w, d, m):
    obj('Paint', [(x - w / 2, y - d / 2, 0.002), (x + w / 2, y - d / 2, 0.002), (x + w / 2, y + d / 2, 0.002), (x - w / 2, y + d / 2, 0.002)], [(0, 1, 2, 3)], m, False)


line(0, 2.5, 80, 0.15, rl)
line(0, 2.78, 80, 0.05, wl)
for y in (-1.5, 1.5):
    line(0.1, y, 6.6, 0.07, wl)
for x in (-3.2, 3.4):
    line(x, 0, 0.07, 3.0, wl)
line(0, -3.2, 80, 0.12, wl)

# materials of the garage
dark_ = flat('dark', (0.018, 0.018, 0.020), 0.42)
mid = flat('mid', (0.055, 0.054, 0.056), 0.55)
red = flat('red', (0.50, 0.010, 0.018), 0.30, coat=0.6, coatr=0.08)
steel = flat('steel', (0.42, 0.42, 0.44), 0.28, metal=1)
white = flat('white', (0.62, 0.61, 0.60), 0.45)
black = flat('black', (0.010, 0.010, 0.011), 0.6)
tube_, strip = glow('tube', (1, 0.96, 0.92), 14), glow('strip', (1, 0.95, 0.90), 9)
prof = [(.17, -.13), (.25, -.155), (.30, -.15), (.338, -.115), (.352, -.05), (.352, .05), (.338, .115), (.30, .15), (.25, .155), (.17, .13)]
s = N('rubber')
s.p(color=(0.013, 0.013, 0.014, 1), rough=s.math('ADD', 0.48, s.math('MULTIPLY', s.noise(40, 4, 0.6, s.pos()), 0.25)), spec=0.35)
rubber, soft = s.m, glow('softring', (0.85, 0.02, 0.03), 0.55)
lens = [N(f'tele{k}') for k in range(3)]
for k, s in enumerate(lens):
    pic = s.img(f'screen{k}.png', s.n('TexCoord').outputs['UV'])
    s.p(color=(0.004, 0.004, 0.004, 1), rough=0.12, emit=pic, glow=2.6)


def ring(r, t, m, at_, n=64):
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    b = np.linspace(0, 2 * np.pi, 10, endpoint=False)
    G = np.array([[((r + t * math.cos(v)) * math.cos(u), (r + t * math.cos(v)) * math.sin(u), t * 0.5 * math.sin(v)) for v in b] for u in a])
    grid('Ring', G, m, closeu=True, closev=True).location = at_


def tyres(x, y, n):
    for i in range(n):
        z, j = 0.165 + i * 0.318, rnd.uniform(-0.014, 0.014)
        lathe('Tyre', prof, rubber, 96).rotation_euler = (math.pi / 2, 0, 0)
        o = coll('Garage').objects[-1]
        o.location = (x + j, y, z)
        for e in (1, -1):
            ring(0.292, 0.011, soft, (x + j, y, z + e * 0.153))
        cyl('Hub', (x + j, y, z), 0.172, 0.23, steel, (0, 0, 1), 40, 0.01)
        cyl('Bore', (x + j, y, z + 0.112), 0.11, 0.02, black, (0, 0, 1), 32, 0)


def cabinet(x, y, w):
    box('Cabinet', (x, y, 0.53), (w, 0.6, 0.94), red, 0.018)
    box('Plinth', (x, y, 0.04), (w - 0.08, 0.5, 0.08), black, 0.004)
    box('Worktop', (x, y, 1.02), (w + 0.05, 0.66, 0.045), steel, 0.008)
    for c in (-1, 1):
        for i in range(4):
            box('Drawer', (x + c * w / 4, y - 0.302, 0.19 + i * 0.225), (w / 2 - 0.03, 0.02, 0.205), red, 0.006)
            box('Pull', (x + c * w / 4, y - 0.325, 0.265 + i * 0.225), (w / 2 - 0.16, 0.022, 0.016), steel, 0.004)
    for i in range(3):        # what lies on top
        h = rnd.uniform(0.07, 0.2)
        box('Kit', (x + rnd.uniform(-0.4, 0.4) * w, y + rnd.uniform(-0.1, 0.12), 1.04 + h / 2), (rnd.uniform(0.12, 0.34), 0.2, h), rnd.choice((black, mid, steel)), 0.01)


def screen(x, y, z, w, k):
    h = w * 0.586
    box('Bezel', (x, y + 0.03, z), (w + 0.05, 0.05, h + 0.05), black, 0.006)
    obj('Screen', [(x - w / 2, y, z - h / 2), (x + w / 2, y, z - h / 2), (x + w / 2, y, z + h / 2), (x - w / 2, y, z + h / 2)], [(0, 1, 2, 3)], lens[k % 3].m, False,
        uv=[(0, 0), (1, 0), (1, 1), (0, 1)], fix=False)


if A['layer'] != 'mask':
    for i in range(-3, 4):
        x, m, back = i * BAY + 0.4, Y + DEEP / 2, Y + DEEP
        p = x - BAY / 2
        box('Pillar', (p, Y + 0.2, OPEN / 2), (0.62, 0.5, OPEN), dark_, 0.012)
        box('Guard', (p, Y - 0.06, 0.35), (0.64, 0.03, 0.7), red, 0.006)
        box('Tube', (p, Y - 0.075, OPEN / 2 + 0.3), (0.045, 0.03, OPEN - 0.75), tube_, 0.004)
        box('Lintel', (x, Y + 0.2, OPEN + 0.5), (BAY, 0.5, 1.0), red, 0.01)
        box('LintelLight', (x, Y - 0.07, OPEN - 0.01), (BAY, 0.05, 0.03), tube_, 0)
        box('Side', (p, m, OPEN / 2), (0.12, DEEP, OPEN), dark_, 0)
        box('Back', (x, back, OPEN / 2), (BAY, 0.1, OPEN), mid, 0)
        box('BackRed', (x, back - 0.07, 0.45), (BAY, 0.04, 0.9), red, 0.004)
        box('BackWhite', (x, back - 0.08, 0.93), (BAY, 0.04, 0.05), white, 0.004)
        box('Ceiling', (x, m, OPEN + 0.06), (BAY, DEEP, 0.1), dark_, 0)
        for o in (-1.5, 0, 1.5):
            box('Strip', (x + o, m, OPEN - 0.02), (0.10, DEEP * 0.8, 0.03), strip, 0)
        for k, o in enumerate((-1.3, 0, 1.3)):
            screen(x + o, back - 0.12, 1.74, 1.14, i * 2 + k)
        cabinet(x - 1.15, back - 0.75, 1.5)
        cabinet(x + 0.75, back - 0.75, 1.5)
        box('Rack', (x + 2.1, back - 0.6, 0.95), (0.5, 0.55, 1.9), black, 0.012)
        for q in range(7):
            box('Lamp', (x + 1.95 + (q * 0.053) % 0.3, back - 0.882, 0.35 + q * 0.21), (0.05, 0.008, 0.012), glow('led', (1, 0.03, 0.05) if q % 3 else (1, 0.95, 0.9), 7), 0)
        tyres(x - 1.75, Y + 1.0, 3 + (i & 1))
        tyres(x - 1.0, Y + 1.25, 3)
        if i % 2:
            tyres(x + 1.75, Y + 1.1, 4)
        # hoses and wheel guns hanging from the front beam
        for o, l in ((-0.55, 0.62), (0.65, 0.5)):
            tube('Hose', [(x + o - 0.25, Y + 0.5, OPEN), (x + o - 0.22, Y + 0.5, OPEN - l), (x + o, Y + 0.5, OPEN - l - 0.22), (x + o + 0.2, Y + 0.5, OPEN - l), (x + o + 0.24, Y + 0.5, OPEN)], 0.016, red, 50, 12)
        area((x, m - 0.3, OPEN - 0.06), (x, m - 0.3, 0), 3.6, 3.8, 260, (1, 0.96, 0.92))
        area((x, Y - 0.5, OPEN + 0.55), (x, Y - 0.2, 0), 4.6, 0.3, 70, (1, 0.96, 0.92))

# light on the car: the pit lane's lamps above and in front, the garages' glow behind
into('Lights')
lit = bpy.data.collections.new('Lit')
for o in list(coll('Car').objects) + [o for o in coll('Garage').objects if o.name.startswith(('Floor', 'Paint'))]:
    if o.type == 'MESH':
        lit.objects.link(o)
for o in (area((-0.6, -3.8, 5.0), (0, 0, 0.3), 11, 1.7, 1250), area((0, 1.2, 5.4), (0, 0, 0.4), 11, 0.7, 700),
          area((7.0, -5.5, 2.4), (1.6, -0.6, 0.4), 1.6, 2.4, 330)):
    o.light_linking.receiver_collection = lit
area((-7.5, 1.5, 2.2), (-1, 0, 0.6), 2.2, 2.0, 420, (1, 0.10, 0.07)).light_linking.receiver_collection = coll('Car')

# the camera walks 28 degrees round the car, as in the first version of this scene
az, Dd, cz, aim = math.radians(28), 14, 1.5, (0.2, 0, 0.95)
run = math.sqrt(Dd * Dd - (cz - aim[2]) ** 2)
FOVX = 2 * math.atan(math.tan(math.radians(16.1) / 2) * 1000 / 450)
cam = camera((aim[0] + run * math.sin(az), -run * math.cos(az), cz), FOVX, 0, aim, focus=Dd - 0.6, stop=4.0)
W = round(U * A['scale'])
ready(W, round(W * V / U), A['s'])
r = sc.render
carobs = [o for o in coll('Car').objects if o.type == 'MESH']
if A['layer'] == 'bg':
    for o in carobs:
        o.hide_render = True
if A['layer'] == 'mask':
    r.film_transparent = True
    r.image_settings.color_mode = 'RGBA'
    for o in coll('Garage').objects:
        o.hide_render = True
if A['spin']:        # half a turn or more within one exposure
    for o in coll('Car').objects:
        if o.name.startswith('Spin'):
            for f in (0, 1, 2):
                o.rotation_euler = (0, 2.7 * f * (1 if o.parent.name.endswith('R') else -1), 0)
                o.keyframe_insert('rotation_euler', frame=f)
            for l in o.animation_data.action.layers:
                for b in l.strips[0].channelbags:
                    for c in b.fcurves:
                        for k in c.keyframe_points:
                            k.interpolation = 'LINEAR'
    sc.frame_set(1)
    r.use_motion_blur = True
    r.motion_blur_shutter = 0.83
from bpy_extras.object_utils import world_to_camera_view as see
sc.view_layers[0].update()
wheel = lambda dx, dy: see(sc, cam, Vector((dx, dy, 0)))
near = lambda dx: 1 / see(sc, cam, Vector((dx, 0, 0))).z
for dx in (-9.0, -6.0, 0.0, 6.0, 7.5):        # where the car is on the card, and how large, when it stands dx metres along the lane
    q = wheel(dx, 0)
    print('at', dx, round(q.x * U, 1), round((1 - q.y) * V, 1), round(near(dx) / near(0), 3), flush=True)
P = [see(sc, cam, o.matrix_world @ Vector(c)) for o in carobs for c in o.bound_box]
print('at', [round(v, 1) for v in (min(p.x for p in P) * U, (1 - max(p.y for p in P)) * V, max(p.x for p in P) * U, (1 - min(p.y for p in P)) * V)], flush=True)
shoot(os.path.abspath(A['out']))
