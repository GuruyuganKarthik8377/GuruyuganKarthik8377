"""The track-limits replay: car 44 over the white line, seen from above, and a close view of the track's edge for the cards.
blender -b -P replay.py -- out=FILE.exr view=wide|edge layer=bg|all|mask scale=1 s=200
Same layers as garage.py, cut apart by cutout.py. The wide camera is also written out in limits.py, edge(), so the line that lights up
lies exactly on the painted one."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from studio import *
from studio import sc
import world
A = args(out='replay.exr', view='wide', layer='bg', turn=0, scale=1.0, s=200)
WIDE = A['view'] == 'wide'
X0, LINE = -250, -3.45          # a stretch of the circuit without grid slots; where its white line runs
YC = LINE - 1.28                # the car's middle: every wheel is past the line
YAW = math.radians(6)
into('Track')
world.asphalt()
world.marbles()
bpy.data.objects['Marbles'].location.x = X0 - 2
world.kerbs([(-3.72, -4.85, X0 - 60, X0 + 40, 0.02), (8.05, 9.2, X0 - 90, X0 + 60, 0.04)])
world.verges()

if WIDE:
    M, root = car.build(0.006)
    root.location = (X0, YC, 0.018)
    root.rotation_euler = (math.radians(1.1), 0, YAW)      # the far wheels ride on the kerb

# rubber left behind by others who ran wide here
into('Track')
s = N('skid')
UV = s.n('TexCoord').outputs['UV']
V = s.n('Mapping', {'Vector': UV, 'Scale': (3, 9, 1)}).outputs[0]
along, across, _ = s.n('SeparateXYZ', {'Vector': UV}).outputs
soft = s.math('MULTIPLY', s.ramp(along, [(0.05, 0), (0.55, 1)]), s.ramp(across, [(0.0, 0), (0.2, 1), (0.8, 1), (1.0, 0)]))
s.p(color=(0.006, 0.006, 0.007, 1), rough=0.55, alpha=s.math('MULTIPLY', soft, s.ramp(s.noise(2, 6, 0.7, V), [(0.35, 0.25), (0.62, 0.85)])))
for off, x1, wide in ((0.80, -2.6, 0.30), (-0.80, -10.2, 0.30), (2.1, 3.4, 0.24), (0.55, -4.0, 0.22)) if WIDE else ():
    q = np.linspace(0, 1, 40)
    x = x1 - 17 * (1 - q)
    y = YC + off - 0.211 * x + 0.004 * (x1 - x) ** 2 * (0.4 if wide < 0.3 else 0)
    keep = y > LINE + 0.12
    G = np.array([[(X0 + a, b - wide / 2, 0.003), (X0 + a, b + wide / 2, 0.003)] for a, b in zip(x[keep], y[keep])])
    if len(G) > 2:
        u = np.array([[(a, 0), (a, 1)] for a in q[keep]]).reshape(-1, 2)
        grid('Skid', G, s.m, uv=u, fix=False)

# night: a pool of floodlight on the track, a little red in the wet patches, and separate lamps that only shape the car
sc.world = bpy.data.worlds.new('dusk')
into('Lights')
P = lambda x, y, z: (X0 + x, YC + y, z)
if WIDE:
    pool = spot(P(1.5, 7, 17), P(-0.4, 0.4, 0), 34000, 44, 1.0, 0.8, (1, 0.93, 0.88))
    fill = area(P(-14, 4, 14), P(-9, 2, 0), 18, 9, 4200, (1, 0.88, 0.84))
    fill.visible_glossy = pool.visible_glossy = False
    area(P(-2, 32, 13), P(-2, 4, 0), 44, 9, 1700, (1, 0.12, 0.08))
    area(P(-14, 26, 14), P(-9, 4, 0), 14, 5, 700, (1, 0.90, 0.85))
    for o in (area(P(0, 3.5, 7), P(0, 0, 0.3), 9, 1.3, 1500, (1, 0.94, 0.90)), area(P(3.5, -8, 6), P(0, 0, 0.4), 8, 1.6, 1300, (1, 0.94, 0.90)),
              area(P(-8, 3, 3), P(-1, 0, 0.6), 2.4, 2, 500, (1, 0.10, 0.06))):
        o.light_linking.receiver_collection = coll('Car')
else:
    area(P(-6, 9, 14), P(0, 2, 0), 12, 8, 5200, (1, 0.94, 0.90)).visible_glossy = False

W = round(1000 * A['scale'])
if WIDE:
    az, d, cy, tx, ty, tz = math.radians(34), 14, 6, -3.2, 0.45, 0.4       # in the car's own directions, as in limits.py
    run = math.sqrt(d * d - (cy - ty) ** 2)
    turn = lambda x, y: (X0 + x * math.cos(YAW) - y * math.sin(YAW), YC + x * math.sin(YAW) + y * math.cos(YAW))
    cam = camera((*turn(tx + run * math.sin(az), -(tz + run * math.cos(az))), cy), 2 * math.atan(math.tan(math.radians(11.5)) * 1000 / 380), 0, (*turn(tx, -tz), ty), focus=11.5, stop=5.6)
    ready(W, round(W * 0.38), A['s'])
else:
    cam = camera((X0 - 3.2, LINE + 1.1, 8.6), math.radians(82), 0, (X0 + 0.4, LINE + 1.1, 0), focus=9, stop=11)
    cam.rotation_euler.z -= math.radians(5)
    ready(W, round(W * 0.29), A['s'])
b = next(n for n in sc.world.node_tree.nodes if n.type == 'BACKGROUND')
b.inputs[0].default_value = (0.05, 0.025, 0.026, 1)
b.inputs[1].default_value = 0.3

r = sc.render
if WIDE:
    carobs = [o for o in coll('Car').objects if o.type == 'MESH']
    if A['layer'] == 'bg':
        for o in carobs:
            o.hide_render = True
    if A['layer'] == 'mask':
        r.film_transparent = True
        r.image_settings.color_mode = 'RGBA'
        for o in coll('Track').objects:
            o.hide_render = True
    spin(0.42, A['turn'] * math.pi / 20)      # turn=1 to 4: the next steps of an eighth of a turn, only the part round the wheels
    from bpy_extras.object_utils import world_to_camera_view as see
    sc.view_layers[0].update()
    pts = [see(sc, cam, o.matrix_world @ Vector(c)) for o in carobs for c in o.bound_box]
    print('at', [round(v, 1) for v in (min(p.x for p in pts) * 1000, (1 - max(p.y for p in pts)) * 380, max(p.x for p in pts) * 1000, (1 - min(p.y for p in pts)) * 380)], flush=True)
    rims = []
    for x, y in ((1.75, -0.924), (-1.75, -0.927)):        # the outer faces of the two near rims, for cutout.py
        q = [see(sc, cam, root.matrix_world @ Vector((x + 0.233 * math.cos(t / 20 * math.pi), y, 0.356 + 0.233 * math.sin(t / 20 * math.pi)))) for t in range(40)]
        rims.append([(p.x * 1000, (1 - p.y) * 380) for p in q])
    if A['turn']:
        flat_ = [p for q in rims for p in q]
        r.use_border = True
        r.border_min_x, r.border_max_x = min(p[0] for p in flat_) / 1000 - 0.02, max(p[0] for p in flat_) / 1000 + 0.02
        r.border_min_y, r.border_max_y = 1 - max(p[1] for p in flat_) / 380 - 0.05, 1 - min(p[1] for p in flat_) / 380 + 0.05
    import json
    open(os.path.join(os.path.dirname(os.path.abspath(A['out'])), 'rims.json'), 'w').write(json.dumps(rims))
    here = see(sc, cam, Vector((X0, YC, 0)))
    for dx, dy in ((0, 0), (-9, 1.9), (-7, 1.5)):        # where the car comes from: place on the card and size
        q = see(sc, cam, Vector((X0 + dx, YC + dy, 0)))
        print('at', dx, dy, round(q.x * 1000, 1), round((1 - q.y) * 380, 1), round(here.z / q.z, 3), flush=True)
shoot(os.path.abspath(A['out']))
