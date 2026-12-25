"""Draws the README header, stats and streak pictures from real GitHub data.

    python scripts/sections.py            stats and streak
    python scripts/sections.py --all      the header too
    python scripts/sections.py data.json  the same, from a local file

Uses only the Python standard library. In GitHub Actions it reads the data with
the built-in GITHUB_TOKEN. Every picture is made in four versions: dark and
light, wide and phone.
"""
import base64
import collections
import datetime as dt
import hashlib
import json
import math
import pathlib
import random
import sys

from profile_data import load

ASSETS = pathlib.Path(__file__).resolve().parent.parent / "assets"

# Text you may want to change.
ROLE = "Flutter and mobile app developer"
PLACE = "Islamabad, Pakistan"
APPS_SHIPPED = 30
LOG = [
    "taking new app projects",
    "127k+ downloads on the stores",
    "30+ apps shipped, iPhone and Android",
    "80+ clients served",
    "small team: design, web, backend, testing",
    "init: computer science degree, AI and ML",
]

# Flutter blue, from quiet to busy.
THEMES = {
    "dark": dict(
        lv=["#101a24", "#0b3350", "#0a5a94", "#0c86d8", "#2bb3fb", "#b5e6ff"],
        cal=["#1c2128", "#0c3a5e", "#0a66a8", "#1396ee", "#6fd0ff"],
        name="#1fa8f7", name2="#7fd6ff", ink="#f0f3f6", dim="#9198a1", acc="#54c5f8", bg="#0d1117",
        lang=["#1fa8f7", "#e8f1f7", "#9adfff", "#0b5a94", "#85909a", "#334a5c"],
    ),
    "light": dict(
        lv=["#edf4f9", "#c4e4f8", "#86c8f1", "#3a9fe0", "#0a6fc0", "#063a69"],
        cal=["#ebedf0", "#b9e0f9", "#72bff0", "#1c8ad8", "#074f8c"],
        name="#0b78d0", name2="#3b9be6", ink="#1f2328", dim="#59636e", acc="#0a68b5", bg="#ffffff",
        lang=["#0b78d0", "#1e2f3d", "#86c8f1", "#063a69", "#86929c", "#cddbe5"],
    ),
}

GLYPHS = {
    "H": ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "D": ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    "L": ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    "I": ["111", "010", "010", "010", "010", "010", "111"],
}


# ---------------------------------------------------------------- data

def calendar(days):
    """{(week, weekday): (level 0 to 4, date)}; weeks start on Sunday."""
    offset = (dt.date.fromisoformat(days[0][0]).weekday() + 1) % 7
    busy = sorted(n for _, n in days if n) or [1]
    cut = [busy[int(len(busy) * p)] for p in (0.25, 0.5, 0.75)]
    return {
        divmod(i + offset, 7): (0 if not n else 1 + sum(n > c for c in cut), date)
        for i, (date, n) in enumerate(days)
    }


def streaks(days):
    """Longest and current run of days with contributions, as (length, first, last)."""
    runs, run = [(0, None, None)], []
    for date, count in days:
        if count:
            run.append(date)
            continue
        if run:
            runs.append((len(run), run[0], run[-1]))
        # A quiet today does not end the streak yet.
        if date != days[-1][0]:
            run = []
    current = (len(run), run[0], run[-1]) if run else (0, None, None)
    return max(runs + [current], key=lambda r: r[0]), current


# ---------------------------------------------------------------- drawing

def box(x, y, s, r):
    k = s - 2 * r
    return (f"M{x + r:.4g} {y:.4g}h{k:.4g}q{r} 0 {r} {r}v{k:.4g}q0 {r}-{r} {r}h-{k:.4g}"
            f"q-{r} 0-{r}-{r}v-{k:.4g}q0-{r} {r}-{r}z")


def path(fill, shapes, extra=""):
    return f'<path fill="{fill}" d="{"".join(shapes)}"{extra}/>'


