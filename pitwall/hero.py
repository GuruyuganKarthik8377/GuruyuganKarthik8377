"""Hero: the camera sweeps round car 44 on the grid while five lights come on. They go out, and it launches.

The track (track.webp, modelled in track3d.html) and the car (car.webp, modelled in car3d.html) are 3D renders
shot with one camera. The same camera is repeated below, so the moving kerbs line up with the rendered ones.
The sweep (sweep.json, filmed in sweep3d.html, packed by sweep.py) ends on that same view and fades into it. A browser that cannot
play it simply shows the finished scene from the start.
"""
import base64
import json
import math
import random
from kit import *

W, SCENE_H, H, OUT = 1000, 600, 712, 4.4       # OUT: lights out, once the opening camera move has settled
CAR = (100, 270, 830, 230)          # box of car.webp inside the 1000x600 scene

# camera shared with car3d.html and track3d.html
AZ, DIST, CAM_Y, AIM_X, AIM_Y, FOV = math.radians(28), 14, 1.5, .2, .95, math.radians(16.1)


def project(x, y, z):
    """World metres to scene pixels."""
    run = math.sqrt(DIST ** 2 - (CAM_Y - AIM_Y) ** 2)
    cx, cz = AIM_X + run * math.sin(AZ), run * math.cos(AZ)
    tilt = math.asin((CAM_Y - AIM_Y) / DIST)
    flat = -(x - cx) * math.sin(AZ) - (z - cz) * math.cos(AZ)
    side = (x - cx) * math.cos(AZ) - (z - cz) * math.sin(AZ)
    deep = flat * math.cos(tilt) - (y - CAM_Y) * math.sin(tilt)
    up = flat * math.sin(tilt) + (y - CAM_Y) * math.cos(tilt)
    k = SCENE_H / 2 / math.tan(FOV / 2)
    return W / 2 + side / deep * k, SCENE_H / 2 - up / deep * k, k / deep


DEFS = """
<radialGradient id="lamp"><stop offset="0" stop-color="#FF2435" stop-opacity=".55"/><stop offset="1" stop-color="#FF2435" stop-opacity="0"/></radialGradient>
<radialGradient id="flash"><stop offset="0" stop-color="#fff"/><stop offset=".25" stop-color="#fff" stop-opacity=".7"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>
<linearGradient id="title" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#050506" stop-opacity=".6"/><stop offset=".32" stop-color="#050506" stop-opacity=".42"/><stop offset=".54" stop-color="#050506" stop-opacity="0"/></linearGradient>
<linearGradient id="titlefade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff"/><stop offset=".6" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>
<mask id="titlemask"><rect width="1000" height="250" fill="url(#titlefade)"/></mask>
<linearGradient id="kred" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#B3121C"/><stop offset="1" stop-color="#E02A33"/></linearGradient>
<linearGradient id="kwhite" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#CFC9C6"/><stop offset="1" stop-color="#F2EDEA"/></linearGradient>
<linearGradient id="under" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#E5252F" stop-opacity=".4"/><stop offset="1" stop-color="#E5252F" stop-opacity="0"/></linearGradient>
<linearGradient id="deck" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#0D0D0F"/><stop offset="1" stop-color="#0D0D0F"/></linearGradient>
"""

def image(name, x, y, w, h):
    data = base64.b64encode((HERE / name).read_bytes()).decode()
    return f'<image x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="none" href="data:image/{name.rsplit(".", 1)[1]};base64,{data}"/>'


def quad(x0, x1, z0, z1, y=.02):
    pts = [project(x, y, z)[:2] for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]
    return "M" + "L".join(f"{n(a)} {n(b)}" for a, b in pts) + "Z"


def kerbs():
    """Red and white blocks sliding past in true perspective, two metres per loop.

    Kept to two passes a second so the large blocks never flash fast enough to be uncomfortable.
    """
    o = []
    for z0, z1, x0, x1 in ((-8.2, -9.25, -16, 8), (3.8, 4.88, -4, 6)):
        o.append(f'<path d="{quad(x0, x1, z0, z1)}" fill="url(#kred)"/>')
        for x in range(x0 + 1, x1 + 3, 2):
            here, there = quad(x - 1, x, z0, z1), quad(x - 3, x - 2, z0, z1)
            o.append(f'<path d="{here}" fill="url(#kwhite)"><animate attributeName="d" from="{here}" to="{there}" begin="{OUT}s" dur=".5s" repeatCount="indefinite"/></path>')
    return "".join(o)


