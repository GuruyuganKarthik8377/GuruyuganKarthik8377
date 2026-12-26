"""Static-content panels: Vantage, project cards, tech stack and buttons."""
import json
import math
import random
from kit import *
from hero import image

OUT = HERE.parent / "assets"
RED, INK, PANEL, SOFT = "#E8202B", "#0D0D0F", "#151518", "#A9A9B0"

# Edit a line, run `python3 pitwall/panels.py`. Screenshots live in pitwall/shots, cropped, in the apps' own colours, a touch darker.
# Fields: place, slug, name, summary, documented result, tech, team ("" if none to credit).
PAIR = [        # side by side, screenshot on top
    ("P2", "levee", "LEVee", "Pays vetted responders before a hurricane lands. AI advises, fixed rules decide.",
     "Paid 53 h before landfall in a sandbox replay", "Next.js / Claude API / PayPal", ""),
    ("P3", "treadle", "Treadle", "Voice-first co-pilot that helps women's self-help groups price and pay fairly.",
     "491 automated tests, six narrow agents", "TypeScript / Lyzr / Next.js", "Team Good Fellas"),
]
WIDE = [        # full width, screenshot on the right (or a drawing, see ART)
    ("P4", "gateway", "AI Prompt Security Gateway", "Python guardrails that block, mask or allow a prompt before it reaches the model.",
     "Built during my internship at Flextronics", "Python / FastAPI / Presidio", "With Harishram B"),
    ("P5", "dropwise", "DropWise", "Estimates the water behind every AI request, then cuts the waste.",
     "22.5% fewer model calls in a replayed test", "Next.js / Bifrost / Tavily", ""),
    ("", "dusk", "Dusk", "Checks that people are fit for safety-critical shifts, using zero-knowledge proofs.",
     "Scores stay private, only a proof is shared", "FastAPI / React / Midnight", ""),
    ("", "yonder", "Yonder", "A star hunt for live events, built on the Stellar blockchain.",
     "A Rust contract pays each winner at once", "Rust / Three.js", "With Harihara Srinivas T"),
]

ICONS = json.loads((HERE / "icons.json").read_text(encoding="utf-8"))["icons"]
STACK = [       # tyre compound, group, (tool, icon)
    ("SOFT", "AI and agents", [("Python", "python"), ("Claude API", "claude"), ("LangGraph", "langgraph"), ("FastAPI", "fastapi"), ("FAISS", "meta")]),
    ("MEDIUM", "Web and mobile", [("TypeScript", "typescript"), ("Next.js", "nextdotjs"), ("React", "react"), ("Tailwind", "tailwindcss"), ("Three.js", "threedotjs"), ("Flutter", "flutter"), ("Dart", "dart")]),
    ("HARD", "Data and infra", [("Supabase", "supabase"), ("Docker", "docker"), ("GitHub Actions", "githubactions"), ("Firebase", "firebase"), ("Vercel", "vercel")]),
    ("INTER", "Web3", [("Solidity", "solidity"), ("Rust", "rust"), ("Hardhat", "hardhat"), ("ethers.js", "ethers"), ("IPFS", "ipfs"), ("Midnight ZK", "midnight"), ("Stellar", "stellar")]),
]
# no public-domain logo for these two, so they get a plain symbol
ICONS["hardhat"] = "M2 17h20v3H2zM4 15.500a8 8 0 0 1 5-7.400V13h1.500V6h3v7H15V8.100a8 8 0 0 1 5 7.400z"
ICONS["midnight"] = "M12 1a11 11 0 1 0 0 22 11 11 0 0 0 0-22zm0 2.200a8.800 8.800 0 1 1 0 17.600 8.800 8.800 0 0 1 0-17.600zM10.700 6h2.600v2.600h-2.600zM10.700 10.700h2.600v2.600h-2.600zM10.700 15.400h2.600V18h-2.600z"


def chip(label, x, y, end=False):
    w = width(label, 16, "semi") + 24
    x = x - w if end else x
    return rect(x, y, w, 32, "#0D0D0F", 7, 'stroke="#fff" stroke-opacity=".22"') + text(label, x + 12, y + 21.5, 16, WHITE, "semi")


def outline(W, H):
    return f'<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="13" fill="none" stroke="#fff" stroke-opacity=".15" stroke-width="1.5"/>'


