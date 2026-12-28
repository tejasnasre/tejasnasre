"""Builds the animated SVGs for the profile README. Standard library only.

  build.py render   draw every SVG from data/stats.json
  build.py stats    refresh data/stats.json from the GitHub API
"""
import json, re, subprocess, sys
from collections import deque
from datetime import date, timedelta
from html import escape
from pathlib import Path

USER = "tejasnasre"
ROOT = Path(__file__).resolve().parent.parent
ASSETS, DATA = ROOT / "assets", ROOT / "data"
FONT = "ui-monospace,SFMono-Regular,Menlo,Consolas,'Liberation Mono',monospace"
THEMES = {
    "dark": dict(bg="#161b22", bar="#262c36", fg="#dde1ea", dim="#8b95a7", line="#444c59",
                 red="#ff4b55", amb="#ffb454", blu="#6cc4ff", grn="#a5d86a"),
    "light": dict(bg="#f7f8fa", bar="#e7eaf0", fg="#1f2533", dim="#5f697c", line="#b9c0cd",
                  red="#d3202f", amb="#9a5200", blu="#0b62b8", grn="#2f7a2c"),
}

# ---------- your details ----------
INFO = [
    ("role", "Software Engineer & Community Organiser"),
    ("now", "Mobile Engineer @ Blosical"),
    ("based", "Nagpur, India"),
    ("uptime", None),
    None,
    ("stack.mobile", "React Native, Expo"),
    ("stack.web", "Next.js, React, TypeScript"),
    ("stack.backend", "Bun, Node.js, Supabase, Redis"),
    None,
    ("true.love", "Bun. sorry, Node."),
    ("bugs", "you mean surprise features?"),
    ("sleep", "undefined is not a function"),
    ("git.blame", "says it's me. git is lying."),
    ("app.review", "rejected by Apple, not by my mom"),
    None,
    ("portfolio", "tejasnasre.is-a.dev"),
]
PHRASES = ["sudo rm -rf my-weekend", "scroll down, snake is hungry", "git push --force && run"]


# ---------- svg helpers ----------
def text(x, y, s, color, fs, cw):
    """Text pinned to a character grid, so any fallback font lines up."""
    return "".join(
        f'<text x="{x + m.start() * cw:.1f}" y="{y:.1f}" fill="{color}" font-size="{fs}" '
        f'textLength="{len(m.group()) * cw:.1f}" lengthAdjust="spacingAndGlyphs">{escape(m.group())}</text>'
        for m in re.finditer(r"\S+", s))


def show(delay, body):
    return f'<g class="show" style="animation-delay:{delay:.2f}s">{body}</g>'


def window(t, w, h, bar, title, desc, css, body):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-labelledby="t d" font-family="{FONT}">
<title id="t">{escape(title)}</title><desc id="d">{escape(desc)}</desc>
<style>.show{{animation:show .35s ease-out both}}@keyframes show{{from{{opacity:0}}to{{opacity:1}}}}
{css}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>
<clipPath id="win"><rect width="{w}" height="{h}" rx="12"/></clipPath>
<g clip-path="url(#win)"><rect width="{w}" height="{h}" fill="{t['bg']}"/><rect width="{w}" height="36" fill="{t['bar']}"/>
<circle cx="22" cy="18" r="6" fill="{t['red']}"/><circle cx="42" cy="18" r="6" fill="{t['amb']}"/><circle cx="62" cy="18" r="6" fill="{t['grn']}"/>
<text x="{w / 2}" y="23" text-anchor="middle" fill="{t['dim']}" font-size="13">{escape(bar)}</text>
{body}</g>
<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="11" fill="none" stroke="{t['line']}" stroke-width="2"/></svg>
'''


# ---------- hero ----------
GLYPHS = {
    "T": "11111 00100 00100 00100 00100 00100 00100", "E": "11111 10000 10000 11110 10000 10000 11111",
    "J": "00111 00010 00010 00010 00010 10010 01100", "A": "01110 10001 10001 11111 10001 10001 10001",
    "S": "01111 10000 10000 01110 00001 00001 11110", "N": "10001 11001 10101 10011 10001 10001 10001",
    "R": "11110 10001 10001 11110 10100 10010 10001"}


def uptime(created):
    a, b = date.fromisoformat(created), date.today()
    months = (b.year - a.year) * 12 + b.month - a.month - (b.day < a.day)
    return f"{months // 12} years, {months % 12} months on GitHub"


def hero(t, stats, dark):
    W, H, fs, cw = 980, 566, 14.2, 8.5
    ix, cols = 440, 60
    css = '''
