"""Terminal, stack ledger, astrolabe and language mosaic."""
from collections import Counter
from datetime import date, timedelta
from math import sqrt

from .geometry import cut_panel, khatam, monogram, n, polar, poly, ring, star_polygon
from .svg import Canvas, measure

MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
LONG = "January February March April May June July August September October November December".split()
WEEKDAYS = "Sunday Monday Tuesday Wednesday Thursday Friday Saturday".split()

# ------------------------------------------------------------------ terminal

SESSION = [
    ("whoami", [("Achraf El Hasnaoui", "Full-stack developer working in data and AI")]),
    ("cat path.log", [("2024 – 2025", "Big Data and AI, EST Fquih Ben Salah"),
                      ("2022 – 2024", "Full-stack web development, ISTA NTIC Beni Mellal"),
                      ("2020 – 2021", "Baccalaureate in physical sciences, Khouribga")]),
    ("ls certificates/", [("Cisco", "Cybersecurity, Python Essentials 1, Hardware Basics"),
                          ("IBM", "Data Science"), ("Microsoft", "Office"), ("Google", "Digital Marketing")]),
    ("locale", [("Arabic", "native"), ("French", "fluent"), ("English", "advanced")]),
    ("status", [("Open to work", "Permanent and fixed-term roles")]),
]
SESSION_COMPACT = {
    "Full-stack developer working in data and AI": "Full-stack, data and AI",
    "Full-stack web development, ISTA NTIC Beni Mellal": "Full-stack web, ISTA NTIC",
    "Big Data and AI, EST Fquih Ben Salah": "Big Data and AI, EST",
    "Baccalaureate in physical sciences, Khouribga": "Bac, physical sciences",
    "Cybersecurity, Python Essentials 1, Hardware Basics": "Security, Python, Hardware",
    "Permanent and fixed-term roles": "Permanent or fixed-term",
}


def about(t, compact):
    alt = "Terminal session. " + " ".join(
        f"{cmd}: " + "; ".join(f"{a}, {b}" for a, b in rows) + "." for cmd, rows in SESSION)
    fs, lh, gap = (14, 24, 14) if compact else (15, 25, 15)
    left, col, top = (22, 134, 82) if compact else (40, 218, 96)
    session = SESSION if compact else [
        (k, [("ar, fr, en", "Arabic native, French fluent, English advanced")] if k == "locale" else r) for k, r in SESSION]
    lines = sum(1 + len(r) for _, r in session)
    h = top + lines * lh + (len(session) - 1) * gap + (14 if compact else 22)
    c = Canvas(400 if compact else 846, int(h), t, alt)
    c.panel(20)
    # title bar: the monogram instead of borrowed window buttons
    bar = 46 if compact else 54
    c.path(poly([(1, bar), (c.w - 1, bar)], False), stroke=t["line"])
    c.path(khatam(left + 9, bar / 2 + .5, 10), stroke=t["accent_text"], sw=1.4)
    c.path(khatam(left + 9, bar / 2 + .5, 4), t["accent_text"])
    c.text(left + 30, bar / 2 + 5, "achraf@aedev", 14, key="monob")
    c.text(c.w - left, bar / 2 + 5, "Beni Mellal, Morocco", 13 if compact else 14, t["muted"], "mono" if not compact else "sans", anchor="end")
    if not compact:
        # watermark monogram, cut into the wall
        for d in monogram(708, 420, 170):
            c.path(d, stroke=t["line"], sw=18, opacity=.7)
        for d in monogram(708, 420, 170):
            c.path(d, stroke=t["bg"], sw=15.6)
    y, i = top, 0
    for k, (cmd, rows) in enumerate(session):
        c.add(f'<g style="animation:say .25s {.3 + i * .16:.2f}s backwards">')
        i += 3
        c.path(khatam(left + 5, y - fs * .34, 5.5), t["accent_text"])
        c.text(left + 20, y, cmd, fs, key="monob")
        c.add("</g>")
        y += lh
        for a, b in rows:
            c.add(f'<g style="animation:say .25s {.3 + i * .16:.2f}s backwards">')
            i += 1
            c.text(left + 20, y, a, fs, t["accent_text"], "mono" if not (compact and len(a) > 14) else "sans")
            if compact:
                b = SESSION_COMPACT.get(b, b)
            c.text(left + col if not (compact and len(a) > 14) else left + 160, y, b, fs + .5, t["muted"] if t["name"] == "dark" else t["text"], "sans")
            c.add("</g>")
            y += lh
        y += gap
    # caret waits after the last answer
    b = SESSION[-1][1][0][1]
    b = SESSION_COMPACT.get(b, b) if compact else b
    x = left + col + measure(b, fs + .5) + 8
    c.rect(x, y - gap - lh - fs * .82, 9, fs * 1.05, t["accent"] if t["name"] == "dark" else t["accent_text"],
           style="animation:blink 1.2s steps(1) infinite")
    c.css.append("@keyframes say{from{opacity:0}}@keyframes blink{50%{opacity:0}}")
    return c


