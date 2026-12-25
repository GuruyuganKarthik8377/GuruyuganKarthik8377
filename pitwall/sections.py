"""Everything around the project cards: driver card, small project cards, open source cards and the closing radio call.

Run `python3 pitwall/sections.py` after editing the text below.
"""
import math
from contributions import car
from hero import image
from kit import *
from panels import chip, GLOW
from visuals import SCENES, VH

OUT = HERE.parent / "assets"
RED, INK, PANEL, SOFT, HOT = "#E8202B", "#0D0D0F", "#151518", "#A9A9B0", "#FF3B45"

FACTS = [       # label, headline, detail
    ("Won", "Jury Recommendation Prize", "SEBI TechSprint 2026, with Vantage"),
    ("Interned", "Flextronics", "RAG systems and prompt guardrails"),
    ("Trained", "Cybersecurity", "Palo Alto Networks, via EduSkills"),
    ("Studying", "Computer Science", "Chennai Institute of Technology"),
]
CHAIN = [       # slug, name, what it does, result or role, tech
    ("trustpay", "Trust-Pay", "Web3 payments, subscriptions and rewards with an on-chain audit log.", "Smart contract records each payment and release", "Solidity / Hardhat / ethers.js"),
    ("dhrw", "DHRW", "Encrypted medical records on IPFS. Patients choose which doctors get access.", "I wrote the smart contract", "Solidity / IPFS / MetaMask"),
    ("authentiq", "AuthentiQ", "AI checks documents for fraud, then seals each result in a hash chain.", "Changing a saved score breaks its seal", "TypeScript / Next.js / SHA-256"),
    ("crowdfund", "CrowdFund-DAO", "Crowdfunding prototype where backers pledge from their own wallet.", "Demo pledges sent through MetaMask", "Ethereum / ethers.js / Firebase"),
]
SMALL = [       # place, slug, name, what it does, result, tech, team, where the picture is centred
    ("P6", "sakshyam", "Sakshyam", "Early warnings for urban crime trends, with the evidence shown.", "88% at spotting crime news, on 150 headlines", "FastAPI / Next.js / Supabase", "Team Good Fellas", 306),
    ("P7", "kavrix", "Kavrix", "Crowd-crush warnings from aerial video.", "Finds about 89% of people, but counts are typically 32% off", "YOLOv8 / FastAPI / React", "Team Haven", 312),
]
SOURCE = [      # slug, project, about it, pull request, what I did, state
    ("wailbrew", "WailBrew", "Homebrew app for macOS", "#362", "Clears the quarantine flag and relaunches apps after an update", "Merged"),
    ("onefile", "One-File-Tools", "Single-page developer tools", "#487", "Added a color-blindness simulator", "Merged"),
    ("firecrawl", "firecrawl", "Web data for AI agents", "#3868", "Lets its Helm chart use external Redis, PostgreSQL and RabbitMQ", "In review"),
]
CALL = [        # pit wall asks, car 44 answers
    ("What's next for you?", "AI security. New safety rules will make it matter even more."),
    ("How do we reach you?", "Box, box. LinkedIn and email are right below."),
]


def save(name, w, h, title, body, defs="", css="", rx=14, at=None):
    edge = f'<rect x=".75" y=".75" width="{w - 1.5}" height="{h - 1.5}" rx="{rx - 1}" fill="none" stroke="#fff" stroke-opacity=".14" stroke-width="1.5"/>'
    out = svg(w, h, title, body + edge, defs, css, rx)
    if at:      # (columns, column): one card in a row, plus the same card on its own for phones
        (OUT / f"m-{name[2:]}.svg").write_text(out, encoding="utf-8")
        out = cell(out, *at)
    (OUT / f"{name}.svg").write_text(out, encoding="utf-8")


