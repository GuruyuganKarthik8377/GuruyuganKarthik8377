"""Resume section: internships as tyre stints, certificates, and hackathons as cars near the flag.

Everything here comes from Guruyugan-Karthik-Resume.pdf. Run `python3 pitwall/resume.py` after changing either.
"""
from contributions import car
from kit import *
from panels import tyre
from sections import HOT, INK, PANEL, RED, SOFT, save

STINTS = [      # tyre, role, where, what, when
    ("SOFT", "AI/ML Intern", "Flextronics", "Prompt security and document Q&A", "Apr to May 2026"),
    ("MEDIUM", "Agentic AI Intern", "Skilleareum.ai", "Learning agents, quizzes and flashcards", "Nov to Dec 2025"),
    ("HARD", "B.E. Computer Science", "", "Chennai Institute of Technology", "2024 to 2028"),
]
PAPERS = [      # issuer, certificates
    ("Palo Alto Networks", "Cybersecurity and Network Security"),
    ("MongoDB", "RAG apps and advanced schema design"),
    ("Anthropic Academy", "AI Fluency and Claude 101"),
]
RACES = [       # result, event, field, share of the field behind (sets where the car stands)
    ("Jury Prize", "SEBI TechSprint 2026", "1 of 7 winners from 512 applications", 1 - 7 / 512),
    ("Top 8", "Tech4Bharat GAVS Hackathon 2026", "500+ teams, Bengaluru", 1 - 8 / 500),
    ("Top 20", "CipherCop 2026 National Hackathon", "200+ teams, Hyderabad", 1 - 20 / 200),
]
TITLE = ("Resume. " + " ".join(f"{role}{', ' + where if where else ''}, {when}: {what}." for _, role, where, what, when in STINTS)
         + " Certificates: " + "; ".join(f"{a}, {c}" for a, c in PAPERS) + ". Hackathons: " + "; ".join(f"{r}, {e}, {f}" for r, e, f, _ in RACES) + ".")
DEFS = ('<radialGradient id="rub"><stop offset=".6" stop-color="#2C2C30"/><stop offset="1" stop-color="#08080A"/></radialGradient>'
        '<linearGradient id="disc" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#4A4A50"/><stop offset=".5" stop-color="#1A1A1D"/><stop offset="1" stop-color="#36363B"/></linearGradient>'
        f'<linearGradient id="trail"><stop offset="0" stop-color="{HOT}" stop-opacity="0"/><stop offset="1" stop-color="{HOT}" stop-opacity=".75"/></linearGradient>'
        '<radialGradient id="warm" cx=".85" cy="1" r=".9"><stop offset="0" stop-color="#5A0D14"/><stop offset="1" stop-color="#5A0D14" stop-opacity="0"/></radialGradient>')
CSS = ("@keyframes r{to{transform:rotate(360deg)}}@keyframes v{0%{transform:translateX(-620px)}22%,100%{transform:none}}.v{animation:v 9s cubic-bezier(.12,.7,.2,1) infinite}")


def spinning(compound, x, y, k, t):
    return f'<g transform="translate({x} {y}) scale({k})"><g style="animation:r {t}s linear infinite">{tyre(compound)}</g></g>'


def lane(i, x0, x1, y, h, share, scale):
    """One strip of track. The car's nose marks how much of the field finished behind it; the line is 100%."""
    line = x1 - 34
    b = f'<clipPath id="k{i}"><rect x="{x0}" y="{y}" width="{x1 - x0}" height="{h}" rx="8"/></clipPath><g clip-path="url(#k{i})">' + rect(x0, y, x1 - x0, h, "#232327")
    b += rect(x0, y, x1 - x0, 3, "#F1EFEE", 0, 'opacity=".7"') + rect(x0, y + h - 3, x1 - x0, 3, "#F1EFEE", 0, 'opacity=".7"')
    b += f'<path d="M{x0} {y + h / 2}H{line}" stroke="#fff" stroke-opacity=".16" stroke-width="1.5" stroke-dasharray="12 14"/>'
    s = (h - 6) / 8
    b += rect(line, y + 3, 2 * s, h - 6, "#F1EFEE") + "".join(rect(line + c * s, y + 3 + r * s, s, s, "#111114") for r in range(8) for c in range(2) if (r + c) % 2)
    nose = x0 + (line - x0) * share
    b += f'<g class="v" style="animation-delay:{i * .35:.2f}s"><g transform="translate({n(nose - 33 * scale)} {y + h / 2}) scale({scale})">{rect(-210, -2.5, 180, 5, "url(#trail)")}{car()}</g></g>'
    return b + "</g>"