# --------------------------------------------------------------------- stack

def stack(t, name, techs):
    alt = f"{name}. " + ", ".join(f"{k}: {len(v)} public {'repository' if len(v) == 1 else 'repositories'}" for k, v in techs.items())
    c = Canvas(418, 268, t, alt)
    c.gutter = 8
    c.panel(14)
    c.text(26, 45, name, 20, key="bold", track=-.2)
    c.path(poly([(26, 63), (392, 63)], False), stroke=t["line"])
    r, step = 8, 19.5
    for j, (tech, repos) in enumerate(techs.items()):
        y = 93 + j * 36
        k = len(repos)
        c.text(26, y + 5.5, tech, 16, key="sans")
        for i in range(8):
            x = 392 - 7 * step - r + i * step
            on = i < k
            c.star(x, y, r, t["accent"] if on else "none",
                   (t["accent_text"] if t["name"] == "light" else None) if on else t["line"], 1)
    return c


# ----------------------------------------------------------------- astrolabe

def astrolabe(t, compact, gh):
    con = gh["contributions"]
    start, end = date.fromisoformat(con["from"]), date.fromisoformat(con["to"])
    span = (end - start).days + 1
    days = sorted((date.fromisoformat(d), k) for d, k in con["days"].items())
    total, active = con["total"], len(days)
    by_month, by_wd = Counter(), Counter()
    for d, k in days:
        by_month[(d.year, d.month)] += k
        by_wd[(d.weekday() + 1) % 7] += k
    top_m = max(by_month, key=lambda m: (by_month[m], m)) if days else None
    top_w = max(by_wd, key=lambda w: by_wd[w]) if days else None
    alt = (f"A year of GitHub contributions drawn as an astrolabe: {total} contributions on {active} days between "
           f"{start.isoformat()} and {end.isoformat()}."
           + (f" Busiest month {LONG[top_m[1] - 1]} with {by_month[top_m]}." if days else ""))
    c = Canvas(400, 660, t, alt) if compact else Canvas(846, 500, t, alt)
    c.panel(20)
    cx, cy, R = (200, 205, 180) if compact else (252, 250, 222)
    r0, r1 = R * .42, R * .80          # Sunday circle, Saturday circle
    ang = lambda d: -90 + 360 * ((d - start).days + .5) / span
    lane = lambda d: r0 + (r1 - r0) * ((d.weekday() + 1) % 7) / 6
    SPIN = 48

    c.glow("sky", opacity=t["glow"] * .8)
    c.path(ring(cx, cy, R), "url(#sky)")
    # limb: one tick per day, months cut in full
    fine = "".join(poly([polar(cx, cy, R * .955, a), polar(cx, cy, R * .985, a)], False)
                   for a in (ang(start + timedelta(i)) for i in range(span)))
    c.path(fine, stroke=t["line2"], sw=.7)
    c.path(ring(cx, cy, R) + ring(cx, cy, R * .94), stroke=t["line2"])
    c.path(ring(cx, cy, R * .85), stroke=t["line"])
    d = start.replace(day=1)
    while d <= end:
        if d >= start:
            c.path(poly([polar(cx, cy, R * .85, ang(d) - .5), polar(cx, cy, R, ang(d) - .5)], False), stroke=t["line2"])
            mid = min(d + timedelta(14), end)
            x, y = polar(cx, cy, R * .895, ang(mid))
            if (end - d).days > 9:
                a = ang(mid) + 90
                if 90 < a % 360 < 270:
                    a += 180
                hot = top_m == (d.year, d.month)
                c.add(f'<g transform="rotate({n(a)} {n(x)} {n(y)})">')
                c.text(x, y + 4.2, MONTHS[d.month - 1], 12, t["accent_text"] if hot else t["muted"], "bold" if hot else "sans", anchor="middle")
                c.add("</g>")
        d = (d + timedelta(32)).replace(day=1)
    # seven weekday circles
    c.path("".join(ring(cx, cy, r0 + (r1 - r0) * i / 6) for i in range(7)), stroke=t["line"], sw=1)
    c.path(star_polygon(cx, cy, r0 * .97, 16, 5), stroke=t["line2"], sw=.7, opacity=.55)
    # constellation in the order the days were lived
    pts = [(*polar(cx, cy, lane(d), ang(d)), k, d) for d, k in days]
    if 1 < len(pts) <= 90:
        c.path(poly([(p[0], p[1]) for p in pts], False), stroke=t["accent_text"], sw=1, opacity=.5, stroke_linejoin="round")
    peak = max((p[2] for p in pts), default=1)
    size = R / 222
    for x, y, k, d in pts:
        c.path(poly([(x, y), polar(cx, cy, R * .94, ang(d))], False), stroke=t["accent_text"], sw=1, opacity=.35)
    for x, y, k, d in pts:
        r = (4.2 + 6.3 * sqrt(k / peak)) * size
        frac = ((d - start).days + .5) / span
        c.path(khatam(x, y, r), t["accent"], t["bg"] if t["name"] == "dark" else t["accent_text"], 1,
               style=f"transform-origin:{n(x)}px {n(y)}px;animation:catch {SPIN}s {frac * SPIN:.2f}s linear infinite")
    # the rule sweeps one year every 48 seconds and wakes each star as it passes
    tip = polar(cx, cy, R * .94, -90)
    hand = poly([polar(cx, cy, r0 * .72, -90), tip], False)
    c.add(f'<g class="fx" style="transform-origin:{n(cx)}px {n(cy)}px;animation:turn {SPIN}s linear infinite">')
    c.path(hand, stroke=t["accent_text"], sw=1.4)
    c.path(khatam(cx, cy - R * .94, 5.5 * size), t["accent"], t["bg"], 1.2)
    c.add("</g>")
    c.css.append("@keyframes turn{to{transform:rotate(360deg)}}@keyframes catch{0%{transform:scale(1.9)}5%,100%{transform:none}}")
    c.path(khatam(cx, cy, r0 * .74, -90), t["bg"], t["accent_text"], 1.4)
    c.text(cx, cy + (9 if compact else 12), str(total), 30 if compact else 38, key="bold", anchor="middle", track=-.8)

    # readings
    short = lambda d: f"{d.day} {MONTHS[d.month - 1]} {d.year}"
    facts = [(str(total), "contributions"), (str(active), "active days"), (str(gh["public_repos"]), "public repositories")]
    gap = max(measure(v, 21 if compact else 25, "bold") for v, _ in facts) + 14
    if compact:
        c.text(28, 440, "Every star is a day I built.", 20, key="bold", track=-.2)
        c.text(28, 466, "Angle is the date, ring is the weekday.", 15, t["muted"])
        for i, (v, l) in enumerate(facts):
            y = 510 + i * 30
            c.text(28, y, v, 21, t["accent_text"], key="bold")
            c.text(28 + max(gap, 42), y, l, 16)
        if days:
            c.text(28, 602, f"Busiest: {LONG[top_m[1] - 1]}, and {WEEKDAYS[top_w]}s", 15)
        c.text(28, 632, f"{short(start)} to {short(end)}", 14, t["muted"])
    else:
        x = 522
        c.text(x, 100, "Every star is", 28, key="bold", track=-.4)
        c.text(x, 134, "a day I built.", 28, t["accent_text"], key="bold", track=-.4)
        c.text(x, 168, "Angle is the date, ring is the weekday,", 15, t["muted"])
        c.text(x, 189, "size is the number of contributions.", 15, t["muted"])
        c.path(poly([(x, 216), (x + 276, 216)], False), stroke=t["line"])
        for i, (v, l) in enumerate(facts):
            y = 254 + i * 38
            c.text(x, y, v, 25, t["accent_text"], key="bold", track=-.4)
            c.text(x + max(gap, 52), y - 1, l, 17)
        c.path(poly([(x, 352), (x + 276, 352)], False), stroke=t["line"])
        if days:
            c.text(x, 384, f"Busiest month: {LONG[top_m[1] - 1]}", 15)
            c.text(x, 407, f"Busiest weekday: {WEEKDAYS[top_w]}", 15)
        c.text(x, 440, f"{short(start)} to {short(end)}", 14, t["muted"])
    return c


