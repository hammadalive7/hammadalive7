"""Draws the pixel art room at the top of the README.

    python scripts/room.py

One picture pixel is 4 SVG units. The room has a night version for GitHub dark
mode and a day version for light mode, each in a wide and a phone crop.
Uses only the Python standard library.
"""
import base64
import collections
import math
import pathlib
import random

ASSETS = pathlib.Path(__file__).resolve().parent.parent / "assets"
W, H, U = 220, 78, 4

# What the monitor shows. "$" lines are typed commands, "+" lines are results.
SCREEN = [
    "$ flutter test",
    "+ All tests passed!",
    "$ flutter build appbundle",
    "+ Built app-release.aab",
    "$ flutter build ipa",
    "+ Built IPA",
]

NIGHT = dict(
    wall="#1b2140", stripe="#1f2648", wall_low="#171c37", rail="#2c3560", skirt="#262d52",
    floor="#3a2a33", plank="#32242d", floor_hi="#46333b", rug="#2a4a6b", rug2="#3a6a8f", rug3="#e0a458",
    sky=["#10183a", "#17224d", "#223063", "#35407a"], hill="#1a2a4a", hill2="#121d36", glass="#3b4a86",
    frame="#7a4a2e", frame_hi="#9a6440", frame_lo="#5a3420",
)
DAY = dict(
    wall="#f1dfc3", stripe="#ecd7b6", wall_low="#e3c9a3", rail="#fff3dc", skirt="#fff3dc",
    floor="#b97f52", plank="#a66e44", floor_hi="#cb9263", rug="#4d8fb8", rug2="#7fc0dd", rug3="#ffcf7a",
    sky=["#6fbdf0", "#8dcdf5", "#aedcf8", "#d3eefb"], hill="#7fb08a", hill2="#4f8f68", glass="#e6f7ff",
    frame="#a5683f", frame_hi="#c98a58", frame_lo="#7d4a2a",
)

LETTERS = {
    "H": ["110011"] * 3 + ["111111"] * 2 + ["110011"] * 4,
    "A": ["011110", "111111", "110011", "110011", "111111", "111111", "110011", "110011", "110011"],
    "M": ["11000011", "11100111", "11111111", "11111111", "11011011"] + ["11000011"] * 4,
    "D": ["111110", "111111"] + ["110011"] * 5 + ["111111", "111110"],
    "L": ["110000"] * 7 + ["111111"] * 2,
    "I": ["1111", "1111"] + ["0110"] * 5 + ["1111", "1111"],
}


class Layer(dict):
    """Pixels by position. Later pixels cover earlier ones."""

    def rect(self, x, y, w, h, color):
        for j in range(y, y + h):
            for i in range(x, x + w):
                if 0 <= i < W and 0 <= j < H:
                    self[i, j] = color

    def art(self, x, y, rows, colors):
        for j, row in enumerate(rows):
            for i, key in enumerate(row):
                if key in colors:
                    self[x + i, y + j] = colors[key]

    def svg(self, extra=""):
        """Joins pixels of one color into rectangles, then into one path."""
        left = dict(self)
        shapes = collections.defaultdict(list)
        for x, y in sorted(self, key=lambda p: (p[1], p[0])):
            if (x, y) not in left:
                continue
            color, w, h = left[x, y], 1, 1
            while left.get((x + w, y)) == color:
                w += 1
            while all(left.get((x + i, y + h)) == color for i in range(w)):
                h += 1
            for j in range(h):
                for i in range(w):
                    del left[x + i, y + j]
            shapes[color].append(f"M{x} {y}h{w}v{h}h-{w}z")
        return f"<g{extra}>" + "".join(f'<path fill="{c}" d="{"".join(d)}"/>' for c, d in shapes.items()) + "</g>"