ARROW = f'<path d="M0 13L13 0M3 0H13V10" fill="none" stroke="{WHITE}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'


GLOW = '<radialGradient id="glow" cx=".5" cy=".35" r=".8"><stop offset="0" stop-color="#7A1018"/><stop offset=".55" stop-color="#2A0A0E"/><stop offset="1" stop-color="#101013"/></radialGradient>'


def window(slug, x, y, w, h):
    """A real screenshot in a small dark browser frame. h is the picture's height, the bar sits above it."""
    dots = "".join(f'<circle cx="{x + 13 + i * 11}" cy="{y + 9}" r="3" fill="{c}"/>' for i, c in enumerate((RED, "#77777E", "#4A4A50")))
    return (rect(x - 1.5, y - 1.5, w + 3, h + 21, "#000", 9, 'opacity=".45"') + rect(x, y, w, h + 18, "#1E1E22", 8) + dots
            + image(f"shots/{slug}.webp", x, y + 18, w, h) + f'<rect x="{x}" y="{y}" width="{w}" height="{h + 18}" rx="8" fill="none" stroke="#fff" stroke-opacity=".22"/>')


def pair(place, slug, name, desc, result, tech, team):
    """Real screenshot on top, name and summary below. Two of these sit side by side."""
    W, H, top = 490, 408, 226
    defs = ('<linearGradient id="veil" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#141417" stop-opacity="0"/><stop offset="1" stop-color="#141417"/></linearGradient>'
            f'<clipPath id="view"><rect width="{W}" height="{top}"/></clipPath>' + GLOW)
    b = rect(0, 0, W, H, "#141417") + f'<g clip-path="url(#view)">{rect(0, 0, W, top, "url(#glow)")}{window(slug, 30, 22, 430, 198)}</g>' + rect(0, top - 40, W, 40.5, "url(#veil)")
    b += chip(place, 22, 236) + (chip(team, W - 18, 236, True) if team else "")
    b += text(name, 22 + width(place, 16) + 36, 261, 27, WHITE, "semi", track=-.6)
    lines = wrap(desc, 18, W - 46)
    assert len(lines) <= 2, (name, lines)
    for j, ln in enumerate(lines):
        b += text(ln, 22, 292 + j * 24, 18, "#C6C6CC", "semi")
    assert width(result, 17) < W - 62, result
    b += rect(22, 336, 4, 20, RED, 2) + text(result, 36, 352, 17, WHITE, "semi")
    b += text(tech.replace(" / ", " · "), 22, 388, 15, SOFT, "mono") + f'<g transform="translate(451 375)">{ARROW}</g>' + outline(W, H)
    out = svg(W, H, f"{name}. {desc} {result}.", b, defs, "", 14)
    (OUT / f"p-{slug}.svg").write_text(cell(out, 2, [p[1] for p in PAIR].index(slug)), encoding="utf-8")
    (OUT / f"m-{slug}.svg").write_text(out, encoding="utf-8")


def gate():
    """Three prompts from the gateway's own demo meet the gate: one stops, one is masked, one goes through."""
    rows = (("My Aadhaar is 1234 5678 9012", "Blocked", RED, WHITE), ("Call me at 9876543210", "Masked", "#2C2C31", WHITE), ("Explain AI", "Allowed", "#F1EFEE", INK))
    gx, css = 812, "@keyframes v{0%,9%{opacity:.15}13%,92%{opacity:1}100%{opacity:.15}}"
    b = f'<path d="M{gx} 16V210" stroke="{RED}" stroke-width="10" stroke-opacity=".22"/><path d="M{gx} 16V210" stroke="#FF3B45" stroke-width="3"/>'
    for i, (said, verdict, fill, ink) in enumerate(rows):
        y, x0 = 24 + i * 64, 532 - i * 14
        w, end = width(said, 16) + 28, (gx - 4 if i == 0 else gx + 24)
        cy, at = y + 25, i * 1.1
        b += rect(x0, y + 4, w, 42, "#0D0D0F", 10, 'stroke="#fff" stroke-opacity=".2"') + text(said, x0 + 14, cy + 5.5, 16, WHITE, "semi")
        b += f'<path d="M{n(x0 + w + 6)} {cy}H{gx - 6}" stroke="#fff" stroke-opacity=".28" stroke-width="2" stroke-dasharray="3 6"/>'
        if i:
            b += f'<path d="M{gx + 6} {cy}H{gx + 22}" stroke="#fff" stroke-opacity=".28" stroke-width="2" stroke-dasharray="3 6"/>'
        css += f"@keyframes m{i}{{0%{{transform:translateX(0);opacity:0}}2%{{opacity:1}}10%{{transform:translateX({end - x0 - w - 6:.0f}px);opacity:1}}13%,100%{{transform:translateX({end - x0 - w - 6:.0f}px);opacity:0}}}}"
        b += f'<circle cx="{n(x0 + w + 6)}" cy="{cy}" r="5" fill="{"#FF3B45" if i == 0 else WHITE}" opacity="0" style="animation:m{i} 9s {at}s linear infinite"/>'
        b += (f'<g style="animation:v 9s {at}s linear infinite">' + rect(gx + 28, y + 6, 122, 38, fill, 9, 'stroke="#fff" stroke-opacity=".3"' if i == 1 else "")
              + text(verdict, gx + 89, cy + 6, 17, ink, "semi", "middle") + "</g>")
    return b, css, ""