def text(x, y, size, fill, body, cls="b", anchor=""):
    a = f' text-anchor="{anchor}"' if anchor else ""
    return f'<text class="{cls}" x="{x:.5g}" y="{y:.5g}" font-size="{size}" fill="{fill}"{a}>{body}</text>'


def heading(c, x, y, title, command, phone):
    size = 16 if phone else 18
    more = f'<tspan class="m" fill="{c["dim"]}">  {command}</tspan>' if command else ""
    return path(c["name"], [box(x, y - 12, 13, 2.5)]) + text(x + 24, y, size, c["ink"], title + more)


def save(name, width, height, label, css, motion, body, space=0):
    """space is the empty room above a section, so sections do not touch."""
    font = {w: base64.b64encode((ASSETS / f"mono-{w}.woff2").read_bytes()).decode() for w in (500, 800)}
    faces = "".join(
        f'@font-face{{font-family:J;font-weight:{w};src:url(data:font/woff2;base64,{f}) format("woff2")}}'
        for w, f in font.items()
    )
    (ASSETS / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 {-space} {width} {height + space}" width="{width}" height="{height + space}"'
        f' role="img" aria-label="{label}"><style>{faces}'
        "text{font-family:J,ui-monospace,Menlo,Consolas,monospace;white-space:pre}.b{font-weight:800}.m{font-weight:500}"
        f"{css}@media (prefers-reduced-motion:no-preference){{{motion}}}"
        "@keyframes f{from{opacity:0}}</style>" + "".join(body) + "</svg>\n"
    )


def name_cells():
    """HAMMAD ALI is 53 columns wide, the same as the weeks in a GitHub year."""
    cells, x = set(), 0
    for word in ("HAMMAD", "ALI"):
        for letter in word:
            rows = GLYPHS[letter]
            cells |= {(x + c, r) for r in range(7) for c, v in enumerate(rows[r]) if v == "1"}
            x += len(rows[0]) + 1
        x += 2
    return cells