def draw(night):
    c = NIGHT if night else DAY
    rnd = random.Random(4)
    room, parts = Layer(), []

    # Wall and floor
    room.rect(0, 0, W, 64, c["wall"])
    for x in range(3, W, 10):
        room.rect(x, 0, 4, 64, c["stripe"])
    room.rect(0, 50, W, 14, c["wall_low"])
    room.rect(0, 49, W, 1, c["rail"])
    room.rect(0, 62, W, 2, c["skirt"])
    room.rect(0, 64, W, 14, c["floor"])
    for k, y in enumerate((64, 68, 73)):
        room.rect(0, y, W, 1, c["plank"] if k else c["floor_hi"])
        for x in range(12 + k * 17, W, 46):
            room.rect(x, y, 1, 5, c["plank"])

    # Rug
    for y, x0, x1 in ((69, 70, 154), (70, 68, 156), (71, 66, 158), (72, 65, 159), (73, 64, 160), (74, 66, 158), (75, 69, 155)):
        room.rect(x0, y, x1 - x0, 1, c["rug"])
    room.rect(70, 70, 84, 1, c["rug2"])
    room.rect(69, 74, 87, 1, c["rug2"])
    for x in range(70, 156, 6):
        room.rect(x, 72, 3, 1, c["rug3"])

    # Window: hills of Islamabad behind the city
    wx, wy, ww, wh = 10, 7, 46, 34
    room.rect(wx - 2, wy - 2, ww + 4, wh + 4, c["frame"])
    room.rect(wx - 2, wy - 2, ww + 4, 1, c["frame_hi"])
    room.rect(wx - 1, wy - 1, ww + 2, wh + 2, c["frame_lo"])
    for i, color in enumerate(c["sky"]):
        room.rect(wx, wy + i * 9, ww, 9 if i < 3 else wh - 27, color)
        if i:
            for x in range(wx + i % 2, wx + ww, 2):
                room[x, wy + i * 9 - 1] = color
    for x in range(ww):
        far = 19 - int(5 * math.sin(x / 9 + 0.6) + 3 * math.sin(x / 4.1))
        near = 27 - int(3 * math.sin(x / 7 + 2.4) + 1.6 * math.sin(x / 2.7))
        room.rect(wx + x, wy + max(far, 10), 1, wh - max(far, 10), c["hill"])
        room.rect(wx + x, wy + near, 1, wh - near, c["hill2"])
    x = wx
    while x < wx + ww:  # houses
        w, h = rnd.choice((3, 4, 5)), rnd.choice((3, 4, 6, 7))
        w = min(w, wx + ww - x)
        room.rect(x, wy + wh - h, w, h, "#0c1428" if night else rnd.choice(("#f4ead8", "#e8d3b5", "#dcc0a0")))
        for j in range(wy + wh - h + 1, wy + wh - 1, 2):
            for i in range(x + 1, x + w - 1, 2):
                if rnd.random() < (0.7 if night else 0.9):
                    room[i, j] = rnd.choice(("#ffd27a", "#ffb84d", "#ffe9b0")) if night else "#7aa6c2"
        x += w
    if night:
        room.art(wx + 33, wy + 3, [".111..", "11.1..", "11....", "11...1", "111111", ".1111."], {"1": "#fff1c4"})
        for i in range(3):
            stars = Layer()
            for _ in range(6):
                stars[wx + rnd.randrange(1, 32), wy + rnd.randrange(1, 13)] = "#dfe7ff"
            parts.append(("back", stars.svg(f' class="tw" style="animation-delay:{i * 1.1:.1f}s"')))
    else:
        room.art(wx + 34, wy + 3, [".1111.", "111111", "111111", "111111", ".1111."], {"1": "#fff3b0"})
        cloud = Layer()
        cloud.art(wx + 6, wy + 5, ["....111....", "..1111111..", "11111111111", ".222222222."], {"1": "#ffffff", "2": "#e3f3fb"})
        parts.append(("back", cloud.svg(' class="cl"')))
    bars = Layer()
    bars.rect(wx + 22, wy, 2, wh, c["frame"])
    bars.rect(wx, wy + 15, ww, 2, c["frame"])
    bars.rect(wx + 22, wy, 1, wh, c["frame_hi"])
    bars.rect(wx, wy + 15, ww, 1, c["frame_hi"])
    bars.rect(wx - 4, wy + wh + 1, ww + 8, 3, c["frame"])
    bars.rect(wx - 4, wy + wh + 1, ww + 8, 1, c["frame_hi"])
    bars.rect(wx - 3, wy + wh + 4, ww + 6, 1, c["frame_lo"])
    # Curtains
    cloth = ("#8c3b4a", "#a64d5c", "#6f2c3a") if night else ("#e8785f", "#f39580", "#cf6048")
    bars.rect(wx - 6, wy - 5, ww + 12, 1, "#d9a441")
    for x0, flip in ((wx - 5, 1), (wx + ww - 2, -1)):
        for i in range(7):
            k = i if flip > 0 else 6 - i
            tall = 36 - (k > 4) * 3
            bars.rect(x0 + i, wy - 4, 1, tall, cloth[(0, 1, 0, 2, 0, 1, 2)[k]])
    parts.append(("mid", bars.svg()))

    front = Layer()
    # Shelves: phones for testing, books, a cup of pens
    for y in (27, 44):
        front.rect(166, y, 46, 2, "#8a5433")
        front.rect(166, y, 46, 1, "#ad7146")
        front.rect(167, y + 2, 2, 3, "#5f3822")
        front.rect(209, y + 2, 2, 3, "#5f3822")
    for x, h, color, band, shade in (
        (168, 11, "#2f7fd1", "#8cc4f7", "#24639f"), (172, 9, "#e0a02e", "#ffe0a0", "#b57f20"), (176, 12, "#3fa86b", "#b0e8c4", "#2f8352"),
        (180, 10, "#d2553f", "#f7b3a5", "#a63f2d"), (184, 11, "#6d5bd0", "#c1b7f5", "#5243a6"),
    ):
        front.rect(x, 27 - h, 4, h, color)
        front.rect(x, 27 - h + 2, 4, 1, band)
        front.rect(x, 27 - h, 1, h, shade)
    front.art(193, 17, ["..1.1...", ".11.11..", "11111.1.", ".111111.", "..111...", "..222222", "..233332", "..222222", "...2222.", "...2222."],
              {"1": "#4caf6e", "2": "#7fa3bd", "3": "#a9c6da"})
    front.rect(203, 22, 5, 5, "#c65b3c")
    front.rect(203, 22, 5, 1, "#e07b58")
    front.rect(204, 17, 1, 5, "#ffd27a")
    front.rect(206, 18, 1, 4, "#7fd6ff")
    for i, x in enumerate((169, 179, 189, 199)):
        front.rect(x, 31, 8, 13, "#0a0d16")
        front.rect(x, 31, 8, 1, "#4b5673")
        front.rect(x + 1, 32, 6, 11, "#1a2236")
        front.rect(x + 2, 43, 4, 1, "#39425c")
    # Clock
    front.art(184, 2, ["...11111...", ".112222211.", ".122222221.", "12222222221", "12222222221", "12222322221", "12222222221",
                       "12222222221", ".122222221.", ".112222211.", "...11111..."], {"1": "#8a5433", "2": "#fbf1da", "3": "#3a2a33"})
    # Floor plant
    front.art(55, 49, [
        ".....1.......", "..1..11..1...", "..11.11.11...", ".1.11111.1.1.", ".11.111111.11", "..1111211111.", "...11121111..",
        "1..1112211..1", ".11.1121111.1", "..1111211111.", "....11211.1..", "......2......", "......2......", "......2......",
        "...4444444...", "...3333333...", "...3333335...", "....33335....", "....33335....", "....33335....", ".....333.....",
        ".............",
    ], {"1": "#3f9d5f" if night else "#4cb56f", "2": "#2b7043", "3": "#c65b3c", "4": "#e07b58", "5": "#a34629"})
    # Chair behind the desk
    dark = ("#2b3350", "#3a4468", "#20263d") if night else ("#3f4a6b", "#56638a", "#313a56")
    # Desk
    front.rect(70, 52, 88, 3, "#a5683f")
    front.rect(70, 52, 88, 1, "#c98a58")
    front.rect(70, 55, 88, 1, "#6b3f25")
    for x in (73, 151):
        front.rect(x, 56, 4, 16, "#8a5433")
        front.rect(x + 3, 56, 1, 16, "#6b3f25")
    front.rect(132, 56, 19, 13, "#94593a")
    front.rect(132, 56, 19, 1, "#6b3f25")
    for y in (58, 64):
        front.rect(134, y, 15, 4, "#a5683f")
        front.rect(134, y, 15, 1, "#c98a58")
        front.rect(140, y + 2, 3, 1, "#ffd27a")
    # Computer under the desk
    front.rect(79, 57, 9, 14, "#181d2e")
    front.rect(79, 57, 9, 1, "#39425c")
    front.rect(81, 60, 5, 1, "#2f3850")
    front.rect(81, 62, 5, 1, "#2f3850")
    front.rect(102, 53, 18, 1, dark[1])
    front.rect(100, 54, 22, 11, dark[0])
    front.rect(100, 54, 1, 11, dark[1])
    front.rect(104, 56, 14, 7, dark[2])
    front.rect(109, 65, 4, 5, "#4b5673")
    front.rect(103, 70, 16, 1, "#39425c")
    for x in (102, 110, 118):
        front.rect(x, 71, 2, 2, "#0a0d16")
    # Monitor
    front.rect(79, 23, 64, 26, "#0a0d16")
    front.rect(79, 23, 64, 1, "#39425c")
    front.rect(81, 25, 60, 22, "#0f1a1f")
    front.rect(107, 49, 8, 2, "#262d45")
    front.rect(101, 51, 20, 1, "#39425c")
    # Tea, keyboard, phone on a stand
    front.rect(94, 52, 1, 1, "#c98a58")
    front.art(123, 47, ["111111.", "122221.", "111111.", "1111111", "111111."][:5], {"1": "#f4ead8", "2": "#b5652f"})
    front.art(131, 41, ["1111111", "1.....1", "1.....1", "1.....1", "1.....1", "1.....1", "1.....1", "1.....1", "1111111", "..222..", ".22222."],
              {"1": "#0a0d16", "2": "#8d97b5"})
    front.rect(132, 42, 5, 7, "#1a2236")
    # Lamp
    front.art(68, 35, ["....1111....", "...111111...", "..11111111..", ".1222222221.", ".....33.....", ".....33.....", ".....33.....", ".....33.....",
                       ".....33.....", ".....33.....", ".....33.....", ".....33.....", ".....33.....", ".....33.....", "....3333....", "...333333...",
                       "...444444..."],
              {"1": "#e0a02e", "2": "#fff1c4", "3": "#39425c"})
    # Armchair
    a = ("#2f7fa8", "#48a3cf", "#235f80", "#6cc0e6", "#f0a04b", "#ffc98a") if night else ("#3a94c4", "#5cb8e4", "#2b749c", "#93d6f3", "#f08a4b", "#ffb98a")
    front.rect(177, 48, 28, 19, a[0])
    front.rect(178, 47, 26, 1, a[1])
    front.rect(177, 48, 28, 1, a[1])
    front.rect(190, 49, 1, 9, a[2])
    front.rect(179, 58, 24, 6, a[1])
    front.rect(179, 58, 24, 1, a[3])
    front.rect(179, 64, 24, 6, a[0])
    front.rect(179, 64, 24, 1, a[2])
    for x in (173, 202):
        front.rect(x, 56, 7, 14, a[0])
        front.rect(x + 1, 55, 5, 1, a[1])
        front.rect(x, 56, 7, 2, a[1])
        front.rect(x + 1, 58, 5, 1, a[2])
        front.rect(x + 1, 70, 3, 2, "#5f3822")
    front.rect(193, 51, 8, 7, a[4])
    front.rect(193, 51, 8, 1, a[5])
    front.rect(195, 53, 4, 3, a[5])
    # Sign with the name
    name = "HAMMAD ALI"
    width = sum(4 if ch == " " else len(LETTERS[ch][0]) + 1 for ch in name) - 1
    sx, sy = 111 - width // 2, 5
    for x in (sx + 6, sx + width - 8):
        front.rect(x, 0, 1, 2, "#caa66a")
    front.rect(sx - 6, 1, width + 12, 17, "#6b3f25")
    front.rect(sx - 5, 2, width + 10, 15, "#f6e4bd")
    front.rect(sx - 5, 2, width + 10, 1, "#fff6df")
    front.rect(sx - 5, 16, width + 10, 1, "#dcc08c")
    for x, y in ((sx - 4, 3), (sx + width + 3, 3), (sx - 4, 15), (sx + width + 3, 15)):
        front[x, y] = "#a5683f"
    x = sx
    for ch in name:
        if ch != " ":
            front.art(x, sy, LETTERS[ch], {"1": "#2a1d2e"})
            x += len(LETTERS[ch][0]) + 1
        else:
            x += 4
    parts.append(("front", front.svg()))

    # Cat on the window sill
    fur = {"1": "#f0a04b", "2": "#c97a2e", "3": "#fff3dc", "4": "#2a1d2e", "5": "#f7b9b0"}
    cat = Layer()
    cat.art(29, 29, ["1..1.....", "1111.....", "141411...", "1155111..", ".3331121.", ".3311121.", ".3311111.", ".3311121.", ".3111111.",
                     ".1111121.", ".1111111.", ".33.1111.", ".33.111.."], fur)
    parts.append(("front", cat.svg()))
    for i, rows in enumerate((["11..", ".11.", "..1.", "..1.", ".11."], ["....", ".111", "...1", "...1", ".11."])):
        tail = Layer()
        tail.art(36, 37, rows, {"1": "#c97a2e"})
        parts.append(("front", tail.svg(f' class="{"ta" if i else "tb"}"')))
    blink = Layer()
    blink.rect(30, 31, 1, 1, "#c97a2e")
    blink.rect(32, 31, 1, 1, "#c97a2e")
    parts.append(("front", blink.svg(' class="bk"')))

    # Phones on the shelf show small app screens
    looks = [("#3f7fff", "#dfe9ff"), ("#ff8a5b", "#ffe7da"), ("#35c48b", "#dcf7ea"), ("#b07cff", "#efe3ff")]
    for i, x in enumerate((169, 179, 189, 199)):
        a, b = looks[i]
        for k in range(2):
            app = Layer()
            app.rect(x + 1, 32, 6, 11, b if k else a)
            if k:
                app.rect(x + 1, 32, 6, 3, a)
                app.rect(x + 2, 36, 4, 2, a)
                app.rect(x + 2, 39, 4, 1, a)
                app.rect(x + 2, 41, 3, 1, a)
            else:
                app.rect(x + 3, 35, 2, 2, b)
                app.rect(x + 2, 39, 4, 1, b)
            parts.append(("front", app.svg(f' class="ap{k}" style="animation-delay:{-i * 1.7:.1f}s"')))
    for k, color in enumerate(("#3ddc84", "#54c5f8")):
        app = Layer()
        app.rect(132, 42, 5, 7, "#eaf7ff" if k else "#12281d")
        app.rect(132, 42, 5, 2, color)
        app.rect(133, 45, 3, 1, color)
        app.rect(133, 47, 2, 1, color)
        parts.append(("front", app.svg(f' class="ap{k}"')))
    # Steam from the tea and the computer light
    for k in range(2):
        steam = Layer()
        for j, dx in enumerate((0, 1, 1, 0) if k else (1, 0, 0, 1)):
            steam[125 + dx, 43 + j] = "#ffffff66"
            if j < 3:
                steam[127 + (1 - dx), 43 + j] = "#ffffff40"
        parts.append(("front", steam.svg(f' class="ap{k} fast"')))
    light = Layer()
    light.rect(85, 67, 1, 1, "#3ddc84")
    parts.append(("front", light.svg(' class="bl"')))
    # Clock hands
    parts.append(("front", '<path fill="#3a2a33" d="M189 7h3v1h-3z"/><path class="mn" fill="#d2553f" d="M189 4h1v4h-1z"/>'))
    return c, room, parts


