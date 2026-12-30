"""Draws the cards under the room: about, stats, experience, apps, stack and the year in code.

    python scripts/cards.py            stats and year (they use GitHub data)
    python scripts/cards.py --all      every card
    python scripts/cards.py data.json  the same, from a local file

Uses only the Python standard library. Cards come in dark and light. The ones
with a lot of text also come in a phone size.
"""
import base64
import collections
import datetime as dt
import html
import json
import pathlib
import sys

from profile_data import load
from room import Layer

ASSETS = pathlib.Path(__file__).resolve().parent.parent / "assets"

# Text you may want to change.
NAME = "Hammad Ali"
ROLE = "Mobile and product engineer, co-founder of Devupix"
ABOUT = (
    "I design, build and ship iOS and Android apps, from the first idea to the store release. "
    "I take care of the parts that have to be right: payments that never charge twice, "
    "bookings that never collide, and data that survives a bad connection."
)
PLACE = "Islamabad, Pakistan"
CLIENTS = "Clients in the US, Germany, UK and Portugal"
NUMBERS = [("30+", "apps shipped"), ("80+", "clients"), ("127K+", "store downloads")]
EXPERIENCE = [
    ("2026 to now", "Devupix", "Co-founder and lead mobile engineer"),
    ("2025 to 2026", "MOTIV MOUSE LLC", "Lead mobile engineer for Agent Polar"),
    ("2024 to 2025", "CodedHarmony", "Flutter developer, full-time"),
    ("2023 to now", "Fiverr and Upwork", "Freelance software engineer"),
    ("2020 to 2024", "Air University", "Bachelor's in Computer Science"),
]
# Every tool from the portfolio: (logo, name). "/" starts a second line.
# A logo is a key in assets/logos.json (official logos) or in ICONS (pixel art).
STACK = [
    ("Mobile", [
        ("flutter", "Flutter"), ("dart", "Dart"), ("riverpod", "Riverpod"), ("bloc", "BLoC"), ("provider", "Provider"),
        ("getx", "GetX"), ("layers", "Clean arch/and MVVM"), ("react", "React/Native"), ("swift", "Swift"),
    ]),
    ("Backend/and data", [
        ("firebase", "Firebase"), ("supabase", "Supabase"), ("nodedotjs", "Node.js"), ("fastapi", "FastAPI"), ("postgresql", "PostgreSQL"),
        ("mongodb", "MongoDB"), ("graphql", "REST and/GraphQL"), ("sqlite", "SQLite"), ("hive", "Hive"),
    ]),
    ("Payments/and release", [
        ("stripe", "Stripe"), ("revenuecat", "RevenueCat"), ("coin", "In-app/purchases"), ("appstore", "App Store/Connect"),
        ("googleplay", "Google Play/Console"), ("codemagic", "Codemagic"), ("githubactions", "GitHub/Actions"), ("git", "Git and/GitHub"),
        ("bug", "Crashlytics/DevTools"),
    ]),
    ("AI and ML", [
        ("python", "Python"), ("tensorflow", "TensorFlow/Lite"), ("spark", "OpenAI API"), ("langchain", "LangChain"),
        ("search", "RAG/systems"), ("modelcontextprotocol", "MCP/servers"),
    ]),
    ("Web and/tools", [
        ("typescript", "TypeScript"), ("react", "React"), ("nextdotjs", "Next.js"), ("tailwindcss", "Tailwind/CSS"),
        ("posthog", "PostHog"), ("resend", "Resend"), ("cloudflare", "Cloudflare"), ("figma", "Figma"),
        ("postman", "Postman"), ("jira", "Jira"), ("androidstudio", "Android/Studio"), ("cplusplus", "C and C++"),
    ]),
]
ICONS = {
    "riverpod": ["............", "..1111......", ".11..11.....", ".1....1.....", ".11..11222..", "..1111...2..", ".........2..", "......3333..", ".....33..33.", ".....3....3.", ".....33..33.", "......3333.."],
    "bloc": ["............", "....2222....", "...233332...", "...233332...", "...233332...", "....2222....", ".1111..1111.", "133331133331", "133331133331", "133331133331", ".1111..1111.", "............"],
    "provider": ["............", "....1111....", "....1331....", "....1111....", ".....22.....", ".....22.....", "..22222222..", "..2..22..2..", ".111.11.111.", ".131.33.131.", ".111.11.111.", "............"],
    "layers": [".....11.....", "...111111...", ".1111111111.", "...111111...", ".2...11...2.", ".222....222.", "...222222...", ".3...22...3.", ".333....333.", "...333333...", ".....33.....", "............"],
    "coin": ["....1111....", "..11222211..", ".1222112221.", ".1221111221.", "122112221221", "122111122221", "122221111221", "122122211221", ".1221111221.", ".1222112221.", "..11222211..", "....1111...."],
    "bug": ["..1......1..", "...1....1...", "....2222....", "...222222...", "1.22322322.1", ".1222222221.", "..22322322..", "112222222211", "..22322322..", ".1222222221.", "1..222222..1", "....2222...."],
    "spark": ["....1.......", "....1.......", "...111......", ".1111111..2.", "...111....2.", "....1...2222", "....1.....2.", ".......3..2.", ".......3....", ".....33333..", ".......3....", ".......3...."],
    "search": ["111111111...", "122222221...", "121112221...", "12222.3333..", "121123....3.", "122223....3.", "121123....3.", "122223....3.", "1222223333..", "11111111.33.", "..........33", "...........3"],
}
ICON_COLORS = {
    "riverpod": ("#54c5f8", "#8b96a5", "#5b8cff"), "bloc": ("#54c5f8", "#3ddc84", "#2b789f"), "provider": ("#ff8a5b", "#8b96a5", "#ffd27a"),
    "layers": ("#3ddc84", "#54c5f8", "#b07cff"), "coin": ("#d9971f", "#ffd27a", "#d9971f"), "bug": ("#8b96a5", "#ff6b57", "#5a1c18"),
    "spark": ("#ffd27a", "#54c5f8", "#b07cff"), "search": ("#8b96a5", "#f6e4bd", "#3ddc84"),
}
APPS = [
    ("agent-polar", "Agent Polar", "Learn cybersecurity, Python and AI with missions, XP and leaderboards.", "4.9 on the App Store"),
    ("atuspa", "ATuSpa", "Wellness marketplace in Tenerife. Two people can never book the same time slot.", ""),
    ("curenatural", "CureNatural", "Personal Ayurveda plans for food, herbs and exercise, with an AI recipe generator.", ""),
    ("prayer-wall", "Prayer Wall", "A prayer community for Hope Rises. Flutter and Supabase, with a Next.js dashboard.", ""),
    ("lookup", "LookUp", "Locks your apps until you do something real, like a short walk or a photo of the sky.", ""),
    ("food-journal", "Food Journal", "Log a meal with text, a photo or your voice. AI counts the calories and explains how.", ""),
]
STORES = {"lookup": "iPhone", "food-journal": "Android"}
BUTTONS = [("portfolio", "Portfolio"), ("linkedin", "LinkedIn"), ("fiverr", "Hire me on Fiverr"), ("email", "Email me")]

