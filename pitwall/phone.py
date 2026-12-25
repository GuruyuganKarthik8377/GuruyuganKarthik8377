"""Phone versions of the full-width pictures. GitHub shrinks a 1000-unit picture to about 340 px on a phone, which makes its text
unreadable, so these are 500 units wide with the parts stacked. The README picks them below 700 px.

Run `python3 pitwall/phone.py` after changing panels.py, sections.py or limits.py.
"""
import math
from kit import *
from contributions import car
from hero import image
from limits import RIGHT, TRIES, edge, left, rich, rwrap
from panels import ART, GLOW, ICONS, PAIR, SHOW, SHOW_DEFS, STACK, WIDE, chip, finding, outline, show, tyre, window
from sections import CALL, FACTS, HOT, INK, PANEL, RED, SOFT, save

W = 500


def para(s, y, size, gap, w=444, x=28, fill="#CFCFD5", track=0):
    """Wrapped text. Returns the drawing and the baseline after the last line."""
    lines = rwrap(s, size, w)
    return "".join(rich(ln, x, y + i * gap, size, fill, track=track) for i, ln in enumerate(lines)), y + len(lines) * gap


def about():
    b, y = para("I'm Guru. AI can be wrong and still sound sure, so people get the final say.", 62, 35, 43, fill=WHITE, track=-1)
    b += rect(29, y - 14, 44, 3, RED)
    t, y = para("I build AI and blockchain tools for problems people really have, to automate the slow parts and give them their time back.", y + 24, 19.5, 28)
    b, y0 = b + t, y
    b += rect(26, y0, 448, 4 * 74, PANEL, 12, 'stroke="#fff" stroke-opacity=".1"')
    for i, (label, head, note) in enumerate(FACTS):
        y = y0 + i * 74
        b += (rect(46, y, 408, 1, "#fff", 0, 'opacity=".1"') if i else "") + text(label, 46, y + 32, 16.5, HOT, "semi") + text(head, 134, y + 32, 20, WHITE, "semi") + text(note, 134, y + 55, 15.8, SOFT, "semi")
        assert 134 + width(note, 15.8) < 468, note
    road = y0 + 4 * 74 + 30
    b += rect(0, road - 6, W, 6, "#F1EFEE") + "".join(rect(i * 40, road - 6, 20, 6, "#D61C27") for i in range(13)) + rect(0, road, W, 68, "#212125") + rect(0, road + 21, W, 26, "#2B2B30")
    b += f'<path d="M0 {road + 34}H{W}" stroke="#fff" stroke-opacity=".18" stroke-width="1.5" stroke-dasharray="14 16"/>'
    b += f'<g transform="translate(150 {road + 34}) scale(1.35)"><g class="c">{rect(-190, -2.5, 160, 5, "url(#t)")}{car()}</g></g>'
    defs = f'<linearGradient id="t"><stop offset="0" stop-color="{HOT}" stop-opacity="0"/><stop offset="1" stop-color="{HOT}" stop-opacity=".8"/></linearGradient>'
    save("m-about", W, road + 68, "About Guru", rect(0, 0, W, road + 68, INK) + b, defs, "@keyframes c{from{transform:translateX(-200px)}to{transform:translateX(520px)}}.c{animation:c 5s linear infinite}")


def winner():
    label = "Jury Recommendation Prize"
    b = rect(0, 0, W, 6, RED) + rect(28, 34, 50, 38, "#F1EFEE", 7) + text("P1", 53, 59.5, 19, INK, "semi", "middle")
    b += rect(86, 34, width(label, 19) + 32, 38, RED, 7) + text(label, 102, 59.5, 19, WHITE, "semi") + text("SEBI Securities Market TechSprint 2026", 29, 104, 19, "#D2D0D3", "semi")
    b += text("Vantage", 24, 184, 84, WHITE, "semi", track=-3.6)
    t, y = para("Finds the stocks your mutual funds secretly share. Rules do the maths, AI explains it.", 224, 21, 29, fill="#DEDEE2")
    b += t + rect(29, y - 8, 442, 1, "#fff", 0, 'opacity=".16"')
    for x, big, small in ((29, "1 of 7", "winning entries"), (240, "512", "applications")):
        b += text(big, x - 1, y + 42, 42, WHITE, "semi", track=-1.4) + text(small, x, y + 69, 18.5, SOFT, "semi")
    b += text("Built with Harihara Srinivas T and Harishram B", 29, y + 110, 18, "#D2D0D3", "semi")
    top = round(y + 116)            # the scene starts here; its screen is 26 units further down
    H = top + 650
    scene = rect(0, 0, W, H, INK) + image("winner-phone.webp", 0, top, W, 650) + rect(0, top - 1, W, 90, "url(#fade)") + show(W, top, top + 412, top + 580, ((130, -14), (370, 14)), 14)
    fade = f'<linearGradient id="fade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{INK}"/><stop offset="1" stop-color="{INK}" stop-opacity="0"/></linearGradient>'
    save("m-vantage", W, H, "Vantage. Jury Recommendation Prize, SEBI Securities Market TechSprint 2026.", scene + b + finding(26, top + 26, 448, 380), SHOW_DEFS + fade, SHOW)