def lamp_light(night):
    """Warm light in flat steps, the way old games did it."""
    if not night:
        return '<path fill="#ffffff" opacity=".16" d="M10 45h46l26 33h-58z"/>'
    steps = "".join(f'<path fill="#ffc861" opacity="{o}" d="M{74 - a} 39h{2 * a}l{b} 13h-{2 * (a + b)}z"/>' for a, b, o in ((5, 12, .10), (4, 8, .12), (3, 5, .12)))
    glow = "".join(f'<path fill="{f}" opacity="{o}" d="M{x} {y}h{w}v{h}h-{w}z"/>' for x, y, w, h, f, o in (
        (72, 19, 78, 33, "#54c5f8", .05), (75, 21, 72, 31, "#54c5f8", .06), (164, 30, 50, 15, "#9db8ff", .05)))
    return steps + glow


def screen():
    out, y = [], 0
    for i, line in enumerate(SCREEN):
        color = "#9fb3bd" if line[0] == "+" else "#e8f5ee"
        mark = f'<tspan fill="#3ddc84">{line[0] if line[0] == "$" else "✓"}</tspan>'
        out.append(f'<text class="ln" style="animation-delay:{0.6 + i * 0.7:.1f}s" x="332" y="{113 + i * 13.6:.1f}" fill="{color}">{mark}{line[1:]}</text>')
    return "".join(out)