.wipe{transform-box:fill-box;transform-origin:100% 50%;transform:scaleX(0);animation:wipe both}
@keyframes wipe{from{transform:scaleX(1)}to{transform:scaleX(0)}}
.px{animation:px .3s ease-out both}@keyframes px{from{opacity:0;transform:translateY(-10px)}to{opacity:1;transform:none}}
.scan{opacity:0;animation:scan 7s linear 3s infinite}
@keyframes scan{0%{opacity:.16;transform:none}45%{opacity:.16}50%,100%{opacity:0;transform:translateY(430px)}}
.ph{opacity:0;animation:ph 15s steps(1) infinite}.ph0{opacity:1}@keyframes ph{0%{opacity:1}33.33%{opacity:0}}
.type{transform-box:fill-box;transform-origin:100% 50%;transform:scaleX(0);animation:type 15s infinite}
@keyframes type{0%{transform:scaleX(1);animation-timing-function:steps(28)}12%,100%{transform:scaleX(0)}}
.blink{animation:blink 1.1s steps(1) infinite}@keyframes blink{50%{opacity:0}}
'''
    cmd = "./tejas.sh"
    b = text(28, 66, "~ $", t["grn"], fs, cw) + text(28 + 4 * cw, 66, cmd, t["fg"], fs, cw)
    b += (f'<rect class="wipe" x="{27 + 4 * cw}" y="52" width="{len(cmd) * cw + 3}" height="20" fill="{t["bg"]}" '
          f'style="animation-delay:.3s;animation-duration:.7s;animation-timing-function:steps({len(cmd)})"/>')

    # portrait: red dots behind, brightness ramp in front (inverted for light mode)
    pcw, lh, top = 4.36, 9.2, 94
    ramp = "  .:-=+*%@" if dark else "@%#*+=:.  "
    for i, row in enumerate((ROOT / "scripts/portrait.txt").read_text().split()):
        out = ""
        for color, chars in ((t["red"], "".join(":" if c == "." else " " for c in row)),
                             (t["fg"], "".join(" " if c == "." else ramp[int(c)] for c in row))):
            if chars.strip():
                out += (f'<text x="28" y="{top + i * lh:.1f}" fill="{color}" font-size="7.6" textLength="{len(row) * pcw:.1f}" '
                        f'lengthAdjust="spacingAndGlyphs">{chars.replace(" ", chr(160))}</text>')
        b += show(1.1 + i * .025, out)
    b += f'<rect class="scan" x="28" y="{top - 24}" width="384" height="14" fill="{t["red"]}"/>'

    cell, x = 8.2, ix
    for i, ch in enumerate("TEJAS NASRE"):
        if ch == " ":
            x += cell * 3
            continue
        g = GLYPHS[ch].split()
        for c in range(5):
            r = "".join(f'<rect x="{x + c * cell:.1f}" y="{86 + k * cell:.1f}" width="6.8" height="6.8"/>' for k in range(7) if g[k][c] == "1")
            b += f'<g class="px" fill="{t["red"] if i < 5 else t["fg"]}" style="animation-delay:{1.2 + (i * 6 + c) * .018:.2f}s">{r}</g>'
        x += cell * 6

    y, d = 174, 2.3
    def pair(col, width, k, v, color="fg"):
        dots = "." * (width - len(k) - len(v) - 2)
        px = ix + col * cw
        return (text(px, y, k, t["amb"], fs, cw) + text(px + (len(k) + 1) * cw, y, dots, t["line"], fs, cw)
                + text(px + (width - len(v)) * cw, y, v, t[color], fs, cw))
    for row in INFO:
        if row is None:
            y += 9
            continue
        k, v = row
        b += show(d, pair(0, cols, k, v or uptime(stats["created"])))
        y, d = y + 20, d + .09
    y += 10
    b += show(d, text(ix, y, "github, last 12 months", t["dim"], fs, cw)
              + f'<line x1="{ix + 23 * cw}" x2="{ix + cols * cw}" y1="{y - 5}" y2="{y - 5}" stroke="{t["line"]}"/>')
    n = lambda k: f"{stats[k]:,}"
    for left, right in ((("contributions", n("contributions"), "grn"), ("commits", n("commits"), "grn")),
                        (("public repos", n("repos"), "blu"), ("followers", n("followers"), "blu"))):
        y, d = y + 20, d + .09
        b += show(d, pair(0, 29, *left) + pair(31, 29, *right))

    y = 544
    b += text(28, y, "~ $", t["grn"], fs, cw)
    for i, p in enumerate(PHRASES):
        s = f'style="animation-delay:{i * 5}s"'
        b += (f'<g class="ph ph{i}" {s}>' + text(28 + 4 * cw, y, p, t["fg"], fs, cw)
              + f'<rect class="blink" x="{28 + (5 + len(p)) * cw:.1f}" y="{y - 14}" width="8" height="18" fill="{t["red"]}"/>'
              + f'<rect class="type" {s} x="{27 + 4 * cw}" y="{y - 15}" width="{(len(p) + 3) * cw:.1f}" height="21" fill="{t["bg"]}"/></g>')
    return window(t, W, H, "tejas@nagpur: ~", "Tejas Nasre, Software Engineer and Community Organiser",
                  "Animated terminal with an ASCII portrait, role, stack and live GitHub stats.", css, b)


# ---------- snake ----------
COLS, ROWS, BODY = 53, 7, 14


def route(start, goals, body):
    """Shortest path from start to the nearest goal that avoids the snake's own body."""
    seen, queue = {start: None}, deque([start])
    while queue:
        cur = queue.popleft()
        if cur in goals and cur != start:
            path = []
            while cur != start:
                path.append(cur)
                cur = seen[cur]
            return path[::-1]
        for dc, dr in ((1, 0), (0, 1), (0, -1), (-1, 0)):
            nxt = (cur[0] + dc, cur[1] + dr)
            if 0 <= nxt[0] < COLS and 0 <= nxt[1] < ROWS and nxt not in seen and nxt not in body:
                seen[nxt] = cur
                queue.append(nxt)
    return None


def play_snake(food):
    """Return the head position at every step, plus the step each square is eaten."""
    path = [(c, 3) for c in range(-BODY - 1, 1)]
    eaten = {(0, 3): len(path) - 1} if (0, 3) in food else {}
    left = set(food) - set(eaten)
    while True:
        goals = left or {(COLS - 1, r) for r in range(ROWS)}
        if not left and path[-1] in goals:
            break
        # if it boxes itself in, it may cross its own tail
        leg = route(path[-1], goals, set(path[-BODY:-1])) or route(path[-1], goals, set())
        for cell in leg:
            path.append(cell)
            if cell in left:
                left.remove(cell)
                eaten[cell] = len(path) - 1
        if not left and path[-1][0] == COLS - 1:
            break
    return path + [(COLS + i, path[-1][1]) for i in range(BODY + 2)], eaten


def snake(t, stats, dark):
    W, H, fs, cw, size, gx, gy = 980, 262, 14.2, 8.5, 17, 40, 96
    levels = [t["bar"]] + (["#1d4a2a", "#2a7a3c", "#45ad54", "#7fdc7a"] if dark else ["#a9dfb0", "#62bd73", "#2f9148", "#17622d"])
    days = {(c, r): d for c, week in enumerate(stats["days"]) for r, d in week}
    food = {k: d for k, d in days.items() if d[0]}
    path, eaten = play_snake(food)
    last = len(path) - 1
    secs = last * .085
    pct = lambda step: f"{step / last * 100:.3f}%"

    # one keyframe per turn; every body segment replays the same route a little later
    turns = [i for i in range(len(path)) if i in (0, last) or
             (path[i][0] - path[i - 1][0], path[i][1] - path[i - 1][1]) != (path[i + 1][0] - path[i][0], path[i + 1][1] - path[i][1])]
    css = "@keyframes go{" + "".join(f"{pct(i)}{{transform:translate({path[i][0] * size}px,{path[i][1] * size}px)}}" for i in turns) + "}"
    css += f".s{{transform:translate(-400px,0);animation:go {secs:.2f}s linear infinite backwards}}.f{{animation:{secs:.2f}s steps(1) infinite}}"
    css += f".n{{opacity:0;animation:{secs:.2f}s steps(1) infinite}}.n0{{opacity:1}}"
    b = ""
    for (c, r), (count, level) in days.items():
        rect = f'x="{gx + c * size}" y="{gy + r * size}" width="13" height="13" rx="3"'
        b += f'<rect {rect} fill="{levels[0]}"/>'
        if count:
            name = f"e{c}_{r}"
            css += f"@keyframes {name}{{{pct(eaten[c, r])},99.9%{{opacity:0}}}}"
            b += f'<rect class="f" {rect} fill="{levels[level]}" style="animation-name:{name}"/>'
    for i in range(BODY - 1, -1, -1):
        grow = ""
        if i >= 5:  # starts short and grows as it eats
            at = sorted(eaten.values())[(i - 5) * len(eaten) // (BODY - 5)] if eaten else 0
            css += f"@keyframes g{i}{{0%{{opacity:0}}{pct(at)}{{opacity:1}}}}"
            grow = f' class="f" style="animation-name:g{i}"'
        inset = min(i * .22, 3)
        eyes = f'<circle cx="{gx + 9}" cy="{gy + 4}" r="1.7" fill="{t["bg"]}"/><circle cx="{gx + 9}" cy="{gy + 9}" r="1.7" fill="{t["bg"]}"/>' if i == 0 else ""
        b += (f'<g class="s" style="animation-delay:{i * .085:.3f}s"><rect{grow} x="{gx - 1 + inset:.1f}" y="{gy - 1 + inset:.1f}" '
              f'width="{15 - 2 * inset:.1f}" height="{15 - 2 * inset:.1f}" rx="4" fill="{t["red"]}"/>{eyes}</g>')

    b += text(28, 66, "~ $", t["grn"], fs, cw) + text(28 + 4 * cw, 66, "./snake --food=contributions", t["fg"], fs, cw)
    order, points, marks = sorted(eaten.items(), key=lambda e: e[1]), 0, [(0, 0)]
    for k, (cell, step) in enumerate(order, 1):
        points += food[cell][0]
        if k % max(1, len(order) // 40) == 0 or k == len(order):
            marks.append((step, points))
    b += text(W - 40 - 11 * cw, 66, "score", t["dim"], fs, cw)
    for i, (step, value) in enumerate(marks):
        end = f"{pct(marks[i + 1][0])}{{opacity:0}}" if i + 1 < len(marks) else ""
        css += f"@keyframes n{i}{{0%{{opacity:{int(i == 0)}}}{pct(step)}{{opacity:1}}{end}}}"
        v = f"{value:,}"
        b += f'<g class="n n{i}" style="animation-name:n{i}">' + text(W - 40 - len(v) * cw, 66, v, t["fg"], fs, cw) + "</g>"
    b += text(gx, 240, f"{points:,} contributions in the last year", t["dim"], fs, cw)
    return window(t, W, H, "snake", "Snake playing itself on my contribution graph",
                  f"A snake eats every day with contributions, {points:,} in total.", css, b)


# ---------- analytics ----------
def analytics(t, stats):
    W, H, fs, cw = 980, 336, 14.2, 8.5
    start = date.fromisoformat(stats["start"])
    days = sorted((start + timedelta(days=c * 7 + r), d[0]) for c, week in enumerate(stats["days"]) for r, d in week)
    months, weekdays, streak, longest = {}, [0] * 7, 0, 0
    for day, count in days:
        months[day.year, day.month] = months.get((day.year, day.month), 0) + count
        weekdays[day.weekday()] += count
        streak = streak + 1 if count else 0
        longest = max(longest, streak)
    best = max(days, key=lambda d: d[1])
    names = "Monday Tuesday Wednesday Thursday Friday Saturday Sunday".split()
    tiles = [(f"{longest} days", "longest streak"), (f"{sum(1 for d in days if d[1])} of {len(days)}", "active days"),
             (f"{best[1]} on {best[0]:%b} {best[0].day}", "best day"), (names[weekdays.index(max(weekdays))], "busiest weekday")]
    css = '''