def wide(place, slug, name, desc, result, tech, team):
    """Picture on top, words below, with the same slanted red edge between them."""
    top = 226
    art, css, more = ART[slug]() if slug in ART else (window(slug, 32, 22, 436, 198), "", "")
    if slug in ART:
        art = f'<g transform="translate(-497 0)">{art}</g>'
    b = f'<g clip-path="url(#view)">{rect(0, 0, W, 250, "url(#glow)")}{art}</g>' + f'<path d="M0 {top + 14}L{W} {top - 6}v7L0 {top + 21}Z" fill="{RED}"/>'
    x = 28 + (width(place, 16) + 38 if place else 0)
    size = min(31, 31 * (474 - x) / width(name, 31, "semi", -.8))
    b += (chip(place, 28, top + 38) if place else "") + text(name, x, top + 64, size, WHITE, "semi", track=-.025 * size)
    t, y = para(desc, top + 98, 19.5, 27)
    b += t
    lines = wrap(result, 18.5, 420)
    b += rect(28, y - 11, 4, 25 * len(lines) - 3, RED, 2) + "".join(text(ln, 44, y + 6 + i * 25, 18.5, WHITE, "semi") for i, ln in enumerate(lines))
    y += 25 * len(lines) + 20
    b += text(tech.replace(" / ", " · "), 28, y, 16, SOFT, "mono")
    if team:
        y += 27
        b += text(team, 28, y, 16.5, SOFT, "semi")
    H = round(y + 24)
    save(f"m-{slug}", W, H, f"{name}. {desc} {result}.", rect(0, 0, W, H, "#141417") + b, f'<clipPath id="view"><path d="M0 0H{W}V{top - 4}L0 {top + 16}Z"/></clipPath>' + GLOW + more, css)


def banner():
    """The same replay as on a computer, cut to the car, with the words underneath."""
    import limits
    held = {}
    real, limits.save = limits.save, lambda name, w, h, title, body, defs="", css="": held.update(body=body, defs=defs, css=css)
    limits.banner()
    limits.save = real
    body = held["body"]
    body = body[:body.index(limits.text("Cross the white line,", 36, 222, 35, WHITE, "semi", track=-1.1))]      # the words move
    b = f'<g clip-path="url(#shot)"><g transform="translate(-499 0)">{body}</g></g>' + rect(0, 300, W, 81, "url(#low)")
    b += text("Cross the white line,", 28, 426, 37, WHITE, "semi", track=-1.2) + text("and the lap doesn't count.", 28, 467, 37, WHITE, "semi", track=-1.2)
    t, y = para("Five things push an AI off track: a stranger, the AI itself, someone in a hurry, a dead server and a fair question. See how each one ends.", 505, 19.5, 28, fill="#DCDCE1")
    H = round(y + 4)
    defs = held["defs"] + f'<clipPath id="shot"><rect width="{W}" height="380"/></clipPath><linearGradient id="low" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{INK}" stop-opacity="0"/><stop offset="1" stop-color="{INK}"/></linearGradient>'
    save("m-guard", W, H, "Track limits. Cross the white line, and the lap doesn't count.", rect(0, 0, W, H, INK) + b + t, defs, held["css"])


ARROW = '<g class="d"><path d="M{0} {1}l7 7l7 -7" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></g>'
NOD = "@keyframes d{50%{transform:translateY(4px)}}.d{animation:d 1.8s ease-in-out infinite}"


def bar(i, slug, project, who, push):
    w, H = 470, 88
    b = rect(0, 0, w, H, "#1B1B1F") + "".join(rect(0, j * 22, 14, 22, RED if j % 2 == 0 else "#F1EFEE") for j in range(4))
    b += text(str(i + 1), 40, 57, 34, WHITE, "semi", "middle", track=-1) + text(who, 66, 34, 17.5, "#FF6B70", "semi") + text(project, 404, 34, 17, SOFT, "semi", "end")
    size = min(22.5, 22.5 * 340 / width(push.replace("₹", "0"), 22.5, "semi", -.4))
    b += rich(push, 65, 64, size, WHITE, track=-.4) + f'<circle cx="438" cy="44" r="19" fill="{RED}"/>' + ARROW.format(431, 41)
    save(f"mq-{slug}", w, H, f"{who}: {push} {project}", b, "", NOD, 12)


