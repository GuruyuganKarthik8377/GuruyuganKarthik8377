"""Shared drawing kit. Text is drawn as outlines because GitHub blocks web fonts in SVGs."""
import json
import re
from pathlib import Path

HERE = Path(__file__).parent
F = json.loads((HERE / "glyphs.json").read_text(encoding="utf-8"))

CARD, LINE = "#121316", "#2A2B31"
ROSSO, GIALLO, PURPLE = "#E5252F", "#E0B100", "#A874E8"
WHITE, GREY, DIM = "#F4F4F6", "#A5A6AF", "#74757F"


def n(v):
    s = f"{v:.1f}"
    return s[:-2] if s.endswith(".0") else s


def width(s, size, font="semi", track=0):
    g, k = F[font]["g"], size / F[font]["upm"]
    return sum(g.get(c, g["?"])[0] * k + track for c in s) - track


def text_d(s, x, y, size, font="semi", anchor="start", track=0):
    g, k = F[font]["g"], size / F[font]["upm"]
    if anchor != "start":
        x -= width(s, size, font, track) * (0.5 if anchor == "middle" else 1)
    out = []
    for c in s:
        adv, cmds = g.get(c, g["?"])
        for cmd in cmds:
            pts = cmd[1:]
            out.append(cmd[0] + " ".join(
                f"{n(x + pts[i] * k)} {n(y - pts[i + 1] * k)}" for i in range(0, len(pts), 2)))
        x += adv * k + track
    return "".join(out)


def text(s, x, y, size, fill=WHITE, font="semi", anchor="start", track=0, extra=""):
    return f'<path fill="{fill}" {extra} d="{text_d(s, x, y, size, font, anchor, track)}"/>'


def wrap(s, size, maxw, font="semi"):
    lines, cur = [], ""
    for w in s.split():
        t = f"{cur} {w}".strip()
        if cur and width(t, size, font) > maxw:
            lines.append(cur)
            cur = w
        else:
            cur = t
    return lines + [cur]


def rect(x, y, w, h, fill, rx=0, extra=""):
    return f'<rect x="{n(x)}" y="{n(y)}" width="{n(w)}" height="{n(h)}" rx="{rx}" fill="{fill}" {extra}/>'


def cell(s, cols, i, total=1000, gut=10):
    """Fit a finished picture into column i of a row, with the gap between columns built into the picture.

    GitHub can only size images in percent, so equal columns with no space between them (4 x 25%) are the one way
    to get rows that end exactly where the full-width cards do."""
    w, h = (float(v) for v in re.search(r'viewBox="0 0 ([\d.]+) ([\d.]+)"', s).groups())
    full, own = total / cols, (total - gut * (cols - 1)) / cols
    k, off = w / own, i * (own + gut) - i * full
    return re.sub(r'width="[\d.]+" height="[\d.]+" viewBox="[^"]+"', f'width="{full * k:.2f}" height="{h:g}" viewBox="{-off * k:.2f} 0 {full * k:.2f} {h:g}"', s, count=1)


def poly(pts, fill, extra=""):
    return f'<path fill="{fill}" {extra} d="M' + "L".join(f"{n(x)} {n(y)}" for x, y in pts) + 'Z"/>'


def svg(w, h, title, body, defs="", css="", rx=12):
    calm = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">'
            f"<title>{title}</title><style>{css}{calm}</style>"
            f'<defs><clipPath id="frame"><rect width="{w}" height="{h}" rx="{rx}"/></clipPath>{defs}</defs>'
            f'<g clip-path="url(#frame)">{body}</g></svg>')
