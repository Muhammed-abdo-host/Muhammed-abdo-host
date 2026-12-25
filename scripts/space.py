"""Shared building blocks for the space-themed profile SVGs.

Everything here is plain Python (standard library only) so the same code runs
locally and inside GitHub Actions. Fonts are embedded as base64 WOFF2 subsets
(scripts/fonts.json), because an SVG loaded through an <img> tag on GitHub
cannot fetch anything from the network.
"""
import json
import math
import os
import random
from xml.sax.saxutils import escape

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ASSETS = os.path.join(ROOT, "assets")

with open(os.path.join(HERE, "fonts.json"), encoding="utf-8") as fh:
    FONTS = json.load(fh)

# short class name -> (fonts.json key, css fallback)
FONT_CLASSES = {
    "g": ("gothic", "sans-serif"),       # URW Gothic Demi, display
    "gb": ("gothicBook", "sans-serif"),  # URW Gothic Book
    "s": ("sans", "sans-serif"),         # Ubuntu Sans 400
    "sb": ("sansBold", "sans-serif"),    # Ubuntu Sans 700
    "m": ("mono", "monospace"),          # Ubuntu Sans Mono 400
    "mb": ("monoBold", "monospace"),     # Ubuntu Sans Mono 700
}

# palette
BG0 = "#04010d"
BG1 = "#0a0522"
BG2 = "#160b3f"
INK = "#efeaff"
INK2 = "#c4baf0"
INK3 = "#8a80c2"
INK4 = "#5d5591"
LINE = "#2d2468"
CYAN = "#67e8f9"
VIOLET = "#a78bfa"
PINK = "#f472b6"
GOLD = "#fcd34d"
GREEN = "#4ade80"
BLUE = "#60a5fa"
ORANGE = "#fb923c"


def fmt(v):
    """Compact number for SVG attributes."""
    s = f"{v:.1f}"
    if s.endswith(".0"):
        s = s[:-2]
    return "0" if s in ("-0", "") else s


def pct(t, total):
    return f"{100 * t / total:.3f}".rstrip("0").rstrip(".") + "%"


def text_width(text, font="s", size=16, ls=0.0):
    f = FONTS[FONT_CLASSES[font][0]]
    adv = f["adv"]
    fallback = adv.get("n", f["upm"] / 2)
    return sum(adv.get(c, fallback) for c in text) * size / f["upm"] + ls * len(text)


def wrap(text, font, size, max_width):
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if cur and text_width(trial, font, size) > max_width:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    if cur:
        lines.append(cur)
    return lines