def header(data, mode, phone):
    c, rnd = THEMES[mode], random.Random(7)
    width = 420 if phone else 880
    body = []

    # Portrait
    rows = json.loads((ASSETS / "portrait.json").read_text())[mode]
    n, size, steps = len(rows), 256, 14
    p, ox = size / n, (width - size) / 2 if phone else 0

    def dot(x, y):
        s = p - 0.75
        return f"M{x * p:.4g} {y * p:.4g}h{s:.3g}v{s:.3g}h-{s:.3g}z"

    face, groups = [], [collections.defaultdict(list) for _ in range(steps)]
    for y, row in enumerate(rows):
        for x, v in enumerate(row):
            if v != ".":
                step = min(steps - 1, int((n - 1 - y) / n * 9 + rnd.random() * 5))
                groups[step][int(v)].append(dot(x, y))
                face.append((x, y))
    body.append(f'<g transform="translate({ox:.4g} 0)">')
    for i, group in enumerate(groups):
        inner = "".join(path(c["lv"][v], d) for v, d in sorted(group.items()))
        body.append(f'<g class="p" style="animation-delay:{i * 0.09:.2f}s">{inner}</g>')
    for i in range(5):
        shine = [dot(*q) for q in rnd.sample(face, 9)]
        body.append(path(c["lv"][5 if mode == "dark" else 3], shine, f' class="g" style="animation-delay:{3 + i * 1.3:.1f}s"'))
    body.append("</g>")

    # The contribution graph that turns into the name
    p = width / 53 if phone else 590 / 53
    s, r = p * 0.84, 1.6 if phone else 2
    x0, y0 = (0, size + 28) if phone else (290, 58)
    cal, name = calendar(data["days"]), name_cells()
    grid, letters = collections.defaultdict(list), collections.defaultdict(list)
    for w in range(53):
        for d in range(7):
            grid[cal.get((w, d), (0,))[0]].append(box(w * p, d * p, s, r))
    for w, d in sorted(name):
        step = int(w / 53 * 20 + rnd.random() * 10)
        letters[step, "name2" if rnd.random() < 0.16 else "name"].append(box(w * p, d * p, s, r))
    body.append(f'<g transform="translate({x0} {y0})"><g class="z">')
    body.append(path(c["lv"][0], [q for group in grid.values() for q in group]))
    body.append('</g><g class="yr">' + "".join(path(c["lv"][v], grid[v]) for v in range(1, 5)) + "</g>")
    for (step, shade), d in sorted(letters.items()):
        body.append(path(c[shade], d, f' class="n" style="animation-delay:{step * 0.075:.3f}s"'))
    body.append("</g>")
    y = y0 + 7 * p + (34 if phone else 42)
    body.append(text(x0, y, 17 if phone else 21, c["ink"], ROLE, "b t1"))
    y += 26 if phone else 30
    body.append(text(x0, y, 15 if phone else 17, c["dim"], PLACE, "m t1"))

    # About, as a git log
    y = y + 56 if phone else 318
    body.append('<g class="t2">' + heading(c, 0, y, "about", "git log --graph", phone) + "</g>")
    y0, gap, fs = y + (36 if phone else 42), 34 if phone else 36, 15 if phone else 17
    length = gap * (len(LOG) - 1)
    body.append(f'<rect class="ln" x="5" y="{y0 - 5:.4g}" width="3" height="{length}" fill="{c["name"]}"/>')
    for i, line in enumerate(LOG):
        y = y0 + i * gap
        node = path(c["name"], [box(0, y - 11.5, 13, 2.5)])
        lead = "" if phone else f'<tspan class="m" fill="{c["dim"]}">{hashlib.sha1(line.encode()).hexdigest()[:7]}  </tspan>'
        if i == 0:
            hole = [box(3.2, y - 8.3, 6.6, 1.2)]
            node += path(c["bg"], hole) + path(c["name2"], hole, ' class="hd"')
            lead += f'<tspan fill="{c["acc"]}">{"(main)" if phone else "(HEAD -&gt; main)"} </tspan>'
        body.append(f'<g class="l" style="animation-delay:{2.4 + i * 0.22:.2f}s">{node}{text(28, y, fs, c["ink"], lead + line)}</g>')

    save(
        file_name("header", mode, phone), width, round(y0 + length + 14),
        f"Hammad Ali. {ROLE}. {PLACE}. " + ". ".join(LOG),
        ".yr{opacity:.13}.z{opacity:.6}.g{opacity:0}",
        ".p{animation:f .5s steps(3) both}.g{animation:g 6.5s steps(4) infinite}.yr{animation:yr 16s linear infinite}"
        ".n{animation:n 16s linear infinite both}.t1{animation:f .4s 1.7s both}.t2{animation:f .3s 2.1s both}"
        f".l{{animation:f .18s both}}.ln{{transform-origin:0 {y0 - 5:.4g}px;animation:ln 1.2s 2.4s steps(24) both}}"
        ".hd{animation:hd 1.6s steps(1) infinite}"
        "@keyframes ln{from{transform:scaleY(0)}}@keyframes hd{50%{opacity:0}}"
        "@keyframes g{0%,12%,100%{opacity:0}4%,8%{opacity:1}}"
        "@keyframes yr{0%,3%{opacity:1}17%,84%{opacity:.13}96%,100%{opacity:1}}"
        "@keyframes n{0%,3%{opacity:0}4.5%,80%{opacity:1}81.5%,100%{opacity:0}}",
        body,
    )