def save(night, phone):
    _, room, parts = draw(night)
    font = base64.b64encode((ASSETS / "mono-500.woff2").read_bytes()).decode()
    by = collections.defaultdict(list)
    for where, svg in parts:
        by[where].append(svg)
    x, w = (100, 560) if phone else (0, W * U)
    css = (
        f'@font-face{{font-family:J;src:url(data:font/woff2;base64,{font}) format("woff2")}}'
        "text{font:500 11px J,ui-monospace,Menlo,Consolas,monospace;white-space:pre}.px{shape-rendering:crispEdges}"
        ".bk,.ap0,.tb{opacity:0}"
        "@media (prefers-reduced-motion:no-preference){"
        ".tw{animation:tw 3.3s steps(1) infinite}.cl{animation:cl 40s steps(20) infinite alternate}"
        ".ap0{animation:a0 7s steps(1) infinite}.ap1{animation:a1 7s steps(1) infinite}.fast{animation-duration:1.4s}"
        ".ta{animation:a1 2.4s steps(1) infinite}.tb{animation:a0 2.4s steps(1) infinite}"
        ".bk{animation:bk 5s steps(1) infinite}.bl{animation:bl 1.6s steps(1) infinite}"
        ".ln{animation:ln 13s steps(1) infinite both}"
        ".mn{transform-origin:189.5px 7.5px;animation:sp 60s steps(4) infinite}}"
        "@keyframes tw{50%{opacity:.25}}@keyframes cl{to{transform:translateX(16px)}}"
        "@keyframes a0{0%{opacity:1}50%,100%{opacity:0}}@keyframes a1{0%{opacity:0}50%,100%{opacity:1}}"
        "@keyframes bk{0%{opacity:0}94%{opacity:1}97%,100%{opacity:0}}@keyframes bl{50%{opacity:.2}}"
        "@keyframes ln{0%{opacity:0}1%{opacity:1}72%,100%{opacity:0}}@keyframes sp{to{transform:rotate(1turn)}}"
    )
    label = "Pixel art of a developer's room with a sign that says Hammad Ali, a monitor running Flutter builds and four test phones on a shelf."
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x} 0 {w} {H * U + 6}" width="{w}" height="{H * U + 6}" role="img" aria-label="{label}">'
        f'<style>{css}</style><clipPath id="r"><rect x="{x}" width="{w}" height="{H * U}" rx="14"/></clipPath><g clip-path="url(#r)">'
        f'<g class="px" transform="scale({U})">{room.svg()}{"".join(by["back"])}{"".join(by["mid"])}{lamp_light(night)}{"".join(by["front"])}</g>'
        f"{screen()}</g></svg>\n"
    )
    name = f"room-{'dark' if night else 'light'}{'-phone' if phone else ''}.svg"
    (ASSETS / name).write_text(svg)


if __name__ == "__main__":
    for is_night in (True, False):
        for is_phone in (False, True):
            save(is_night, is_phone)