THEMES = {
    "dark": dict(card="#12171f", slot="#1a212c", line="#252d39", ink="#f3f1ea", soft="#aab4c0", dim="#8b96a5", green="#3ddc84",
                 year=["#1d2430", "#12492f", "#1a7a49", "#2bb56a", "#7df0ae"]),
    "light": dict(card="#fbf8f1", slot="#ffffff", line="#e4dac6", ink="#2a1d2e", soft="#54505c", dim="#6d6875", green="#137a45",
                  year=["#e6decd", "#b7e3c6", "#6fc793", "#2b9d60", "#0f5f37"]),
}
FONTS = {"Z": ("jersey-400", 400), "I": ("inter-400", 400), "B": ("inter-700", 700), "M": ("mono-500", 500)}
WIDTH = {"I": 0.505, "M": 0.6}


def text(x, y, size, fill, body, font="I", extra=""):
    return f'<text class="{font}" x="{x:.5g}" y="{y:.5g}" font-size="{size}" fill="{fill}"{extra}>{html.escape(body)}</text>'


def wrap(body, room, size, font="I"):
    lines, line = [], ""
    for word in body.split():
        if len(f"{line} {word}") * size * WIDTH[font] > room and line:
            lines.append(line)
            line = word
        else:
            line = f"{line} {word}".strip()
    return lines + [line]