def rush():
    """Fine light streaks racing back along the asphalt."""
    r, o = random.Random(11), []
    for i in range(26):
        z, ln = r.uniform(-7.6, 3.3), r.uniform(1.2, 4)
        _, _, k = project(0, 0, z)
        a, b = 6 + max(0, -z) * .55, -6 + min(0, z) * 1.1
        w = k * r.uniform(.006, .016)

        def seg(x):
            p, q = project(x, .02, z), project(x + ln, .02, z)
            return f"M{n(p[0])} {n(p[1])}L{n(q[0])} {n(q[1])}"
        d = (a - b + ln) / 15
        o.append(f'<path d="{seg(a)}" stroke="{r.choice(("#FFFFFF", "#FFC9C4", "#FF7A74"))}" stroke-width="{w:.1f}" stroke-linecap="round" opacity="{r.uniform(.10, .26):.2f}">'
                 f'<animate attributeName="d" from="{seg(a)}" to="{seg(b - ln)}" begin="{OUT + r.uniform(0, d):.2f}s" dur="{d:.2f}s" repeatCount="indefinite"/></path>')
    return f'<g fill="none">{"".join(o)}</g>'


def flashes():
    """Cameras going off in the grandstand."""
    r, o = random.Random(4), []
    for i in range(16):
        x, y, d = r.uniform(592, 990), r.uniform(147, 186), r.uniform(4, 8)
        o.append(f'<circle cx="{n(x)}" cy="{n(y)}" r="{r.uniform(3.5, 6):.1f}" fill="url(#flash)" opacity="0">'
                 f'<animate attributeName="opacity" values="0;0;1;0;0" keyTimes="0;.47;.48;.52;1" begin="{OUT + r.uniform(0, 5):.2f}s" dur="{d:.2f}s" repeatCount="indefinite"/></circle>')
    return "".join(o)


def sparks():
    r, o = random.Random(5), []
    x0, y0, _ = project(-1.6, .04, .3)
    for i in range(40):
        burst = i < 26
        dx, up = -r.uniform(120, 330), -r.uniform(6, 58)
        d = r.uniform(.45, .95)
        t = OUT + 1.2 + r.uniform(0, 1.2)
        begin = f"{t:.2f}s;{t + 4.6:.2f}s;{t + 9.4:.2f}s" if burst else f"{t + r.uniform(0, 1):.2f}s"
        count = "3" if burst else "indefinite"
        o.append(f'<path d="M0 0h{n(r.uniform(4, 13))}" stroke="{r.choice(("#FFFFFF", "#FFB3A6", "#FF4A3C"))}" stroke-width="{r.uniform(1, 2):.1f}" stroke-linecap="round" opacity="0">'
                 f'<animateMotion path="M{n(x0 + r.uniform(-8, 40))} {n(y0)}q{n(dx * .5)} {n(up * 1.6)} {n(dx)} {n(up * .2)}" dur="{d:.2f}s" begin="{begin}" repeatCount="{count}"/>'
                 f'<animate attributeName="opacity" values="0;1;.8;0" dur="{d:.2f}s" begin="{begin}" repeatCount="{count}"/></path>')
    return "".join(o)


def spin(x, z):
    """Faint turning light across the spokes, squashed to match the camera angle."""
    cx, cy, k = project(x, .36, z)
    r = .2 * k
    turn = f'<animateTransform attributeName="transform" type="rotate" from="0" to="360" begin="{OUT}s" dur=".5s" repeatCount="indefinite"/>'
    arms = "".join(f'<path d="M0 -6L-2 -{r:.1f}A{r:.1f} {r:.1f} 0 0 1 8 -{r - 1:.1f}Z" fill="#fff" opacity=".13" transform="rotate({a})"/>' for a in range(0, 360, 72))
    return f'<g transform="translate({n(cx)} {n(cy)}) scale({math.cos(AZ):.3f} 1)"><g>{turn}{arms}</g></g>'


LAPS = [(0, 96), (6, 214), (13, 292), (21, 326), (27, 331), (30, 118), (34, 96), (40, 236), (47, 301), (50, 172), (54, 158),
        (61, 262), (68, 311), (72, 324), (75, 148), (79, 122), (87, 246), (94, 302), (97, 112), (100, 96)]


def speed(p):
    p %= 100
    for (a, va), (b, vb) in zip(LAPS, LAPS[1:]):
        if a <= p <= b:
            t = (p - a) / (b - a)
            t = t * t * (3 - 2 * t) if vb < va else 1 - (1 - t) ** 1.7
            return va + (vb - va) * t
    return LAPS[0][1]