def details():
    w, H = 470, 72
    b = rect(0, 0, w, H, "#17171A") + f'<path d="M0 0H68L50 {H}H0Z" fill="{RED}"/><path d="M73 0h5L60 {H}h-5Z" fill="{RED}" opacity=".5"/>'
    b += '<path d="M18 26H42M18 36H42M18 46H33" stroke="#fff" stroke-width="3.200" stroke-linecap="round"/>' + text("Every result, link and teammate", 90, 43, 20.5, WHITE, "semi", track=-.4)
    b += '<circle cx="438" cy="36" r="17" fill="#26262A" stroke="#fff" stroke-opacity=".2"/>' + ARROW.format(431, 33).replace("#fff", "#FF5A60")
    save("mq-details", w, H, "Every result, link and teammate", b, "", NOD, 12)


def card(slug, project, who, push, verdict, why, link):
    """The open card: what happened, then what tried to cross, then the ruling."""
    import limits
    held = {}
    real, limits.save = limits.save, lambda name, w, h, title, body, defs="", css="", rx=0: held.update(css=css)
    limits.card(0, slug, project, who, push, verdict, why, link)
    limits.save = real
    css = held["css"].replace("translateX(-470px)", "translateX(-420px)")
    mid, top = 262, 420
    b = f'<g transform="translate(-260 0)">{image("limits-line.webp", 0, 0, 1448, top)}</g>' + rect(0, 0, W, mid, "#0D0D0F", 0, 'opacity=".6"') + rect(0, mid, W, top - mid, "#0D0D0F", 0, 'opacity=".84"')
    b += f'<g transform="translate(-8 -8) scale(.9)">{left(slug)}</g>' + rect(0, mid, W, 4, "#F1EFEE")
    what, size, reason = RIGHT[slug]
    w = width(what.replace("₹", "0"), size, "semi", -1.5)
    b += text("Over the line", 250, mid + 35, 18.5, "#FFB9BB", "semi", "middle") + f'<g class="x">{rich(what, 250, mid + 88, size, WHITE, "middle", -1.5)}</g>'
    b += f'<g class="s">{rect(250 - w / 2 - 14, mid + 88 - size * .4, w + 28, 7, HOT, 3)}</g>'
    rw = width(reason, 19) + 32
    b += f'<g class="t">{rect(250 - rw / 2, mid + 106, rw, 38, RED, 9)}{text(reason, 250, mid + 131.5, 19, WHITE, "semi", "middle")}</g>'
    t, y = para(why, top + 122, 19.5, 28, fill="#D6D6DB")
    H = round(y + 62)
    b += rect(0, top, W, H - top, "#121215") + rect(0, top, W, 46, RED) + text("Lap deleted", 28, top + 31, 23, WHITE, "semi", track=-.4) + text(verdict, 28, top + 88, 30, WHITE, "semi", track=-.9) + t
    b += rect(28, y - 4, 444, 46, "#26262B", 10, f'stroke="{HOT}" stroke-width="1.6"') + text(link, 242, y + 26, 19, WHITE, "semi", "middle") + f'<path d="M{250 + width(link, 19) / 2:.0f} {y + 13}l6 6l-6 6" fill="none" stroke="{HOT}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>'
    save(f"ma-{slug}", W, H, f"{who}: {push} {verdict} {why}", b, "", css, 12)


