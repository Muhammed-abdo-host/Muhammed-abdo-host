from datetime import date, timedelta
from pathlib import Path
import re
from urllib.request import Request, urlopen


USERNAME = "Muhammed-abdo-host"
OUTPUT = Path("assets/contribution-galaxy.svg")


def fetch_contributions():
    end = date.today()
    start = end - timedelta(days=365)
    url = f"https://github.com/users/{USERNAME}/contributions?from={start}&to={end}"
    request = Request(url, headers={"User-Agent": "github-profile-action"})
    with urlopen(request, timeout=30) as response:
        return response.read().decode("utf-8")


def build_points(source):
    matches = re.findall(r'data-count="(\d+)"', source)
    if not matches:
        raise RuntimeError("GitHub contributions page contained no daily contribution counts")
    counts = [int(value) for value in matches[-365:]]
    counts.extend([0] * (365 - len(counts)))
    return counts


def render(counts):
    total = sum(counts)
    points = []
    for index, count in enumerate(counts):
        angle = index * 0.34
        radius = 18 + index * 0.32
        center_x = 600 + radius * __import__("math").cos(angle)
        center_y = 170 + radius * __import__("math").sin(angle)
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


OUTPUT.write_text(render(build_points(fetch_contributions())), encoding="utf-8")