def about():
    """Driver card: who I am on the left, the facts on the right, car 44 passing underneath."""
    W, H, road = 1000, 424, 356
    css = "@keyframes c{from{transform:translateX(-420px)}to{transform:translateX(960px)}}.c{animation:c 7s linear infinite}"
    defs = f'<linearGradient id="t"><stop offset="0" stop-color="{HOT}" stop-opacity="0"/><stop offset="1" stop-color="{HOT}" stop-opacity=".8"/></linearGradient>'
    b = rect(0, 0, W, H, INK) + rect(0, 0, 6, road - 6, RED)
    for i, ln in enumerate(wrap("I'm Guru. AI can be wrong and still sound sure, so people get the final say.", 37, 500)):
        b += text(ln, 40, 74 + i * 46, 37, WHITE, "semi", track=-1.1)
    b += rect(41, 232, 44, 3, RED)
    for i, ln in enumerate(wrap("I build AI and blockchain tools for problems people really have, to automate the slow parts and give them their time back.", 18.5, 480)):
        b += text(ln, 41, 268 + i * 27, 18.5, "#CFCFD5", "semi")
    x0, w = 580, 384
    b += rect(x0, 34, w, 288, PANEL, 12, 'stroke="#fff" stroke-opacity=".1"')
    for i, (label, head, note) in enumerate(FACTS):
        y = 34 + i * 72
        if i:
            b += rect(x0 + 22, y, w - 44, 1, "#fff", 0, 'opacity=".1"')
        b += text(label, x0 + 22, y + 32, 15.5, HOT, "semi") + text(head, x0 + 100, y + 32, 18, WHITE, "semi") + text(note, x0 + 100, y + 54, 13.8, SOFT, "semi")
        assert x0 + 100 + width(note, 13.8) < x0 + w - 12, note
    b += rect(0, road - 6, W, 6, "#F1EFEE") + "".join(rect(i * 40, road - 6, 20, 6, "#D61C27") for i in range(25))
    b += rect(0, road, W, H - road, "#212125") + rect(0, road + 21, W, 26, "#2B2B30")
    b += f'<path d="M0 {road + 34}H{W}" stroke="#fff" stroke-opacity=".18" stroke-width="1.5" stroke-dasharray="14 16"/>'
    b += f'<g transform="translate(300 {road + 34}) scale(1.35)"><g class="c">{rect(-190, -2.5, 160, 5, "url(#t)")}{car()}</g></g>'
    save("about", W, H, "About Guru", b, defs, css)


