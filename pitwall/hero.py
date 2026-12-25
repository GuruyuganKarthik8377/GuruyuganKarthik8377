"""Hero: the camera sweeps round car 44 on the grid while five lights come on. They go out, and it launches.

Everything you see is filmed in 3D (pitwall/blender) and packed into film.json / film-phone.json by film.py.
Up to lights out the film shows whole pictures. After that the world runs past in one layer and the car sits on top in
another, so it stays sharp while everything behind it blurs. The speed part is a loop of 20 frames that joins up with itself.
A browser that cannot play it simply shows the car at speed from the start.
"""
import base64
import json
from kit import *

W, SCENE_H, H, OUT, FPS = 1000, 600, 712, 4.4, 24      # OUT: lights out, once the opening camera move has settled


DEFS = """
<radialGradient id="lamp"><stop offset="0" stop-color="#FF2435" stop-opacity=".55"/><stop offset="1" stop-color="#FF2435" stop-opacity="0"/></radialGradient>
<linearGradient id="title" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#050506" stop-opacity=".6"/><stop offset=".32" stop-color="#050506" stop-opacity=".42"/><stop offset=".54" stop-color="#050506" stop-opacity="0"/></linearGradient>
<linearGradient id="titlefade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff"/><stop offset=".6" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>
<mask id="titlemask"><rect width="1000" height="250" fill="url(#titlefade)"/></mask>
<radialGradient id="calm" cx=".31" cy=".5" r=".5"><stop offset="0" stop-color="#0B0607" stop-opacity=".78"/><stop offset=".5" stop-color="#0B0607" stop-opacity=".56"/><stop offset="1" stop-color="#0B0607" stop-opacity="0"/></radialGradient>
<linearGradient id="under" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#E5252F" stop-opacity=".4"/><stop offset="1" stop-color="#E5252F" stop-opacity="0"/></linearGradient>
<linearGradient id="deck" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#0D0D0F"/><stop offset="1" stop-color="#0D0D0F"/></linearGradient>
"""

def image(name, x, y, w, h):
    data = base64.b64encode((HERE / name).read_bytes()).decode()
    return f'<image x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="none" href="data:image/{name.rsplit(".", 1)[1]};base64,{data}"/>'


def picture(data, x=0, y=0, w=W, h=SCENE_H, kind="avif", extra="", inner=""):
    return f'<image x="{x}" y="{y}" width="{w}" height="{h}" preserveAspectRatio="none" {extra} href="data:image/{kind};base64,{data}">{inner}</image>'


def cut(c, kind="avif", extra="", inner=""):
    return picture(c["data"], c["x"], c["y"], c["w"], c["h"], kind, extra, inner)


def reel(frames, t0, end):
    """One picture per frame. Each stays up a little into the next, so there is never a gap."""
    last = len(frames) - 1
    return "".join(picture(f, extra='visibility="hidden"', inner=f'<set attributeName="visibility" to="visible" begin="{t0 + i / FPS:.3f}s" dur="{end - t0 - i / FPS if i == last else 2.5 / FPS:.3f}s"/>')
                   for i, f in enumerate(frames))


def every(cycle, start, shows):
    """Visible during the given (from, to) stretches of a repeating cycle, in seconds."""
    keys, vals = [0], ["hidden"]
    for a, b in shows:
        if a <= 0:
            vals[0] = "visible"
        else:
            keys.append(a / cycle)
            vals.append("visible")
        if b < cycle - 1e-6:
            keys.append(b / cycle)
            vals.append("hidden")
    return (f'<animate attributeName="visibility" calcMode="discrete" values="{";".join(vals)}" keyTimes="{";".join(f"{k:.5f}" for k in keys)}" '
            f'begin="{start:.3f}s" dur="{cycle:.4f}s" repeatCount="indefinite"/>')


def loop(frames, start):
    """The speed loop. The first frame lies underneath all the time; the others take turns on top of it."""
    n = len(frames)
    return "".join(picture(f, extra='visibility="hidden"', inner=f'<set attributeName="visibility" to="visible" begin="{start:.3f}s"/>' if j == 0 else every(n / FPS, start, [(j / FPS, min(n, j + 2.5) / FPS)]))
                   for j, f in enumerate(frames))