def mix(c1, c2, t):
    a = [int(c1[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(c2[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x + (y - x) * t):02x}" for x, y in zip(a, b))


BASE_CSS = (
    "g,path,rect,circle,ellipse,line,text,polygon,use{transform-box:view-box;transform-origin:0 0}"
    ".tw0{animation:tw 2.7s ease-in-out infinite}"
    ".tw1{animation:tw 3.6s ease-in-out -1.1s infinite}"
    ".tw2{animation:tw 4.4s ease-in-out -2.3s infinite}"
    ".tw3{animation:tw 5.6s ease-in-out -0.6s infinite}"
    ".tw4{animation:tw 6.5s ease-in-out -3.9s infinite}"
    "@keyframes tw{0%,100%{opacity:.15}50%{opacity:1}}"
    ".sp0{animation:sp 4.2s ease-in-out infinite}"
    ".sp1{animation:sp 5.8s ease-in-out -2.1s infinite}"
    ".sp2{animation:sp 7.1s ease-in-out -4.4s infinite}"
    "@keyframes sp{0%,100%{transform:scale(.35);opacity:.3}50%{transform:scale(1);opacity:1}}"
    ".blink{animation:blink 1.05s step-end infinite}"
    "@keyframes blink{50%{opacity:0}}"
    ".pulse{animation:pulse 2.2s ease-out infinite}"
    "@keyframes pulse{0%{transform:scale(.6);opacity:.9}100%{transform:scale(2.6);opacity:0}}"
    ".spinL{animation:spin 60s linear infinite}"
    "@keyframes spin{to{transform:rotate(-360deg)}}"
    "@keyframes spinR{to{transform:rotate(360deg)}}"
)

# Reduced motion: `file.svg#still` freezes everything (used from README <picture>),
# and the media query covers viewers who open the SVG directly.
STILL_CSS = (
    "#still:target~*,#still:target~* *{animation:none!important}"
    "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
)


class Svg:
    def __init__(self, w, h, title, seed=1):
        self.w, self.h, self.title = w, h, title
        self.defs, self.css, self.body = [], [], []
        self.fonts = set()
        self.rng = random.Random(seed)
        self._n = 0

    def uid(self, prefix="i"):
        self._n += 1
        return f"{prefix}{self._n}"

    def add(self, *parts):
        self.body.extend(parts)

    def font(self, cls):
        self.fonts.add(cls)
        return cls

    def text(self, x, y, s, font="s", size=16, fill=INK, anchor="start", ls=0.0,
             cls="", attrs="", opacity=None):
        """Text with optional tracking. Letter-spaced text gets explicit glyph
        positions so it looks the same in every browser."""
        self.fonts.add(font)
        classes = f"{font} {cls}".strip()
        op = f' opacity="{opacity}"' if opacity is not None else ""
        if ls:
            w = text_width(s, font, size, ls) - ls
            start = x - (w / 2 if anchor == "middle" else w if anchor == "end" else 0)
            f = FONTS[FONT_CLASSES[font][0]]
            xs, cx = [], start
            for c in s:
                xs.append(fmt(cx))
                cx += f["adv"].get(c, f["upm"] / 2) * size / f["upm"] + ls
            return (f'<text x="{" ".join(xs)}" y="{fmt(y)}" class="{classes}" font-size="{fmt(size)}" '
                    f'fill="{fill}"{op}{attrs}>{escape(s)}</text>')
        anc = f' text-anchor="{anchor}"' if anchor != "start" else ""
        return (f'<text x="{fmt(x)}" y="{fmt(y)}" class="{classes}" font-size="{fmt(size)}" '
                f'fill="{fill}"{anc}{op}{attrs}>{escape(s)}</text>')

    def render(self):
        font_css = "".join(
            f"@font-face{{font-family:mm-{c};src:url(data:font/woff2;base64,{FONTS[FONT_CLASSES[c][0]]['woff2']}) format('woff2')}}"
            f".{c}{{font-family:mm-{c},{FONT_CLASSES[c][1]}}}"
            for c in sorted(self.fonts)
        )
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" '
            f'width="{self.w}" height="{self.h}" role="img" aria-labelledby="title">'
            f'<title id="title">{escape(self.title)}</title>'
            f"<style>{font_css}{BASE_CSS}{''.join(self.css)}{STILL_CSS}</style>"
            f'<g id="still"/>'
            f"<defs>{''.join(self.defs)}</defs>"
            f"{''.join(self.body)}</svg>"
        )

    def save(self, name):
        path = os.path.join(ASSETS, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        data = self.render()
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(data)
        print(f"  wrote assets/{name}  ({len(data) / 1024:.0f} KB)")


# ---------------------------------------------------------------- backdrop

def backdrop(svg, rx=18, nebulae=(), stars=180, twinkles=30, sparkles=4, border=True,
             area=None):
    """Deep-space card: gradient, nebula glows, star field, glowing border."""
    w, h = svg.w, svg.h
    rng = svg.rng
    bg, clip, edge = svg.uid("bg"), svg.uid("clip"), svg.uid("edge")
    svg.defs.append(
        f'<radialGradient id="{bg}" cx="62%" cy="38%" r="85%">'
        f'<stop offset="0" stop-color="{BG2}"/><stop offset=".55" stop-color="{BG1}"/>'
        f'<stop offset="1" stop-color="{BG0}"/></radialGradient>'
        f'<clipPath id="{clip}"><rect width="{w}" height="{h}" rx="{rx}"/></clipPath>'
        f'<linearGradient id="{edge}" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0" stop-color="{VIOLET}" stop-opacity=".7"/>'
        f'<stop offset=".5" stop-color="{CYAN}" stop-opacity=".18"/>'
        f'<stop offset="1" stop-color="{PINK}" stop-opacity=".6"/></linearGradient>'
    )
    parts = [f'<g clip-path="url(#{clip})"><rect width="{w}" height="{h}" fill="url(#{bg})"/>']
    for (nx, ny, nr, color, op) in nebulae:
        gid = svg.uid("neb")
        svg.defs.append(
            f'<radialGradient id="{gid}"><stop offset="0" stop-color="{color}" stop-opacity="{op}"/>'
            f'<stop offset=".45" stop-color="{color}" stop-opacity="{op * .35:.3f}"/>'
            f'<stop offset="1" stop-color="{color}" stop-opacity="0"/></radialGradient>'
        )
        parts.append(f'<circle cx="{fmt(nx)}" cy="{fmt(ny)}" r="{fmt(nr)}" fill="url(#{gid})"/>')
    x0, y0, x1, y1 = area or (0, 0, w, h)
    # static stars, grouped by brightness to keep the file small
    tiers = {0.25: [], 0.45: [], 0.7: []}
    for _ in range(stars):
        tier = rng.choice((0.25, 0.25, 0.45, 0.45, 0.7))
        tiers[tier].append((rng.uniform(x0, x1), rng.uniform(y0, y1), rng.choice((0.5, 0.6, 0.7, 0.9, 1.1))))
    for op, pts in tiers.items():
        parts.append(f'<g fill="#fff" opacity="{op}">' + "".join(
            f'<circle cx="{fmt(x)}" cy="{fmt(y)}" r="{r}"/>' for x, y, r in pts) + "</g>")
    # twinkling stars
    tw = []
    for i in range(twinkles):
        color = rng.choice(("#ffffff", "#ffffff", "#cfe3ff", "#ffe9c9", "#e9d5ff"))
        tw.append(f'<circle class="tw{i % 5}" cx="{fmt(rng.uniform(x0, x1))}" cy="{fmt(rng.uniform(y0, y1))}" '
                  f'r="{rng.choice((0.9, 1.1, 1.3, 1.6))}" fill="{color}"/>')
    parts.append("<g opacity=\".9\">" + "".join(tw) + "</g>")
    for i in range(sparkles):
        parts.append(sparkle(rng.uniform(x0 + 20, x1 - 20), rng.uniform(y0 + 20, y1 - 20),
                             rng.uniform(5, 8), f"sp{i % 3}"))
    parts.append("</g>")
    if border:
        parts.append(f'<rect x=".75" y=".75" width="{w - 1.5}" height="{h - 1.5}" rx="{rx - .75}" '
                     f'fill="none" stroke="url(#{edge})" stroke-width="1.5"/>')
    svg.add(*parts)
    return clip


def sparkle(x, y, s, cls="sp0", color="#ffffff"):
    d = f"M0 {fmt(-s)}Q0 0 {fmt(s)} 0Q0 0 0 {fmt(s)}Q0 0 {fmt(-s)} 0Q0 0 0 {fmt(-s)}Z"
    return (f'<g transform="translate({fmt(x)} {fmt(y)})"><path class="{cls}" d="{d}" fill="{color}"/>'
            f'<circle class="{cls}" r="{fmt(s * .28)}" fill="{color}"/></g>')


def shooting_stars(svg, specs):
    """specs: (x, y, angle_deg, length, travel, period, delay)."""
    gid = svg.uid("trail")
    svg.defs.append(
        f'<linearGradient id="{gid}"><stop offset="0" stop-color="#fff" stop-opacity="0"/>'
        f'<stop offset=".8" stop-color="#dff4ff" stop-opacity=".9"/><stop offset="1" stop-color="#fff"/></linearGradient>'
    )
    out = []
    for (x, y, ang, length, travel, period, delay) in specs:
        k = svg.uid("ss")
        svg.css.append(
            f".{k}{{opacity:0;animation:{k} {period}s linear {delay}s infinite}}"
            f"@keyframes {k}{{0%{{transform:translateX(0);opacity:0}}1%{{opacity:1}}"
            f"7%{{transform:translateX({travel}px);opacity:0}}100%{{transform:translateX({travel}px);opacity:0}}}}"
        )
        out.append(
            f'<g transform="translate({fmt(x)} {fmt(y)}) rotate({ang})"><g class="{k}">'
            f'<rect x="{-length}" y="-.9" width="{length}" height="1.8" rx=".9" fill="url(#{gid})"/>'
            f'<circle r="1.8" fill="#fff"/></g></g>'
        )
    svg.add(*out)


# ---------------------------------------------------------------- galaxy

class Dots:
    """Lots of small dots, drawn as zero-length round-capped segments and grouped
    by style. Roughly a third of the bytes of separate <circle> elements."""

    def __init__(self):
        self.groups = {}

    def add(self, x, y, diameter, color, alpha=1):
        self.groups.setdefault((color, alpha, diameter), []).append(f"M{fmt(x)} {fmt(y)}h0")

    def render(self):
        return "".join(
            f'<path d="{"".join(segs)}" stroke="{c}" stroke-opacity="{a}" stroke-width="{d}" '
            f'stroke-linecap="round" fill="none"/>'
            for (c, a, d), segs in sorted(self.groups.items()))


GALAXY_BANDS = ((0.16, "#fff1dc"), (0.32, "#ffd9f0"), (0.5, "#dccbff"), (0.7, "#b4c6ff"), (9, "#8eaaff"))


def galaxy(svg, cx, cy, R, seed=7, tilt=-16, squash=0.42, period=150, arms=2,
           n_arm=760, n_bulge=300, n_dust=560, winding=2.7, inflow=6, glow=1.0):
    """A tilted, slowly rotating spiral galaxy made of a few thousand dots."""
    rng = random.Random(seed)
    halo, core, haze_v, haze_b, haze_p, spin = (svg.uid(p) for p in ("halo", "core", "hzv", "hzb", "hzp", "spin"))
    svg.defs.append(
        f'<radialGradient id="{halo}"><stop offset="0" stop-color="#7c3aed" stop-opacity="{.42 * glow:.2f}"/>'
        f'<stop offset=".5" stop-color="#4c1d95" stop-opacity="{.16 * glow:.2f}"/>'
        f'<stop offset="1" stop-color="#1e1b4b" stop-opacity="0"/></radialGradient>'
        f'<radialGradient id="{core}"><stop offset="0" stop-color="#fffaf0"/>'
        f'<stop offset=".1" stop-color="#ffe6bd" stop-opacity=".95"/>'
        f'<stop offset=".3" stop-color="#ffb3dd" stop-opacity=".45"/>'
        f'<stop offset=".6" stop-color="#a855f7" stop-opacity=".14"/>'
        f'<stop offset="1" stop-color="#6d28d9" stop-opacity="0"/></radialGradient>'
        + "".join(
            f'<radialGradient id="{gid}"><stop offset="0" stop-color="{c}" stop-opacity="{o}"/>'
            f'<stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>'
            for gid, c, o in ((haze_v, "#8b5cf6", .42), (haze_b, "#60a5fa", .34), (haze_p, "#f472b6", .36))
        )
    )
    r0 = 0.06 * R
    phimax = winding * math.pi
    b = math.log(R / r0) / phimax
    dots = Dots()

    def band(t):
        for limit, color in GALAXY_BANDS:
            if t < limit:
                return color
        return GALAXY_BANDS[-1][1]

    haze = []
    for k in range(arms):
        base = k * 2 * math.pi / arms
        for i in range(n_arm):
            # sample by radius (not by angle) so the outer arms get their share of stars
            t = rng.random() ** 0.85
            r = r0 + (R - r0) * t
            phi = math.log(r / r0) / b
            ang = base + phi + rng.gauss(0, 0.2 * (1 - 0.45 * t))
            rr = abs(r + rng.gauss(0, 0.03 * R + 0.065 * r))
            x, y = rr * math.cos(ang), rr * math.sin(ang)
            roll = rng.random()
            if roll < 0.045:
                dots.add(x, y, rng.choice((2.2, 2.8, 3.4)), "#ff9ad5", 0.9)
            elif roll < 0.12:
                dots.add(x, y, rng.choice((1.8, 2.4, 3)), "#ffffff", 0.95)
            else:
                dots.add(x, y, rng.choice((1, 1.4, 1.8, 2.2)), band(rr / R), rng.choice((0.4, 0.6, 0.8, 1)))
        for j in range(30):
            t = 0.04 + 0.94 * j / 29
            r = r0 + (R - r0) * t
            ang = base + math.log(r / r0) / b
            hz = (haze_p if 0.25 <= t <= 0.55 else haze_b if t > 0.7 else haze_v)
            haze.append(f'<circle cx="{fmt(r * math.cos(ang))}" cy="{fmt(r * math.sin(ang))}" '
                        f'r="{fmt(R * (0.07 + 0.07 * t))}" fill="url(#{hz})"/>')
    for _ in range(n_bulge):
        rr = abs(rng.gauss(0, 0.11 * R))
        a = rng.uniform(0, 2 * math.pi)
        dots.add(rr * math.cos(a), rr * math.sin(a), rng.choice((1.2, 1.8, 2.4)),
                 rng.choice(("#fff4e0", "#ffe2bf", "#ffd6ec", "#ffffff")), rng.choice((0.6, 0.8, 1)))
    for _ in range(n_dust):
        rr = R * min(1.15, rng.expovariate(1 / 0.45))
        a = rng.uniform(0, 2 * math.pi)
        dots.add(rr * math.cos(a), rr * math.sin(a), rng.choice((0.8, 1.2, 1.6)),
                 rng.choice(("#9d8df1", "#7d9bf0", "#c4b5fd")), rng.choice((0.3, 0.45, 0.6)))
    dots = dots.render()

    # "data" flowing in along the arms toward the core
    flows = []
    for i in range(inflow):
        k = svg.uid("fl")
        arm = i % arms
        base = arm * 2 * math.pi / arms
        steps = 24
        frames = []
        for s in range(steps + 1):
            phi = phimax * (1 - s / steps) * 0.95
            r = r0 * math.exp(b * phi)
            frames.append((s / steps, r * math.cos(base + phi), r * math.sin(base + phi)))
        dur = 7 + (i % 3) * 1.7
        kf = "".join(f"{p * 85:.2f}%{{transform:translate({fmt(x)}px,{fmt(y)}px)}}" for p, x, y in frames)
        svg.css.append(
            f".{k}{{animation:{k} {dur:.1f}s linear {-i * 2.3:.1f}s infinite}}"
            f"@keyframes {k}{{{kf}100%{{transform:translate(0,0)}}}}"
            f".{k}o{{animation:{k}o {dur:.1f}s linear {-i * 2.3:.1f}s infinite}}"
            f"@keyframes {k}o{{0%,100%{{opacity:0}}8%{{opacity:1}}75%{{opacity:1}}86%{{opacity:0}}}}"
        )
        flows.append(f'<g class="{k}"><circle class="{k}o" r="2.2" fill="{CYAN}"/></g>')

    svg.css.append(f".{spin}{{animation:spin {period}s linear infinite}}")
    svg.add(
        f'<ellipse cx="{fmt(cx)}" cy="{fmt(cy)}" rx="{fmt(R * 1.35)}" ry="{fmt(R * 1.35 * max(squash, .55))}" '
        f'transform="rotate({tilt} {fmt(cx)} {fmt(cy)})" fill="url(#{halo})"/>',
        f'<g transform="translate({fmt(cx)} {fmt(cy)}) rotate({tilt}) scale(1 {squash})">'
        f'<g class="{spin}"><g opacity=".9">{"".join(haze)}</g>{dots}{"".join(flows)}</g></g>',
        f'<ellipse cx="{fmt(cx)}" cy="{fmt(cy)}" rx="{fmt(R * .42)}" ry="{fmt(R * .3)}" '
        f'transform="rotate({tilt} {fmt(cx)} {fmt(cy)})" fill="url(#{core})"/>',
        f'<circle cx="{fmt(cx)}" cy="{fmt(cy)}" r="{fmt(R * .025)}" fill="#fff"/>',
    )


# ---------------------------------------------------------------- typing

def typewriter(svg, x, y, phrases, font="m", size=20, fill=INK, type_dt=0.075, del_dt=0.03,
               hold=2.4, gap=0.5, cursor=CYAN):
    """Types each phrase, holds it, deletes it, moves on. Pure CSS, one
    opacity animation per character, so it works wherever SVG animations do."""
    cw = text_width("M", font, size)
    slots, t = [], 0.0
    for p in phrases:
        span = gap + len(p) * type_dt + hold + len(p) * del_dt + 0.25
        slots.append((t, span))
        t += span
    total = t
    svg.fonts.add(font)
    out = [f'<g class="{font}" font-size="{fmt(size)}" fill="{fill}">']
    cursor_frames = []
    for i, (p, (start, _)) in enumerate(zip(phrases, slots)):
        t0 = start + gap
        typed = t0 + len(p) * type_dt
        del0 = typed + hold
        cursor_frames.append((start, 0))
        for j, ch in enumerate(p):
            appear = t0 + j * type_dt
            vanish = del0 + (len(p) - 1 - j) * del_dt
            cursor_frames.append((appear, j + 1))
            cursor_frames.append((vanish, j))
            if ch == " ":
                continue
            k = svg.uid("c")
            base = 1 if i == 0 else 0
            svg.css.append(
                f".{k}{{opacity:{base};animation:{k} {total:.2f}s step-end infinite}}"
                f"@keyframes {k}{{0%{{opacity:0}}{pct(appear, total)}{{opacity:1}}{pct(vanish, total)}{{opacity:0}}}}"
            )
            out.append(f'<text x="{fmt(x + j * cw)}" y="{fmt(y)}" class="{k}">{escape(ch)}</text>')
    out.append("</g>")
    cursor_frames.sort()
    k = svg.uid("cur")
    kf = "".join(f"{pct(t, total)}{{transform:translateX({fmt(n * cw)}px)}}" for t, n in cursor_frames)
    svg.css.append(
        f".{k}{{transform:translateX({fmt(len(phrases[0]) * cw)}px);animation:{k} {total:.2f}s step-end infinite}}"
        f"@keyframes {k}{{0%{{transform:translateX(0)}}{kf}}}"
    )
    out.append(f'<g class="{k}"><rect class="blink" x="{fmt(x + 2)}" y="{fmt(y - size * .82)}" '
               f'width="{fmt(size * .5)}" height="{fmt(size * 1.0)}" rx="1.5" fill="{cursor}" opacity=".85"/></g>')
    svg.add(*out)
    return max(len(p) for p in phrases) * cw


def pill(svg, x, y, label, font="s", size=14, fill=INK2, stroke=LINE, bg="#0f0a2e", pad=12, h=30,
         dot=None, anchor="start"):
    w = text_width(label, font, size) + pad * 2 + (16 if dot else 0)
    if anchor == "middle":
        x -= w / 2
    parts = [f'<rect x="{fmt(x)}" y="{fmt(y)}" width="{fmt(w)}" height="{h}" rx="{h / 2}" fill="{bg}" '
             f'stroke="{stroke}" stroke-width="1"/>']
    tx = x + pad
    if dot:
        cx, cy = x + pad + 4, y + h / 2
        parts.append(f'<g transform="translate({fmt(cx)} {fmt(cy)})"><circle class="pulse" r="4" fill="{dot}"/>'
                     f'<circle r="4" fill="{dot}"/></g>')
        tx += 16
    parts.append(svg.text(tx, y + h / 2 + size * .36, label, font, size, fill))
    svg.add(*parts)
    return w