def telemetry(live, x1=786, phone=False):
    """Speed and throttle traces scroll left; the big number is the trace value at the playhead.
    Until lights out the car is standing: 0 km/h in first. The trace starts rolling after a short launch."""
    go = OUT + .72
    x0, y0, dur = 214, 514, 16
    tile = x1 - x0
    o = []
    for i in range(5):
        o.append(rect(x0 + tile * i / 4, 508, 1, 80, "#fff", 0, 'opacity=".09"'))

    def yy(v):
        return y0 + 44 - (v - 90) / 245 * 44
    pts = [(x0 + tile * i / 120, yy(speed(i / 1.2))) for i in range(241)]
    line = "M" + "L".join(f"{n(x)} {n(y)}" for x, y in pts)
    thr = "M" + "L".join(f"{n(x0 + tile * i / 60)} {582 if speed(i / .6 + .8) < speed(i / .6) else 570}" for i in range(121))
    roll = f'<animateTransform attributeName="transform" type="translate" from="0 0" to="-{tile} 0" begin="{go}s" dur="{dur}s" repeatCount="indefinite"/>' if live else ""
    o.append(f'<clipPath id="scope"><rect x="{x0}" y="500" width="{tile}" height="96"/></clipPath>'
             f'<g clip-path="url(#scope)"><g>{roll}<path d="{line}L{pts[-1][0]} 562L{x0} 562Z" fill="url(#under)"/>'
             f'<path d="{line}" fill="none" stroke="#FF5A5F" stroke-width="2.4"/><path d="{thr}" fill="none" stroke="#F1EFEE" stroke-width="1.8"/></g></g>')
    o.append(rect(x1 - 1, 504, 2, 88, WHITE) + f'<path d="M{x1 - 6} 500h12l-6 8z" fill="{WHITE}"/>')
    o.append(text("Speed", 40, 526, 14, "#A9A9B0", "semi") + text("km/h", 136, 574, 14, "#A9A9B0", "semi"))
    if not phone:
        o.append(text("Gear", 822, 526, 14, "#A9A9B0", "semi") + text("Throttle", 886, 526, 14, "#A9A9B0", "semi"))
        o.append(rect(886, 562, 78, 10, "#fff", 5, 'opacity=".16"'))
    count = 32

    def frame(i):
        v = speed(i * 100 / count)
        return show(v, min(8, max(2, int((v - 60) / 36) + 1)), speed(i * 100 / count + 1) >= v)

    def show(v, g, up):
        big = text(f"{v:.0f}", 38, 574, 48, WHITE, "semi", track=-1.5)
        return big if phone else (big + text(str(g), 822, 574, 42, WHITE, "semi")
                + rect(886, 562, 78 * (min(1, .35 + v / 420) if up else .08), 10, "#F1EFEE" if up else "#FF3B45", 5))
    if not live:
        return "".join(o) + frame(6)
    o.append(f'<g>{show(0, 1, False)}<set attributeName="visibility" to="hidden" begin="{OUT}s"/></g>')
    for j, v in enumerate((19, 38, 57, 76)):
        o.append(f'<g visibility="hidden">{show(v, 1, True)}<set attributeName="visibility" to="visible" begin="{OUT + j * .18:.2f}s" dur=".18s"/></g>')
    keys = ";".join(f"{j / count:.4f}" for j in range(count))
    for i in range(count):
        vals = ";".join("visible" if j == i else "hidden" for j in range(count))
        o.append(f'<g visibility="hidden"><animate attributeName="visibility" calcMode="discrete" values="{vals}" keyTimes="{keys}" begin="{go}s" dur="{dur}s" repeatCount="indefinite"/>{frame(i)}</g>')
    return "".join(o)


def lights(live):
    o = [rect(752, 44, 208, 52, "#0A0A0C", 12, 'opacity=".85"')]
    for i in range(5):
        x = 780 + i * 38
        o.append(f'<circle cx="{x}" cy="70" r="13" fill="#1D1D20" stroke="#4A4A50" stroke-width="1"/>')
        if live:
            t = .9 + i * .62
            o.append(f'<g opacity="0"><circle cx="{x}" cy="70" r="34" fill="url(#lamp)"/><circle cx="{x}" cy="70" r="13" fill="#FF2434"/><circle cx="{x}" cy="67" r="6" fill="#FF8D92" opacity=".7"/>'
                     f'<set attributeName="opacity" to="1" begin="{t:.2f}s" dur="{OUT - t:.2f}s"/></g>')
    return "".join(o)