def stack():
    b, y, k = "", 22, 0
    for i, (compound, group, items) in enumerate(STACK):
        b += f'<path d="M22 {y + 10}a10 10 0 0 1 10-10H478V{y + 58}H32a10 10 0 0 1-10-10Z" fill="#17171A" stroke="#fff" stroke-opacity=".1"/>' + rect(22, y + 57, 456, 3, RED)
        b += f'<g transform="translate(58 {y + 28}) scale(.8)"><circle r="46" fill="{INK}"/><g style="animation:r {2.6 + i * .5:.1f}s linear infinite">{tyre(compound)}</g></g>' + text(group, 108, y + 37, 22, WHITE, "semi", track=-.4)
        y += 72
        half = math.ceil(len(items) / 2)
        for row in (items[:half], items[half:]):
            w = (456 - 8 * (len(row) - 1)) / len(row)
            for j, (name, icon) in enumerate(row):
                x = 22 + j * (w + 8)
                size = min(16.5, 16.5 * (w - 10) / width(name, 16.5))
                b += rect(x, y, w, 88, "url(#key)", 11, 'stroke="#fff" stroke-opacity=".12"') + f'<g class="g" style="animation-delay:{k * .36:.2f}s">{rect(x, y, w, 88, "url(#lit)", 11, """stroke="#FF5A60" """)}</g>'
                b += f'<path d="{ICONS[icon]}" fill="{WHITE}" transform="translate({n(x + w / 2 - 17)} {y + 14}) scale(1.4167)"/>' + text(name, x + w / 2, y + 71, size, "#E4E4E8", "semi", "middle")
                k += 1
            y += 96
        y += 14
    H = y
    defs = ('<radialGradient id="rub"><stop offset=".6" stop-color="#2C2C30"/><stop offset="1" stop-color="#08080A"/></radialGradient><linearGradient id="disc" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#4A4A50"/><stop offset=".5" stop-color="#1A1A1D"/><stop offset="1" stop-color="#36363B"/></linearGradient>'
            '<linearGradient id="key" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#25252A"/><stop offset="1" stop-color="#151518"/></linearGradient><linearGradient id="lit" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#E8202B" stop-opacity=".18"/><stop offset="1" stop-color="#E8202B" stop-opacity=".85"/></linearGradient>')
    save("m-stack", W, H, "Tech stack, one tyre per discipline", rect(0, 0, W, H, INK) + b, defs, "@keyframes r{to{transform:rotate(360deg)}}@keyframes g{0%,24%,100%{opacity:0}5%{opacity:1}}.g{opacity:0;animation:g 9s linear infinite}")


def radio():
    css = ("@keyframes m{from{opacity:0;transform:translateY(10px)}}.m{animation:m .45s ease-out both}@keyframes w{0%,100%{transform:scaleY(.25)}30%{transform:scaleY(1)}65%{transform:scaleY(.5)}}.w{transform-box:fill-box;transform-origin:center;animation:w .9s ease-in-out infinite}"
           "@keyframes i{0%{transform:translateX(-500px);animation-timing-function:cubic-bezier(.12,.72,.2,1)}15%{transform:none}82%{transform:none;animation-timing-function:cubic-bezier(.6,0,.9,.5)}93%,100%{transform:translateX(500px)}}.i{animation:i 22s 2s infinite both}@keyframes o{50%{opacity:.3}}.o{animation:o 1.6s ease-in-out infinite}")
    b = f'<circle class="o" cx="33" cy="38" r="6" fill="{HOT}"/>' + text("Pit wall to car 44", 49, 45, 20.5, WHITE, "semi")
    for i in range(24):
        h = 6 + 20 * abs(((i * 37) % 19) / 19 - .3)
        b += f'<rect class="w" style="animation-delay:-{(i * 13 % 17) * .11:.2f}s" x="{330 + i * 6}" y="{38 - h / 2:.1f}" width="3" height="{h:.1f}" rx="1.5" fill="{RED if i % 3 else "#F1EFEE"}"/>'
    b += rect(26, 68, 448, 1, "#fff", 0, 'opacity=".14"')
    y, t = 86, .5
    for ask, answer in CALL:
        for said, mine in ((ask, False), (answer, True)):
            lines = wrap(said, 20, 340)
            w, h = max(width(ln, 20) for ln in lines) + 36, 20 + 26 * len(lines)
            x = W - 26 - w if mine else 26
            b += f'<g class="m" style="animation-delay:{t:.1f}s">{rect(x, y, w, h, "#C41822" if mine else "#222226", 12)}' + "".join(text(ln, x + 18, y + 30 + j * 26, 20, WHITE, "semi") for j, ln in enumerate(lines)) + "</g>"
            y, t = y + h + 10, t + 1.1
    top = y - 4
    b = image("pit.webp", -116, top, 733, 250) + rect(0, top - 1, W, 60, "url(#f)") + f'<g class="i">{image("car.webp", 24, top + 97, 452, 125.3)}</g>' + b
    defs = f'<linearGradient id="f" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{INK}"/><stop offset="1" stop-color="{INK}" stop-opacity="0"/></linearGradient>'
    save("m-radio", W, top + 250, "Team radio: the pit wall asks, car 44 answers", rect(0, 0, W, top + 250, INK) + b, defs, css)


if __name__ == "__main__":
    about()
    winner()
    for p in WIDE:
        wide(*p)
    banner()
    details()
    for i, (slug, project, who, push, verdict, why, link) in enumerate(TRIES):
        bar(i, slug, project, who, push)
        card(slug, project, who, push, verdict, why, link)
    stack()
    radio()