def scene(slug):
    """Small moving picture for a blockchain card, drawn in a 180 x 200 box."""
    if slug == "trustpay":
        path = "M46 142C46 92 134 108 134 58"
        o = f'<path d="{path}" fill="none" stroke="#5A5A62" stroke-width="2" stroke-dasharray="3 6"/>'
        for k in range(3):
            o += f'<g class="v" style="offset-path:path(\'{path}\');offset-rotate:0deg;offset-distance:{25 + k * 25}%;animation-duration:3.6s;animation-delay:-{k * 1.2:.1f}s"><circle r="8" fill="{RED}" stroke="#FF8A84" stroke-width="1.5"/><path d="M0 -4V4" stroke="#fff" stroke-width="2"/></g>'
        for x, y in ((46, 146), (134, 54)):
            o += rect(x - 27, y - 19, 54, 38, "#222226", 8, 'stroke="#fff" stroke-opacity=".5" stroke-width="1.5"') + rect(x + 7, y - 7, 20, 14, "#F1EFEE", 4) + f'<circle cx="{x + 14}" cy="{y}" r="2.600" fill="{RED}"/>'
        return o
    if slug == "dhrw":
        beat = "M50 104H70L77 90L87 122L96 80L103 104H130"
        o = rect(46, 38, 88, 118, "#222226", 9, 'stroke="#fff" stroke-opacity=".5" stroke-width="1.5"') + rect(60, 54, 40, 5, "#F1EFEE", 2.5) + rect(60, 66, 58, 5, "#5A5A62", 2.5) + rect(60, 136, 34, 5, "#5A5A62", 2.5)
        o += f'<path d="{beat}" fill="none" stroke="#5A5A62" stroke-width="2"/><path class="h" d="{beat}" fill="none" stroke="#FF4A52" stroke-width="3" stroke-linejoin="round" stroke-linecap="round" stroke-dasharray="60 160"/>'
        return o + f'<circle cx="132" cy="150" r="21" fill="{RED}" stroke="{INK}" stroke-width="4"/><path d="M127 148V143a5 5 0 0 1 10 0V148" fill="none" stroke="#fff" stroke-width="2.400"/>' + rect(124, 148, 16, 11, "#fff", 2.5)
    if slug == "authentiq":
        o = rect(56, 26, 68, 86, "#222226", 8, 'stroke="#fff" stroke-opacity=".5" stroke-width="1.5"') + "".join(rect(68, y, w, 5, c, 2.5) for y, w, c in ((40, 30, "#F1EFEE"), (54, 44, "#5A5A62"), (66, 38, "#5A5A62"), (78, 44, "#5A5A62"), (90, 24, "#5A5A62")))
        o += f'<g class="q"><rect x="48" y="30" width="84" height="16" fill="{RED}" opacity=".22"/><path d="M48 46H132" stroke="#FF4A52" stroke-width="2.5"/></g>'
        o += '<path d="M90 114V138" stroke="#5A5A62" stroke-width="2" stroke-dasharray="3 5"/><path d="M34 158H146" stroke="#FF4A52" stroke-width="3"/>'
        for k, x in enumerate((34, 90, 146)):
            o += rect(x - 19, 139, 38, 38, RED if k == 1 else "#222226", 8, 'stroke="#fff" stroke-opacity=".6" stroke-width="1.5"')
            o += f'<path d="M{x - 7} 158L{x - 2} 163L{x + 8} 152" fill="none" stroke="#fff" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>'
        return o
    o = '<circle cx="90" cy="100" r="52" fill="none" stroke="#2C2C31" stroke-width="13"/>'
    o += f'<circle class="u" cx="90" cy="100" r="52" fill="none" stroke="{RED}" stroke-width="13" stroke-linecap="round" stroke-dasharray="327" stroke-dashoffset="70" transform="rotate(-90 90 100)"/>'
    for k in range(6):
        a = k * math.tau / 6 + .4
        o += f'<g transform="translate({n(90 + 82 * math.cos(a))} {n(100 + 82 * math.sin(a))})"><circle class="j" style="--x:{n(-62 * math.cos(a))}px;--y:{n(-62 * math.sin(a))}px;animation-delay:-{k * .6:.1f}s" r="4" fill="#F1EFEE"/></g>'
    return o + f'<path d="M90 76L111 100L90 124L69 100Z" fill="#F1EFEE"/><path d="M90 76L111 100L90 108L69 100Z" fill="#fff"/><path d="M90 108V124L69 100Z" fill="#8C8C93"/>'


