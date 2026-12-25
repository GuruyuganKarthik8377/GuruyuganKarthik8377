"""Films the opening. blender -b -P film.py -- out=DIR shot=sweep|go frames=0,10,20-30 w=1000 s=64 layer=all|bg|car
sweep: 100 frames, the camera swings round the car on the grid. go: frames from lights out; the camera travels with the car."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy, math, time, random
bpy.ops.wm.read_factory_settings(use_empty=True)
from lib import *
import lib, car
A = dict(
    out='out', shot='sweep', frames='0', w=1000, s=64, layer='all', haze=0.62, h=0.006, rivals=1, wheels=0, seed=0, crop='', blur=1,
    masts=1, vol=0.35, surge=1, red=280.0, turn=0.0, smear=0.0
)
for q in sys.argv[sys.argv.index('--') + 1:]:
    k, v = q.split('=', 1)
    A[k] = type(A[k])(v) if not isinstance(A[k], int) else int(float(v))
FR = []
for q in A['frames'].split(','):
    a, _, b = q.partition('-')
    b, _, st = b.partition('/')
    FR += range(int(a), int(b or a) + 1, int(st or 1))
t0 = time.time()
sc = bpy.context.scene
M, root = car.build(A['h'])
from world import *
import world
bpy.context.view_layer.update()

# STEP metres a frame at full speed: LOOP/STEP = 20 frames
FPS = 24
N_SWEEP = 100
OUT = 4.4
VMAX = 86.4
T = 3.0
STEP = VMAX / FPS


# the car's journey after lights out
def dist(f):
    t = max(0, f / FPS)
    u = min(1, t / T)
    p = 1.5
    return VMAX * T * (u - (1 - (1 - u) ** (p + 1)) / (p + 1)) + VMAX * max(0, t - T)


def surge(f):
    t = max(0, f / FPS)
    return 0.34 * min(1, t / 0.42) ** 2 * (3 - 2 * min(1, t / 0.42)) if t < 0.42 else 0.34 * (1 - (lambda q: q * q * (3 - 2 * q))(min(1, (t - 0.42) / 1.7)))


def kmh(f):
    return (dist(f + 0.01) - dist(f - 0.01)) / 0.02 * FPS * 3.6


# the camera's path. When (0 to 1), angle round the car, distance, height, the point it looks at (forward, up, across), field of view
KEYS = [
    [0.00, 79, 3.9, 0.30, 2.30, 0.42, 0.20, 33],
    [0.28, 70, 4.9, 0.36, 1.85, 0.46, 0.18, 31],
    [0.62, 54, 8.3, 0.54, 0.95, 0.68, 0.06, 23],
    [1, HERO['az'], HERO['D'], HERO['z'], HERO['ax'], HERO['az_'], 0, HERO['fov']],
]


def view(u):
    s = u * u * (3 - 2 * u)
    o = 1 - (1 - u) ** 2
    e = s * 0.35 + o * 0.65
    K = np.array(KEYS, float)
    i = min(len(K) - 2, max(0, int(np.searchsorted(K[:, 0], e, 'right')) - 1))
    m = np.zeros_like(K)
    for k in range(len(K)):
        a, b = (max(0, k - 1), min(len(K) - 1, k + 1))
        m[k] = (K[b] - K[a]) / (K[b, 0] - K[a, 0])
    m[-1] *= 0.6
    h = K[i + 1, 0] - K[i, 0]
    t = (e - K[i, 0]) / h
    v = (2 * t ** 3 - 3 * t ** 2 + 1) * K[i] + (t ** 3 - 2 * t ** 2 + t) * h * m[i] + (-2 * t ** 3 + 3 * t ** 2) * K[i + 1] + (t ** 3 - t ** 2) * h * m[i + 1]
    _, az, D, z, ax, az_, ay, fov = v
    p = eye(az, D, z, ax, ay, az_)
    aim = Vector((ax, ay, az_))
    fp = Vector((2.3, -0.35, 0.36)).lerp(Vector((0.9, -0.75, 0.5)), min(1, e / 0.55))
    return (p, aim, fov, (fp - p).dot((aim - p).normalized()))


# rig: camera and lights. lead: the car inside it
rig = bpy.data.objects.new('Rig', None)
sc.collection.objects.link(rig)
lead = bpy.data.objects.new('Lead', None)
sc.collection.objects.link(lead)
lead.parent = rig
into('Rivals')


def rivals():
    dg = bpy.context.evaluated_depsgraph_get()
    parts = []
    for o in list(coll('Car').objects):
        if o.type != 'MESH' or o.name.split('.')[0] in ('Hole', 'Stud') or any((m and m.name in ('solidity', 'nextjs') for m in o.data.materials)):
            continue
        parts.append((o.matrix_world.copy(), bpy.data.meshes.new_from_object(o.evaluated_get(dg))))
    cols = [(0.03, 0.032, 0.036), (0.5, 0.49, 0.47), (0.012, 0.012, 0.014), (0.055, 0.058, 0.064), (0.34, 0.33, 0.32), (0.02, 0.02, 0.022)]
    for i, (x, y) in enumerate([(-16, 0), (-24, 4.2), (-32, 0), (-40, 4.2), (-48, 0), (-56, 4.2)]):
        p = flat(f'rival{i}', cols[i], 0.32, metal=0.4 if i % 2 == 0 else 0, coat=1.0, coatr=0.03)
        for mw, me in parts:
            o = bpy.data.objects.new('riv', me)
            o.matrix_world = Matrix.Translation((x, y, 0)) @ mw
            coll('Rivals').objects.link(o)
            for sl in o.material_slots:
                if sl.material and sl.material.name in ('Paint', 'red', 'paint'):
                    m = sl.material
                    sl.link = 'OBJECT'
                    sl.material = p


if A['rivals'] and A['shot'] == 'sweep' and (min(FR) < 70):
    rivals()
root.parent = lead
grid_world()
straight()
drive_zone()
soften_drive(A['layer'] == 'car')
sky()
car_lights()
RED = gantry()
if A['haze']:
    haze(A['haze'])
for o in coll('Lights').objects:
    if o.type == 'LIGHT':
        o.parent = rig

# cameras going off in the grandstand: each one lights up for a single frame
into('Track')
_r = random.Random(12)
_seats = sorted((o for o in coll('Track').objects if o.name.split('.')[0] == 'p'), key=lambda o: o.name)
FL = []
for k in range(110):
    o = _r.choice(_seats)
    b = cyl(
        'Flash', tuple(o.location + Vector((-0.25 * F.x, -0.25 * F.y, 0.85))), 0.16, 0.02, glow('flash', (1, 0.97, 0.95), 120), tuple(-F),
        16, 0
    )
    b['z'] = b.location.z
    FL.append((b, _r.randint(34, 176)))


def flashes(g):
    for b, at_ in FL:
        b.location.z = b['z'] if at_ == g else -40.0


# only the narrow beams light the haze: cleaner sky, same look
for o in bpy.data.objects:
    if o.type == 'LIGHT':
        o.data.volume_factor = 1.0 if o.data.type == 'SPOT' and math.degrees(o.data.spot_size) < 8 else A['vol'] if o.data.type == 'SPOT' else 0.0

# render settings
c = bpy.data.cameras.new('c')
c.sensor_fit = 'VERTICAL'
c.sensor_height = 24
c.dof.use_dof = True
c.dof.aperture_fstop = HERO['f']
c.dof.aperture_blades = 9
c.clip_end = 3500
co = bpy.data.objects.new('cam', c)
sc.collection.objects.link(co)
sc.camera = co
co.parent = rig
co.rotation_mode = 'QUATERNION'


def pose(p, aim, fov, fd):
    co.location = p
    co.rotation_quaternion = (aim - p).to_track_quat('-Z', 'Y')
    c.angle_y = math.radians(fov)
    c.dof.focus_distance = fd


def key(f):
    for ob, pr in (
        (lead, 'location'), (co, 'location'), (co, 'rotation_quaternion'), (c, 'lens'), (c.dof, 'focus_distance'), (rig, 'location')
    ):
        ob.keyframe_insert(pr, frame=f)


OFF = 1000
R0 = min(FR)
R1 = max(FR)
qprev = None
for f in range(R0 - 1, R1 + 2):
    if A['shot'] == 'sweep':
        u = min(1, max(0, f / (N_SWEEP - 1)))
        p, aim, fov, fd = view(u)
        rig.location = lead.location = (0, 0, 0)
    else:
        # car layer: the car stands still in its own picture, only the wheels blur
        p, aim, fov, fd = view(1)
        g = surge(f) if A['surge'] else 0
        ff = FR[0] if A['layer'] == 'car' else f
        lead.location = (g, 0, 0)
        rig.location = (dist(ff) - g, 0, 0)
    pose(p, aim, fov, fd)
    if qprev and qprev.dot(co.rotation_quaternion) < 0:
        co.rotation_quaternion.negate()
    qprev = co.rotation_quaternion.copy()
    key(f + OFF)


def curves(idb):
    ad = idb.animation_data
    if not ad or not ad.action:
        return []
    try:
        return list(ad.action.fcurves)
    except AttributeError:
        return [fc for l in ad.action.layers for st in l.strips for cb in st.channelbags for fc in cb.fcurves]


for idb in (co, c, rig, lead):
    for fc in curves(idb):
        for k in fc.keyframe_points:
            k.interpolation = 'LINEAR'

# wheels at racing speed: about 38 turns a second, so half a turn or more inside one exposure.
# smear= sets a shorter blur instead (radians), and turn= where the wheel stands: the frames of a wheel that is seen turning
if A['wheels']:
    for o in coll('Car').objects:
        if o.name.startswith('Spin'):
            for f in range(R0 - 1, R1 + 2):
                q = A['turn'] + A['smear'] / 0.8333 * (f - R0) if A['smear'] else 2.7 * (f - R0)
                o.rotation_euler = (0, q * (1 if o.parent.name.endswith('R') else -1), 0)
                o.keyframe_insert('rotation_euler', frame=f + OFF)
            for fc in curves(o):
                for k in fc.keyframe_points:
                    k.interpolation = 'LINEAR'
if not A['masts']:
    for o in coll('Drive').objects:
        if o.type == 'LIGHT' and o.location.y < 0:
            o.hide_render = True
r = sc.render
r.engine = 'CYCLES'
pf = bpy.context.preferences.addons['cycles'].preferences
pf.compute_device_type = 'METAL'
pf.get_devices()
[setattr(d, 'use', d.type == 'METAL') for d in pf.devices]
cy = sc.cycles
cy.device = 'GPU'
cy.samples = A['s']
cy.use_adaptive_sampling = True
cy.adaptive_threshold = 0.012
cy.use_denoising = True
cy.denoiser = 'OPENIMAGEDENOISE'
cy.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
cy.denoising_use_gpu = True
cy.max_bounces = 8
cy.glossy_bounces = 5
cy.volume_bounces = 1
cy.sample_clamp_indirect = 6
cy.volume_step_rate = 2
cy.seed = A['seed']
r.use_persistent_data = True
r.use_motion_blur = bool(A['blur'])
r.motion_blur_shutter = 0.5 if A['shot'] == 'sweep' else 0.8333
r.resolution_x = A['w']
r.resolution_y = round(A['w'] * 0.6)
r.resolution_percentage = 100
sc.view_settings.view_transform = 'AgX'
r.image_settings.media_type = 'MULTI_LAYER_IMAGE' if hasattr(r.image_settings, 'media_type') and A['layer'] != 'car' else 'IMAGE'
r.image_settings.file_format = 'OPEN_EXR' if A['layer'] == 'car' else 'OPEN_EXR_MULTILAYER'
r.image_settings.color_depth = '16'

# mist = where there is only sky
vl = bpy.context.view_layer
vl.use_pass_mist = True
sc.world.mist_settings.start = 1000
sc.world.mist_settings.depth = 500
sc.world.mist_settings.falloff = 'LINEAR'
if A['crop']:
    r.use_border = True
    r.use_crop_to_border = True
    r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = [float(v) for v in A['crop'].split(',')]
carobs = [o for o in coll('Car').objects if o.type == 'MESH']
if A['layer'] == 'bg':
    for o in carobs:
        o.visible_camera = False
if A['layer'] == 'car':
    r.film_transparent = True
    r.image_settings.color_mode = 'RGBA'
    for n in ('Track', 'Straight', 'Drive', 'Haze', 'Rivals'):
        for o in coll(n).objects:
            if n == 'Haze':
                o.hide_render = True
            elif o.type == 'MESH':
                o.is_holdout = True
os.makedirs(A['out'], exist_ok=True)
print('built', round(time.time() - t0, 1), 's; objects', len(bpy.data.objects), '; flashes at', sorted((a for _, a in FL)), flush=True)
for f in FR:
    if A['layer'] == 'car' and A['shot'] == 'go':
        rig.animation_data_clear()
        rig.location = (dist(f), 0, 0)
    t = f / FPS
    on = [A['shot'] == 'sweep' and t >= 0.9 + 0.62 * i for i in range(5)]
    for (q, l), v in zip(RED, on):
        q.default_value = 40.0 if v else 0.0
        l.energy = A['red'] if v else 0.0
    r.filepath = f"{A['out']}/{f:03d}.exr"
    if os.path.exists(r.filepath):
        continue
    flashes(f if A['shot'] == 'sweep' else 106 + f)
    sc.frame_set(f + OFF)
    t1 = time.time()
    bpy.ops.render.render(write_still=True)
    print(f'frame {f}: {time.time() - t1:.1f} s' + ('' if A['shot'] == 'sweep' else f'  x={dist(f):.1f} m  {kmh(f):.0f} km/h'), flush=True)