def travelled(f):
    """Metres covered f frames after lights out (same curve as in pitwall/blender/film.py)."""
    t, v, full, p = max(0, f / FPS), 86.4, 3.0, 1.5
    u = min(1, t / full)
    return v * full * (u - (1 - (1 - u) ** (p + 1)) / (p + 1)) + v * max(0, t - full)


def shine(frames, launch):
    """Floodlights rolling over the bodywork: in step with the loop, and at the right places during the launch."""
    n, start, o = len(frames), OUT + launch / FPS, []
    shown = {j: [] for j in range(n)}
    for f in range(12, launch):
        shown[round((travelled(f) - travelled(launch)) / (travelled(launch + 1) - travelled(launch))) % n].append(f)
    for j, c in enumerate(frames):
        if c:
            sets = "".join(f'<set attributeName="visibility" to="visible" begin="{OUT + f / FPS:.3f}s" dur="{1 / FPS:.3f}s"/>' for f in shown[j])
            o.append(cut(c, extra='visibility="hidden"', inner=sets + every(n / FPS, start, [(j / FPS, (j + 1) / FPS)])))
    return "".join(o)


def sparks(frames, start, cycle=12.5, again=5.1):
    """Two showers of sparks in every cycle, when the floor touches the road."""
    return "".join(cut(c, extra='visibility="hidden"', inner=every(cycle, start, [(i / FPS, (i + 1) / FPS), (again + i / FPS, again + (i + 1) / FPS)]))
                   for i, c in enumerate(frames) if c)


def wheels(frames, start):
    """The rims turning: a short loop on top of the car, one step per film frame. The first step stays underneath, so there is never a gap."""
    n = len(frames)
    return "".join(cut(c, "webp", 'visibility="hidden"', f'<set attributeName="visibility" to="visible" begin="{start:.3f}s"/>' if j == 0 else every(n / FPS, start, [(j / FPS, min(n, j + 1.5) / FPS)]))
                   for j, c in enumerate(frames))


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
    count, best = 32, 6         # the still shows the car at speed, so its trace ends at the same 322 km/h
    at = "" if live else f' transform="translate({n(-tile * best / count)} 0)"'
    o.append(f'<clipPath id="scope"><rect x="{x0}" y="500" width="{tile}" height="96"/></clipPath>'
             f'<g clip-path="url(#scope)"><g{at}>{roll}<path d="{line}L{pts[-1][0]} 562L{x0} 562Z" fill="url(#under)"/>'
             f'<path d="{line}" fill="none" stroke="#FF5A5F" stroke-width="2.4"/><path d="{thr}" fill="none" stroke="#F1EFEE" stroke-width="1.8"/></g></g>')
    o.append(rect(x1 - 1, 504, 2, 88, WHITE) + f'<path d="M{x1 - 6} 500h12l-6 8z" fill="{WHITE}"/>')
    o.append(text("Speed", 40, 526, 14, "#A9A9B0", "semi") + text("km/h", 136, 574, 14, "#A9A9B0", "semi"))
    if not phone:
        o.append(text("Gear", 822, 526, 14, "#A9A9B0", "semi") + text("Throttle", 886, 526, 14, "#A9A9B0", "semi"))
        o.append(rect(886, 562, 78, 10, "#fff", 5, 'opacity=".16"'))

    def frame(i):
        v = speed(i * 100 / count)
        return show(v, min(8, max(2, int((v - 60) / 36) + 1)), speed(i * 100 / count + 1) >= v)

    def show(v, g, up):
        big = text(f"{v:.0f}", 38, 574, 48, WHITE, "semi", track=-1.5)
        return big if phone else (big + text(str(g), 822, 574, 42, WHITE, "semi")
                + rect(886, 562, 78 * (min(1, .35 + v / 420) if up else .08), 10, "#F1EFEE" if up else "#FF3B45", 5))
    if not live:
        return "".join(o) + frame(best)
    o.append(f'<g>{show(0, 1, False)}<set attributeName="visibility" to="hidden" begin="{OUT}s"/></g>')
    for j, v in enumerate((19, 38, 57, 76)):
        o.append(f'<g visibility="hidden">{show(v, 1, True)}<set attributeName="visibility" to="visible" begin="{OUT + j * .18:.2f}s" dur=".18s"/></g>')
    keys = ";".join(f"{j / count:.4f}" for j in range(count))
    for i in range(count):
        vals = ";".join("visible" if j == i else "hidden" for j in range(count))
        o.append(f'<g visibility="hidden"><animate attributeName="visibility" calcMode="discrete" values="{vals}" keyTimes="{keys}" begin="{go}s" dur="{dur}s" repeatCount="indefinite"/>{frame(i)}</g>')
    return "".join(o)


