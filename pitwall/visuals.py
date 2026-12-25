"""Six small animated scenes, one per project. Each returns (defs, css, body) for a 490 x 190 area."""
import math
import random
from kit import *

VW, VH = 490, 190


def lg(i, *stops, v=True):
    ax = 'x1="0" y1="0" x2="0" y2="1"' if v else ""
    return f'<linearGradient id="{i}" {ax}>' + "".join(
        f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in stops) + "</linearGradient>"


def rg(i, *stops):
    return f'<radialGradient id="{i}">' + "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in stops) + "</radialGradient>"


def bg(a, b):
    return lg("bg", (0, a, 1), (1, b, 1)), rect(0, 0, VW, VH, "url(#bg)")


def line(pts, col, w=1.5, extra=""):
    return f'<path d="M{"L".join(f"{n(x)} {n(y)}" for x, y in pts)}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="round" stroke-linejoin="round" {extra}/>'


def dot(x, y, r, col, extra=""):
    return f'<circle cx="{n(x)}" cy="{n(y)}" r="{n(r)}" fill="{col}" {extra}/>'


def sakshyam():
    """City map with area-level signals; only the checked one is raised."""
    d, b = bg("#17171A", "#0C0C0E")
    css = "@keyframes q{0%{transform:scale(.25);opacity:.9}100%{transform:scale(1);opacity:0}}.q{animation:q 3s ease-out infinite;transform-box:fill-box;transform-origin:center}@keyframes c{0%{transform:translateX(-90px)}100%{transform:translateX(560px)}}.c{animation:c 6s linear infinite}"
    r = random.Random(12)
    for i in range(-3, 16):
        for j in range(-1, 8):
            x, y = i * 40 + j * 11, j * 30 - i * 3
            w, h = r.uniform(25, 34), r.uniform(16, 24)
            b += f'<path d="M{n(x)} {n(y)}l{n(w)} -2 {n(h * .35)} {n(h)} -{n(w)} 2Z" fill="{r.choice(("#26262A", "#202024", "#2D2D32", "#1B1B1E"))}"/>'
    b += '<path d="M-10 150C90 128 130 60 220 74S380 150 500 92" fill="none" stroke="#5A5A62" stroke-width="11" opacity=".5"/><path d="M60 -10L170 200M330 -10L300 200" stroke="#77777E" stroke-width="3.5" opacity=".45"/>'
    d += rg("am", (0, "#B9B9C0", .75), (1, "#B9B9C0", 0)) + rg("rd", (0, "#FF4A55", .95), (1, "#FF4A55", 0)) + lg("sc", (0, "#FFFFFF", 0), (1, "#FFFFFF", .35), v=False)
    for x, y, q in ((92, 58, 40), (206, 134, 46), (418, 132, 38), (396, 38, 30)):
        b += dot(x, y, q, "url(#am)") + dot(x, y, 4, "#FFFFFF")
    b += dot(300, 80, 62, "url(#rd)")
    for i in range(3):
        b += f'<circle class="q" style="animation-delay:{i}s" cx="300" cy="80" r="68" fill="none" stroke="#FF8088" stroke-width="2"/>'
    b += dot(300, 80, 13, "#FF3B48") + '<path d="M294 80l4.4 4.6 8-9" fill="none" stroke="#fff" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>'
    b += f'<g class="c">{rect(-10, 0, 80, VH, "url(#sc)")}</g>'
    return d, css, b


def kavrix():
    """Aerial crowd view: density heat rising where people compress."""
    d, b = bg("#1A1A1D", "#0C0C0E")
    d += rg("h1", (0, "#FF2A36", .85), (.4, "#C4141F", .55), (.75, "#6A0B13", .22), (1, "#6A0B13", 0)) + rg("h2", (0, "#6A0B13", .55), (1, "#6A0B13", 0))
    css = "@keyframes z{0%,100%{transform:scale(.8);opacity:.65}50%{transform:scale(1.08);opacity:1}}.z{animation:z 5s ease-in-out infinite;transform-box:fill-box;transform-origin:center}@keyframes m{0%,100%{transform:translate(0,0)}50%{transform:translate(9px,-3px)}}.m{animation:m 5s ease-in-out infinite}.k{animation:m 7s ease-in-out infinite reverse}@keyframes x{0%,100%{transform:translateY(0)}50%{transform:translateY(150px)}}.x{animation:x 7s ease-in-out infinite}"
    b += '<path d="M0 26L490 4M0 172L490 186" stroke="#FFFFFF" stroke-width="2" opacity=".35"/>'
    b += f'<ellipse class="z" cx="318" cy="96" rx="112" ry="78" fill="url(#h1)"/><ellipse class="z" style="animation-delay:-2s" cx="122" cy="112" rx="86" ry="54" fill="url(#h2)"/>'
    r = random.Random(4)
    for cls, col in (("m", "#FFFFFF"), ("k", "#B9B9C0")):
        p = ""
        for _ in range(185):
            if r.random() < .55:
                x, y = r.gauss(318, 48), r.gauss(96, 32)
            else:
                x, y = r.uniform(8, 482), r.uniform(28, 170)
            if 4 < x < 486 and 14 < y < 182:
                p += f"M{n(x)} {n(y)}h0"
        b += f'<path class="{cls}" d="{p}" stroke="{col}" stroke-width="4.6" stroke-linecap="round"/>'
    b += '<path d="M222 50V30H244M392 30H414V50M414 142V162H392M244 162H222V142" fill="none" stroke="#fff" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>'
    b += '<g class="x"><path d="M0 20H490" stroke="#FF5A5F" stroke-width="1.6" opacity=".75"/></g>'
    return d, css, b


SCENES = {"sakshyam": sakshyam, "kavrix": kavrix}
