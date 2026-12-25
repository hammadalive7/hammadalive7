"""Draws assets/activity.svg from the GitHub contribution calendar.

Uses only the Python standard library. In GitHub Actions it reads the calendar
with the built-in GITHUB_TOKEN. For a local test, pass a JSON file with
[["2026-01-31", 4], ...] as the first argument.
"""
import base64
import datetime as dt
import json
import os
import pathlib
import sys
import urllib.request

LOGIN = os.environ.get("PROFILE_LOGIN", "hammadalive7")
ASSETS = pathlib.Path(__file__).resolve().parent.parent / "assets"
QUERY = """query($login:String!){user(login:$login){contributionsCollection{
contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}"""

TOP = ["#2F5BFF", "#5E86FF", "#9DB8FF", "#FFD27A", "#FF8A5B"]
LEFT = ["#1A3BC4", "#3D63DE", "#7391E8", "#D9A94E", "#D9663A"]
RIGHT = ["#1431A6", "#2F52C4", "#5C7AD1", "#B98C3A", "#B54F28"]


def load_days():
    if len(sys.argv) > 1:
        return [tuple(d) for d in json.load(open(sys.argv[1]))]
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": LOGIN}}).encode(),
        headers={"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}"},
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        body = json.load(response)
    if body.get("errors"):
        raise SystemExit(f"GitHub API error: {body['errors']}")
    weeks = body["data"]["user"]["contributionsCollection"]["contributionCalendar"]["weeks"]
    return [(d["date"], d["contributionCount"]) for w in weeks for d in w["contributionDays"]]


def longest_streak(days):
    best = run = 0
    for _, count in days:
        run = run + 1 if count else 0
        best = max(best, run)
    return best


def level(count):
    """0 for a quiet day, then 1 to 4 for up to 9, 24, 49 and 50+ contributions."""
    return 0 if count == 0 else 1 if count < 10 else 2 if count < 25 else 3 if count < 50 else 4


def draw(days):
    first = dt.date.fromisoformat(days[0][0])
    offset = (first.weekday() + 1) % 7  # weeks start on Sunday
    peak = max(count for _, count in days) or 1
    # Isometric tile: half width, half height. Weeks run right and slightly down.
    ax, ay, bx, by = 15.0, 4.8, -11.6, 8.2
    ox, oy = 436, 122
    gap = 0.86
    cells = []
    for i, (date, count) in enumerate(days):
        week, day = divmod(i + offset, 7)
        cells.append((week + day, week, day, date, count))
    cells.sort(key=lambda c: (c[0], c[2]))
    shapes = []
    for _, week, day, date, count in cells:
        x, y = ox + week * ax + day * bx, oy + week * ay + day * by
        h = 3 if count == 0 else 6 + 104 * (count / peak) ** 0.75
        lv = level(count)
        w1, w2 = (ax * gap, ay * gap), (bx * gap, by * gap)
        a = (x, y - h)
        b = (x + w1[0], y + w1[1] - h)
        c = (x + w1[0] + w2[0], y + w1[1] + w2[1] - h)
        d = (x + w2[0], y + w2[1] - h)

        def poly(points, fill):
            return f'<path fill="{fill}" d="M' + "L".join(f"{px:.1f} {py:.1f}" for px, py in points) + 'z"/>'

        shapes.append(
            poly([d, c, (c[0], c[1] + h), (d[0], d[1] + h)], LEFT[lv])
            + poly([c, b, (b[0], b[1] + h), (c[0], c[1] + h)], RIGHT[lv])
            + poly([a, b, c, d], TOP[lv])
        )
    total = sum(count for _, count in days)
    active = sum(1 for _, count in days if count)
    font = {w: base64.b64encode((ASSETS / f"bricolage-{w}.woff2").read_bytes()).decode() for w in ("800", "500")}
    facts = [(f"{active}", "active days"), (f"{longest_streak(days)}", "days in the longest streak"), (f"{peak}", "on the busiest day")]
    side = "".join(
        f'<text class="p" x="64" y="{292 + i * 42}" fill="#DDE6FF"><tspan class="b" fill="#FFF7E8">{n}</tspan> {t}</text>'
        for i, (n, t) in enumerate(facts)
    )
    label = f"{total:,} contributions in the last year, {active} active days, longest streak {longest_streak(days)} days"
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 480" role="img" aria-label="{label}">
<style>@font-face{{font-family:B;font-weight:800;src:url(data:font/woff2;base64,{font['800']}) format("woff2")}}
@font-face{{font-family:B;font-weight:500;src:url(data:font/woff2;base64,{font['500']}) format("woff2")}}
.t{{font:800 92px B,system-ui,sans-serif;letter-spacing:-2.5px}}.p{{font:500 28px B,system-ui,sans-serif}}.b{{font-weight:800}}</style>
<rect width="1280" height="480" rx="30" fill="#0B1F6B"/>
{''.join(shapes)}
<text class="t" x="58" y="152" fill="#FFF7E8">{total:,}</text>
<text class="p" x="64" y="194" fill="#DDE6FF">contributions</text><text class="p" x="64" y="228" fill="#DDE6FF">in the last year</text>
{side}
</svg>"""


if __name__ == "__main__":
    (ASSETS / "activity.svg").write_text(draw(load_days()))