def lights(live):
    """The five start lights. They leave the picture once the race is on, as on TV, and the still shows the car already racing."""
    if not live:
        return ""
    gone = OUT + 1.1
    o = [f'<g opacity="0"><set attributeName="opacity" to="1" begin="0s" dur="{gone:.1f}s"/><animate attributeName="opacity" from="1" to="0" begin="{gone:.1f}s" dur=".7s"/>',
         rect(752, 44, 208, 52, "#0A0A0C", 12, 'opacity=".85"')]
    for i in range(5):
        x, t = 780 + i * 38, .9 + i * .62
        o.append(f'<circle cx="{x}" cy="70" r="13" fill="#1D1D20" stroke="#4A4A50" stroke-width="1"/>'
                 f'<g opacity="0"><circle cx="{x}" cy="70" r="34" fill="url(#lamp)"/><circle cx="{x}" cy="70" r="13" fill="#FF2434"/><circle cx="{x}" cy="67" r="6" fill="#FF8D92" opacity=".7"/>'
                 f'<set attributeName="opacity" to="1" begin="{t:.2f}s" dur="{OUT - t:.2f}s"/></g>')
    return "".join(o) + "</g>"


def scene(film, live):
    speed = cut(film["speed"], "webp")
    if not live:
        return [picture(film["still"], kind="webp"), cut(film["sparks"][6]), speed]
    launch, run = film["launch"], film["run"]
    flat_out = OUT + launch / FPS
    grid = cut(film["grid"], extra='visibility="hidden"', inner=f'<set attributeName="visibility" to="visible" dur="{OUT + .26:.2f}s"/><animate attributeName="opacity" from="1" to="0" begin="{OUT + .05:.2f}s" dur=".2s" fill="freeze"/>')
    # the car runs ahead of the camera, then the camera catches up
    ahead = lambda kind, vals: f'<animateTransform attributeName="transform" type="{kind}" calcMode="discrete" values="{";".join(vals)}" begin="{OUT}s" dur="{launch / FPS:.3f}s"/>'
    shake = f'<animateTransform attributeName="transform" type="translate" begin="{OUT + .2:.1f}s" values="0 0;.5 -.7;-.4 .5;.6 .2;-.2 -.4;0 0" dur=".43s" repeatCount="indefinite"/>'
    car = (f'<g>{ahead("translate", [f"{x} {y}" for _, x, y in film["lead"]])}<g>{ahead("scale", [str(k) for k, _, _ in film["lead"]])}'
           f'<g>{shake}{speed}{wheels(film["wheels"], OUT + 1 / FPS)}{grid}{shine(film["shine"], launch)}</g></g></g>')
    # a little hand-held movement once it is flying
    zoom = "".join(f'<animateTransform attributeName="transform" type="{kind}" values="{v}" begin="{OUT}s" dur="2.4s" calcMode="spline" keySplines=".4 0 .6 1" keyTimes="0;1" fill="freeze"{more}/>'
                   for kind, v, more in (("translate", "0 0;-7 -4.2", ""), ("scale", "1;1.014", ' additive="sum"')))
    sway = (f'<animateTransform attributeName="transform" type="translate" begin="{OUT + 1.2:.1f}s" values="0 0;4 1.6;-3 -1.2;2 1;-4 .6;0 0" keyTimes="0;.22;.45;.63;.84;1" calcMode="spline" '
            f'keySplines="{";".join([".4 0 .6 1"] * 5)}" dur="7.3s" repeatCount="indefinite"/>')
    world = picture(film["still"], kind="webp") + loop(run[launch:], flat_out) + reel(run[:launch], OUT, flat_out + .02) + sparks(film["sparks"], OUT + 2.3) + car
    return [f'<g>{zoom}<g>{sway}{world}</g></g>',
            f'<g>{reel(film["sweep"], 0, OUT + .2)}<animate attributeName="opacity" from="1" to="0" begin="{OUT}s" dur=".14s" fill="freeze"/><set attributeName="display" to="none" begin="{OUT + .2:.1f}s"/></g>',
            f'<rect width="{W}" height="{SCENE_H}" fill="#050506" opacity="0"><animate attributeName="opacity" from=".8" to="0" dur=".9s"/></rect>']


