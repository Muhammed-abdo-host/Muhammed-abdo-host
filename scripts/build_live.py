"""Builds the parts of the profile that change: the GitHub "observatory"
(contribution galaxy + stats), the project cards, and the latest Medium posts
in README.md. GitHub Actions runs it every day (.github/workflows/refresh.yml).

    GITHUB_TOKEN=... python3 scripts/build_live.py

Only public data is used, so the numbers match what any visitor can see.
"""
import datetime as dt
import json
import math
import os
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET

import profile_data as P
from space import (CYAN, GOLD, GREEN, INK, INK2, INK3, LINE, PINK, ROOT, VIOLET, Dots, Svg, backdrop,
                   fmt, text_width, wrap)

LOGIN = os.environ.get("PROFILE_LOGIN", P.LOGIN)

QUERY = """
query($login: String!) {
  user(login: $login) {
    followers { totalCount }
    allPublic: repositories(ownerAffiliations: OWNER, privacy: PUBLIC) { totalCount }
    repositories(first: 100, ownerAffiliations: OWNER, privacy: PUBLIC, isFork: false) {
      totalCount
      nodes { name stargazerCount forkCount primaryLanguage { name color } }
    }
    contributionsCollection {
      contributionCalendar { totalContributions weeks { contributionDays { date contributionCount } } }
    }
  }
  prs: search(query: "author:LOGIN is:pr is:public", type: ISSUE) { issueCount }
}
"""


