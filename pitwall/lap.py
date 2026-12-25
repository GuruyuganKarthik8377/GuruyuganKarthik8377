"""Section headings. The page is one lap: each heading shows the circuit with the part already covered in red, the last one the flag.

Run `python3 pitwall/lap.py` after changing a heading. GitHub picks the light or dark file to match the visitor's theme.
"""
import math
from kit import *

OUT = HERE.parent / "assets"
STOPS = [("projects", "Projects"), ("blockchain", "Blockchain builds"), ("limits", "Track limits"), ("contributions", "Contributions"),
         ("stack", "Tech stack"), ("source", "Open source"), ("resume", "Resume"), ("radio", "Team radio")]
TRACK = [(142, 70), (146, 46), (112, 46), (124, 22), (98, 6), (84, 33), (62, 33), (54, 8), (14, 12), (6, 38), (28, 50), (12, 70)]     # corners


def circuit(r=9):
    """Straights joined by rounded corners, starting on the main straight."""
    d, m = "M34 70", len(TRACK)
    for i, (x, y) in enumerate(TRACK):
        for (a, b), cmd in ((TRACK[i - 1], "L"), (TRACK[(i + 1) % m], f"Q{x} {y} ")):
            far = math.dist((x, y), (a, b))
            k = min(r, far * .45) / far
            d += f"{cmd}{n(x + (a - x) * k)} {n(y + (b - y) * k)}"
    return d + "Z"


def heading(k, slug, label, light):
    W, H, path, done = 1000, 92, circuit(), (k + 1) / len(STOPS)
    ink, grey, back = ("#16161A", "#C3C3CA", "#fff") if light else (WHITE, "#46464E", "#0D1117")
    css = f"@keyframes d{{0%{{offset-distance:{100 * k / len(STOPS):.1f}%}}45%,100%{{offset-distance:{100 * done:.1f}%}}}}.d{{animation:d 5s cubic-bezier(.4,0,.2,1) infinite}}"
    b = text(label, 0, 67, 55, ink, "semi", track=-2)
    b += f'<g transform="translate(848 7)"><path d="{path}" fill="none" stroke="{grey}" stroke-width="6" stroke-linejoin="round"/>'
    b += f'<path d="{path}" fill="none" stroke="{RED}" stroke-width="6" stroke-linecap="round" stroke-linejoin="round" pathLength="100" stroke-dasharray="{100 * done:.1f} 100"/>'
    if done < 1:
        b += rect(32.5, 63, 3, 14, ink)
        b += f'<circle class="d" r="6.5" fill="{ink}" stroke="{RED}" stroke-width="3" style="offset-path:path(\'{path}\');offset-distance:{100 * done:.1f}%"/>'
    else:       # home: a chequered flag planted on the line
        b += f'<path d="M34 72V34" stroke="{ink}" stroke-width="3" stroke-linecap="round"/>' + rect(34, 32, 32, 20, "#fff", 0, f'stroke="{ink}" stroke-width="1.5"')
        b += "".join(rect(34 + x * 6.4, 32 + y * 6.67, 6.4, 6.67, "#111114") for x in range(5) for y in range(3) if (x + y) % 2)
    (OUT / f"h-{slug}{'-light' if light else ''}.svg").write_text(svg(W, H, label, b + "</g>", "", css, 0), encoding="utf-8")


RED = "#E8202B"

if __name__ == "__main__":
    for k, (slug, label) in enumerate(STOPS):
        heading(k, slug, label, False)
        heading(k, slug, label, True)
