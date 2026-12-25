"""Builds the hand-made (static content) animated SVGs in assets/.

    python3 scripts/build_art.py

Each panel comes in two sizes: the wide one for desktop and a "-small" one
that the README serves to screens under 800px.
"""
import math

import profile_data as P
from space import (CYAN, GOLD, GREEN, INK, INK2, INK3, INK4, LINE, PINK, VIOLET, Svg,
                   backdrop, escape, fmt, galaxy, pct, pill, shooting_stars,
                   text_width, typewriter)


# ------------------------------------------------------------------ hero

def name_block(svg, x, y1, y2, size, anchor="start", ls=5):
    """Two-line gradient name with a light sweep running across it."""
    grad, sweep, clip, k = svg.uid("ng"), svg.uid("sw"), svg.uid("nc"), svg.uid("swp")
    w = max(text_width(P.FIRST, "g", size, ls), text_width(P.LAST, "g", size, ls)) - ls
    x0 = x - w / 2 if anchor == "middle" else x
    svg.defs.append(
        f'<linearGradient id="{grad}" gradientUnits="userSpaceOnUse" x1="{fmt(x0)}" y1="{fmt(y1 - size)}" '
        f'x2="{fmt(x0 + w)}" y2="{fmt(y2)}"><stop offset="0" stop-color="#7df9ff"/>'
        f'<stop offset=".45" stop-color="#b9a4ff"/><stop offset="1" stop-color="#ff8ad8"/></linearGradient>'
        f'<linearGradient id="{sweep}"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
        f'<stop offset=".5" stop-color="#fff" stop-opacity=".85"/><stop offset="1" stop-color="#fff" stop-opacity="0"/>'
        f'</linearGradient>'
        f'<clipPath id="{clip}">{svg.text(x, y1, P.FIRST, "g", size, "#fff", anchor, ls)}'
        f'{svg.text(x, y2, P.LAST, "g", size, "#fff", anchor, ls)}</clipPath>'
    )
    svg.css.append(
        f".{k}{{transform:translateX(-160px) skewX(-18deg);animation:{k} 7s ease-in-out 1.5s infinite}}"
        f"@keyframes {k}{{0%{{transform:translateX(-160px) skewX(-18deg)}}"
        f"45%,100%{{transform:translateX({fmt(w + 260)}px) skewX(-18deg)}}}}"
    )
    glow = svg.uid("glow")
    svg.defs.append(f'<filter id="{glow}" x="-10%" y="-30%" width="120%" height="160%">'
                    f'<feGaussianBlur stdDeviation="9"/></filter>')
    svg.add(
        # soft static glow behind the letters (a filter on a static layer is cheap)
        f'<g filter="url(#{glow})" opacity=".55">'
        f'{svg.text(x, y1, P.FIRST, "g", size, f"url(#{grad})", anchor, ls)}'
        f'{svg.text(x, y2, P.LAST, "g", size, f"url(#{grad})", anchor, ls)}</g>',
        svg.text(x, y1, P.FIRST, "g", size, f"url(#{grad})", anchor, ls),
        svg.text(x, y2, P.LAST, "g", size, f"url(#{grad})", anchor, ls),
        f'<g clip-path="url(#{clip})"><rect class="{k}" x="{fmt(x0)}" y="{fmt(y1 - size)}" width="90" '
        f'height="{fmt(y2 - y1 + size * 1.3)}" fill="url(#{sweep})" opacity=".7"/></g>',
    )
    return w


def role_line(svg, x, y, size=15, anchor="start"):
    w = text_width(P.ROLE_LINE, "m", size, 2.2) - 2.2
    x0 = x - w / 2 if anchor == "middle" else x
    svg.add(
        f'<rect x="{fmt(x0 - 26)}" y="{fmt(y - size * .42)}" width="16" height="2" rx="1" fill="{CYAN}"/>'
        if anchor == "start" else "",
        svg.text(x, y, P.ROLE_LINE, "m", size, CYAN, anchor, 2.2),
    )


def hero(small=False):
    if small:
        svg = Svg(600, 760, f"{P.FIRST.title()} {P.LAST.title()}, data engineer in Cairo, Egypt. "
                  "A spiral galaxy turns slowly above the name.", seed=11)
        backdrop(svg, nebulae=[(300, 230, 340, "#5b21b6", .6), (60, 520, 260, "#9d174d", .25),
                               (560, 680, 280, "#0e7490", .25)], stars=170, twinkles=34, sparkles=4)
        shooting_stars(svg, [(560, 40, 150, 120, 420, 8, 2), (420, 400, 160, 90, 300, 11, 6.5)])
        galaxy(svg, 300, 235, 255, seed=5, tilt=-18, squash=.44)
        role_line(svg, 300, 466, 17, "middle")
        name_block(svg, 300, 546, 624, 72, "middle", ls=4)
        tw_size = 21
        longest = max(len(t) for t in P.TAGLINES) + 3
        cw = text_width("M", "m", tw_size)
        x0 = 300 - longest * cw / 2
        svg.add(svg.text(x0, 680, "~$", "m", tw_size, PINK))
        typewriter(svg, x0 + cw * 3, 680, P.TAGLINES, size=tw_size)
        pill(svg, 300, 704, P.STATUS, font="m", size=15, dot=GREEN, anchor="middle", h=34)
        svg.save("hero-small.svg")
        return

    svg = Svg(1200, 480, f"{P.FIRST.title()} {P.LAST.title()}, data engineer in Cairo, Egypt. "
              "A spiral galaxy turns slowly next to the name while a terminal line types what I work on.", seed=7)
    backdrop(svg, nebulae=[(880, 230, 460, "#5b21b6", .6), (140, 60, 330, "#9d174d", .26),
                           (480, 500, 380, "#0e7490", .22), (1180, 460, 260, "#1d4ed8", .3)],
             stars=230, twinkles=42, sparkles=5)
    shooting_stars(svg, [(1160, 30, 152, 150, 560, 9, 1.5), (640, 20, 140, 100, 380, 13, 7)])
    galaxy(svg, 890, 244, 285, seed=3, tilt=-18, squash=.42)
    role_line(svg, 98, 116, 16)
    name_block(svg, 72, 206, 292, 90, ls=5)
    cw = text_width("M", "m", 22)
    svg.add(svg.text(72, 356, "~$", "m", 22, PINK))
    typewriter(svg, 72 + cw * 3, 356, P.TAGLINES, size=22)
    pill(svg, 72, 392, P.STATUS, font="m", size=15.5, dot=GREEN, h=36)
    svg.save("hero.svg")