ART = {"gateway": gate}


def wide(place, slug, name, desc, result, tech, team):
    """Full-width card: summary on the left, real screenshot on the right behind a slanted red edge."""
    W, H, px = 1000, 226, 470
    defs = f'<clipPath id="view"><path d="M{px + 34} 0H{W}V{H}H{px - 14}Z"/></clipPath>' + GLOW
    art, css, more = ART[slug]() if slug in ART else (window(slug, px + 82, 14, 396, 180), "", "")
    defs += more
    shot = rect(px - 14, 0, W - px + 14, H, "url(#glow)") + art
    b = rect(0, 0, W, H, "#141417") + f'<g clip-path="url(#view)">{shot}</g><path d="M{px + 34} 0h7L{px - 7} {H}h-7Z" fill="{RED}"/>'
    x = 30
    if place:
        b += chip(place, 30, 22)
        x += width(place, 16) + 24 + 14
    size = min(32, 32 * (px - x) / width(name, 32, "semi", -.8))
    b += text(name, x, 49, size, WHITE, "semi", track=-.025 * size)
    lines = wrap(desc, 18.5, 400)
    assert len(lines) <= 3, (name, lines)
    for j, ln in enumerate(lines):
        b += text(ln, 30, 84 + j * 25, 18.5, "#CFCFD5", "semi")
    lines = wrap(result, 17.5, 390)
    for j, ln in enumerate(lines):
        b += text(ln, 46, 157 + j * 23, 17.5, WHITE, "semi")
    b += rect(30, 141, 4, 23 * len(lines) - 2, RED, 2)
    b += text(tech.replace(" / ", " · "), 30, 202, 15, SOFT, "mono")
    if team:
        b += text(team, 30 + width(tech, 15, "mono") + 18, 202, 15, SOFT, "semi")
    b += outline(W, H)
    (OUT / f"p-{slug}.svg").write_text(svg(W, H, f"{name}. {desc} {result}.", b, defs, css, 14), encoding="utf-8")


def repeats():
    """Vantage's look-through on its own demo portfolio (data/mock and lib/analytics/overlap.ts in that repo).

    Returns every company held more than once with its share of equity by source, and their combined share.
    """
    flexi, midcap, bluechip = 420000 * .95, 280000 * .95, 195000 * .97      # fund value x equity share
    direct = {"HDFC Bank": 200000, "Reliance Industries": 110000, "Infosys": 65000}
    held = {"HDFC Bank": (9.2, 9.5), "ICICI Bank": (8.1, 8.7), "Axis Bank": (5.4, 3.1), "Reliance Industries": (4.8, 7.2),
            "Infosys": (4.1, 5.4), "Bharti Airtel": (3.6, 4.6), "Larsen & Toubro": (3.2, 4.1), "State Bank of India": (3.0, 2.6)}
    equity = flexi + midcap + bluechip + sum(direct.values())
    rows = [(k, [100 * v / equity for v in (direct.get(k, 0), flexi * a / 100, bluechip * b / 100)]) for k, (a, b) in held.items()]
    return sorted(rows, key=lambda r: -sum(r[1])), sum(sum(v) for _, v in rows)