def panel(c, width, height, x=0, y=0):
    return f'<rect x="{x + 1}" y="{y + 1}" width="{width - 2}" height="{height - 2}" rx="13" fill="{c["card"]}" stroke="{c["line"]}" stroke-width="2"/>'


def title(c, x, y, body, size=26):
    """A green pixel arrow and a word, like a prompt."""
    arrow = "".join(f"M{x + dx * 3} {y - 15 + i * 3}h3v3h-3z" for i, dx in enumerate((0, 1, 2, 1, 0)))
    return f'<path fill="{c["green"]}" d="{arrow}"/>' + text(x + 18, y, size, c["green"], body.upper(), "Z", ' letter-spacing=".6"')


def save(name, width, height, label, body, css="", gap=0):
    """gap is empty room under the card."""
    joined = "".join(body)
    used = [k for k in FONTS if f'class="{k}' in joined]
    faces = "".join(
        f'@font-face{{font-family:{k};src:url(data:font/woff2;base64,{base64.b64encode((ASSETS / f"{FONTS[k][0]}.woff2").read_bytes()).decode()}) format("woff2")}}'
        f'.{k}{{font-family:{k},{"ui-monospace,Menlo,monospace" if k in "MZ" else "system-ui,sans-serif"}}}' for k in used
    )
    (ASSETS / f"{name}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height + gap}" width="{width}" height="{height + gap}" role="img" aria-label="{html.escape(label)}">'
        f"<style>{faces}text{{white-space:pre}}{css}</style>{joined}</svg>\n"
    )


def about(data, mode, phone):
    c = THEMES[mode]
    width = 420 if phone else 880
    size, room = (16, 372) if phone else (18, 822)
    body, y = [title(c, 24, 44, "About"), text(24, 82, 30, c["ink"], NAME, "B")], 110
    for i, line in enumerate(wrap(ROLE, room, 16 if phone else 18)):
        y += 22 if i else 0
        body.append(text(24, y, 16 if phone else 18, c["ink"], line))
    y += 36
    for i, line in enumerate(wrap(ABOUT, room, size)):
        y += size + 9 if i else 0
        body.append(text(24, y, size, c["soft"], line))
    y += 36
    for i, line in enumerate((PLACE, CLIENTS) if phone else (f"{PLACE}    {CLIENTS}",)):
        y += 20 if i else 0
        body.append(text(24, y, 13 if phone else 14.5, c["dim"], line, "M"))
    height = y + 24
    save(card("about", mode, phone), width, height, f"{NAME}. {ROLE}. {ABOUT} {PLACE}. {CLIENTS}.", [panel(c, width, height)] + body, gap=6)


def longest_streak(days):
    best = run = 0
    for _, count in days:
        run = run + 1 if count else 0
        best = max(best, run)
    return best