# ------------------------------------------------------------------ about (terminal)

class Timeline:
    """One loop clock per SVG. at(t) returns a class that keeps an element
    hidden until second t of the loop. With animations off (reduced motion)
    everything just shows, which is the finished state."""

    def __init__(self, svg, total):
        self.svg, self.total, self.cache = svg, total, {}

    def at(self, t):
        key = round(t, 2)
        if key not in self.cache:
            k = self.svg.uid("a")
            self.svg.css.append(
                f".{k}{{animation:{k} {self.total}s step-end infinite}}"
                f"@keyframes {k}{{0%{{opacity:0}}{pct(key, self.total)}{{opacity:1}}}}")
            self.cache[key] = k
        return self.cache[key]

    def type(self, x, y, text, t0, dt, cw, fill=None):
        """Characters that appear one by one; returns (svg, end time, cursor steps)."""
        out, steps = [], []
        f = f' fill="{fill}"' if fill else ""
        for j, ch in enumerate(text):
            t = t0 + j * dt
            steps.append((t, x + (j + 1) * cw))
            if ch != " ":
                out.append(f'<text x="{fmt(x + j * cw)}" y="{fmt(y)}" class="{self.at(t)}"{f}>{escape(ch)}</text>')
        return "".join(out), t0 + len(text) * dt, steps

    def cursor(self, frames, w, h, color=CYAN):
        """frames: (t, x, y, visible); the first must be at t=0, the last is the resting state."""
        k = self.svg.uid("cur")
        kf = "".join(f"{pct(t, self.total)}{{transform:translate({fmt(x)}px,{fmt(y)}px);opacity:{int(v)}}}"
                     for t, x, y, v in frames)
        _, x, y, _ = frames[-1]
        self.svg.css.append(f".{k}{{transform:translate({fmt(x)}px,{fmt(y)}px);"
                            f"animation:{k} {self.total}s step-end infinite}}@keyframes {k}{{{kf}}}")
        return (f'<g class="{k}"><rect class="blink" x="1" y="{fmt(-h * .8)}" width="{fmt(w)}" '
                f'height="{fmt(h)}" rx="1.5" fill="{color}" opacity=".85"/></g>')