GROW = "@keyframes g{from{transform:scaleX(0)}}.g{transform-box:fill-box;transform-origin:left;animation:g 1.1s cubic-bezier(.2,.8,.2,1) both}"


def finding(x0, y0, w0, h0):
    """What Vantage finds, straight from the app's own demo portfolio, shown on the big screen of the winner's scene."""
    rows, total = repeats()
    b = rect(x0, y0, w0, h0, "url(#screen)", 3)
    b += text(f"{total:.1f}%", x0 + 22, y0 + 52, 42, "#FF4A52", "semi", track=-1.4)
    tx = x0 + 22 + width(f"{total:.1f}%", 42, track=-1.4) + 18
    b += text("of the demo portfolio's equity sits in", tx, y0 + 33, 15, WHITE, "semi") + text(f"{len(rows)} companies it owns more than once", tx, y0 + 53, 15, WHITE, "semi")
    tones, x = ("#77777E", RED, "#F1EFEE"), x0 + 23
    for name, col in zip(("Held directly", "HDFC Flexi Cap", "ICICI Bluechip"), tones):
        b += rect(x, y0 + 75, 11, 11, col, 3) + text(name, x + 18, y0 + 85.5, 14.5, SOFT, "semi")
        x += width(name, 14.5) + 42
    bar, scale = x0 + 184, 186 / sum(rows[0][1])
    for i, (name, parts) in enumerate(rows):
        y, x = y0 + 108 + i * 32, bar
        b += text(name, x0 + 23, y + 14, 15.5, WHITE, "semi") + text(f"{sum(parts):.1f}%", x0 + w0 - 20, y + 14, 15.5, WHITE, "semi", "end")
        segs = ""
        for v, col in zip(parts, tones):
            if v:
                segs += rect(x, y, max(2, v * scale - 2), 18, col, 2)
                x += v * scale
        b += f'<g class="g" style="animation-delay:{.15 + i * .06:.2f}s">{segs}</g>'
    return b


SHOW = (GROW + "@keyframes b{50%{opacity:.25}}.b{animation:b 7s ease-in-out infinite}"
        "@keyframes f{0%{transform:translateY(var(--a)) rotate(0);opacity:0}8%{opacity:1}88%{opacity:1}100%{transform:translateY(var(--z)) rotate(500deg);opacity:0}}.f{transform-box:fill-box;transform-origin:center;animation:f linear infinite}")
SHOW_DEFS = ('<radialGradient id="beam"><stop offset="0" stop-color="#FFEDEA" stop-opacity=".3"/><stop offset="1" stop-color="#FFEDEA" stop-opacity="0"/></radialGradient>'
             '<linearGradient id="screen" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1A1A1E"/><stop offset="1" stop-color="#101012"/></linearGradient>')


def show(w, top, clear, floor, lamps, pieces):
    """What moves in the winner's scene: lamps that breathe, and confetti that only falls below `clear`, away from the words. Without motion it is a frozen moment of the same scene."""
    b = "".join(f'<ellipse class="b" style="animation-delay:-{i * 2.6:.1f}s" cx="0" cy="190" rx="62" ry="230" fill="url(#beam)" transform="translate({x} {top}) rotate({a})"/>' for i, (x, a) in enumerate(lamps))
    r = random.Random(44)
    for i in range(pieces):
        x, y, t = (i + r.random()) * w / pieces, clear + 20 + r.random() * (floor - clear - 60), 5 + r.random() * 5
        hide = 790 < x < 950        # keeps the P1 board clear
        b += (f'<rect class="f" style="--a:{clear - y:.0f}px;--z:{floor + r.random() * 60 - y:.0f}px;animation-duration:{t:.1f}s;animation-delay:-{r.random() * t:.1f}s" x="{x:.0f}" y="{y:.0f}" '
              f'width="{5 + r.random() * 4:.1f}" height="{3 + r.random() * 3:.1f}" fill="{("#E8202B", "#F4F2F0", "#B5121D", "#FF5A60")[i % 4]}"/>') * (not hide)
    return b