def chain():
    """Blockchain builds, two to a row."""
    W, H, px = 490, 220, 306
    css = ("@keyframes v{to{offset-distance:100%}from{offset-distance:0%}}.v{animation:v 5s linear infinite}"
           "@keyframes h{from{stroke-dashoffset:60}to{stroke-dashoffset:-160}}.h{animation:h 2.4s linear infinite}"
           "@keyframes u{0%{stroke-dashoffset:327}70%,100%{stroke-dashoffset:70}}.u{animation:u 5s ease-out infinite alternate}"
           "@keyframes j{0%{opacity:0}20%{opacity:1}80%,100%{transform:translate(var(--x),var(--y));opacity:0}}.j{animation:j 3.6s ease-in infinite}"
           "@keyframes q{50%{transform:translateY(58px)}}.q{animation:q 4s ease-in-out infinite}")
    defs = f'<clipPath id="pic"><path d="M{px + 22} 0H{W}V{H}H{px - 14}Z"/></clipPath>' + GLOW
    for i, (slug, name, note, result, tech) in enumerate(CHAIN):
        b = rect(0, 0, W, H, PANEL) + f'<g clip-path="url(#pic)">{rect(px - 14, 0, W - px + 14, H, "url(#glow)")}<g transform="translate({px + 6} 10)">{scene(slug)}</g></g>'
        b += f'<path d="M{px + 22} 0h5L{px - 9} {H}h-5Z" fill="{RED}"/>'
        b += text(name, 22, 45, 26, WHITE, "semi", track=-.6)
        lines = wrap(note, 16.5, 270)
        assert len(lines) <= 3, lines
        for j, ln in enumerate(lines):
            b += text(ln, 22, 75 + j * 22, 16.5, "#CFCFD5", "semi")
        lines = wrap(result, 15.5, 250)
        assert len(lines) <= 2, lines
        for j, ln in enumerate(lines):
            b += text(ln, 36, H - 44 - (len(lines) - 1 - j) * 20, 15.5, WHITE, "semi")
        b += rect(22, H - 57 - (len(lines) - 1) * 20, 4, 20 * len(lines) - 3, RED, 2)
        b += text(tech.replace(" / ", " · "), 22, H - 17, 12.6, SOFT, "mono")
        assert 22 + width(tech, 12.6, "mono") < px - 4, tech
        save(f"c-{slug}", W, H, f"{name}. {note} {result}.", b, defs, css, at=(2, i % 2))


def small():
    """Two compact project cards side by side."""
    W, H, px = 490, 236, 306
    for i, (place, slug, name, note, result, tech, team, cx) in enumerate(SMALL):
        defs, css, picture = SCENES[slug]()
        k = H / VH
        defs += f'<clipPath id="pic"><path d="M{px + 26} 0H{W}V{H}H{px - 14}Z"/></clipPath>'
        b = rect(0, 0, W, H, PANEL) + f'<g clip-path="url(#pic)"><g transform="translate({n(px + 90 - cx * k)} 0) scale({k:.4f})">{picture}</g></g>'
        b += f'<path d="M{px + 26} 0h5L{px - 9} {H}h-5Z" fill="{RED}"/>' + chip(place, 22, 22)
        b += text(name, 22 + width(place, 16) + 36, 46, 25, WHITE, "semi", track=-.6)
        lines = wrap(note, 16.5, 270)
        assert len(lines) <= 3, lines
        for j, ln in enumerate(lines):
            b += text(ln, 22, 80 + j * 22, 16.5, "#CFCFD5", "semi")
        lines = wrap(result, 15.5, 250)
        assert len(lines) <= 3, lines
        for j, ln in enumerate(lines):
            b += text(ln, 36, H - 42 - (len(lines) - 1 - j) * 20, 15.5, WHITE, "semi")
        b += rect(22, H - 55 - (len(lines) - 1) * 20, 4, 20 * len(lines) - 3, RED, 2)
        b += text(tech.replace(" / ", " · "), 22, H - 16, 12.6, SOFT, "mono") + chip(team, W - 12, H - 44, True)
        save(f"p-{slug}", W, H, f"{name}. {note} {result}. {team}.", b, defs, css, at=(2, i))


def details():
    """The row that opens the full table of results."""
    W, H = 1000, 78
    b = rect(0, 0, W, H, "#17171A") + f'<path d="M0 0H92L70 {H}H0Z" fill="{RED}"/><path d="M98 0h5L81 {H}h-5Z" fill="{RED}" opacity=".5"/>'
    b += '<path d="M26 28H54M26 39H54M26 50H44" stroke="#fff" stroke-width="3.400" stroke-linecap="round"/>' + text("Every result, link and teammate", 122, 47, 24, WHITE, "semi", track=-.4)
    b += f'<circle cx="956" cy="39" r="18" fill="#26262A" stroke="#fff" stroke-opacity=".2"/><g class="d"><path d="M949 36L956 43L963 36" fill="none" stroke="#FF5A60" stroke-width="2.800" stroke-linecap="round" stroke-linejoin="round"/></g>'
    save("q-details", W, H, "Every result, link and teammate", b, "", "@keyframes d{50%{transform:translateY(4px)}}.d{animation:d 1.8s ease-in-out infinite}", 12)