def github(token):
    body = json.dumps({"query": QUERY.replace("LOGIN", LOGIN), "variables": {"login": LOGIN}}).encode()
    req = urllib.request.Request("https://api.github.com/graphql", data=body, headers={
        "Authorization": f"bearer {token}", "Content-Type": "application/json", "User-Agent": "profile-refresh"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.load(resp)
    if "errors" in data:
        raise SystemExit(f"GraphQL error: {data['errors']}")
    return data["data"]


def summarise(data):
    user = data["user"]
    days = [d for w in user["contributionsCollection"]["contributionCalendar"]["weeks"] for d in w["contributionDays"]]
    days.sort(key=lambda d: d["date"])
    counts = [d["contributionCount"] for d in days]
    longest = run = 0
    for c in counts:
        run = run + 1 if c else 0
        longest = max(longest, run)
    current = 0
    for c in reversed(counts[:-1] if counts and counts[-1] == 0 else counts):
        if not c:
            break
        current += 1
    best = max(days, key=lambda d: d["contributionCount"]) if days else None
    repos = user["repositories"]["nodes"]
    langs = {}
    for r in repos:
        lang = r["primaryLanguage"]
        if lang:
            langs.setdefault(lang["name"], [0, lang["color"] or "#8b949e"])[0] += 1
    return {
        "days": days,
        "total": user["contributionsCollection"]["contributionCalendar"]["totalContributions"],
        "active": sum(1 for c in counts if c),
        "longest": longest,
        "current": current,
        "best": best,
        "stars": sum(r["stargazerCount"] for r in repos),
        "repos": user["allPublic"]["totalCount"],
        "followers": user["followers"]["totalCount"],
        "prs": data["prs"]["issueCount"],
        "langs": sorted(langs.items(), key=lambda kv: -kv[1][0]),
        "by_repo": {r["name"]: r for r in repos},
    }


# ------------------------------------------------------------------ observatory

def levels(days):
    nz = sorted(d["contributionCount"] for d in days if d["contributionCount"])
    if not nz:
        return lambda c: 0
    q = [nz[int(len(nz) * f)] for f in (.25, .5, .75)]
    return lambda c: 0 if c == 0 else 1 if c <= q[0] else 2 if c <= q[1] else 3 if c <= q[2] else 4


STYLE = {  # level -> (diameter, colour, opacity)
    0: (2.6, "#8b80e6", .6),
    1: (3.2, "#93c5fd", .9),
    2: (4.4, "#c4b5fd", .95),
    3: (5.8, "#f5d0fe", 1),
    4: (7.4, "#fde68a", 1),
}


def contribution_galaxy(svg, s, cx, cy, R, tilt=-14, squash=.52):
    """Every day of the last year is a star on a two-arm spiral, oldest at the core."""
    days, level = s["days"], levels(s["days"])
    n = len(days)
    rng = svg.rng
    halo, core, glow = svg.uid("halo"), svg.uid("core"), svg.uid("sg")
    svg.defs.append(
        f'<radialGradient id="{halo}"><stop offset="0" stop-color="#7c3aed" stop-opacity=".45"/>'
        f'<stop offset=".6" stop-color="#4c1d95" stop-opacity=".12"/><stop offset="1" stop-color="#1e1b4b" stop-opacity="0"/>'
        f'</radialGradient><radialGradient id="{core}"><stop offset="0" stop-color="#fffaf0"/>'
        f'<stop offset=".18" stop-color="#ffd9a8" stop-opacity=".8"/><stop offset=".5" stop-color="#c084fc" stop-opacity=".2"/>'
        f'<stop offset="1" stop-color="#7c3aed" stop-opacity="0"/></radialGradient>'
        f'<radialGradient id="{glow}"><stop offset="0" stop-color="#fde68a" stop-opacity=".7"/>'
        f'<stop offset="1" stop-color="#fde68a" stop-opacity="0"/></radialGradient>'
    )
    dots, halos = Dots(), []
    turns, r0 = 1.5, .12 * R
    for i, d in enumerate(days):
        t = i / max(n - 1, 1)
        arm = i % 2
        r = r0 + (R - r0) * t
        ang = arm * math.pi + t * turns * 2 * math.pi + rng.gauss(0, .05)
        rr = r + rng.gauss(0, .025 * R)
        x, y = rr * math.cos(ang), rr * math.sin(ang)
        lv = level(d["contributionCount"])
        size, color, op = STYLE[lv]
        dots.add(x, y, size, color, op)
        if lv >= 3:
            halos.append(f'<circle cx="{fmt(x)}" cy="{fmt(y)}" r="{fmt(size * 1.9)}" fill="url(#{glow})"/>')
        d["_xy"] = (x, y)
    # soft glow along both arms, plus dust, so the spiral reads as a galaxy even in quiet months
    hz = svg.uid("hz")
    svg.defs.append(f'<radialGradient id="{hz}"><stop offset="0" stop-color="#8b5cf6" stop-opacity=".38"/>'
                    f'<stop offset="1" stop-color="#8b5cf6" stop-opacity="0"/></radialGradient>')
    haze = []
    for arm in (0, 1):
        for j in range(34):
            t = j / 33
            r = r0 + (R - r0) * t
            ang = arm * math.pi + t * turns * 2 * math.pi
            haze.append(f'<circle cx="{fmt(r * math.cos(ang))}" cy="{fmt(r * math.sin(ang))}" '
                        f'r="{fmt(R * (.07 + .05 * t))}" fill="url(#{hz})"/>')
    halos[:0] = haze
    for _ in range(900):
        t = rng.random()
        arm = rng.randrange(2)
        r = r0 + (R - r0) * t
        ang = arm * math.pi + t * turns * 2 * math.pi + rng.gauss(0, .22)
        rr = abs(r + rng.gauss(0, .06 * R))
        dots.add(rr * math.cos(ang), rr * math.sin(ang), rng.choice((1, 1.4, 1.8)),
                 rng.choice(("#a78bfa", "#818cf8", "#f0abfc", "#c7d2fe")), rng.choice((.3, .45, .6)))
    spin = svg.uid("spin")
    svg.css.append(f".{spin}{{animation:spin 240s linear infinite}}")
    tx, ty = days[-1]["_xy"] if days else (0, 0)
    svg.add(
        f'<ellipse cx="{fmt(cx)}" cy="{fmt(cy)}" rx="{fmt(R * 1.3)}" ry="{fmt(R * 1.3 * max(squash, .6))}" '
        f'transform="rotate({tilt} {fmt(cx)} {fmt(cy)})" fill="url(#{halo})"/>',
        f'<g transform="translate({fmt(cx)} {fmt(cy)}) rotate({tilt}) scale(1 {squash})"><g class="{spin}">'
        f'{"".join(halos)}{dots.render()}'
        f'<g transform="translate({fmt(tx)} {fmt(ty)})"><circle class="pulse" r="6" fill="none" stroke="{CYAN}" '
        f'stroke-width="2"/><circle r="3" fill="{CYAN}"/></g></g></g>',
        f'<ellipse cx="{fmt(cx)}" cy="{fmt(cy)}" rx="{fmt(R * .3)}" ry="{fmt(R * .22)}" '
        f'transform="rotate({tilt} {fmt(cx)} {fmt(cy)})" fill="url(#{core})"/>',
    )


def icon(kind, x, y, color, s=1.0):
    """Tiny line icons, 18x18, top-left at (x, y)."""
    paths = {
        "star": "M9 1.5l2.3 4.8 5.2.7-3.8 3.6.9 5.2L9 13.3l-4.6 2.5.9-5.2L1.5 7l5.2-.7z",
        "repo": "M3 2.5h10.5v13H5a2 2 0 0 1-2-2zM3 13.5a2 2 0 0 1 2-2h8.5M6 5.5h4",
        "people": "M6.5 8a3 3 0 1 0 0-6 3 3 0 0 0 0 6zM1.5 16c0-3 2.2-5 5-5s5 2 5 5M12 2.5a3 3 0 0 1 0 5.6M13.5 11c1.8.6 3 2.4 3 5",
        "pr": "M4.5 2v14M4.5 2a2 2 0 1 0 0 .1M13.5 16a2 2 0 1 0 0-.1M13.5 14V7a3 3 0 0 0-3-3H8m2-2-2 2 2 2",
        "flame": "M9 1.5c.5 3 4.5 5 4.5 9a4.5 4.5 0 0 1-9 0c0-2 1-3.2 2-4 0 1.5.8 2.5 1.8 2.8C8 7 8 4 9 1.5z",
        "calendar": "M2.5 4h13v11.5h-13zM2.5 7.5h13M6 2v3.5M12 2v3.5",
        "fork": "M5 2.2a1.6 1.6 0 1 0 0 .1M13 2.2a1.6 1.6 0 1 0 0 .1M9 15.8a1.6 1.6 0 1 0 0 .1M5 4v2.5a2 2 0 0 0 2 2h4a2 2 0 0 0 2-2V4M9 8.5v5.5",
    }
    return (f'<path transform="translate({fmt(x)} {fmt(y)}) scale({s})" d="{paths[kind]}" fill="none" '
            f'stroke="{color}" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>')


def observatory(s, today, small=False):
    W, H = (600, 960) if small else (1200, 470)
    best = s["best"]
    best_txt = f"{best['contributionCount']} on {dt.date.fromisoformat(best['date']):%d %b %Y}" if best else "-"
    title = (f"GitHub observatory, updated {today:%d %B %Y}. {s['total']} contributions in the last 12 months, drawn "
             f"as a spiral galaxy where every star is one day. Active days: {s['active']}. Longest streak: "
             f"{s['longest']} days. Busiest day: {best_txt}. Stars earned: {s['stars']}. Public repositories: "
             f"{s['repos']}. Followers: {s['followers']}. Public pull requests: {s['prs']}.")
    svg = Svg(W, H, title, seed=61 if small else 63)
    if small:
        backdrop(svg, nebulae=[(300, 250, 320, "#5b21b6", .55), (560, 900, 260, "#0e7490", .25)],
                 stars=170, twinkles=30, sparkles=3)
        contribution_galaxy(svg, s, 300, 240, 232)
        svg.add(svg.text(300, 432, "each star is one day · brighter = busier", "m", 16, INK3, "middle"))
        x0, y0, cols, tile_w = 40, 470, 2, 260
    else:
        backdrop(svg, nebulae=[(290, 235, 330, "#5b21b6", .6), (1150, 440, 300, "#0e7490", .25),
                               (900, 30, 260, "#9d174d", .18)], stars=220, twinkles=36, sparkles=4)
        contribution_galaxy(svg, s, 290, 222, 225)
        svg.add(svg.text(290, 446, "each star is one day · brighter = busier", "m", 14, INK3, "middle"))
        x0, y0, cols, tile_w = 600, 50, 3, 186
    big = f"{s['total']:,}"
    grad = svg.uid("bg")
    svg.defs.append(f'<linearGradient id="{grad}" x1="0" x2="1"><stop offset="0" stop-color="#7df9ff"/>'
                    f'<stop offset=".5" stop-color="#b9a4ff"/><stop offset="1" stop-color="#ff8ad8"/></linearGradient>')
    svg.add(
        svg.text(x0, y0 + 22, "GITHUB OBSERVATORY", "g", 24 if not small else 26, INK, ls=4),
        svg.text(x0, y0 + 50, f"last 12 months · updated {today:%d %b %Y}", "m", 14 if not small else 16, INK3),
        svg.text(x0, y0 + 122, big, "g", 66, f"url(#{grad})", ls=2),
        svg.text(x0 + text_width(big, "g", 66, 2) + 16, y0 + 104, "contributions", "s", 18, INK2),
        svg.text(x0 + text_width(big, "g", 66, 2) + 16, y0 + 126, "in the last year", "s", 15, INK3),
    )
    tiles = [("star", "Stars earned", s["stars"], GOLD), ("repo", "Public repos", s["repos"], CYAN),
             ("people", "Followers", s["followers"], PINK), ("pr", "Public PRs", s["prs"], VIOLET),
             ("calendar", "Active days", s["active"], GREEN), ("flame", "Longest streak", f"{s['longest']}d", "#fb923c")]
    th, gap = 74, 12
    for i, (ic, label, value, color) in enumerate(tiles):
        tx = x0 + (i % cols) * (tile_w + gap)
        ty = y0 + 150 + (i // cols) * (th + gap)
        svg.add(
            f'<rect x="{fmt(tx)}" y="{fmt(ty)}" width="{tile_w}" height="{th}" rx="12" fill="#0c0728" fill-opacity=".75" '
            f'stroke="{color}" stroke-opacity=".35"/>',
            icon(ic, tx + 14, ty + 14, color),
            svg.text(tx + 40, ty + 29, label, "m", 13.5 if not small else 16, INK3),
            svg.text(tx + 14, ty + 62, f"{value:,}" if isinstance(value, int) else value, "sb", 24, INK),
        )
    # top languages by public repository
    ly = y0 + 150 + math.ceil(len(tiles) / cols) * (th + gap) + 18
    total = sum(v[0] for _, v in s["langs"]) or 1
    bar_w = cols * tile_w + (cols - 1) * gap
    svg.add(svg.text(x0, ly, "top languages · by public repo", "m", 13.5 if not small else 16, INK3))
    clip = svg.uid("lc")
    svg.defs.append(f'<clipPath id="{clip}"><rect x="{fmt(x0)}" y="{fmt(ly + 12)}" width="{fmt(bar_w)}" height="10" rx="5"/></clipPath>')
    bx, parts, legend_x, legend_y = x0, [], x0, ly + 46
    for name, (count, color) in s["langs"][:5]:
        w = bar_w * count / total
        parts.append(f'<rect x="{fmt(bx)}" y="{fmt(ly + 12)}" width="{fmt(w + .5)}" height="10" fill="{color}"/>')
        bx += w
        label = f"{name} {round(100 * count / total)}%"
        lw = text_width(label, "m", 13.5 if not small else 16) + 30
        if legend_x + lw > x0 + bar_w:
            legend_x, legend_y = x0, legend_y + 24
        svg.add(f'<circle cx="{fmt(legend_x + 5)}" cy="{fmt(legend_y - 5)}" r="5" fill="{color}"/>',
                svg.text(legend_x + 16, legend_y, label, "m", 13.5 if not small else 16, INK2))
        legend_x += lw
    svg.add(f'<g clip-path="url(#{clip})"><rect x="{fmt(x0)}" y="{fmt(ly + 12)}" width="{fmt(bar_w)}" height="10" '
            f'fill="{LINE}"/>{"".join(parts)}</g>')
    svg.save("observatory-small.svg" if small else "observatory.svg")


# ------------------------------------------------------------------ project cards

def card(project, repo):
    W, H = 520, 220
    color = project["color"]
    stars = repo["stargazerCount"] if repo else 0
    forks = repo["forkCount"] if repo else 0
    lang = (repo or {}).get("primaryLanguage") or {}
    svg = Svg(W, H, f"{project['title']}: {project['desc']} Built with {', '.join(project['tags'])}. "
                    f"{stars} stars, {forks} forks.", seed=sum(map(ord, project["repo"])))
    backdrop(svg, rx=16, nebulae=[(W * .85, H * .15, 220, color, .28), (W * .1, H, 200, "#5b21b6", .35)],
             stars=60, twinkles=12, sparkles=1)
    pg = svg.uid("pg")
    svg.defs.append(f'<radialGradient id="{pg}" cx=".32" cy=".3" r=".8"><stop offset="0" stop-color="#fff"/>'
                    f'<stop offset=".35" stop-color="{color}"/><stop offset="1" stop-color="#0b0626"/></radialGradient>')
    # a comet that runs around the border
    per = 2 * (W + H) - 8 * 16 + 2 * math.pi * 16
    k = svg.uid("comet")
    delay = -(sum(map(ord, project["repo"])) % 70) / 10
    svg.css.append(f".{k}{{stroke-dasharray:90 {fmt(per)};animation:{k} 9s linear {delay}s infinite}}"
                   f"@keyframes {k}{{from{{stroke-dashoffset:0}}to{{stroke-dashoffset:-{fmt(per + 90)}}}}}")
    svg.add(f'<rect class="{k}" x=".75" y=".75" width="{W - 1.5}" height="{H - 1.5}" rx="15.25" fill="none" '
            f'stroke="{color}" stroke-width="2" stroke-linecap="round"/>')
    title = project["title"]
    svg.add(
        f'<g transform="translate(38 44)"><circle r="20" fill="{color}" opacity=".14"/>'
        f'<ellipse rx="22" ry="6" fill="none" stroke="{color}" stroke-width="1.6" opacity=".8" transform="rotate(-20)"/>'
        f'<circle r="12" fill="url(#{pg})"/></g>',
        svg.text(70, 52, title, "sb", 22, INK),
    )
    # stars / forks, top right
    sx = W - 24
    for ic, value in (("fork", forks), ("star", stars)):
        label = str(value)
        lw = text_width(label, "m", 15)
        sx -= lw
        svg.add(svg.text(sx, 50, label, "m", 15, INK))
        sx -= 24
        svg.add(icon(ic, sx, 36, GOLD if ic == "star" else INK3, .95))
        sx -= 14
    for i, line in enumerate(wrap(project["desc"], "s", 15.5, W - 52)[:3]):
        svg.add(svg.text(26, 92 + i * 23, line, "s", 15.5, INK2))
    tx, ty = 26, H - 44
    for tag in project["tags"]:
        tw = text_width(tag, "m", 13) + 20
        if tx + tw > W - 150:
            break
        svg.add(f'<rect x="{fmt(tx)}" y="{ty}" width="{fmt(tw)}" height="24" rx="12" fill="{color}" fill-opacity=".12" '
                f'stroke="{color}" stroke-opacity=".5"/>',
                svg.text(tx + tw / 2, ty + 16.5, tag, "m", 13, INK, "middle"))
        tx += tw + 8
    if lang.get("name"):
        svg.add(f'<circle cx="{fmt(W - 26 - text_width(lang["name"], "m", 14) - 12)}" cy="{ty + 12}" r="5.5" '
                f'fill="{lang.get("color") or INK3}"/>',
                svg.text(W - 26, ty + 17, lang["name"], "m", 14, INK2, "end"))
    svg.save(f"projects/{project['repo'].strip('-').lower()}.svg")


def projects_small(s):
    """All featured projects stacked in one tall image with bigger type, for phones."""
    W, pad, ch, gap = 600, 18, 250, 16
    H = pad * 2 + len(P.FEATURED) * (ch + gap) - gap
    svg = Svg(W, H, "Featured projects. " + " ".join(f"{p['title']}: {p['desc']}" for p in P.FEATURED), seed=71)
    backdrop(svg, nebulae=[(W * .8, H * .15, 300, "#5b21b6", .45), (W * .1, H * .6, 260, "#9d174d", .22),
                           (W * .9, H * .9, 280, "#0e7490", .28)], stars=260, twinkles=36, sparkles=4)
    for i, project in enumerate(P.FEATURED):
        repo = s["by_repo"].get(project["repo"]) or {}
        color, x, y, w = project["color"], pad, pad + i * (ch + gap), W - 2 * pad
        pg = svg.uid("pg")
        svg.defs.append(f'<radialGradient id="{pg}" cx=".32" cy=".3" r=".8"><stop offset="0" stop-color="#fff"/>'
                        f'<stop offset=".35" stop-color="{color}"/><stop offset="1" stop-color="#0b0626"/></radialGradient>')
        svg.add(
            f'<rect x="{x}" y="{y}" width="{w}" height="{ch}" rx="16" fill="#0c0728" fill-opacity=".8" '
            f'stroke="{color}" stroke-opacity=".55" stroke-width="1.5"/>',
            f'<g transform="translate({x + 36} {y + 42})"><circle r="22" fill="{color}" opacity=".14"/>'
            f'<ellipse rx="24" ry="6.5" fill="none" stroke="{color}" stroke-width="1.8" opacity=".8" '
            f'transform="rotate(-20)"/><circle r="13" fill="url(#{pg})"/></g>',
            svg.text(x + 70, y + 52, project["title"], "sb", 27, INK),
        )
        svg.add(icon("star", x + w - 74, y + 30, GOLD, 1.1),
                svg.text(x + w - 50, y + 47, str(repo.get("stargazerCount", 0)), "m", 19, INK))
        for k, line in enumerate(wrap(project["desc"], "s", 20, w - 44)[:3]):
            svg.add(svg.text(x + 22, y + 96 + k * 28, line, "s", 20, INK2))
        tx, ty = x + 22, y + ch - 48
        for tag in project["tags"]:
            tw = text_width(tag, "m", 16) + 24
            if tx + tw > x + w - 20:
                break
            svg.add(f'<rect x="{fmt(tx)}" y="{ty}" width="{fmt(tw)}" height="30" rx="15" fill="{color}" '
                    f'fill-opacity=".12" stroke="{color}" stroke-opacity=".5"/>',
                    svg.text(tx + tw / 2, ty + 20.5, tag, "m", 16, INK, "middle"))
            tx += tw + 9
    svg.save("projects-small.svg")


# ------------------------------------------------------------------ medium

def medium_posts(limit=5):
    if not P.MEDIUM_FEED:
        return []
    req = urllib.request.Request(P.MEDIUM_FEED, headers={"User-Agent": "Mozilla/5.0 (profile-refresh)"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        root = ET.fromstring(resp.read())
    posts = []
    for item in root.iter("item"):
        when = dt.datetime.strptime(item.findtext("pubDate"), "%a, %d %b %Y %H:%M:%S %Z")
        posts.append((item.findtext("title").strip(), item.findtext("link").split("?")[0], when))
    return posts[:limit]


def update_readme(posts):
    path = os.path.join(ROOT, "README.md")
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    lines = "\n".join(f"- [{t}]({u}) <sub>· {w:%b %Y}</sub>" for t, u, w in posts)
    new = re.sub(r"(<!-- MEDIUM:START -->).*?(<!-- MEDIUM:END -->)",
                 lambda m: f"{m.group(1)}\n{lines}\n{m.group(2)}", text, flags=re.S)
    if new != text:
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(new)
        print("  updated README.md (latest posts)")


def main():
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        sys.exit("Set GITHUB_TOKEN (in Actions it is provided automatically).")
    today = dt.datetime.now(dt.timezone.utc).date()
    s = summarise(github(token))
    observatory(s, today)
    observatory(s, today, small=True)
    for project in P.FEATURED:
        card(project, s["by_repo"].get(project["repo"]))
    projects_small(s)
    try:
        update_readme(medium_posts())
    except Exception as exc:  # the feed is a nice-to-have; never fail the run over it
        print(f"  skipped Medium posts: {exc}")


if __name__ == "__main__":
    main()
