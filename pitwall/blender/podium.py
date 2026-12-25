"""The winner's scene behind the Vantage card: car 44 on a lit podium under a big screen.
blender -b -P podium.py -- out=FILE.exr phone=0|1 scale=1 s=200        (scale=1 is 1000 pixels wide)
Positions come in card units, so the chart drawn by panels.py lands exactly on the screen. The camera looks straight ahead,
which keeps the screen a true rectangle."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from studio import *
from studio import sc
A = args(out='podium.exr', phone=0, scale=1.0, s=200)
ph = A['phone']

# card size, horizon, car centre, card units per metre at the car, and the screen's rectangle
U, VV, HY, CX, SC = (500, 650, 424, 246, 76) if ph else (1000, 660, 356, 440, 110)
LX, LY, LW, LH = (26, 26, 448, 380) if ph else (516, 36, 448, 380)
D, EY, TURN = 15, 2.05, 30
AX = (U / 2 - CX) / SC
rnd = random.Random(7)


def at(u, v, y):
    """card units to metres at depth y: x, z, and card units per metre there"""
    s = SC * D / (D + y)
    return AX + (u - U / 2) / s, EY - (v - HY) / s, s


M, root = car.build(0.006)
root.rotation_euler = (0, 0, -math.radians(TURN))
FL = -0.16        # the hall floor; the podium's top is 0
PR = 3.6

# hall floor: dark polished concrete
into('Hall')
s = N('hall')
P = s.pos()
worn = s.noise(0.9, 6, 0.6, P)
fine = s.noise(14, 5, 0.65, P)
s.p(color=s.ramp(worn, [(0.3, (0.010, 0.010, 0.011)), (0.7, (0.022, 0.021, 0.022))]),
    rough=s.math('ADD', 0.10, s.math('MULTIPLY', s.math('MULTIPLY', worn, fine), 0.42)), spec=0.5, normal=s.bump(fine, 0.05, 0.002))
obj('Hall', [(-30, -16, FL), (30, -16, FL), (30, 14, FL), (-30, 14, FL)], [(0, 1, 2, 3)], s.m, False)

# back wall: tall dark panels, thin red light in some of the gaps
YW = 6.5
for i in range(-14, 15):
    x = i * 1.3 + 0.35
    s = N(f'panel{i}')
    v = 0.010 + 0.007 * rnd.random()
    s.p(color=(v, v * 0.98, v, 1), rough=s.math('ADD', 0.34, s.math('MULTIPLY', s.noise(2.2, 5, 0.6, s.pos()), 0.22)), metal=0.35)
    box('Panel', (x, YW + 0.1 + (0.03 if i % 2 else 0), 4), (1.272, 0.16, 12.6), s.m, 0.012)
    if i % 3 == 0 and (ph or x > -1):        # none behind the words on the left
        box('Line', (x + 0.65, YW + 0.06, 4), (0.022, 0.05, 12), glow('redline', (1, 0.02, 0.03), 3.2), 0)
box('Skirt', (0, YW - 0.02, FL + 0.07), (60, 0.04, 0.03), glow('skirt', (1, 0.03, 0.045), 9), 0)

# the screen: a metal frame, a dark face for the chart, light along two edges, and hangers
YS = 4.0
x0, z0, k = at(LX, LY, YS)
w, h = LW / k, LH / k
x, z, b = x0 + w / 2, z0 - h / 2, 0.075
metal = flat('frame', (0.05, 0.05, 0.055), 0.32, metal=0.9)
box('Frame', (x, YS + 0.13, z), (w + b * 2, 0.22, h + b * 2), metal, 0.012)
box('Face', (x, YS + 0.012, z), (w, 0.01, h), dark('face', (0.0072, 0.0072, 0.0082)), 0)
for e in (1, -1):
    box('Edge', (x, YS + 0.005, z + e * (h / 2 + b * 0.5)), (w + b * 2, 0.02, 0.018), glow('edge', (1, 0.035, 0.05), 12), 0)
for o in (-0.36, 0.36):
    box('Hanger', (x + o * w, YS + 0.16, z + h / 2 + 2), (0.06, 0.06, 4), metal, 0.004)
area((x, YS - 0.35, z - h / 2 - 0.12), (x - 1, 1, FL), w, 0.12, 60, (1, 0.08, 0.09))

# truss with lamps, just at the top edge
steel = flat('steel', (0.36, 0.36, 0.38), 0.28, metal=1)
if not ph:
    TZ = at(0, 14, 1.6)[1]
    for zz, yy in ((0, 0), (0.26, 0), (0.13, 0.22)):
        cyl('Chord', (0, 1.6 + yy, TZ + zz), 0.024, 40, steel, (1, 0, 0), 16, 0)
    for i in range(-60, 60):
        cyl('Web', (i * 0.26, 1.6, TZ + 0.13), 0.011, 0.37, steel, (0.70, 0, 0.71 if i % 2 else -0.71), 10, 0)

# podium: a low round step with a satin top, a red inlay and a ring of light round the edge
s = N('top')
P = s.pos()
q = s.n('SeparateXYZ', {'Vector': P})
r = s.math('SQRT', s.math('ADD', s.math('MULTIPLY', q.outputs[0], q.outputs[0]), s.math('MULTIPLY', q.outputs[1], q.outputs[1])))
ring = lambda a, b_: s.math('MULTIPLY', s.math('GREATER_THAN', r, a), s.math('LESS_THAN', r, b_))
smear = s.noise(3.5, 7, 0.62, P)
base = s.ramp(smear, [(0.3, (0.028, 0.028, 0.030)), (0.75, (0.050, 0.049, 0.052))])
base = s.mix(ring(3.26, 3.30), base, (0.72, 0.012, 0.022, 1))
base = s.mix(ring(3.19, 3.205), base, (0.5, 0.49, 0.48, 1))
s.p(color=base, rough=s.math('ADD', 0.05, s.math('MULTIPLY', smear, 0.17)), metal=0.3, coat=0.8, coatr=0.04, normal=s.bump(s.noise(60, 3, 0.5, P), 0.03, 0.001))
cyl('Podium', (0, 0, -0.045), PR, 0.09, s.m, (0, 0, 1), 256, 0.012)
cyl('Rim', (0, 0, -0.105), PR - 0.02, 0.035, glow('rim', (1, 0.93, 0.9), 14), (0, 0, 1), 256, 0)
cyl('Base', (0, 0, -0.14), PR + 0.01, 0.04, flat('base', (0.03, 0.03, 0.032), 0.35, metal=0.8), (0, 0, 1), 256, 0.006)

# the P1 board, turned a little towards the car
if not ph:
    g = bpy.data.objects.new('BoardRoot', None)
    coll('Hall').objects.link(g)
    bx, _, _ = at(874, 0, -0.9)
    g.location = (bx, -0.9, FL)
    g.rotation_euler = (0, 0, -0.2)
    bw, bh = 1.06, 1.22
    s = N('p1')
    uv = s.n('TexCoord').outputs['UV']
    pic = s.img('p1.png', uv)
    s.p(color=pic, rough=0.32, coat=0.5, coatr=0.08, emit=pic, glow=0.10)
    parts = [box('BoardBack', (0, 0, 0.24 + bh / 2), (bw + 0.07, 0.05, bh + 0.07), flat('boardedge', (0.78, 0.77, 0.75), 0.4), 0.01),
             obj('Board', [(-bw / 2, -0.027, 0.24), (bw / 2, -0.027, 0.24), (bw / 2, -0.027, 0.24 + bh), (-bw / 2, -0.027, 0.24 + bh)], [(0, 1, 2, 3)], s.m, False,
                 uv=[(0, 0), (1, 0), (1, 1), (0, 1)], fix=False)]
    for o in (-0.36, 0.36):
        parts += [box('Leg', (o, 0.03, 0.15), (0.05, 0.05, 0.34), steel, 0.006), box('Foot', (o, 0, 0.02), (0.07, 0.5, 0.035), metal, 0.008)]
    for o in parts:
        o.parent = g

# confetti that has already landed; panels.py draws the pieces still falling
cols = [flat(f'conf{i}', c, 0.35) for i, c in enumerate(((0.75, 0.012, 0.022), (0.78, 0.76, 0.74), (0.42, 0.008, 0.014), (0.85, 0.05, 0.06)))]
for i in range(110 if ph else 230):
    a, q = rnd.uniform(0, 6.283), math.sqrt(rnd.random()) * (4.2 if ph else 6.4)
    px, py = math.cos(a) * q, math.sin(a) * q * 0.8 - 0.6
    lift = 0 if math.hypot(px, py) < PR - 0.05 else FL
    if abs(math.hypot(px, py) - PR) < 0.06:
        continue
    l, t = rnd.uniform(0.022, 0.04), rnd.uniform(0.014, 0.024)
    up = rnd.uniform(0.002, 0.012)
    o = obj('Bit', [(-l, -t, 0), (0, -t, up), (l, -t, 0), (l, t, up * 0.6), (0, t, up * 1.5), (-l, t, 0)], [(0, 1, 4, 5), (1, 2, 3, 4)], cols[i % 4], False)
    o.location = (px, py, lift + 0.003)
    o.rotation_euler = (rnd.uniform(-0.1, 0.1), rnd.uniform(-0.1, 0.1), rnd.uniform(0, 6.28))

# light on the car: long soft boxes above, red from behind; they leave the wall and the screen dark
into('Lights')
lit = bpy.data.collections.new('Lit')
for o in list(coll('Car').objects) + list(coll('Hall').objects):
    if o.type == 'MESH' and not o.name.startswith(('Panel', 'Line', 'Skirt', 'Frame', 'Face', 'Edge', 'Hanger')):
        lit.objects.link(o)
for o in (area((-0.8, -4.2, 5.2), (0, 0, 0.3), 10, 1.8, 1500), area((0.3, 1.0, 5.6), (0, 0, 0.4), 9, 0.7, 900),
          area((6.8, -6.0, 2.4), (1.8, -1.0, 0.4), 1.6, 2.6, 420), area((-7.0, 2.2, 2.4), (-1, 0, 0.6), 2.5, 2.2, 900, (1, 0.07, 0.05)),
          area((6.6, 3.2, 2.2), (1.5, 0, 0.5), 2.0, 2.0, 500, (1, 0.07, 0.05))):
    o.light_linking.receiver_collection = lit
area((0.2, 5.0, 0.1), (0.2, YW, 1.7), 8, 0.5, 420, (1, 0.02, 0.03))        # washes the foot of the wall behind the car
for i in range(-14, 15):        # small lamps above the panels, grazing down
    if i % 3 != 1:
        o = spot((i * 1.3 + 0.35, YW - 0.35, 5.6), (i * 1.3 + 0.35, YW + 0.05, 2.6), 160, 62, 0.9, 0.05, (1, 0.72, 0.66))
        o.data.volume_factor = 0
top = at(0, -60 if ph else -40, 1.4)[1]
for bx, tx in ((-2.2, -0.6), (2.2, 0.6)) if ph else ((-5.2, -2.6), (-1.6, -0.9), (2.2, 0.9)):
    spot((bx, 1.9, top), (tx, 0.5, 0), 34000, 9, 0.8, 0.05, (1, 0.92, 0.88))
for bx in (-3, 3) if ph else (-6.4, -4.0, 5.9):
    spot((bx, 5.6, top + 1), (bx * 0.8, 5.7, 0), 26000, 7, 0.8, 0.05, (1, 0.03, 0.04))
haze((0, 0, 4), (40, 13, 9), 0.006, 0.3)

f = SC * D                      # lens length in card units
camera((AX, -D, EY), 2 * math.atan(U / 2 / f), (HY - VV / 2) / U, focus=D - 1.1, stop=4.0)
W = round(1000 * A['scale'])
ready(W, round(W * VV / U), A['s'])
shoot(os.path.abspath(A['out']))
