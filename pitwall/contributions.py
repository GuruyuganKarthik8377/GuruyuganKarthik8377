"""Contribution map: car 44 drives through a year of GitHub activity and picks up every active day.

Reads GITHUB_TOKEN and GITHUB_USER. Pass a JSON file path to use saved data instead.
Writes OUTPUT.svg and OUTPUT-phone.svg (last 26 weeks), each with a motionless -still copy.
Usage: python3 contributions.py OUTPUT.svg [saved.json]
"""
import heapq
import json
import math
import os
import re
import sys
import urllib.request
from datetime import date
from kit import *

QUERY = """query($u:String!){user(login:$u){
 contributionsCollection{contributionCalendar{totalContributions weeks{contributionDays{date contributionCount}}}}
 repositories(first:100,privacy:PUBLIC,isFork:false,ownerAffiliations:OWNER){nodes{
  languages(first:10,orderBy:{field:SIZE,direction:DESC}){edges{size node{name}}}}}}}"""

def fetch():
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        json.dumps({"query": QUERY, "variables": {"u": os.environ["GITHUB_USER"]}}).encode(),
        {"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "User-Agent": "profile-readme"})
    with urllib.request.urlopen(req, timeout=30) as r:
        data = json.load(r)
    if data.get("errors"):
        sys.exit(f"GitHub API error: {data['errors']}")
    return data


HEAT = ("#1D1D20", "#5A0E14", "#97121B", "#D61C27", "#FF5A5F")      # quiet day to busiest


def car():
    """Top-down car pointing right, about 66 x 26 units, centred on its own middle."""
    tyre = lambda x, y, w, h: rect(x, y, w, h, "#050506", 2.4) + rect(x + 1.6, y + h / 2 - .8, w - 3.2, 1.6, "#FF3B45", .8)
    return ('<ellipse cx="-1" cy="2.5" rx="33" ry="12" fill="#000" opacity=".45"/>'
            + tyre(-26, -13, 14, 7.5) + tyre(-26, 5.5, 14, 7.5) + tyre(13, -12.5, 12, 6.5) + tyre(13, 6, 12, 6.5)
            + '<path d="M-19 -7V7M19 -7V7" stroke="#2A2A2E" stroke-width="1.6"/>'
            '<path d="M-33 -9.500H-27.500V9.500H-33Z" fill="#B40F19"/><path d="M-31 -9.500V9.500" stroke="#fff" stroke-width="1.2"/>'
            '<path d="M27 -11.500Q32 -11 33 -4V4Q32 11 27 11.500L25.500 4V-4Z" fill="#E8202B"/><path d="M29.500 -10.500V10.500" stroke="#fff" stroke-opacity=".8" stroke-width="1"/>'
            '<path d="M-28 -2.600L-14 -5.500L-10 -9.200H4Q9 -8.600 11 -4.500L31 -2.200Q33.500 0 31 2.200L11 4.500Q9 8.600 4 9.200H-10L-14 5.500L-28 2.600Z" fill="#E8202B"/>'
            '<path d="M-28 -1.200L-2 -2.800V2.800L-28 1.200Z" fill="#8E0C14"/><path d="M12 -1.100L31 -.7V.7L12 1.100Z" fill="#fff" opacity=".9"/>'
            '<path d="M-3 0A7 4.600 0 0 1 11 0A7 4.600 0 0 1 -3 0Z" fill="#0A0A0C"/><circle cx="2.500" r="3" fill="#FFD21F"/>'
            '<path d="M-3.500 -3.600Q8 -5.600 11.500 0Q8 5.600 -3.500 3.600" fill="none" stroke="#1A1A1D" stroke-width="1.5"/>')


TURN = {(1, 0): ((0, 1), (0, -1)), (-1, 0): ((0, 1), (0, -1)), (0, 1): ((1, 0), (-1, 0)), (0, -1): ((1, 0), (-1, 0))}


def route(days, cols):
    """Plan the drive as a list of (column, row) squares, the way the snake does it: always on to the next
    active day, never reversing. A corner needs two squares of straight before the next one, so the car
    has room to turn. It may run one square outside the calendar. Comes in from the left, leaves on the right."""
    def drive(state, goal, cost):
        queue, seen, best, tick = [(0, 0, state, None)], {}, None, 0
        while queue:
            d, _, here, back = heapq.heappop(queue)
            if best and d >= best[0]:
                break
            if here in seen:
                continue
            seen[here] = back
            c, r, h, since = here
            if back and goal(c, r):
                total = d + cost(c)
                if not best or total < best[0]:
                    best = (total, here)
            for new in (h,) + (TURN[h] if since >= 2 and -1 <= c <= cols else ()):
                nc, nr = c + new[0], r + new[1]
                if -1 <= nr <= 7 and nc <= cols + 3 and (nc >= -1 or new == (1, 0)):
                    tick += 1
                    step = (nc, nr, new, min(2, since + 1) if new == h else 1)
                    heapq.heappush(queue, (d + 1 + (new != h) * .6, tick, step, here))
        here, path = best[1], []
        while here != state:
            path.append(here)
            here = seen[here]
        return path[::-1]

    left = set(days)
    state = (-4, min(left)[1] if left else 3, (1, 0), 2)
    path = [state]
    while left:
        first = min(c for c, _ in left)         # days further back are worth fetching first
        path += drive(path[-1], lambda c, r: (c, r) in left, lambda c: 1.2 * (c - first))
        left -= {(c, r) for c, r, _, _ in path}
    path += drive(path[-1], lambda c, r: c == cols + 3, lambda c: 0)
    return [(c, r) for c, r, _, _ in path]


def draw(data, live=True, phone=False):
    user = data["data"]["user"]
    cal = user["contributionsCollection"]["contributionCalendar"]
    weeks = [w["contributionDays"] for w in cal["weeks"]][-53:]
    days = [d for w in weeks for d in w]
    counts = [d["contributionCount"] for d in days]
    top = max(counts) or 1
    best = days[counts.index(max(counts))]
    streak = run = 0
    for c in counts:
        run = run + 1 if c else 0
        streak = max(streak, run)
    langs = {}
    for repo in user["repositories"]["nodes"]:
        for e in repo["languages"]["edges"]:
            langs[e["node"]["name"]] = langs.get(e["node"]["name"], 0) + e["size"]

    W, H, low = (500, 480, 46) if phone else (1000, 432, 0)      # low: how much further down things sit
    pitch, size, full = (17.1, 14, W - 64) if phone else (17.72, 14.6, W - 64)
    weeks = weeks[-26:] if phone else weeks
    x0, y0 = (W - pitch * len(weeks) + pitch - size) / 2, 146 + low / 2
    active = {(i, (date.fromisoformat(d["date"]).weekday() + 1) % 7): d["contributionCount"]
              for i, w in enumerate(weeks) for d in w if d["contributionCount"]}
    at = lambda c, r: (x0 + c * pitch + size / 2, y0 + r * pitch + size / 2)

    # the drive: straight lines between corners, each corner rounded by one square
    cells = route(active, len(weeks))
    turns = [cells[0]] + [b for a, b, c in zip(cells, cells[1:], cells[2:]) if (b[0] - a[0], b[1] - a[1]) != (c[0] - b[0], c[1] - b[1])]
    nodes = [at(*c) for c in turns] + [(W + 260, at(*cells[-1])[1])]     # runs on until the trail has left too
    rad, step = pitch * .96, 3
    path, pts, bendy = f"M{n(nodes[0][0])} {n(nodes[0][1])}", [], []
    here = nodes[0]
    def line(a, b_):
        k = max(1, round(math.dist(a, b_) / step))
        pts.extend((a[0] + (b_[0] - a[0]) * j / k, a[1] + (b_[1] - a[1]) * j / k) for j in range(k))
        bendy.extend([0] * k)
    for a, c, z in zip(nodes, nodes[1:], nodes[2:]):
        da, dz = math.dist(a, c), math.dist(c, z)
        ua, uz = ((c[0] - a[0]) / da, (c[1] - a[1]) / da), ((z[0] - c[0]) / dz, (z[1] - c[1]) / dz)
        p, q = (c[0] - ua[0] * rad, c[1] - ua[1] * rad), (c[0] + uz[0] * rad, c[1] + uz[1] * rad)
        line(here, p)
        k = round(rad * math.pi / 2 / step)
        for j in range(k):
            t = j / k * math.pi / 2
            pts.append((c[0] - ua[0] * rad * (1 - math.sin(t)) + uz[0] * rad * (1 - math.cos(t)),
                        c[1] - ua[1] * rad * (1 - math.sin(t)) + uz[1] * rad * (1 - math.cos(t))))
            bendy.append(1)
        side = int(ua[0] * uz[1] - ua[1] * uz[0] > 0)
        path += f"L{p[0]:.2f} {p[1]:.2f}A{rad:.2f} {rad:.2f} 0 0 {side} {q[0]:.2f} {q[1]:.2f}"
        here = q
    line(here, nodes[-1])
    path += f"L{nodes[-1][0]:.2f} {nodes[-1][1]:.2f}"
    m = len(pts)
    pts.append(nodes[-1])
    # quick on the straights, slower through the corners
    v = [1 - .45 * k for k in bendy]
    for i in range(1, m):
        v[i] = min(v[i], v[i - 1] + .02)
    for i in reversed(range(m - 1)):
        v[i] = min(v[i], v[i + 1] + .035)
    clock, run = [0], [0]
    for i, s in enumerate(v):
        gap = math.dist(pts[i], pts[i + 1])
        clock.append(clock[-1] + gap / s)
        run.append(run[-1] + gap)
    length = run[-1]
    dur = round(min(40, max(14, clock[-1] / 235)), 1)       # about 235 units a second, however busy the year was
    clock = [.96 * t / clock[-1] for t in clock]     # the last moment is kept for the squares to refill
    idx = sorted({*range(0, m, 9), m})
    kp = ";".join(f"{run[i] / length:.4f}" for i in idx) + ";1"
    kt = ";".join(f"{clock[i]:.4f}" for i in idx) + ";1"

    b = [rect(0, 0, W, H, "#0D0D0F")]
    b.append(text("My year on GitHub", 31, 48, 27, WHITE, "semi", track=-.6))
    x = W - 32 - width("More", 15.5, "semi")
    b.append(text("More", x, 47, 15.5, "#9A9AA1", "semi"))
    for j, col in enumerate(reversed(HEAT)):
        b.append(rect(x - 26 - j * 20, 34, 15, 15, col, 3.5))
    b.append(text("Less", x - 26 - 4 * 20 - 11, 47, 15.5, "#9A9AA1", "semi", "end"))

    # calendar
    firsts = [date.fromisoformat(w[0]["date"]) for w in weeks]
    marks = [i for i, d in enumerate(firsts) if not i or d.month != firsts[i - 1].month]
    for i, after in zip(marks, marks[1:] + [len(weeks)]):
        if after - i > 2:       # skip a part-month too narrow for its label
            b.append(text(f"{firsts[i]:%b}", x0 + i * pitch, y0 - 25, 14, "#9A9AA1", "semi"))
    level = lambda c: 0 if not c else 1 + min(3, int(3.999 * (c - 1) / max(1, top - 1) + .35)) if top > 1 else 4
    busy = []
    for i, w in enumerate(weeks):
        for d in w:
            wd = (date.fromisoformat(d["date"]).weekday() + 1) % 7
            x, y, c = x0 + i * pitch, y0 + wd * pitch, d["contributionCount"]
            if not c:
                b.append(rect(x, y, size, size, HEAT[0], 3.4))
                continue
            # the square flashes and empties as the nose reaches it, then refills at the end of the drive
            mx, my = at(i, wd)
            hit = next(j for j, q in enumerate(pts) if math.dist(q, (mx, my)) < pitch * .5)
            t, col = clock[max(0, hit - 5)], HEAT[level(c)]
            again = .972 + .02 * i / len(weeks)
            keys = f"0;{t:.4f};{t + .25 / dur:.4f};{t + .8 / dur:.4f};{again:.4f};{again + .006:.4f};1"
            busy.append(f'<rect x="{n(x)}" y="{n(y)}" width="{size}" height="{size}" rx="3.4" fill="{col}">'
                        f'<animate attributeName="fill" values="{col};{col};#fff;{HEAT[0]};{HEAT[0]};{col};{col}" keyTimes="{keys}" dur="{dur}s" repeatCount="indefinite"/></rect>')
    b += busy

    # car 44 with a fading red trail
    if live:
        for tail, wide, op in ((190, 3, .25), (115, 4.5, .4), (55, 6.5, .65)):
            off = ";".join(f"{tail - run[i]:.1f}" for i in idx) + f";{tail - length:.1f}"
            b.append(f'<path d="{path}" fill="none" stroke="#FF2A36" stroke-opacity="{op}" stroke-width="{wide}" stroke-dasharray="{tail} {length:.0f}" stroke-dashoffset="{tail}">'
                     f'<animate attributeName="stroke-dashoffset" values="{off}" keyTimes="{kt}" dur="{dur}s" repeatCount="indefinite"/></path>')
        b.append(f'<g><g transform="scale(.74)">{car()}</g><animateMotion path="{path}" rotate="auto" dur="{dur}s" repeatCount="indefinite" calcMode="linear" keyPoints="{kp}" keyTimes="{kt}"/></g>')
    else:
        px, py = next(q for q in pts if q[0] > 150)
        b.append(f'<g transform="translate({n(px)} {n(py)}) scale(.74)">{car()}</g>')

    # totals and languages
    day = date.fromisoformat(best["date"])
    note = (f"{cal['totalContributions']:,} contributions, {sum(1 for c in counts if c)} active days, "
            f"best streak {streak} day{'s' * (streak != 1)}, busiest day {day.day} {day:%b}")
    if phone:
        b += [text(ln, 32, 78 + i * 22, 16, "#9A9AA1", "semi") for i, ln in enumerate(wrap(note + ". The last 26 weeks are shown", 16, full))]
    else:
        b.append(text(note, 32, 76, 16.5, "#9A9AA1", "semi"))
    total = sum(langs.values()) or 1
    top5 = sorted(langs.items(), key=lambda kv: -kv[1])[:5]
    b.append(text("Languages across my public repos", 32, 346 + low / 2, 18, WHITE, "semi", track=-.2))
    x, tones = 32, ("#E8202B", "#97121B", "#F1EFEE", "#8C8C93", "#4A4A50")
    b.append('<clipPath id="mix"><rect x="32" y="' + n(362 + low / 2) + f'" width="{full}" height="12" rx="6"/></clipPath><g clip-path="url(#mix)">' + rect(32, 362 + low / 2, full, 12, "#2A2A2E"))
    for i, (k, s) in enumerate(top5):
        b.append(rect(x, 362 + low / 2, full * s / total - 2, 12, tones[i]))
        x += full * s / total
    b.append("</g>")
    x, y = 32, 406 + low / 2
    for i, (k, s) in enumerate(top5):
        lab = f"{k} {s / total:.0%}"
        if x + 19 + width(lab, 16, "semi") > W - 24:
            x, y = 32, y + 26
        b.append(rect(x, y - 11, 11, 11, tones[i], 3) + text(lab, x + 19, y, 16, "#D6D6DB", "semi"))
        x += width(lab, 16, "semi") + 48
    b.append(f'<rect x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="13" fill="none" stroke="#fff" stroke-opacity=".12" stroke-width="1.5"/>')
    body = "".join(b)
    if not live:            # for visitors who ask for reduced motion
        body = re.sub(r"<animate[^>]*/>", "", body)
    return svg(W, H, f"{cal['totalContributions']} GitHub contributions in the last 12 months, with a red car driving through the calendar and collecting each active day", body, "", "", 14)


if __name__ == "__main__":
    data = json.load(open(sys.argv[2])) if len(sys.argv) > 2 else fetch()
    out = Path(sys.argv[1])
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(draw(data), encoding="utf-8")
    out.with_stem(out.stem + "-still").write_text(draw(data, False), encoding="utf-8")
    out.with_stem(out.stem + "-phone").write_text(draw(data, True, True), encoding="utf-8")
    out.with_stem(out.stem + "-phone-still").write_text(draw(data, False, True), encoding="utf-8")
    print("wrote", out)