def source():
    """One card per contribution: a branch that has rejoined the main line, or is still on its way."""
    H = 262
    css = "@keyframes d{0%{offset-distance:0%}70%,100%{offset-distance:100%}}.d{animation:d 4s ease-in-out infinite}@keyframes o{50%{opacity:.35}}.o{animation:o 2s ease-in-out infinite}"
    for i, (slug, name, about_it, pr, did, state) in enumerate(SOURCE):
        W = 320
        merged = state == "Merged"
        path = "M58 62C92 62 88 30 124 30H188C224 30 220 62 254 62" if merged else "M58 62C92 62 88 30 124 30H214"
        b = rect(0, 0, W, H, PANEL) + rect(0, 0, W, 88, INK) + rect(0, 60.8, W, 2.4, "#5A5A62")
        b += f'<path d="{path}" fill="none" stroke="{RED}" stroke-width="3" stroke-linecap="round"/>'
        for x in (24, 58, 156, 254, 296):
            b += f'<circle cx="{x}" cy="62" r="5" fill="{RED if merged and x == 254 else INK}" stroke="{RED if merged and x == 254 else "#8C8C93"}" stroke-width="2"/>'
        for x in (124, 156, 188):
            b += f'<circle cx="{x}" cy="30" r="4.5" fill="{RED}"/>'
        if not merged:
            b += f'<path d="M222 32C246 36 240 60 254 62" fill="none" stroke="{RED}" stroke-width="2" stroke-dasharray="4 5"/><circle class="o" cx="214" cy="30" r="6" fill="#fff"/>'
        b += f'<circle class="d" style="offset-path:path(\'{path}\');offset-distance:100%" r="3.6" fill="#fff"/>'
        b += text(name, 20, 122, 22, WHITE, "semi", track=-.4) + text(about_it, 20, 144, 14.5, SOFT, "semi")
        lines = wrap(did, 16, W - 40)
        assert len(lines) <= 3, lines
        for j, ln in enumerate(lines):
            b += text(ln, 20, 174 + j * 21, 16, "#DEDEE2", "semi")
        w = width(state, 14.5) + 22
        b += rect(20, 226, w, 24, RED if merged else "none", 6, "" if merged else 'stroke="#F1EFEE" stroke-width="1.4"') + text(state, 31, 243, 14.5, WHITE, "semi")
        b += text(pr, W - 20, 243, 15, SOFT, "mono", "end")
        save(f"o-{slug}", W, H, f"{name} {pr}. {did}. {state}.", b, "", css, 12, at=(3, i))
        W = 500         # phones: the branch sits beside the name
        k = b.index(rect(0, 60.8, 320, 2.4, "#5A5A62")) + len(rect(0, 60.8, 320, 2.4, "#5A5A62"))
        graph = b[k:b.index(text(name, 20, 122, 22, WHITE, "semi", track=-.4))]
        b = rect(0, 0, W, 190, PANEL) + f'<g transform="translate(290 10) scale(.62)">{rect(24, 60.8, 272, 2.4, "#5A5A62")}{graph}</g>' + text(name, 28, 46, 26, WHITE, "semi", track=-.5) + text(about_it, 28, 71, 16.5, SOFT, "semi")
        for j, ln in enumerate(wrap(did, 18.5, 444)):
            b += text(ln, 28, 105 + j * 25, 18.5, "#DEDEE2", "semi")
        w = width(state, 16) + 24
        b += rect(28, 146, w, 27, RED if merged else "none", 6, "" if merged else 'stroke="#F1EFEE" stroke-width="1.4"') + text(state, 40, 165, 16, WHITE, "semi") + text(pr, W - 28, 165, 16.5, SOFT, "mono", "end")
        save(f"m-{slug}", W, 190, f"{name} {pr}. {did}. {state}.", b, "", css, 12)