def winner():
    """Vantage, the award winner: car 44 on the podium, what it won on the left, what it finds on the big screen."""
    W, H = 1000, 660
    css = SHOW
    b = image("winner.webp", 0, 0, W, H) + rect(-260, -190, 940, 760, "url(#calm)") + show(W, 0, 424, 590, ((-14, -17), (292, -6), (650, 11)), 24) + rect(0, 0, 6, H, RED)
    label = "Jury Recommendation Prize"
    b += rect(40, 38, width(label, 19) + 32, 38, RED, 7) + text(label, 56, 63.5, 19, WHITE, "semi")
    b += text("SEBI Securities Market TechSprint 2026", 41, 107, 18.5, "#D2D0D3", "semi")
    b += text("Vantage", 36, 187, 84, WHITE, "semi", track=-3.6)
    for j, ln in enumerate(("Finds the stocks your mutual funds secretly", "share. Rules do the maths, AI explains it.")):
        b += text(ln, 41, 227 + j * 28, 20.5, "#DEDEE2", "semi")
    b += rect(41, 283, 420, 1, "#fff", 0, 'opacity=".16"')
    for x, big, small in ((41, "1 of 7", "winning entries"), (236, "512", "applications")):
        b += text(big, x - 1, 334, 42, WHITE, "semi", track=-1.4) + text(small, x, 360, 17.5, "#D2D0D3", "semi")
    b += text("Built with Harihara Srinivas T and Harishram B", 41, 404, 17, "#D2D0D3", "semi")

    b += finding(516, 36, 448, 380)
    b += f'<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="13" fill="none" stroke="#fff" stroke-opacity=".14" stroke-width="1.5"/>'
    (OUT / "vantage.svg").write_text(svg(W, H, "Vantage. Jury Recommendation Prize, SEBI Securities Market TechSprint 2026.", b, SHOW_DEFS + '<radialGradient id="calm"><stop offset=".45" stop-color="#0D0D0F" stop-opacity=".66"/><stop offset="1" stop-color="#0D0D0F" stop-opacity="0"/></radialGradient>', css, 14), encoding="utf-8")


def link(label, icon, W):
    """One of the buttons under a project. The live site and the resume get the red one."""
    H, col = 50, "#FF3B45"
    marks = {"live": f'<circle r="5" fill="{col}"/><circle r="5" fill="none" stroke="{col}" class="p"/>',
             "video": f'<path d="M-4.500 -6.500L7 0L-4.500 6.500Z" fill="{col}"/>',
             "guide": f'<path d="M-6 -4.500H6M-6 0H6M-6 4.500H2" stroke="{col}" stroke-width="2" stroke-linecap="round"/>',
             "shots": f'<rect x="-7" y="-5.500" width="14" height="11" rx="2" fill="none" stroke="{col}" stroke-width="1.8"/><path d="M-5 4L-1 -.5L1.500 2L3.500 0L6 3" fill="none" stroke="{col}" stroke-width="1.6"/>',
             "code": f'<path d="M-3 -5.500L-8 0L-3 5.500M3 -5.500L8 0L3 5.500" fill="none" stroke="{col}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>',
             "in": f'<rect x="-8" y="-8" width="16" height="16" rx="3" fill="{col}"/><path d="M-4.300 -1V4.500M-.500 4.500V-1M-.500 1.500C-.500 -1.800 4.300 -1.800 4.300 1.500V4.500" fill="none" stroke="#19191C" stroke-width="2"/><circle cx="-4.300" cy="-4" r="1.300" fill="#19191C"/>',
             "mail": f'<rect x="-8" y="-6" width="16" height="12" rx="2" fill="none" stroke="{col}" stroke-width="1.8"/><path d="M-7 -4.500L0 1L7 -4.500" fill="none" stroke="{col}" stroke-width="1.8"/>',
             "flag": f'<path d="M-6 8V-7H7L4 -2.500L7 2H-6" fill="none" stroke="{col}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>',
             "branch": f'<path d="M-4 -4V4M-4 2C-4 -1 4 1 4 -3" fill="none" stroke="{col}" stroke-width="1.8"/><circle cx="-4" cy="-6" r="2.300" fill="{col}"/><circle cx="-4" cy="6" r="2.300" fill="{col}"/><circle cx="4" cy="-5" r="2.300" fill="{col}"/>',
             "cv": f'<path d="M-6 -8H2L6.500 -3.500V8H-6Z" fill="none" stroke="{col}" stroke-width="1.8" stroke-linejoin="round"/><path d="M-2.800 0H3.300M-2.800 3.600H3.300" stroke="{col}" stroke-width="1.6" stroke-linecap="round"/>',
             "down": f'<path d="M0 -7.500V2.500M-4.500 -1.500L0 3L4.500 -1.500M-7 7H7" fill="none" stroke="{col}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>',
             "award": f'<path d="M0 -7L2.100 -2.500L7 -2L3.300 1.300L4.400 6.200L0 3.600L-4.400 6.200L-3.300 1.300L-7 -2L-2.100 -2.500Z" fill="{col}"/>'}
    marks["pdf"], marks["contract"] = marks["cv"], marks["code"]
    css = "@keyframes p{from{r:5px;opacity:.9}to{r:13px;opacity:0}}.p{animation:p 1.8s ease-out infinite}"
    size, hot = 18.5, icon in ("live", "pdf")
    x = (W - width(label, size) - 26) / 2
    defs = '<linearGradient id="f" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5E1017"/><stop offset="1" stop-color="#3A0B10"/></linearGradient>' if hot else ""
    b = rect(0, 0, W, H, "url(#f)" if hot else "#19191C") + f'<g transform="translate({n(x + 7)} {H / 2})">{marks[icon]}</g>' + text(label, x + 26, H / 2 + 6.5, size, WHITE, "semi")
    b += f'<rect x=".75" y=".75" width="{W - 1.5:.2f}" height="{H - 1.5}" rx="9" fill="none" stroke="{"#FF4A52" if hot else "#fff"}" stroke-opacity="{.6 if hot else .16}" stroke-width="1.5"/>'
    return svg(f"{W:.2f}", H, label, b, defs, css, 10)