.col{transform-box:fill-box;transform-origin:50% 100%;animation:col .7s cubic-bezier(.2,.8,.2,1) both}@keyframes col{from{transform:scaleY(0)}to{transform:none}}
.row{transform-box:fill-box;transform-origin:0 50%;animation:row .7s cubic-bezier(.2,.8,.2,1) both}@keyframes row{from{transform:scaleX(0)}to{transform:none}}
'''
    b = text(28, 66, "~ $", t["grn"], fs, cw) + text(28 + 4 * cw, 66, "./analytics --no-cookies", t["fg"], fs, cw)
    for i, (value, label) in enumerate(tiles):
        b += show(.2 + i * .12, text(28 + i * 236, 108, value, t["fg"], 22, 13.2) + text(28 + i * 236, 130, label, t["dim"], 13, 7.8))

    # contributions per month, last 12 calendar months
    left, right, top, base = 64, 540, 196, 290
    b += text(28, 172, "contributions per month", t["dim"], 13, 7.8)
    data = sorted(months.items())[-12:]
    peak = max(v for _, v in data) or 1
    step = next(s for s in (1, 2, 5, 10, 20, 25, 50, 100, 200, 250, 500, 1000, 2500, 10**9) if s * 2 >= peak)
    scale = (base - top) / max(peak, step)
    for tick in (0, step, 2 * step):
        if tick * scale <= base - top:
            y = base - tick * scale
            b += f'<line x1="{left}" x2="{right}" y1="{y:.1f}" y2="{y:.1f}" stroke="{t["line"]}" stroke-width="1"/>'
            b += text(left - 8 - len(str(tick)) * 7.2, y + 4, str(tick), t["dim"], 12, 7.2)
    slot, top_i = (right - left) / 12, max(range(len(data)), key=lambda i: data[i][1])
    for i, ((year, month), v) in enumerate(data):
        x, h = left + i * slot + (slot - 22) / 2, v * scale
        k = min(4, h)
        if v:
            b += (f'<path class="col" style="animation-delay:{.4 + i * .05:.2f}s" fill="{t["blu"]}" d="M{x:.1f} {base}V{base - h + k:.1f}'
                  f'q0 -{k:.1f} {k:.1f} -{k:.1f}h{22 - 2 * k:.1f}q{k:.1f} 0 {k:.1f} {k:.1f}V{base}z"/>')
        if i in (top_i, len(data) - 1):
            b += show(1.1, text(x + 11 - len(str(v)) * 3.6, base - h - 6, str(v), t["fg"], 12, 7.2))
        b += text(x + 11 - 10.8, base + 18, f"{date(year, month, 1):%b}", t["dim"], 12, 7.2)

    # languages: each repo counts equally, so one repo full of build output can't dominate
    x0 = 590
    b += text(x0, 172, "languages, average share per public repo", t["dim"], 13, 7.8)
    for i, (name, share) in enumerate(stats["languages"]):
        y = 206 + i * 28
        width = max(2, share / stats["languages"][0][1] * 208)
        k = min(4, width / 2)
        b += text(x0, y, name, t["fg"], 13, 7.8)
        b += (f'<path class="row" style="animation-delay:{.6 + i * .1:.1f}s" fill="{t["blu"]}" d="M{x0 + 100} {y - 11}h{width - k:.1f}'
              f'q{k:.1f} 0 {k:.1f} {k:.1f}v{14 - 2 * k:.1f}q0 {k:.1f} -{k:.1f} {k:.1f}h-{width - k:.1f}z"/>')
        b += text(x0 + 100 + width + 8, y, f"{share:.0f}%", t["fg"], 13, 7.8)
    desc = ("; ".join(f"{label}: {value}" for value, label in tiles) + ". Contributions per month: "
            + ", ".join(f"{date(y, m, 1):%b} {v}" for (y, m), v in data) + ". Languages: "
            + ", ".join(f"{n} {s:.0f}%" for n, s in stats["languages"]) + ".")
    return window(t, W, H, "analytics", "GitHub analytics for the last year", desc, css, b)


# ---------- commands ----------
def load(name):
    return json.loads((DATA / name).read_text())


def save(name, value):
    DATA.mkdir(exist_ok=True)
    (DATA / name).write_text(json.dumps(value) + "\n")


def gh(*args):
    return subprocess.run(["gh", *args], check=True, capture_output=True, text=True).stdout


def cmd_render():
    ASSETS.mkdir(exist_ok=True)
    stats = load("stats.json")
    for name, t in THEMES.items():
        for kind, svg in (("hero", hero(t, stats, name == "dark")), ("snake", snake(t, stats, name == "dark")), ("analytics", analytics(t, stats))):
            (ASSETS / f"{kind}-{name}.svg").write_text(svg)


def cmd_stats():
    q = '''query($u:String!){user(login:$u){createdAt followers{totalCount}
      all:repositories(ownerAffiliations:OWNER,privacy:PUBLIC){totalCount}
      own:repositories(ownerAffiliations:OWNER,privacy:PUBLIC,isFork:false,first:100){nodes{name
        languages(first:20,orderBy:{field:SIZE,direction:DESC}){totalSize edges{size node{name}}}}}
      contributionsCollection{totalCommitContributions contributionCalendar{totalContributions
      weeks{contributionDays{date weekday contributionCount contributionLevel}}}}}}'''
    u = json.loads(gh("api", "graphql", "-f", "query=" + q, "-f", "u=" + USER))["data"]["user"]
    c = u["contributionsCollection"]
    level = ["NONE", "FIRST_QUARTILE", "SECOND_QUARTILE", "THIRD_QUARTILE", "FOURTH_QUARTILE"].index
    first = c["contributionCalendar"]["weeks"][-COLS:][0]["contributionDays"][0]
    start = date.fromisoformat(first["date"]) - timedelta(days=first["weekday"])  # the Sunday of the first column
    repos = [r["languages"] for r in u["own"]["nodes"] if r["name"].lower() != USER and r["languages"]["totalSize"]]
    shares = {}
    for repo in repos:
        for e in repo["edges"]:
            shares[e["node"]["name"]] = shares.get(e["node"]["name"], 0) + e["size"] / repo["totalSize"] / len(repos) * 100
    languages = [[n, round(s, 1)] for n, s in sorted(shares.items(), key=lambda s: -s[1])[:4]]
    days = [[[d["weekday"], [d["contributionCount"], level(d["contributionLevel"])]] for d in w["contributionDays"]]
            for w in c["contributionCalendar"]["weeks"]][-COLS:]
    save("stats.json", dict(created=u["createdAt"][:10], followers=u["followers"]["totalCount"], repos=u["all"]["totalCount"],
                            start=start.isoformat(), languages=languages,
                            commits=c["totalCommitContributions"], contributions=c["contributionCalendar"]["totalContributions"], days=days))


if __name__ == "__main__":
    commands = {"render": cmd_render, "stats": cmd_stats}
    if len(sys.argv) != 2 or sys.argv[1] not in commands:
        sys.exit(__doc__)
    commands[sys.argv[1]]()