def edged(name, s, x, y, size, track=0):
    """Small type over a moving picture: a soft dark edge keeps the letters readable whatever passes behind them."""
    return (f'<defs><path id="{name}" d="{text_d(s, x, y, size, "semi", track=track)}"/></defs><g fill="none" stroke="#0B0607" stroke-linejoin="round">'
            + "".join(f'<use href="#{name}" stroke-width="{w}" stroke-opacity="{o}"/>' for w, o in ((16, .05), (12, .06), (8.5, .07), (5.5, .08), (3, .09)))
            + f'</g><use href="#{name}" fill="{WHITE}"/>')


def hero(live=True, phone=False):
    b = scene(json.loads((HERE / ("film-phone.json" if phone else "film.json")).read_text()), live)
    if phone:
        return small(b, live)
    # a shade behind the tagline: light most of the time, deeper while the lit grandstand passes behind it
    b.append('<rect y="98" width="800" height="132" fill="url(#calm)" opacity=".45">' + (f'<animate attributeName="opacity" values=".45;1;1;.45" keyTimes="0;.2;.8;1" begin="{OUT - 1.9:.1f}s" dur="5s"/>' if live else "") + '</rect>')
    b.append('<rect width="1000" height="250" fill="url(#title)" mask="url(#titlemask)"/>')
    b.append(text("Guruyugan Karthik", 38, 98, 72, WHITE, "semi", track=-2.8))
    b.append(edged("role", "AI Security and Blockchain Engineer", 41, 141, 27.5, -.5))
    b.append(edged("line", LINE, 42, 177, 21))
    b += [lights(live), rect(0, SCENE_H, W, H - SCENE_H, "url(#deck)"), rect(0, SCENE_H, W, 2, ROSSO),
          f'<g transform="translate(0 108)">{telemetry(live)}</g>']
    return svg(W, H, f"Guruyugan Karthik. AI Security and Blockchain Engineer. {LINE}", "".join(b), DEFS)


def small(scene, live):
    """For phones: the same scene at half size, with the name above it at a size you can read."""
    w, top = 500, 128
    b = [rect(0, 0, w, 520, "#0D0D0F"), f'<g transform="translate(-10 {top}) scale(.52)"><clipPath id="shot"><rect width="{W}" height="{SCENE_H}"/></clipPath><g clip-path="url(#shot)">{"".join(scene)}</g></g>',
         f'<rect y="{top - 3}" width="{w}" height="73" fill="url(#top)"/>', text("Guruyugan Karthik", 23, 66, 50, WHITE, "semi", track=-2),
         text("AI Security and Blockchain Engineer", 25, 101, 22.5, WHITE, "semi", track=-.4), text(LINE, 25, 134, 19.5, "#E4E2E4", "semi"),
         f'<g transform="translate({w - 24 - 960 * .56:.1f} {154 - 44 * .56:.1f}) scale(.56)">{lights(live)}</g>']
    end = top + SCENE_H * .52
    b += [rect(0, end, w, 100, "#0D0D0F"), rect(0, end, w, 2, ROSSO), f'<g transform="translate(-10 {end - 424:.0f}) scale(.86)">{telemetry(live, 566, True)}</g>']
    top_ = '<linearGradient id="top" x1="0" y1="0" x2="0" y2="1"><stop offset=".06" stop-color="#0D0D0F"/><stop offset="1" stop-color="#0D0D0F" stop-opacity="0"/></linearGradient>'
    return svg(w, 536, f"Guruyugan Karthik. AI Security and Blockchain Engineer. {LINE}", "".join(b), DEFS + top_)


LINE = "I build AI agents that know when to brake."

if __name__ == "__main__":
    out = HERE.parent / "assets"
    (out / "hero.svg").write_text(hero(), encoding="utf-8")
    (out / "hero-still.svg").write_text(hero(False), encoding="utf-8")
    (out / "m-hero.svg").write_text(hero(phone=True), encoding="utf-8")
    (out / "m-hero-still.svg").write_text(hero(False, True), encoding="utf-8")