def stats(data, mode, phone):
    c = THEMES[mode]
    items = NUMBERS + [(f"{longest_streak(data['days'])} days", "best GitHub streak")]
    width, height = (420, 192) if phone else (880, 116)
    body = [panel(c, width, height)]
    xs = (24, 220) if phone else (24, 236, 424, 664)
    for i, (number, name) in enumerate(items):
        x, y = (xs[i % 2], 62 + i // 2 * 80) if phone else (xs[i], 66)
        body.append(text(x, y, 54, c["ink"], number.upper(), "Z", ' letter-spacing="1"'))
        body.append(text(x, y + 24, 21, c["dim"], name.upper(), "Z", ' letter-spacing=".6"'))
    save(card("stats", mode, phone), width, height, ", ".join(f"{a} {b}" for a, b in items), body, gap=6)


def year(data, mode, phone):
    """The last year as a small city: one block for each day."""
    c, days = THEMES[mode], data["days"]
    width, height = (420, 326) if phone else (880, 340)
    offset = (dt.date.fromisoformat(days[0][0]).weekday() + 1) % 7
    peak = max(n for _, n in days) or 1
    k = 0.42 if phone else 0.73
    ax, ay, bx, by = 15 * k, 4.8 * k, -11.6 * k, 8.2 * k
    ox, oy = (62, 180) if phone else (290, 96)

    def shade(color, by_):
        rgb = [int(color[i:i + 2], 16) for i in (1, 3, 5)]
        return "#" + "".join(f"{int(v * by_):02x}" for v in rgb)

    cells = sorted((sum(divmod(i + offset, 7)), *divmod(i + offset, 7), n) for i, (_, n) in enumerate(days))
    faces = []
    for _, w, d, n in cells:
        x, y = ox + w * ax + d * bx, oy + w * ay + d * by
        h = (3 if not n else 6 + 100 * (n / peak) ** 0.75) * k
        color = c["year"][0 if not n else 1 if n < 10 else 2 if n < 25 else 3 if n < 50 else 4]
        g = 0.86
        a, b = (x, y - h), (x + ax * g, y + ay * g - h)
        e, f = (x + (ax + bx) * g, y + (ay + by) * g - h), (x + bx * g, y + by * g - h)
        low = lambda p: (p[0], p[1] + h)
        for points, tone in (((f, e, low(e), low(f)), 0.72), ((e, b, low(b), low(e)), 0.55), ((a, b, e, f), 1)):
            faces.append(f'<path fill="{shade(color, tone)}" d="M' + "L".join(f"{p:.1f} {q:.1f}" for p, q in points) + 'z"/>')
    total = f"{sum(n for _, n in days):,}"
    active = sum(1 for _, n in days if n)
    body = [panel(c, width, height), title(c, 24, 44, "My year in code"), "".join(faces)]
    if phone:
        body.append(text(24, 100, 54, c["ink"], total, "Z", ' letter-spacing="1"'))
        body.append(text(24, 124, 21, c["dim"], "CONTRIBUTIONS", "Z", ' letter-spacing=".6"'))
        body.append(text(220, 100, 54, c["ink"], str(active), "Z", ' letter-spacing="1"'))
        body.append(text(220, 124, 21, c["dim"], "ACTIVE DAYS", "Z", ' letter-spacing=".6"'))
    else:
        for i, (a, b) in enumerate(((total, "contributions"), (str(active), "active days"))):
            body.append(text(24, 196 + i * 84, 54, c["ink"], a, "Z", ' letter-spacing="1"'))
            body.append(text(24, 220 + i * 84, 21, c["dim"], b.upper(), "Z", ' letter-spacing=".6"'))
    save(card("year", mode, phone), width, height, f"My year in code: {total} contributions on {active} active days. Each block is one day.", body, gap=6)


def light(color):
    """Relative luminance, 0 for black and 1 for white."""
    parts = [int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    parts = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in parts]
    return 0.2126 * parts[0] + 0.7152 * parts[1] + 0.0722 * parts[2]


def readable(color, ground, ink):
    """Keeps a brand color, but moves it until it is easy to see on the slot."""
    if max(int(color[i:i + 2], 16) for i in (1, 3, 5)) < 80:
        return ink
    toward = 255 if light(ground) < 0.5 else 0
    for _ in range(40):
        a, b = sorted((light(color), light(ground)))
        if (b + 0.05) / (a + 0.05) >= (3.6 if toward else 2.4):
            break
        color = "#" + "".join(f"{round(int(color[i:i + 2], 16) * 0.95 + toward * 0.05):02x}" for i in (1, 3, 5))
    return color


def stack(data, mode, phone):
    """Every tool in its own slot, like an inventory in a game."""
    c = THEMES[mode]
    logos = json.loads((ASSETS / "logos.json").read_text())
    width = 420 if phone else 880
    left, tall = (24, 92) if phone else (138, 98)
    slot, edge = (c["slot"], c["line"])
    body, spots, y = [title(c, 24, 44, "Stack")], [], 78 if phone else 72
    total = f"{sum(len(tools) for _, tools in STACK)} tools"
    body.append(text(width - 24, 43, 21, c["dim"], total.upper(), "Z", ' text-anchor="end" letter-spacing=".6"'))
    for group, tools in STACK:
        columns = 3 if phone else 6 if len(tools) == 12 else 9
        pitch = 124 if phone else 720 / columns
        if phone:
            body.append(text(24, y + 12, 25, c["ink"], group.replace("/", " "), "Z", ' letter-spacing=".5"'))
            y += 28
        else:
            for i, line in enumerate(group.split("/")):
                body.append(text(24, y + (24 if "/" in group else 34) + i * 22, 25, c["ink"], line, "Z", ' letter-spacing=".5"'))
        for i, (logo, name) in enumerate(tools):
            middle = left + (i % columns) * pitch + pitch / 2
            x, v = middle - 26, y + i // columns * tall
            spots.append((x, v))
            shape = "M4 0h44v4h4v44h-4v4h-44v-4h-4v-44h4z"
            body.append(f'<g transform="translate({x:g} {v:g})"><path fill="{edge}" d="{shape}"/><path fill="{slot}" d="M4 2h44v2h2v44h-2v2h-44v-2h-2v-44h2z"/>')
            if logo in logos:
                fill = readable(logos[logo]["hex"].lower(), slot, c["ink"])
                body.append(f'<path fill="{fill}" transform="translate(12 12) scale(1.1667)" d="{logos[logo]["d"]}"/></g>')
            else:
                art = Layer()
                shades = [readable(k, slot, c["ink"]) if logo != "coin" else k for k in ICON_COLORS[logo]]
                art.art(0, 0, ICONS[logo], dict(zip("123", shades)))
                body.append(f'<g transform="translate(11 11) scale(2.5)" shape-rendering="crispEdges">{art.svg()}</g></g>')
            for k, line in enumerate(name.split("/")):
                body.append(text(middle, v + 67 + k * 14, 12.5, c["soft"], line, "I", ' text-anchor="middle"'))
        y += -(-len(tools) // columns) * tall + (10 if phone else 0)
    # A cursor visits the slots one by one
    x0, y0 = spots[0]
    stops = "".join(f"{i * 100 / len(spots):.2f}%{{transform:translate({x - x0:g}px,{v - y0:g}px)}}" for i, (x, v) in enumerate(spots))
    corner = "M-4-4h14v4h-10v10h-4zM42-4h14v14h-4v-10h-10zM-4 42h4v10h10v4h-14zM52 42h4v14h-14v-4h10z"
    body.append(f'<g transform="translate({x0:g} {y0:g})"><path class="cur" fill="{c["green"]}" d="{corner}"/></g>')
    css = (f".cur{{opacity:0}}@media (prefers-reduced-motion:no-preference){{.cur{{opacity:1;animation:cur {len(spots) * 0.7:.1f}s steps(1) infinite}}}}"
           f"@keyframes cur{{{stops}}}")
    height = round(y + (2 if phone else 4))
    label = "Stack. " + ". ".join(f"{g.replace('/', ' ')}: " + ", ".join(n.replace("/", " ") for _, n in tools) for g, tools in STACK)
    save(card("stack", mode, phone), width, height, label, [panel(c, width, height)] + body, css, gap=6)


def experience(data, mode, phone):
    """A commit line: the newest job first."""
    c = THEMES[mode]
    width, step, y = (420, 62, 88) if phone else (880, 38, 88)
    body = [title(c, 24, 44, "Experience")]
    last = y + step * (len(EXPERIENCE) - 1)
    body.append(f'<path fill="{c["line"]}" d="M29 {y - 6}h3v{last - y}h-3z"/>')
    for i, (when, place, job) in enumerate(EXPERIENCE):
        v = y + i * step
        now = when.endswith("now")
        body.append(f'<path fill="{c["green"] if now else c["dim"]}" d="M24 {v - 13}h13v13h-13z"/>')
        if not now:
            body.append(f'<path fill="{c["card"]}" d="M27 {v - 10}h7v7h-7z"/>')
        if phone:
            body.append(text(52, v, 25, c["ink"], place, "Z", ' letter-spacing=".5"'))
            body.append(text(396, v - 1, 12.5, c["dim"], when, "M", ' text-anchor="end"'))
            body.append(text(52, v + 22, 15, c["soft"], job))
        else:
            body.append(text(52, v, 14, c["dim"], when, "M"))
            body.append(text(184, v, 25, c["ink"], place, "Z", ' letter-spacing=".5"'))
            body.append(text(396, v, 17, c["soft"], job))
    height = last + (44 if phone else 28)
    label = "Experience. " + ". ".join(f"{a}: {c_}, {b}" for a, b, c_ in EXPERIENCE)
    save(card("experience", mode, phone), width, height, label, [panel(c, width, height)] + body, gap=6)


def heading(data, mode, phone):
    save(card("apps", mode, phone), 420 if phone else 880, 50, "Apps in the stores", [title(THEMES[mode], 4, 34, "Apps in the stores", 30)])


def apps(data, mode, phone):
    if phone:
        return
    c, width, height = THEMES[mode], 416, 446
    star = "M7 0h2v3h2v2h5v2h-2v2h-2v2h1v4h-2v-1h-2v-2h-2v2h-2v1h-2v-4h1v-2h-2v-2h-2v-2h5v-2h2z"
    for key, name, about_app, rating in APPS:
        cover = base64.b64encode((ASSETS / f"{key}.webp").read_bytes()).decode()
        body = [panel(c, width, height), f'<clipPath id="c"><rect x="10" y="10" width="{width - 20}" height="297" rx="7"/></clipPath>'
                f'<image href="data:image/webp;base64,{cover}" x="10" y="10" width="{width - 20}" height="297" clip-path="url(#c)"/>']
        body.append(text(20, 341, 32, c["ink"], name, "Z", ' letter-spacing=".5"'))
        lines = wrap(about_app, 376, 15)
        assert len(lines) <= 2, f"{name}: the text needs {len(lines)} lines, two fit"
        body += [text(20, 366 + i * 22, 15, c["soft"], line) for i, line in enumerate(lines)]
        x = 20
        if rating:
            body.append(f'<path fill="{c["green"]}" transform="translate(20 412)" d="{star}"/>')
            x = 42
        where = rating or STORES.get(key, "iPhone and Android")
        body.append(text(x, 427, 21, c["green"], where.upper(), "Z", ' letter-spacing=".5"'))
        if rating:
            body.append(text(width - 20, 427, 21, c["dim"], "IPHONE AND ANDROID", "Z", ' text-anchor="end" letter-spacing=".5"'))
        save(card(f"app-{key}", mode, False), width, height, f"{name}. {about_app} {where}", body, gap=2)


def buttons(data, mode, phone):
    if phone:
        return
    c = THEMES[mode]
    for key, name in BUTTONS:
        main = key == "fiverr"
        fill, ink = (c["green"], "#0c1a12" if mode == "dark" else "#ffffff") if main else (c["card"], c["ink"])
        edge = c["green"] if main else c["line"]
        notch = "M4 0h196v4h4v36h-4v4h-196v-4h-4v-36h4z"
        body = [f'<path fill="{edge}" d="{notch}"/>', f'<path fill="{fill}" transform="translate(2 2) scale(.98 .91)" d="{notch}"/>',
                text(102, 30, 25, ink, name, "Z", ' text-anchor="middle" letter-spacing=".6"')]
        save(card(f"link-{key}", mode, False), 204, 44, name, body, gap=4)


def card(name, mode, phone):
    return f"{name}-{mode}{'-phone' if phone else ''}"


if __name__ == "__main__":
    found = load()
    chosen = [stats, year] + ([about, experience, stack, heading, apps, buttons] if "--all" in sys.argv else [])
    for draw_card in chosen:
        for theme in THEMES:
            for small in (False, True):
                draw_card(found, theme, small)