def ringed_planet(svg, cx, cy, r, tilt=-18, cls=""):
    """Gas giant with rings, drifting storm bands and a moon that passes behind it."""
    clip, body, shade, front, ringg = (svg.uid(p) for p in ("pc", "pb", "ps", "pf", "pr"))
    svg.defs.append(
        f'<clipPath id="{clip}"><circle cx="{fmt(cx)}" cy="{fmt(cy)}" r="{fmt(r)}"/></clipPath>'
        f'<linearGradient id="{body}" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="#312e81"/><stop offset=".22" stop-color="#6d28d9"/>'
        f'<stop offset=".4" stop-color="#c084fc"/><stop offset=".52" stop-color="#f5d0fe"/>'
        f'<stop offset=".64" stop-color="#e879f9"/><stop offset=".82" stop-color="#7e22ce"/>'
        f'<stop offset="1" stop-color="#2e1065"/></linearGradient>'
        f'<radialGradient id="{shade}" cx=".34" cy=".3" r=".85">'
        f'<stop offset="0" stop-color="#fff" stop-opacity=".4"/><stop offset=".33" stop-color="#fff" stop-opacity="0"/>'
        f'<stop offset=".6" stop-color="#05010f" stop-opacity="0"/><stop offset="1" stop-color="#05010f" stop-opacity=".8"/>'
        f'</radialGradient>'
        f'<linearGradient id="{ringg}" x1="0" x2="1"><stop offset="0" stop-color="#f0abfc" stop-opacity=".25"/>'
        f'<stop offset=".5" stop-color="#fde68a" stop-opacity=".9"/><stop offset="1" stop-color="#a5b4fc" stop-opacity=".3"/>'
        f'</linearGradient>'
        f'<clipPath id="{front}"><rect x="{fmt(-3 * r)}" y="0" width="{fmt(6 * r)}" height="{fmt(3 * r)}" '
        f'transform="translate({fmt(cx)} {fmt(cy)}) rotate({tilt})"/></clipPath>'
    )
    rot = f'transform="rotate({tilt} {fmt(cx)} {fmt(cy)})"'
    rings = "".join(
        f'<ellipse cx="{fmt(cx)}" cy="{fmt(cy)}" rx="{fmt(r * k)}" ry="{fmt(r * k * .26)}" fill="none" '
        f'stroke="url(#{ringg})" stroke-width="{fmt(r * sw)}" opacity="{op}" {rot}/>'
        for k, sw, op in ((1.5, .09, .9), (1.66, .05, .65), (1.84, .1, .45), (2.02, .025, .55)))
    storm = svg.uid("storm")
    period = 2.8 * r
    svg.css.append(f".{storm}{{animation:{storm} 16s linear infinite}}"
                   f"@keyframes {storm}{{to{{transform:translateX({fmt(period)}px)}}}}")
    spots = ""
    for copy in (0, 1):
        off = -copy * period
        for dx, dy, w, h, c in ((-0.5, -0.34, .32, .07, "#fdf4ff"), (0.3, 0.12, .22, .09, "#581c87"),
                                (0.9, -0.08, .4, .05, "#f5d0fe"), (-1.1, 0.4, .3, .06, "#3b0764"),
                                (1.3, 0.3, .18, .07, "#fae8ff")):
            spots += (f'<ellipse cx="{fmt(cx + off + dx * r)}" cy="{fmt(cy + dy * r)}" rx="{fmt(w * r)}" '
                      f'ry="{fmt(h * r)}" fill="{c}" opacity=".55"/>')
    bands = "".join(f'<rect x="{fmt(cx - 1.3 * r)}" y="{fmt(cy + dy * r)}" width="{fmt(2.6 * r)}" '
                    f'height="{fmt(h * r)}" fill="{c}" opacity=".28"/>'
                    for dy, h, c in ((-.62, .1, "#1e1b4b"), (-.18, .06, "#fdf4ff"), (.22, .12, "#4c1d95"),
                                     (.55, .05, "#f5d0fe")))
    # moon on a tilted orbit; one copy behind the planet, one in front
    mk, mb, mf = svg.uid("moon"), svg.uid("mb"), svg.uid("mf")
    steps, kf = 48, []
    a, bb = 2.4 * r, 0.62 * r
    ct, st = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    for i in range(steps + 1):
        th = 2 * math.pi * i / steps
        lx, ly = a * math.cos(th), bb * math.sin(th)
        kf.append(f"{100 * i / steps:.2f}%{{transform:translate({fmt(cx + lx * ct - ly * st)}px,"
                  f"{fmt(cy + lx * st + ly * ct)}px)}}")
    svg.css.append(
        f".{mk}{{transform:translate({fmt(cx + a * ct)}px,{fmt(cy + a * st)}px);animation:{mk} 11s linear infinite}}"
        f"@keyframes {mk}{{{''.join(kf)}}}"
        f".{mb}{{opacity:0;animation:{mb} 11s step-end infinite}}@keyframes {mb}{{0%{{opacity:0}}50%{{opacity:1}}}}"
        f".{mf}{{animation:{mf} 11s step-end infinite}}@keyframes {mf}{{0%{{opacity:1}}50%{{opacity:0}}}}"
    )
    moon = lambda c: (f'<g class="{mk}"><g class="{c}"><circle r="{fmt(r * .13)}" fill="#c7d2fe"/>'
                      f'<circle cx="{fmt(r * .04)}" cy="{fmt(r * .04)}" r="{fmt(r * .1)}" fill="#6366f1" opacity=".45"/></g></g>')
    svg.add(
        f'<g class="{cls}">',
        rings,
        moon(mb),
        f'<circle cx="{fmt(cx)}" cy="{fmt(cy)}" r="{fmt(r)}" fill="url(#{body})" {rot}/>',
        f'<g clip-path="url(#{clip})"><g {rot}>{bands}<g class="{storm}">{spots}</g></g></g>',
        f'<circle cx="{fmt(cx)}" cy="{fmt(cy)}" r="{fmt(r)}" fill="url(#{shade})"/>',
        f'<g clip-path="url(#{front})">{rings}</g>',
        moon(mf),
        "</g>",
    )


def window_chrome(svg, title, status_left, status_right, overlay=True):
    w, h = svg.w, svg.h
    clip = backdrop(svg, nebulae=[(w * .8, h * .3, w * .45, "#5b21b6", .45), (w * .1, h * .9, w * .4, "#0e7490", .25)],
                    stars=130, twinkles=20, sparkles=2)
    svg.add(
        f'<g clip-path="url(#{clip})">',
        f'<rect y="46" width="{w}" height="{h - 46}" fill="#05020f" opacity=".5"/>' if overlay else "",
        f'<rect width="{w}" height="46" fill="#120a33" opacity=".85"/>',
        f'<rect y="{h - 34}" width="{w}" height="34" fill="#140b3a"/>',
        f'<rect y="{h - 34}" width="{fmt(text_width(status_left, "mb", 13) + 28)}" height="34" fill="{VIOLET}"/>',
        "</g>",
        f'<path d="M0 46.5H{w}M0 {h - 34.5}H{w}" stroke="{LINE}"/>',
        "".join(f'<circle cx="{26 + i * 22}" cy="23" r="6.5" fill="{c}"/>'
                for i, c in enumerate(("#ff5f57", "#febc2e", "#28c840"))),
        svg.text(w / 2, 28, title, "m", 13.5, INK3, "middle"),
        svg.text(14, h - 12, status_left, "mb", 13, "#140b3a"),
        svg.text(w - 16, h - 12, status_right, "m", 13, INK3, "end"),
    )


def neofetch(svg, tl, x, y, t0, size=15, step=24):
    """Header, dashes and key/value lines starting at (x, y). Returns end y and time."""
    cw = text_width("M", "m", size)
    out = [f'<g class="{tl.at(t0)}">{svg.text(x, y, "mohamed@milky-way", "mb", size + 1, CYAN)}</g>',
           f'<g class="{tl.at(t0 + .1)}">{svg.text(x, y + 22, "-" * 17, "m", size, INK4)}</g>']
    yy, t = y + 22 + step + 2, t0 + .2
    for key, val in P.NEOFETCH:
        out.append(f'<g class="{tl.at(t)}">{svg.text(x, yy, key + ":", "mb", size, VIOLET)}'
                   f'{svg.text(x + 12 * cw, yy, val, "m", size, INK)}</g>')
        yy += step
        t += .07
    colors = ("#1e1b4b", "#7c3aed", "#a78bfa", "#f472b6", "#fb923c", "#facc15", "#4ade80", "#67e8f9")
    out.append(f'<g class="{tl.at(t + .1)}">' + "".join(
        f'<rect x="{fmt(x + i * 3 * cw)}" y="{fmt(yy - 12)}" width="{fmt(3 * cw)}" height="14" fill="{c}"/>'
        for i, c in enumerate(colors)) + "</g>")
    svg.add(*out)
    return yy + 14, t + .2


