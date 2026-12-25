from datetime import date, timedelta
import json
import math
import os
from pathlib import Path
from urllib.request import Request, urlopen


USERNAME = os.environ.get("PROFILE_LOGIN", "Muhammed-abdo-host")
OUTPUT = Path("assets/contribution-galaxy.svg")
QUERY = """
query($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    contributionsCollection(from: $from, to: $to) {
      contributionCalendar {
        weeks {
          contributionDays { contributionCount }
        }
      }
    }
  }
}
"""


def fetch_contributions():
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        raise RuntimeError("GITHUB_TOKEN is required to refresh contribution data")

    end = date.today()
    start = end - timedelta(days=364)
    payload = json.dumps({
        "query": QUERY,
        "variables": {
            "login": USERNAME,
            "from": f"{start}T00:00:00Z",
            "to": f"{end}T23:59:59Z",
        },
    }).encode("utf-8")
    request = Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "github-profile-action",
        },
    )
    with urlopen(request, timeout=30) as response:
        result = json.load(response)

    if result.get("errors"):
        raise RuntimeError(f"GitHub GraphQL request failed: {result['errors']}")
    user = result.get("data", {}).get("user")
    if user is None:
        raise RuntimeError(f"GitHub user {USERNAME!r} was not found")

    weeks = user["contributionsCollection"]["contributionCalendar"]["weeks"]
    counts = [day["contributionCount"] for week in weeks for day in week["contributionDays"]]
    if not counts:
        raise RuntimeError("GitHub returned no daily contribution counts")
    counts = counts[-365:]
    return counts + [0] * (365 - len(counts))


def render(counts):
    total = sum(counts)
    points = []
    for index, count in enumerate(counts):
        angle = index * 0.34
        radius = 18 + index * 0.32
        center_x = 600 + radius * math.cos(angle)
        center_y = 170 + radius * math.sin(angle)
        color = "#1e293b" if count == 0 else "#0e7490" if count < 3 else "#06b6d4" if count < 7 else "#67e8f9"
        points.append(f'<circle cx="{center_x:.1f}" cy="{center_y:.1f}" r="{1.8 + min(count, 8) * .15:.1f}" fill="{color}"/>')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 340" role="img">
  <defs><radialGradient id="bg"><stop stop-color="#312e81"/><stop offset="1" stop-color="#080b1a"/></radialGradient></defs>
  <rect width="1200" height="340" rx="20" fill="url(#bg)"/>
  <g opacity=".8">{"".join(points)}</g>
  <circle cx="600" cy="170" r="10" fill="#f0abfc"/>
  <text x="54" y="58" fill="#67e8f9" font-family="monospace" font-size="17" letter-spacing="3">GITHUB OBSERVATORY</text>
  <text x="54" y="102" fill="#f8fafc" font-family="Arial, sans-serif" font-size="30" font-weight="700">Contribution Galaxy</text>
  <text x="54" y="136" fill="#cbd5e1" font-family="monospace" font-size="16">Last 365 days · {total} public contributions</text>
  <text x="54" y="292" fill="#94a3b8" font-family="monospace" font-size="13">Updated automatically by GitHub Actions</text>
</svg>'''


OUTPUT.write_text(render(fetch_contributions()), encoding="utf-8")