# ----------------------------------------------------------------- languages

def shares(langs, keep=6, tiles=100):
    """Largest-remainder rounding, so the mosaic always holds exactly 100 tiles."""
    items = sorted(langs.items(), key=lambda kv: -kv[1])
    head, tail = items[:keep], items[keep:]
    if tail:
        head.append(("Other", sum(v for _, v in tail)))
    s = sum(v for _, v in head) or 1
    raw = [(k, v * tiles / s) for k, v in head]
    out = {k: int(v) for k, v in raw}
    for k, _ in sorted(raw, key=lambda kv: int(kv[1]) - kv[1])[:tiles - sum(out.values())]:
        out[k] += 1
    return [(k, v) for k, v in out.items() if v]


def languages(t, compact, gh):
    data = shares(gh["languages"])
    alt = "Languages across public repositories, as 100 tiles: " + ", ".join(f"{k} {v}%" for k, v in data)
    c = Canvas(400, 534, t, alt) if compact else Canvas(846, 262, t, alt)
    c.panel(20)
    styles = [  # fill, stroke, centre
        (t["accent"], t["accent_text"], None), (t["silver"], t["silver"], None), (t["mid"], t["mid"], None),
        (t["tint"], t["accent_text"], t["accent"]), (t["slate"], t["slate"], None),
        ("none", t["silver"], t["silver"]), ("none", t["line2"], None)]
    cols = 10 if compact else 20
    a = 34.4 if compact else 24.6
    x0, y0 = (28 + a / 2, 74 + a / 2) if compact else (40 + a / 2, 82 + a / 2)
    c.text(28 if compact else 40, 46, "What the code is made of", 20, key="bold", track=-.2)

    def tile(x, y, r, s):
        f, st, dot = s
        c.star(x, y, r, f, st, 1)
        if dot:
            c.star(x, y, r * .42, dot, rot=22.5)

    i = 0
    # fill column by column so each language reads as one block
    rows = 100 // cols
    for (k, v), s in zip(data, styles):
        for _ in range(v):
            col, row = (i // rows, i % rows) if not compact else (i % cols, i // cols)
            tile(x0 + col * a, y0 + row * a, a / 2 - .6, s)
            i += 1
    if compact:
        for j, ((k, v), s) in enumerate(zip(data, styles)):
            x, y = 38 + (j % 2) * 178, 448 - 1 + (j // 2) * 19
            y = 442 + (j // 2) * 21
            tile(x, y - 4.5, 7, s)
            c.text(x + 16, y, "Jupyter" if k.startswith("Jupyter") else k, 14.5)
            c.text(x + 140, y, f"{v}%", 14.5, t["muted"], anchor="end")
    else:
        for j, ((k, v), s) in enumerate(zip(data, styles)):
            y = 52 + j * 28.5
            tile(588, y - 5, 8, s)
            c.text(608, y, k, 15.5)
            c.text(806, y, f"{v}%", 15.5, t["muted"], anchor="end")
        c.text(40, 234, "One tile is one percent of my public code, without bundled libraries.", 14.5, t["muted"])
    return c