def stats(data, mode, phone):
    c = THEMES[mode]
    width = 420 if phone else 880
    total = sum(n for _, n in data["days"])
    bars = [
        (f"{total:,}", total, "contributions"), (f"{data['repos']}", data["repos"], "repos"),
        (f"{APPS_SHIPPED}+", APPS_SHIPPED, "apps shipped"), (f"{data['pulls']}", data["pulls"], "pull requests"),
        (f"{data['stars']}", data["stars"], "stars"),
    ]
    if phone:  # shorter names
        bars = [(a, b, name) for (a, b, _), name in zip(bars, ("contribs", "repos", "apps", "pulls", "stars"))]
    body = [heading(c, 0, 18, "stats", "", phone)]
    # Bars: stacked squares on a log scale, so small numbers stay visible
    cell, step, cols = (11, 12.6, 5) if phone else (13, 15, 6)
    slot, floor, most = (84 if phone else 112), (252 if phone else 268), 13
    top = math.log(max(b[1] for b in bars) + 1)
    for i, (label, value, name) in enumerate(bars):
        height = max(1, round(most * math.log(value + 1) / top))
        x = i * slot
        for row in range(height):
            shade = c["cal"][4] if row >= height - 1 else c["name"] if row % 3 else c["cal"][3]
            y = floor - row * step - cell
            body.append(path(shade, [box(x + k * step, y, cell, 2) for k in range(cols)],
                             f' class="s" style="animation-delay:{i * 0.12 + row * 0.06:.2f}s"'))
        body.append(text(x, floor - height * step - 8, 16 if phone else 20, c["ink"], label))
        body.append(text(x, floor + 24, 12 if phone else 12.5, c["dim"], name, "m"))

    # Languages: 100 squares
    langs = sorted(data["languages"].items(), key=lambda kv: (-kv[1], kv[0]))
    langs = [(k.replace("Jupyter Notebook", "Jupyter"), v) for k, v in langs]
    if len(langs) > 6:
        langs = langs[:5] + [("Other", sum(v for _, v in langs[5:]))]
    whole = sum(v for _, v in langs) or 1
    share = [v * 100 / whole for _, v in langs]
    count = [int(v) for v in share]
    for i in sorted(range(len(share)), key=lambda i: count[i] - share[i])[: 100 - sum(count)]:
        count[i] += 1
    lx, ly = (0, 326) if phone else (588, 18)
    body.append(heading(c, lx, ly, "languages", "", phone))
    gy, k, order = ly + 34, 0, [i for i, m in enumerate(count) for _ in range(m)]
    cell, step = (15, 17.4) if phone else (13, 15)
    for row in range(10):
        by = collections.defaultdict(list)
        for col in range(10):
            by[order[k]].append(box(lx + col * step, gy + row * step, cell, 2))
            k += 1
        body.append(f'<g class="s" style="animation-delay:{0.3 + row * 0.08:.2f}s">'
                    + "".join(path(c["lang"][i], d) for i, d in by.items()) + "</g>")
    kx = lx + 10 * step + 18
    for i, (name, _) in enumerate(langs):
        y = gy + 12 + i * (28 if phone else 25)
        body.append(path(c["lang"][i], [box(kx, y - 10, 10, 2)]))
        body.append(text(kx + 18, y, 14 if phone else 12.5, c["ink"], name, "m"))
        body.append(text(width, y, 14 if phone else 12.5, c["dim"], f"{share[i]:.0f}%", "m", "end"))
    note = gy + 10 * step + (20 if phone else 0)
    if phone:
        body.append(text(lx, note, 13, c["dim"], "main language of my public repos", "m"))
        height = note + 12
    else:
        body.append(text(lx, floor + 24, 12.5, c["dim"], "main language of my public repos", "m"))
        height = floor + 36
    label = ", ".join(f"{v} {n}" for v, _, n in bars) + ". Languages: " + ", ".join(f"{n} {p:.0f}%" for (n, _), p in zip(langs, share))
    save(file_name("stats", mode, phone), width, round(height), label, "",
         ".s{animation:s 14s steps(1) infinite both}@keyframes s{0%{opacity:0}1%,94%{opacity:1}95%,100%{opacity:0}}", body, 30)