# car 44 comes down the pit lane, stops at the garage and leaves again, every 22 seconds. It follows the lane's own perspective:
# the two far ends are where the camera of blender/garage.py sees the car 12 m before and 7 m after the box.
STOP = ("@keyframes i{0%{transform:translate(-847px,-48px) scale(.715);animation-timing-function:cubic-bezier(.12,.72,.2,1)}15%{transform:none}82%{transform:none;animation-timing-function:cubic-bezier(.6,0,.9,.5)}93%,100%{transform:translate(900px,51px) scale(1.303)}}"
        ".i{transform-origin:480px 277px;animation:i 22s 2s infinite both}@keyframes j{0%,8%{opacity:1}14%,82%{opacity:0}84%,100%{opacity:1}}.j{animation:j 22s 2s infinite both}")


def pit(x, y, k=1):
    """The garage, 1000 x 341, with car 44 in front of it. Without motion the car stands at the box."""
    car, wheels = (image(f"pit-{part}.webp", 180, 120, 700, 221) for part in ("car", "wheels"))
    return f'<g transform="translate({x} {y}) scale({k})">{image("pit.webp", 0, 0, 1000, 341)}<g class="i">{car}<g class="j" opacity="0">{wheels}</g></g></g>'


def radio():
    """The pit wall asks, car 44 answers, during a pit stop."""
    W, H, top = 1000, 582, 241
    css = ("@keyframes m{from{opacity:0;transform:translateY(10px)}}.m{animation:m .45s ease-out both}"
           "@keyframes w{0%,100%{transform:scaleY(.25)}30%{transform:scaleY(1)}65%{transform:scaleY(.5)}}.w{transform-box:fill-box;transform-origin:center;animation:w .9s ease-in-out infinite}"
           "@keyframes o{50%{opacity:.3}}.o{animation:o 1.6s ease-in-out infinite}" + STOP)
    defs = f'<linearGradient id="f" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{INK}"/><stop offset="1" stop-color="{INK}" stop-opacity="0"/></linearGradient>'
    b = rect(0, 0, W, H, INK) + pit(0, top) + rect(0, top - 1, W, 74, "url(#f)")
    # channel header
    b += f'<circle class="o" cx="42" cy="38" r="6" fill="{HOT}"/>' + text("Pit wall to car 44", 58, 44.5, 19, WHITE, "semi")
    for i in range(40):
        h = 6 + 20 * abs(((i * 37) % 19) / 19 - .3)
        b += f'<rect class="w" style="animation-delay:-{(i * 13 % 17) * .11:.2f}s" x="{726 + i * 6}" y="{38 - h / 2:.1f}" width="3" height="{h:.1f}" rx="1.5" fill="{RED if i % 3 else "#F1EFEE"}"/>'
    b += rect(36, 66, W - 72, 1, "#fff", 0, 'opacity=".14"')
    size, t = 19.5, .5
    for i, (ask, answer) in enumerate(CALL):
        y = 82 + i * 80
        wa, wb = width(ask, size) + 36, width(answer, size) + 36
        assert 36 + wa + 8 < W - 36 - wb, (ask, 36 + wa, W - 36 - wb)
        b += f'<g class="m" style="animation-delay:{t:.1f}s">{rect(36, y, wa, 44, "#222226", 12)}{text(ask, 54, y + 28.5, size, WHITE, "semi")}</g>'
        b += f'<g class="m" style="animation-delay:{t + 1:.1f}s">{rect(W - 36 - wb, y + 28, wb, 44, "#C41822", 12)}{text(answer, W - 18 - wb, y + 56.5, size, WHITE, "semi")}</g>'
        t += 2.3
    save("radio", W, H, "Team radio: the pit wall asks, car 44 answers", b, defs, css)


if __name__ == "__main__":
    about()
    chain()
    small()
    details()
    source()
    radio()