def about(small=False):
    total = 30
    size, step = (18, 28) if small else (16, 26)
    cw = text_width("M", "m", size)
    title = ("Terminal window titled mohamed@milky-way. neofetch prints: " +
             "; ".join(f"{k}: {v}" for k, v in P.NEOFETCH) + ". cat now.md prints: " + "; ".join(P.NOW) +
             ("." if small else ". ls certs prints: " + ", ".join(P.CERTS) + "."))
    W, H = (600, 1030) if small else (1200, 612)
    svg = Svg(W, H, title, seed=21 if small else 23)
    tl = Timeline(svg, total)
    window_chrome(svg, "mohamed@milky-way: ~", " milky-way ", "0:neofetch  1:now.md*" if not small else "zsh")
    svg.fonts.add("m")
    prompt = lambda x, y, cls="": (f'<g class="{cls}">' if cls else "<g>") + svg.text(x, y, "~$", "m", size, PINK) + "</g>"
    frames = []
    L = 36
    # --- left pane (or top on mobile): neofetch
    svg.add(prompt(L, 86))
    typed, t_end, steps = tl.type(L + 3 * cw, 86, "neofetch", .7, .09, cw)
    svg.add(f'<g class="m" font-size="{size}" fill="{INK}">{typed}</g>')
    frames.append((0, L + 3 * cw, 86, True))
    frames += [(t, x, 86, True) for t, x in steps]
    frames.append((t_end + .15, L + 3 * cw, 86, False))
    if small:
        ringed_planet(svg, 300, 200, 50, cls=tl.at(1.75))
        y_end, t = neofetch(svg, tl, 40, 318, 1.85, size, step)
        R = L
        y = y_end + 40
    else:
        ringed_planet(svg, 176, 300, 60, cls=tl.at(1.75))
        y_end, t = neofetch(svg, tl, 338, 128, 1.85, size, step)
        svg.add(prompt(L, H - 62, tl.at(t + .1)))
        svg.add(f'<path d="M720.5 47V{H - 35}" stroke="{LINE}"/>')
        R, y = 748, 86
    # --- right pane (or below on mobile): now.md, then certs
    t = max(t + .4, 3.4)
    svg.add(prompt(R, y, tl.at(t - .3) if small else ""))
    typed, t_end, steps = tl.type(R + 3 * cw, y, "cat now.md", t + .2, .09, cw)
    svg.add(f'<g class="m" font-size="{size}" fill="{INK}">{typed}</g>')
    frames.append((t - .3, R + 3 * cw, y, True))
    frames += [(tt, x, y, True) for tt, x in steps]
    frames.append((t_end + .15, R + 3 * cw, y, False))
    t = t_end + .35
    y += step + 6
    svg.add(f'<g class="{tl.at(t)}">{svg.text(R, y, "# now", "mb", size, GOLD)}</g>')
    max_chars = 52 if small else 46
    for item in P.NOW:
        words, lines, cur = item.split(), [], ""
        for word in words:
            if cur and len(cur) + 1 + len(word) > max_chars:
                lines.append(cur)
                cur = word
            else:
                cur = f"{cur} {word}".strip()
        lines.append(cur)
        for i, line in enumerate(lines):
            y += step
            t += .12
            svg.add(f'<g class="{tl.at(t)}">' + (svg.text(R, y, "-", "m", size, PINK) if i == 0 else "") +
                    svg.text(R + 2 * cw, y, line, "m", size, INK2) + "</g>")
    if not small:
        y += step + 14
        t += .5
        svg.add(prompt(R, y, tl.at(t)))
        typed, t_end, steps = tl.type(R + 3 * cw, y, "ls certs/", t + .3, .09, cw)
        svg.add(f'<g class="m" font-size="{size}" fill="{INK}">{typed}</g>')
        frames.append((t, R + 3 * cw, y, True))
        frames += [(tt, x, y, True) for tt, x in steps]
        frames.append((t_end + .15, R + 3 * cw, y, False))
        t = t_end + .3
        for i in range(0, len(P.CERTS), 2):
            y += step
            t += .1
            row = "".join(svg.text(R + col * 24 * cw, y, name, "mb", size, GREEN)
                          for col, name in enumerate(P.CERTS[i:i + 2]))
            svg.add(f'<g class="{tl.at(t)}">{row}</g>')
        y += step + 14
        t += .5
        svg.add(prompt(R, y, tl.at(t)))
        typed, t_end, steps = tl.type(R + 3 * cw, y, "cat contact.txt", t + .3, .08, cw)
        svg.add(f'<g class="m" font-size="{size}" fill="{INK}">{typed}</g>')
        frames.append((t, R + 3 * cw, y, True))
        frames += [(tt, x, y, True) for tt, x in steps]
        frames.append((t_end + .15, R + 3 * cw, y, False))
        t = t_end + .3
        for key, val in P.CONTACT:
            y += step
            t += .1
            svg.add(f'<g class="{tl.at(t)}">{svg.text(R, y, key, "mb", size, VIOLET)}'
                    f'{svg.text(R + 11 * cw, y, val, "m", size, CYAN)}</g>')
    y += step + 14
    t += .4
    svg.add(prompt(R, y, tl.at(t)))
    frames.append((t, R + 3 * cw, y, True))
    svg.add(tl.cursor(frames, cw * .9, size * 1.2))
    svg.save("about-small.svg" if small else "about.svg")


# ------------------------------------------------------------------ journey (career)