def streak(data, mode, phone):
    c, rnd = THEMES[mode], random.Random(3)
    cal = calendar(data["days"])
    best, now = streaks(data["days"])
    weeks = max(w for w, _ in cal) + 1
    first = weeks - 27 if phone else 0  # the phone version shows the last half year
    width = 420 if phone else 880
    left, top = (0, 62) if phone else (40, 64)
    p = (width - left) / (weeks - first) if phone else 12.2
    s, r = p * 0.83, 2.4 if phone else 2
    body = [heading(c, 0, 18, "streak", "", phone)]
    seen = None
    for w in range(first, weeks):
        date = cal.get((w, 0), cal.get((w, 6), (0, None)))[1]
        month = date and date[5:7]
        if month and month != seen:
            if seen is not None or int(date[8:]) <= 7:
                if w < weeks - 1:
                    body.append(text(left + (w - first) * p, top - 10, 12.5, c["dim"], dt.date.fromisoformat(date).strftime("%b"), "m"))
            seen = month
    if not phone:
        for d, name in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
            body.append(text(0, top + d * p + 9.5, 12.5, c["dim"], name, "m"))
    empty, steps = [], collections.defaultdict(list)
    for (w, d), (v, date) in sorted(cal.items()):
        if w < first:
            continue
        shape = box(left + (w - first) * p, top + d * p, s, r)
        empty.append(shape)
        if v:
            steps[int((w - first) / (weeks - first) * 26 + rnd.random() * 5), v].append(shape)
    body.append(path(c["cal"][0], empty))
    for (i, v), d in sorted(steps.items()):
        body.append(path(c["cal"][v], d, f' class="s" style="animation-delay:{i * 0.07:.2f}s"'))
    # A ring on today
    w, d = max(cal)
    x, y = left + (w - first) * p - 1.6, top + d * p - 1.6
    body.append(f'<rect class="now" x="{x:.4g}" y="{y:.4g}" width="{s + 3.2:.4g}" height="{s + 3.2:.4g}" rx="3" fill="none" stroke="{c["ink"]}" stroke-width="1.6"/>')

    def day(value):
        t = dt.date.fromisoformat(value)
        return f"{t:%b} {t.day}"

    def fact(run, name):
        plural = "day" if run[0] == 1 else "days"
        when = day(run[1]) if run[1] == run[2] else f"{day(run[1])} to {day(run[2])}"
        return f"{run[0]} {plural}", name, when

    facts = [fact(best, "longest streak")]
    if now[0] > 1:
        facts.insert(0, fact(now, "current streak"))
    else:
        facts.insert(0, (f"{sum(1 for _, n in data['days'] if n)} days", "active this year", ""))
    for i, (big, name, when) in enumerate(facts):
        if phone:
            x, y = i * 210, top + 7 * p + 36
        else:
            x, y = 716, top - 12 + i * 62
        body.append(text(x, y, 20, c["ink"], big))
        body.append(text(x, y + 18, 12.5, c["dim"], name, "m"))
        body.append(text(x, y + 34, 12.5, c["dim"], when, "m"))
    height = top + 7 * p + (80 if phone else 10)
    label = "Contribution calendar for the last year. " + ". ".join(" ".join(f).strip() for f in facts)
    save(file_name("streak", mode, phone), width, round(height), label, "",
         ".s{animation:s 14s steps(1) infinite both}@keyframes s{0%{opacity:0}1%,90%{opacity:1}91%,100%{opacity:0}}"
         ".now{animation:now 1.6s steps(1) infinite}@keyframes now{50%{opacity:.25}}", body, 30)


def file_name(section, mode, phone):
    return f"{section}-{mode}{'-phone' if phone else ''}"


if __name__ == "__main__":
    found = load()
    sections = [stats, streak] + ([header] if "--all" in sys.argv else [])
    for section in sections:
        for theme in THEMES:
            for small in (False, True):
                section(found, theme, small)