LABEL = {"live": "Live app", "video": "Demo video", "guide": "Demo guide", "shots": "Screenshots", "code": "Source code", "contract": "Smart contract", "award": "SEBI results",
         "in": "LinkedIn", "mail": "Email", "flag": "Projects", "branch": "Open source", "cv": "Resume", "pdf": "Open resume", "down": "Download PDF"}
SHORT = {"live": "app", "video": "video", "guide": "guide", "shots": "shots", "contract": "contract"}       # after the project's name, on phones
ROWS = [        # every row of buttons on the page. A name says which project it belongs to when two share a row
    ("in", "mail", "cv", "flag", "branch"), ("pdf", "down"), ("live", "video", "code", "award"), ("guide", "code"), ("video", "code"), ("live", "shots"), ("live", "shots", "code"),
    ("live LEVee", "video LEVee", "live Treadle", "video Treadle"), ("guide Sakshyam", "shots Sakshyam", "live Kavrix", "guide Kavrix"), ("contract Trust-Pay", "contract DHRW"),
]


def links():
    for row in ROWS:
        cols = len(row)
        for i, item in enumerate(row):
            icon, _, who = item.partition(" ")
            (OUT / f"l-{icon}-{cols}{i + 1}.svg").write_text(cell(link(LABEL[icon], icon, (1000 - 10 * (cols - 1)) / cols), cols, i), encoding="utf-8")
            alone = cols % 2 and i == cols - 1          # phones: two to a row, and a last odd one gets the row to itself
            label = f"{who} {SHORT[icon]}" if who else LABEL[icon]
            name = f"t-{icon}{'-' + who.lower() if who else ''}-{'11' if alone else f'2{i % 2 + 1}'}"
            out = link(label, icon, 500 if alone else 245)
            (OUT / f"{name}.svg").write_text(out if alone else cell(out, 2, i % 2, 500), encoding="utf-8")


COMPOUND = {"SOFT": "#E8202B", "MEDIUM": "#FFD12E", "HARD": "#F4F4F6", "INTER": "#3DB54A"}