def sweep(name='sweep.json'):
    """The opening camera move, one picture per frame. Each stays up a little into the next, so there is never a gap."""
    d = json.loads((HERE / name).read_text())
    fps, last = d['fps'], len(d['frames']) - 1
    return ''.join(
        f'<image width="{W}" height="{SCENE_H}" visibility="hidden" href="data:image/avif;base64,{f}">'
        f'<set attributeName="visibility" to="visible" begin="{i / fps:.3f}s" dur="{OUT + .1 - i / fps if i == last else 2.5 / fps:.3f}s"/></image>'
        for i, f in enumerate(d['frames']))


def hero(live=True, phone=False):
    b = [image("track.webp", 0, 0, W, SCENE_H)]
    car = image("car.webp", *CAR)
    if live:
        b += [flashes(), kerbs(), rush()]
        car += spin(1.75, .95) + spin(-1.75, .95)
        shake = f'<animateTransform attributeName="transform" type="translate" begin="{OUT}s" values="0 0;.4 -.7;-.3 .4;.5 .2;0 0" dur=".37s" repeatCount="indefinite"/>'
        pull = f'<animateTransform attributeName="transform" type="translate" begin="{OUT}s" values="0 0;14 .8;-10 -.6;7 .4;0 0" keyTimes="0;.18;.5;.78;1" calcMode="spline" keySplines=".3 0 .3 1;.4 0 .6 1;.4 0 .6 1;.4 0 .6 1" dur="13s" repeatCount="indefinite"/>'
        b.append(f"<g>{pull}<g>{shake}{car}</g></g>" + sparks())
        b.append(f'<g>{sweep("sweep-phone.json" if phone else "sweep.json")}<animate attributeName="opacity" from="1" to="0" begin="{OUT - .28}s" dur=".28s" fill="freeze"/>'
                 f'<set attributeName="display" to="none" begin="{OUT + .1:.1f}s"/></g>')
        b.append(f'<rect width="{W}" height="{SCENE_H}" fill="#050506" opacity="0"><animate attributeName="opacity" from=".7" to="0" dur=".9s"/></rect>')
    else:
        b.append(car)
    if phone:
        return small(b, live)
    b.append('<rect width="1000" height="250" fill="url(#title)" mask="url(#titlemask)"/>')
    b.append(text("Guruyugan Karthik", 38, 98, 72, WHITE, "semi", track=-2.8))
    b.append(text("AI Security and Blockchain Engineer", 41, 141, 27.5, WHITE, "semi", track=-.5))
    b.append(text(LINE, 42, 177, 21, "#E4E2E4", "semi"))
    b += [lights(live), rect(0, SCENE_H, W, H - SCENE_H, "url(#deck)"), rect(0, SCENE_H, W, 2, ROSSO),
          f'<g transform="translate(0 108)">{telemetry(live)}</g>']
    return svg(W, H, f"Guruyugan Karthik. AI Security and Blockchain Engineer. {LINE}", "".join(b), DEFS)


def small(scene, live):
    """For phones: the same scene at half size, with the name above it at a size you can read."""
    w, top = 500, 128
    b = [rect(0, 0, w, 520, "#0D0D0F"), f'<g transform="translate(-10 {top}) scale(.52)"><clipPath id="shot"><rect width="{W}" height="{SCENE_H}"/></clipPath><g clip-path="url(#shot)">{"".join(scene)}</g></g>',
         f'<rect y="{top}" width="{w}" height="70" fill="url(#top)"/>', text("Guruyugan Karthik", 23, 66, 50, WHITE, "semi", track=-2),
         text("AI Security and Blockchain Engineer", 25, 101, 22.5, WHITE, "semi", track=-.4), text(LINE, 25, 134, 19.5, "#E4E2E4", "semi")]
    end = top + SCENE_H * .52
    b += [rect(0, end, w, 100, "#0D0D0F"), rect(0, end, w, 2, ROSSO), f'<g transform="translate(-10 {end - 424:.0f}) scale(.86)">{telemetry(live, 566, True)}</g>']
    top_ = '<linearGradient id="top" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0D0D0F"/><stop offset="1" stop-color="#0D0D0F" stop-opacity="0"/></linearGradient>'
    return svg(w, 536, f"Guruyugan Karthik. AI Security and Blockchain Engineer. {LINE}", "".join(b), DEFS + top_)


LINE = "I build AI agents that know when to brake."

if __name__ == "__main__":
    out = HERE.parent / "assets"
    (out / "hero.svg").write_text(hero(), encoding="utf-8")
    (out / "hero-still.svg").write_text(hero(False), encoding="utf-8")
    (out / "m-hero.svg").write_text(hero(phone=True), encoding="utf-8")
    (out / "m-hero-still.svg").write_text(hero(False, True), encoding="utf-8")