def catmull_rom(pts):
    """Smooth cubic segments through every point."""
    segs = []
    for i in range(len(pts) - 1):
        p0 = pts[i - 1] if i else pts[i]
        p1, p2 = pts[i], pts[i + 1]
        p3 = pts[i + 2] if i + 2 < len(pts) else pts[i + 1]
        c1 = (p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6)
        c2 = (p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6)
        segs.append((p1, c1, c2, p2))
    return segs


def bezier(seg, t):
    (x0, y0), (x1, y1), (x2, y2), (x3, y3) = seg
    u = 1 - t
    x = u ** 3 * x0 + 3 * u * u * t * x1 + 3 * u * t * t * x2 + t ** 3 * x3
    y = u ** 3 * y0 + 3 * u * u * t * y1 + 3 * u * t * t * y2 + t ** 3 * y3
    dx = 3 * u * u * (x1 - x0) + 6 * u * t * (x2 - x1) + 3 * t * t * (x3 - x2)
    dy = 3 * u * u * (y1 - y0) + 6 * u * t * (y2 - y1) + 3 * t * t * (y3 - y2)
    return x, y, math.degrees(math.atan2(dy, dx))


def sample_segment(seg, n):
    """n+1 points evenly spaced by arc length, plus the segment length."""
    fine = [bezier(seg, i / 400) for i in range(401)]
    acc = [0.0]
    for a, b in zip(fine, fine[1:]):
        acc.append(acc[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    total, out, j = acc[-1], [], 0
    for i in range(n + 1):
        target = total * i / n
        while j < 400 and acc[j + 1] < target:
            j += 1
        out.append(fine[min(j + 1, 400)] if i else fine[0])
    return out, total


def rocket():
    return ('<g transform="translate(-13 0)"><path class="flame" d="M0 -4.5L-17 0L0 4.5Z" fill="#fb923c"/>'
            '<path class="flame" d="M0 -2.5L-10 0L0 2.5Z" fill="#fde68a"/></g>'
            '<path d="M-12 -7L-19 -15L-4 -7ZM-12 7L-19 15L-4 7Z" fill="#f472b6"/>'
            '<path d="M-14 -7H5Q17 -6 22 0Q17 6 5 7H-14Z" fill="#ede9fe"/>'
            '<path d="M-14 -7H-9V7H-14Z" fill="#a78bfa"/>'
            '<circle cx="5" r="3.4" fill="#67e8f9" stroke="#312e81" stroke-width="1.6"/>')


def journey(small=False):
    n = len(P.JOURNEY)
    if small:
        W, H = 600, 1170
        pts = [(74 if i % 2 == 0 else 54, 120 + i * 232) for i in range(n)]
    else:
        W, H = 1200, 500
        pts = [(130 + i * 235, 300 if i % 2 == 0 else 196) for i in range(n)]
    title = "Career path drawn as a rocket's flight between planets. " + " ".join(
        f"{j['when']}: {j['org']}, {j['role']}, {j['lines'][0]}, {j['lines'][1]}." for j in P.JOURNEY)
    svg = Svg(W, H, title, seed=31 if small else 33)
    backdrop(svg, nebulae=[(W * .2, H * .2, W * .35, "#9d174d", .22), (W * .75, H * .75, W * .4, "#5b21b6", .45),
                           (W * .95, H * .1, W * .25, "#0e7490", .3)], stars=200 if small else 220,
             twinkles=34, sparkles=4)
    segs = catmull_rom(pts)
    d = f"M{fmt(pts[0][0])} {fmt(pts[0][1])}" + "".join(
        f"C{fmt(c1[0])} {fmt(c1[1])} {fmt(c2[0])} {fmt(c2[1])} {fmt(p2[0])} {fmt(p2[1])}" for _, c1, c2, p2 in segs)
    # timing: constant speed between stops, a short pause at every planet
    total, start, hold, speed = 20.0, 0.8, 0.9, 150.0
    samples, t, frames, arrive = [], start, [], [0.0]
    length_done = 0.0
    trail = [(0.0, 0.0)]
    frames.append((0.0, *pts[0], bezier(segs[0], 0)[2]))
    for i, seg in enumerate(segs):
        pts_i, seg_len = sample_segment(seg, 22)
        dur = seg_len / speed
        frames.append((t, pts_i[0][0], pts_i[0][1], pts_i[0][2]))
        trail.append((t, length_done))
        for k, (x, y, a) in enumerate(pts_i[1:], 1):
            tt = t + dur * k / 22
            frames.append((tt, x, y, a))
            trail.append((tt, length_done + seg_len * k / 22))
        t += dur
        length_done += seg_len
        arrive.append(t)
        t += hold
    end_angle = frames[-1][3]
    fade_at = total - 1.2
    frames.append((fade_at, pts[-1][0], pts[-1][1], end_angle))
    L = length_done
    tg, gl = svg.uid("tg"), svg.uid("glow")
    svg.defs.append(
        f'<linearGradient id="{tg}" gradientUnits="userSpaceOnUse" x1="{fmt(pts[0][0])}" y1="{fmt(pts[0][1])}" '
        f'x2="{fmt(pts[-1][0])}" y2="{fmt(pts[-1][1])}">'
        + "".join(f'<stop offset="{i / (n - 1):.2f}" stop-color="{j["color"]}"/>' for i, j in enumerate(P.JOURNEY))
        + "</linearGradient>"
        f'<filter id="{gl}" x="-5%" y="-30%" width="110%" height="160%"><feGaussianBlur stdDeviation="4"/></filter>'
    )
    rk, tk, op = svg.uid("rk"), svg.uid("trl"), svg.uid("rop")
    kf = "".join(f"{pct(tt, total)}{{transform:translate({fmt(x)}px,{fmt(y)}px) rotate({a:.1f}deg)}}"
                 for tt, x, y, a in frames)
    tkf = "".join(f"{pct(tt, total)}{{stroke-dashoffset:{fmt(L + 4 - s)}}}" for tt, s in trail)
    svg.css.append(
        f".{rk}{{transform:translate({fmt(pts[-1][0])}px,{fmt(pts[-1][1])}px) rotate({end_angle:.1f}deg);"
        f"animation:{rk} {total}s linear infinite}}@keyframes {rk}{{{kf}100%{{transform:translate({fmt(pts[-1][0])}px,"
        f"{fmt(pts[-1][1])}px) rotate({end_angle:.1f}deg)}}}}"
        f".{tk}{{stroke-dashoffset:0;animation:{tk} {total}s linear infinite}}"
        f"@keyframes {tk}{{{tkf}{pct(fade_at, total)}{{stroke-dashoffset:0}}100%{{stroke-dashoffset:0}}}}"
        f".{op}{{animation:{op} {total}s linear infinite}}"
        f"@keyframes {op}{{0%{{opacity:0}}3%{{opacity:1}}{pct(fade_at, total)}{{opacity:1}}"
        f"{pct(fade_at + .8, total)}{{opacity:0}}100%{{opacity:0}}}}"
        ".flame{animation:flick .16s steps(2) infinite}@keyframes flick{50%{transform:scaleX(.6)}}"
    )
    svg.add(
        f'<path d="{d}" fill="none" stroke="{INK4}" stroke-width="2" stroke-dasharray="2 9" stroke-linecap="round"/>',
        f'<g class="{op}"><path class="{tk}" d="{d}" fill="none" stroke="url(#{tg})" stroke-width="7" opacity=".45" '
        f'filter="url(#{gl})" stroke-dasharray="{fmt(L + 4)} {fmt(L + 4)}"/>'
        f'<path class="{tk}" d="{d}" fill="none" stroke="url(#{tg})" stroke-width="2.6" stroke-linecap="round" '
        f'stroke-dasharray="{fmt(L + 4)} {fmt(L + 4)}"/></g>',
    )
    # planets and cards
    for i, (job, (x, y)) in enumerate(zip(P.JOURNEY, pts)):
        c = job["color"]
        lit = svg.uid("lit")
        ta = arrive[i]
        svg.css.append(
            f".{lit}{{animation:{lit} {total}s linear infinite}}"
            f"@keyframes {lit}{{0%,{pct(ta, total)}{{opacity:.28}}{pct(ta + .35, total)},100%{{opacity:1}}}}"
            if ta > 0 else "")
        pg = svg.uid("pl")
        svg.defs.append(f'<radialGradient id="{pg}" cx=".35" cy=".35" r=".75"><stop offset="0" stop-color="#fff"/>'
                        f'<stop offset=".35" stop-color="{c}"/><stop offset="1" stop-color="#0b0626"/></radialGradient>')
        is_next = i == n - 1
        svg.add(
            f'<g class="{lit if ta > 0 else ""}">',
            f'<g transform="translate({fmt(x)} {fmt(y)})"><circle class="pulse" r="16" fill="none" stroke="{c}" '
            f'stroke-width="2"/>' + (f'<circle class="pulse" r="16" fill="none" stroke="{c}" stroke-width="2" '
                                     f'style="animation-delay:-1.1s"/>' if is_next else "") +
            f'<circle r="22" fill="{c}" opacity=".16"/><circle r="13" fill="url(#{pg})"/></g>',
        )
        # card
        if small:
            cx0, cw_, ch_ = 118, 458, 176
            cy0 = y - ch_ / 2
            fs = dict(pill=16, ph=30, org=27, role=20, line=17, y_org=48, y_role=86, y_l1=122, y_l2=152)
        else:
            cw_, ch_ = 300, 138
            cx0 = min(max(x - cw_ / 2, 22), W - 22 - cw_)
            cy0 = y + 34 if i % 2 == 0 else y - 34 - ch_
            fs = dict(pill=13, ph=24, org=21, role=16, line=14, y_org=37, y_role=68, y_l1=96, y_l2=120)
        when_w = text_width(job["when"], "mb", fs["pill"]) + fs["ph"] * .8
        org_y = cy0 + fs["y_org"]
        svg.add(
            f'<rect x="{fmt(cx0)}" y="{fmt(cy0)}" width="{cw_}" height="{ch_}" rx="14" fill="#0c0728" '
            f'fill-opacity=".82" stroke="{c}" stroke-opacity=".45"/>',
            f'<rect x="{fmt(cx0 + 16)}" y="{fmt(org_y - fs["ph"] * .78)}" width="{fmt(when_w)}" height="{fs["ph"]}" '
            f'rx="{fs["ph"] / 2}" fill="{c}" fill-opacity=".16" stroke="{c}" stroke-opacity=".6"/>',
            svg.text(cx0 + 16 + when_w / 2, org_y - fs["ph"] * .78 + fs["ph"] / 2 + fs["pill"] * .36, job["when"],
                     "mb", fs["pill"], c, "middle"),
            svg.text(cx0 + 16 + when_w + 12, org_y, job["org"], "sb", fs["org"], INK),
            svg.text(cx0 + 16, cy0 + fs["y_role"], job["role"], "s", fs["role"], INK2),
            svg.text(cx0 + 16, cy0 + fs["y_l1"], job["lines"][0], "m", fs["line"], INK3),
            svg.text(cx0 + 16, cy0 + fs["y_l2"], job["lines"][1], "mb", fs["line"], c),
            "</g>",
        )
    svg.add(f'<g class="{op}"><g class="{rk}">{rocket()}</g></g>')
    svg.save("journey-small.svg" if small else "journey.svg")


# ------------------------------------------------------------------ universe (tech stack)

def universe(small=False):
    if small:
        W, H, cx, cy, sun = 600, 660, 300, 282, 40
        radii, squash, label, pr = (100, 168, 232), (1, 1, 1), 17, (15, 13.5, 12)
    else:
        W, H, cx, cy, sun = 1200, 580, 600, 282, 50
        radii, squash, label, pr = (200, 345, 500), (.4, .37, .35), 15.5, (16, 14, 12)
    periods = (40, 62, 90)
    names = ", ".join(n for orbit in P.ORBITS for n, _ in orbit)
    svg = Svg(W, H, f"My tech stack as a solar system. SQL and Python sit in the middle as the sun. "
                    f"Planets on three orbits: {names}.", seed=41 if small else 43)
    backdrop(svg, nebulae=[(cx, cy, W * .5, "#5b21b6", .5), (W * .08, H * .15, W * .3, "#9d174d", .22),
                           (W * .92, H * .85, W * .3, "#0e7490", .28)], stars=220, twinkles=36, sparkles=4)
    # orbit rings
    rings = []
    for a, s, c in zip(radii, squash, (CYAN, VIOLET, PINK)):
        rings.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{a}" ry="{fmt(a * s)}" fill="none" stroke="{c}" '
                     f'stroke-opacity=".35" stroke-width="1.2" stroke-dasharray="3 7"/>'
                     f'<ellipse cx="{cx}" cy="{cy}" rx="{a}" ry="{fmt(a * s)}" fill="none" stroke="{c}" '
                     f'stroke-opacity=".06" stroke-width="12"/>')
    svg.add(*rings)
    back, front = [], []
    for o, (orbit, a, s, period, r) in enumerate(zip(P.ORBITS, radii, squash, periods, pr)):
        b = a * s
        mv, fv, bv = svg.uid("orb"), svg.uid("of"), svg.uid("ob")
        steps, kf = 60, []
        for i in range(steps + 1):
            th = 2 * math.pi * i / steps
            depth = (1 + math.sin(th)) / 2 if not small else .72
            kf.append(f"{100 * i / steps:.2f}%{{transform:translate({fmt(cx + a * math.cos(th))}px,"
                      f"{fmt(cy + b * math.sin(th))}px) scale({.74 + .36 * depth:.3f});opacity:{.5 + .5 * depth:.2f}}}")
        svg.css.append(
            f".{mv}{{animation:{mv} {period}s linear infinite}}@keyframes {mv}{{{''.join(kf)}}}"
            f".{fv}{{animation:{fv} {period}s step-end infinite}}@keyframes {fv}{{0%{{opacity:1}}50%{{opacity:0}}}}"
            f".{bv}{{animation:{bv} {period}s step-end infinite}}@keyframes {bv}{{0%{{opacity:0}}50%{{opacity:1}}}}")
        for j, (name, color) in enumerate(orbit):
            phase = j / len(orbit) + o * .13
            th = 2 * math.pi * phase
            depth = (1 + math.sin(th)) / 2 if not small else .72
            delay = f"animation-delay:{-phase * period:.2f}s"
            base = (f"transform:translate({fmt(cx + a * math.cos(th))}px,{fmt(cy + b * math.sin(th))}px) "
                    f"scale({.74 + .36 * depth:.3f});opacity:{.5 + .5 * depth:.2f}")
            gid = svg.uid("pg")
            svg.defs.append(f'<radialGradient id="{gid}" cx=".32" cy=".3" r=".8"><stop offset="0" stop-color="#fff"/>'
                            f'<stop offset=".3" stop-color="{color}"/><stop offset="1" stop-color="#0b0626"/></radialGradient>')
            ring = (f'<ellipse rx="{fmt(r * 1.7)}" ry="{fmt(r * .45)}" fill="none" stroke="{color}" stroke-width="1.6" '
                    f'opacity=".7" transform="rotate(-18)"/>' if j % 3 == 1 else "")
            body = (f'<circle r="{fmt(r * 1.9)}" fill="{color}" opacity=".12"/>{ring}'
                    f'<circle r="{fmt(r)}" fill="url(#{gid})"/>'
                    + svg.text(0, r + label + 4, name, "m", label, INK2, "middle"))
            sin_pos = math.sin(th) >= 0
            for layer, vis, on in ((front, fv, sin_pos), (back, bv, not sin_pos)):
                layer.append(f'<g class="{mv}" style="{base};{delay}"><g class="{vis}" '
                             f'style="opacity:{1 if on else 0};{delay}">{body}</g></g>')
    svg.add(*back)
    # the sun: SQL + Python
    sg, cg = svg.uid("sun"), svg.uid("cor")
    svg.defs.append(
        f'<radialGradient id="{sg}" cx=".4" cy=".38" r=".7"><stop offset="0" stop-color="#fffbeb"/>'
        f'<stop offset=".45" stop-color="#fde68a"/><stop offset=".8" stop-color="#fb923c"/>'
        f'<stop offset="1" stop-color="#ea580c"/></radialGradient>'
        f'<radialGradient id="{cg}"><stop offset=".35" stop-color="#fbbf24" stop-opacity=".55"/>'
        f'<stop offset=".6" stop-color="#f472b6" stop-opacity=".18"/><stop offset="1" stop-color="#7c3aed" stop-opacity="0"/>'
        f'</radialGradient>'
    )
    svg.add(
        f'<circle cx="{cx}" cy="{cy}" r="{sun * 2.6}" fill="url(#{cg})"/>',
        f'<g transform="translate({cx} {cy})"><circle class="pulse" r="{sun}" fill="none" stroke="#fde68a" '
        f'stroke-width="2"/><circle class="pulse" r="{sun}" fill="none" stroke="#fde68a" stroke-width="2" '
        f'style="animation-delay:-1.1s"/></g>',
        f'<circle cx="{cx}" cy="{cy}" r="{sun}" fill="url(#{sg})"/>',
        svg.text(cx, cy + sun * .08, P.CORE[0], "g", sun * .58, "#3b0764", "middle", 1.5),
        svg.text(cx, cy + sun * .5, P.CORE[1], "gb", sun * .26, "#5b21b6", "middle", 2),
    )
    svg.add(*front)
    # legend
    lx, ly = (24, H - 92) if not small else (28, H - 86)
    for i, txt in enumerate(P.ORBIT_NAMES):
        y = ly + i * (24 if not small else 27)
        svg.add(f'<ellipse cx="{lx + 8}" cy="{y - 5}" rx="8" ry="4" fill="none" stroke="{(CYAN, VIOLET, PINK)[i]}" '
                f'stroke-width="2"/>', svg.text(lx + 24, y, txt, "m", 14 if not small else 17, INK3))
    svg.save("universe-small.svg" if small else "universe.svg")


# ------------------------------------------------------------------ footer

def footer(small=False):
    W, H = (600, 380) if small else (1200, 300)
    svg = Svg(W, H, "Thanks for stopping by. A rocket lifts off from a planet's horizon. "
                    "End of stream, offset committed.", seed=51 if small else 53)
    horizon = H - (92 if small else 70)
    backdrop(svg, nebulae=[(W * .5, horizon, W * .55, "#7c3aed", .5), (W * .1, H * .2, W * .25, "#9d174d", .22),
                           (W * .9, H * .2, W * .25, "#0e7490", .28)], stars=160 if small else 200,
             twinkles=30, sparkles=3, area=(0, 0, W, horizon - 20))
    R = W * 2.2
    pg, rim, gl, sm = svg.uid("pl"), svg.uid("rim"), svg.uid("gl"), svg.uid("smoke")
    svg.defs.append(
        f'<linearGradient id="{pg}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2e1065"/>'
        f'<stop offset=".05" stop-color="#140a33"/><stop offset="1" stop-color="#05020f"/></linearGradient>'
        f'<linearGradient id="{rim}" x1="0" x2="1"><stop offset="0" stop-color="{CYAN}" stop-opacity="0"/>'
        f'<stop offset=".5" stop-color="#f0abfc"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></linearGradient>'
        f'<filter id="{gl}" x="-10%" y="-200%" width="120%" height="500%"><feGaussianBlur stdDeviation="8"/></filter>'
        f'<radialGradient id="{sm}"><stop offset="0" stop-color="#e9d5ff" stop-opacity=".55"/>'
        f'<stop offset="1" stop-color="#e9d5ff" stop-opacity="0"/></radialGradient>'
    )
    cy = horizon + R
    arc = f"M{fmt(W / 2 - R)} {fmt(cy)}A{fmt(R)} {fmt(R)} 0 0 1 {fmt(W / 2 + R)} {fmt(cy)}"
    # rocket lift-off from the horizon, then a long quiet pause
    lx = W * (.76 if not small else .78)
    rk, sk = svg.uid("lift"), svg.uid("puff")
    svg.css.append(
        f".{rk}{{opacity:0;animation:{rk} 12s ease-in infinite}}"
        f"@keyframes {rk}{{0%{{transform:translate(0,0);opacity:0}}4%{{transform:translate(0,0);opacity:1}}"
        f"30%{{transform:translate({fmt(W * .12)}px,-{fmt(horizon + 60)}px);opacity:1}}"
        f"31%,100%{{transform:translate({fmt(W * .12)}px,-{fmt(horizon + 60)}px);opacity:0}}}}"
        f".{sk}{{opacity:0;animation:{sk} 12s ease-out infinite}}"
        f"@keyframes {sk}{{0%,3%{{transform:scale(.2);opacity:0}}8%{{opacity:.9}}40%{{transform:scale(1.6);opacity:0}}"
        f"100%{{opacity:0}}}}"
    )
    ang = math.degrees(math.atan2(-(horizon + 60), W * .12))
    svg.add(
        f'<path d="{arc}" fill="none" stroke="url(#{rim})" stroke-width="10" filter="url(#{gl})" opacity=".8"/>',
        f'<g transform="translate({fmt(lx)} {fmt(horizon - 8)})"><ellipse class="{sk}" rx="34" ry="12" '
        f'fill="url(#{sm})"/></g>',
        f'<g transform="translate({fmt(lx)} {fmt(horizon - 14)})"><g class="{rk}"><g transform="rotate({ang:.1f})">'
        f'{rocket()}</g></g></g>',
        f'<path d="{arc}Z" fill="url(#{pg})"/>',
        f'<path d="{arc}" fill="none" stroke="url(#{rim})" stroke-width="1.6"/>',
    )
    # a few city-light-like data centres on the planet
    for i in range(7 if small else 12):
        x = W * (.08 + .84 * i / (6 if small else 11)) + svg.rng.uniform(-14, 14)
        y = cy - math.sqrt(max(R * R - (x - W / 2) ** 2, 0)) + svg.rng.uniform(10, 34)
        svg.add(f'<circle class="tw{i % 5}" cx="{fmt(x)}" cy="{fmt(y)}" r="1.6" fill="{GOLD}" opacity=".8"/>')
    if small:
        svg.add(svg.text(W / 2, 112, "THANKS FOR", "g", 40, "#efe9ff", "middle", 5),
                svg.text(W / 2, 162, "STOPPING BY", "g", 40, "#efe9ff", "middle", 5),
                svg.text(W / 2, 210, "end of stream · offset committed", "m", 18, INK3, "middle"))
    else:
        svg.add(svg.text(W / 2, 118, "THANKS FOR STOPPING BY", "g", 40, "#efe9ff", "middle", 6),
                svg.text(W / 2, 160, "end of stream · offset committed", "m", 18, INK3, "middle"))
    svg.save("footer-small.svg" if small else "footer.svg")


if __name__ == "__main__":
    import sys
    which = sys.argv[1:] or ["hero"]
    for name in which:
        fn = globals()[name]
        fn(small=False)
        fn(small=True)