def desktop():
    W, H = 1000, 566
    b = rect(0, 0, W, H, INK) + rect(0, 0, W, H, "url(#warm)") + rect(0, 0, 6, H, RED)
    x0, w0, x1, w1, top, row = 32, 556, 604, 370, 28, 74
    for x, w in ((x0, w0), (x1, w1)):
        b += rect(x, top, w, 42 + 3 * row, PANEL, 12, 'stroke="#fff" stroke-opacity=".1"')
    b += text("Experience", x0 + 20, top + 31, 17, HOT, "semi") + text("Certificates", x1 + 22, top + 31, 17, HOT, "semi")
    for i, (compound, role, where, what, when) in enumerate(STINTS):
        y = top + 42 + i * row
        b += rect(x0 + 20, y, w0 - 40, 1, "#fff", 0, 'opacity=".1"') + spinning(compound, x0 + 48, y + 37, .68, 2.8 + i * .6)
        b += text(role, x0 + 92, y + 32, 19, WHITE, "semi", track=-.3) + (text(where, x0 + 92 + width(role, 19, track=-.3) + 12, y + 32, 17, "#FF7A7F", "semi") if where else "")
        b += text(what, x0 + 92, y + 56, 15.5, "#C4C4CA", "semi") + text(when, x0 + w0 - 20, y + 32, 14.8, SOFT, "semi", "end")
    for i, (issuer, names) in enumerate(PAPERS):
        y = top + 42 + i * row
        b += rect(x1 + 22, y, w1 - 44, 1, "#fff", 0, 'opacity=".1"') + text(issuer, x1 + 22, y + 32, 18, WHITE, "semi", track=-.2) + text(names, x1 + 22, y + 56, 15.5, "#C4C4CA", "semi")
        assert width(names, 15.5) < w1 - 40, names
    y = top + 42 + 3 * row + 38
    b += text("Hackathon finishes", x0, y, 21, WHITE, "semi", track=-.4) + text("Closer to the flag means more of the field behind", 968, y, 15, SOFT, "semi", "end")
    for i, (result, event, field, share) in enumerate(RACES):
        t = y + 20 + i * 66
        b += text(result, x0, t + 36, 25, WHITE, "semi", track=-.6) + text(event, x0 + 146, t + 24, 16, WHITE, "semi") + text(field, x0 + 146, t + 45, 14.8, SOFT, "semi")
        b += lane(i, 490, 968, t, 56, share, 1.15)
    save("resume", W, H, TITLE.replace("&", "&amp;"), b, DEFS, CSS)


def phone():
    W, x0, w0, row = 500, 24, 452, 100
    b, y = "", 24
    b += rect(x0, y, w0, 44 + 3 * row, PANEL, 12, 'stroke="#fff" stroke-opacity=".1"') + text("Experience", x0 + 18, y + 31, 19, HOT, "semi")
    y += 44
    for i, (compound, role, where, what, when) in enumerate(STINTS):
        b += rect(x0 + 18, y, w0 - 36, 1, "#fff", 0, 'opacity=".1"') + spinning(compound, x0 + 48, y + 50, .78, 2.8 + i * .6)
        b += text(role, x0 + 96, y + 32, 20.5, WHITE, "semi", track=-.3) + (text(where, x0 + 96, y + 57, 17.5, "#FF7A7F", "semi") if where else text(when, x0 + 96, y + 57, 16.5, SOFT, "semi"))
        if where:
            b += text(when, x0 + w0 - 18, y + 57, 16.5, SOFT, "semi", "end")
        size = min(16.5, 16.5 * (w0 - 112) / width(what, 16.5))
        b += text(what, x0 + 96, y + 81, size, "#C4C4CA", "semi")
        y += row
    y += 14
    b += rect(x0, y, w0, 44 + 3 * 74, PANEL, 12, 'stroke="#fff" stroke-opacity=".1"') + text("Certificates", x0 + 18, y + 31, 19, HOT, "semi")
    y += 44
    for issuer, names in PAPERS:
        b += rect(x0 + 18, y, w0 - 36, 1, "#fff", 0, 'opacity=".1"') + text(issuer, x0 + 18, y + 33, 20, WHITE, "semi", track=-.2) + text(names, x0 + 18, y + 58, 17, "#C4C4CA", "semi")
        y += 74
    y += 44
    b += text("Hackathon finishes", x0, y, 24, WHITE, "semi", track=-.4) + text("Closer to the flag means more of the field behind", x0, y + 26, 16.5, SOFT, "semi")
    y += 46
    for i, (result, event, field, share) in enumerate(RACES):
        b += text(result, x0, y + 25, 25, WHITE, "semi", track=-.6) + text(field, x0 + w0, y + 24, 16.2, SOFT, "semi", "end") + text(event, x0, y + 50, 17.5, WHITE, "semi")
        b += lane(i, x0, x0 + w0, y + 62, 54, share, 1.1)
        y += 140
    H = round(y - 2)
    save("m-resume", W, H, TITLE.replace("&", "&amp;"), rect(0, 0, W, H, INK) + rect(0, 0, W, H, "url(#warm)") + rect(0, 0, W, 6, RED) + b, DEFS, CSS)


if __name__ == "__main__":
    desktop()
    phone()