def tyre(compound, spokes=10):
    """A tyre seen side on, 84 units across: compound name and colour band on the sidewall, matching rim. The intermediate has rain grooves cut into its edge."""
    col, size, base = COMPOUND[compound], 11, 30.2
    t = '<circle r="42" fill="url(#rub)"/><circle r="41.4" fill="none" stroke="#6C6E7C" stroke-width="1" opacity=".7"/>'
    if compound == "INTER":
        t += "".join(f'<path d="M-1.6 -42.6L1.6 -37.4" stroke="{INK}" stroke-width="2.2" transform="rotate({k * 12})"/>' for k in range(30))
    span = width(compound, size, "semi", 1.2) / 34
    a, r = span / 2 + .16, 34.2
    for turn in (0, 180):
        x, y = r * math.sin(a), -r * math.cos(a)
        t += f'<path d="M{x:.2f} {y:.2f}A{r} {r} 0 0 1 {x:.2f} {-y:.2f}" fill="none" stroke="{col}" stroke-width="4.6" transform="rotate({turn})"/>'
        at = -span / 2
        for c in compound:
            w = width(c, size) / 34
            t += f'<g transform="rotate({turn + math.degrees(at + w / 2):.1f})">{text(c, 0, -base, size, col, "semi", "middle")}</g>'
            at += w + 1.2 / 34
    t += f'<circle r="26.500" fill="#08080A"/><circle r="24.500" fill="url(#disc)" stroke="{col}" stroke-width="2.400"/>'
    for k in range(spokes):
        t += f'<path d="M-1.700 -6L-3.600 -22.500H2.200L1.700 -6Z" fill="#9A9CAA" opacity=".65" transform="rotate({k * 360 / spokes:.0f})"/>'
    return t + f'<circle r="6" fill="#12131C" stroke="#8A8C99"/><circle r="2.600" fill="{col}"/>'


def stack():
    """Four tyres, four disciplines: the three dry compounds and the intermediate for a wet track. Each tool is a key that lights up in turn, like a start sequence."""
    W, x0, x1, pitch = 1000, 262, 970, 112
    H = 22 + pitch * len(STACK) + 6
    css = "@keyframes r{to{transform:rotate(360deg)}}@keyframes g{0%,24%,100%{opacity:0}5%{opacity:1}}.g{opacity:0;animation:g 9s linear infinite}"
    defs = ('<radialGradient id="rub"><stop offset=".6" stop-color="#2C2C30"/><stop offset="1" stop-color="#08080A"/></radialGradient>'
            '<linearGradient id="disc" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#4A4A50"/><stop offset=".5" stop-color="#1A1A1D"/><stop offset="1" stop-color="#36363B"/></linearGradient>'
            '<linearGradient id="key" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#25252A"/><stop offset="1" stop-color="#151518"/></linearGradient>'
            '<linearGradient id="lit" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#E8202B" stop-opacity=".18"/><stop offset="1" stop-color="#E8202B" stop-opacity=".85"/></linearGradient>'
            '<pattern id="weave" width="8" height="8" patternUnits="userSpaceOnUse"><path d="M0 0h4v4H0zM4 4h4v4H4z" fill="#fff" opacity=".035"/></pattern>')
    b = rect(0, 0, W, H, INK) + rect(0, 0, W, H, "url(#weave)")
    k = 0
    for i, (compound, group, items) in enumerate(STACK):
        y = 22 + i * pitch
        b += f'<path d="M22 {y + 10}a10 10 0 0 1 10-10H246L226 {y + 94}H32a10 10 0 0 1-10-10Z" fill="#17171A" stroke="#fff" stroke-opacity=".1"/><path d="M246 {y}h8L234 {y + 94}h-8Z" fill="{RED}"/>'
        b += f'<g transform="translate(69 {y + 47})"><g style="animation:r {2.6 + i * .5:.1f}s linear infinite">{tyre(compound)}</g></g>'
        lines = group.split(" and ")
        lines = [lines[0], "and " + lines[1]] if len(lines) > 1 else lines
        for j, ln in enumerate(lines):
            b += text(ln, 121, y + 53 + (j - (len(lines) - 1) / 2) * 23, 19, WHITE, "semi", track=-.3)
        w = (x1 - x0 + 8) / len(items)
        for j, (name, icon) in enumerate(items):
            x, kw = x0 + j * w, w - 8
            size = min(15, 15 * (kw - 10) / width(name, 15))
            b += rect(x, y + 2, kw, 94, "#050506", 11) + rect(x, y, kw, 92, "url(#key)", 11, 'stroke="#fff" stroke-opacity=".12"')
            b += f'<g class="g" style="animation-delay:{k * .36:.2f}s">{rect(x, y, kw, 92, "url(#lit)", 11, f"""stroke="#FF5A60" """)}</g>'
            b += f'<path d="{ICONS[icon]}" fill="{WHITE}" transform="translate({n(x + kw / 2 - 16)} {y + 17}) scale(1.333)"/>'
            b += text(name, x + kw / 2, y + 73, size, "#E4E4E8", "semi", "middle") + rect(x + kw / 2 - 12, y + 83, 24, 2.6, RED, 1.3)
            k += 1
    b += f'<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="13" fill="none" stroke="#fff" stroke-opacity=".12" stroke-width="1.5"/>'
    (OUT / "stack.svg").write_text(svg(W, H, "Tech stack, one tyre per discipline", b, defs, css, 14), encoding="utf-8")


def button(i, slug, label, note, mark, primary=False, W=320):
    """Contact button: icon tile, label, note and an arrow, on a plate with one cut corner."""
    H, cut = 104, 24
    shape = f"M13 1H{W - 13}a12 12 0 0 1 12 12V{H - cut}L{W - cut} {H - 1}H13a12 12 0 0 1-12-12V13a12 12 0 0 1 12-12Z"
    fill, tile, ink, soft = ("url(#f)", "#fff", "#C41822", "#FFD9DB") if primary else ("url(#f)", RED, WHITE, SOFT)
    top, low = ("#E3222D", "#A9101A") if primary else ("#212125", "#131316")
    css = ("@keyframes a{0%,60%,100%{transform:translateX(0)}75%{transform:translateX(7px)}}.a{animation:a 2.6s ease-in-out infinite}"
           "@keyframes l{from{transform:translateX(-120px)}to{transform:translateX(520px)}}.l{animation:l 3.4s linear infinite}")
    defs = (f'<linearGradient id="f" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{top}"/><stop offset="1" stop-color="{low}"/></linearGradient><clipPath id="p"><path d="{shape}"/></clipPath>'
            f'<linearGradient id="t"><stop offset="0" stop-color="{"#fff" if primary else RED}" stop-opacity="0"/><stop offset="1" stop-color="{"#fff" if primary else "#FF5A60"}"/></linearGradient>')
    b = f'<g clip-path="url(#p)">{rect(0, 0, W, H, fill)}'
    b += "".join(f'<path d="M{W - 116 + k * 26} 0h11L{W - 145 + k * 26} {H}h-11Z" fill="#fff" opacity="{.03 + k * .012:.3f}"/>' for k in range(5))
    b += f'<g class="l">{rect(0, H - 4, 110, 3, "url(#t)")}</g></g>'
    b += rect(20, 26, 52, 52, tile, 12) + f'<g transform="translate(46 52)" fill="{ink}" stroke="{ink}">{mark}</g>'
    b += text(label, 88, 49, 22, WHITE, "semi", track=-.4) + text(note, 88, 72, 14.5, soft, "semi")
    b += f'<g class="a"><path d="M{W - 44} 52H{W - 24}M{W - 32} 44L{W - 24} 52L{W - 32} 60" fill="none" stroke="{WHITE if primary else "#FF5A60"}" stroke-width="2.600" stroke-linecap="round" stroke-linejoin="round"/></g>'
    b += f'<path d="{shape}" fill="none" stroke="#fff" stroke-opacity="{.3 if primary else .16}" stroke-width="1.5"/>'
    out = svg(W, H, f"{label}. {note}", b, defs, css, 12)
    if W == 320:
        (OUT / f"b-{slug}.svg").write_text(cell(out, 3, i), encoding="utf-8")
        button(i, slug, label, note, mark, primary, 500)
    else:
        (OUT / f"m-{slug}.svg").write_text(out, encoding="utf-8")


if __name__ == "__main__":
    for p in PAIR:
        pair(*p)
    for p in WIDE:
        wide(*p)
    winner()
    links()
    stack()
    button(0, "linkedin", "LinkedIn", "Let's connect", '<circle cx="-9.500" cy="-10" r="3.200" stroke="none"/><path d="M-9.500 -3V11.500M-1.500 11.500V-3M-1.500 4C-1.500 -4.500 10 -4.500 10 4V11.500" fill="none" stroke-width="5"/>', True)
    button(1, "email", "Email", "Send me a message", '<rect x="-14" y="-10" width="28" height="20" rx="3" fill="none" stroke-width="2.600"/><path d="M-13 -8L0 2.500L13 -8" fill="none" stroke-width="2.600" stroke-linejoin="round"/>')
    button(2, "github", "Repositories", "Browse all my code", f'<path d="{ICONS["github"]}" stroke="none" transform="translate(-16 -16) scale(1.333)"/>')
