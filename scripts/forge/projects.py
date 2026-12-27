"""Project cards. Each illustration draws what the repository does, not a stock icon."""
from math import cos, pi, sin

from .geometry import khatam, kite, lettering, n, polar, poly, ring, star_polygon
from .svg import Canvas, measure

W, H = 418, 316


def wrap(s, size, width, key="sans"):
    lines, cur = [], ""
    for word in s.split():
        trial = f"{cur} {word}".strip()
        if measure(trial, size, key) > width and cur:
            lines.append(cur)
            cur = word
        else:
            cur = trial
    return lines + [cur]


def words(c, x, y, width, title, body, tech, big=False):
    t = c.t
    c.text(x, y, title, 26 if big else 20, key="bold", track=-.3)
    y += 32 if big else 26
    fs, lh = (16, 23) if big else (15, 21)
    for line in wrap(body, fs, width):
        c.text(x, y, line, fs, t["muted"])
        y += lh
    return y


def card(t, title, body, tech, art):
    c = Canvas(W, H, t, f"{title}. {body} Built with {tech}.")
    c.gutter = 8
    c.panel(14)
    c.add('<g clip-path="url(#panel)">')
    c.tiling(38)
    c.fade("veil", [(0, .5 * t["pattern"]), (.5, 0)], 0, 0, 0, 1)
    c.rect(0, 0, W, H, "url(#tiling)", mask="url(#veil)")
    art(c)
    c.add("</g>")
    words(c, 26, 204, W - 52, title, body, tech)
    c.text(26, H - 26, tech, 13, t["accent_text"], "mono")
    arrow(c, W - 34, 34)
    return c


def arrow(c, x, y):
    c.path(f"M{n(x - 6)} {n(y + 6)}L{n(x + 5)} {n(y - 5)}M{n(x - 4)} {n(y - 5)}H{n(x + 5)}V{n(y + 4)}",
           stroke=c.t["muted"], sw=1.6)


# ------------------------------------------------------------- illustrations

def art_noor(c):
    """A Qibla compass: the needle hunts, then settles on the bearing."""
    t, cx, cy = c.t, W / 2, 96
    c.glow("g")
    c.path(ring(cx, cy, 120), "url(#g)")
    c.path(ring(cx, cy, 70) + ring(cx, cy, 60), t["bg"], t["line2"], 1.2)
    c.path("".join(poly([polar(cx, cy, 60, a), polar(cx, cy, 70 if a % 45 else 76, a)], False) for a in range(0, 360, 15)),
           stroke=t["line2"], sw=1.2)
    c.path(star_polygon(cx, cy, 56, 16, 6), stroke=t["line2"], sw=.8)
    a = -38
    c.path(khatam(*polar(cx, cy, 65, a), 9), t["accent"], t["bg"], 2)
    tip, l, r, tail = polar(cx, cy, 50, a), polar(cx, cy, 9, a + 90), polar(cx, cy, 9, a - 90), polar(cx, cy, 34, a + 180)
    c.add(f'<g style="transform-origin:{n(cx)}px {n(cy)}px;animation:hunt 7s ease-in-out infinite">')
    c.path(poly([tip, l, r]), t["accent"])
    c.path(poly([tail, l, r]), t["bg"], t["text"], 1.4)
    c.add("</g>")
    c.path(khatam(cx, cy, 5), t["text"])
    c.css.append("@keyframes hunt{0%,60%,100%{transform:none}12%{transform:rotate(-24deg)}26%{transform:rotate(13deg)}40%{transform:rotate(-5deg)}50%{transform:rotate(2deg)}}")


def art_stock(c):
    """Isometric shelves. The short stack has dropped under its minimum level."""
    t = c.t
    s, h = 25, 21
    dx, dy = s * cos(pi / 6), s * sin(pi / 6)

    def box(x, y, hot, cls=""):
        top = [(x, y - h - dy), (x + dx, y - h), (x, y - h + dy), (x - dx, y - h)]
        left = [(x - dx, y - h), (x, y - h + dy), (x, y + dy), (x - dx, y)]
        right = [(x + dx, y - h), (x, y - h + dy), (x, y + dy), (x + dx, y)]
        f = (t["accent"], "#00A6C4", "#007C94") if hot else (t["raised"], t["bg"], t["line"])
        edge = "#080B12" if hot else t["line2"]
        c.add(f"<g{cls}>")
        for d, col in ((left, f[1]), (right, f[2]), (top, f[0])):
            c.path(poly(d), col, edge, 1.1, stroke_linejoin="round")
        c.add("</g>")

    base = 146
    level = base - 2.5 * h - 6
    for i, k in enumerate((4, 5, 3, 1, 4)):
        x = W / 2 + (i - 2) * 58
        c.path(poly([(x, base - dy - 4), (x + dx + 5, base), (x, base + dy + 4), (x - dx - 5, base)]), "none", t["line2"], 1)
        for j in range(k):
            hot = k == 1
            box(x, base - j * h, hot, ' style="animation:low 3.2s ease-in-out infinite"' if hot else "")
    x0, x1 = W / 2 - 154, W / 2 + 154
    c.path(poly([(x0, level), (x1, level)], False), stroke=t["accent_text"], sw=1.3, stroke_dasharray="5 5")
    c.text(x0 - 8, level + 4, "min", 13, t["accent_text"], "mono", anchor="end")
    c.css.append("@keyframes low{50%{opacity:.55}}")


def art_tajine(c):
    """A tajine whose rim is the day's calorie ring."""
    t, cx, cy = c.t, W / 2, 98
    c.glow("g")
    c.path(ring(cx, cy, 125), "url(#g)")
    R = 74
    arc = lambda a0, a1: (
        "M{} {}A{r} {r} 0 {l} 1 {} {}".format(*(n(v) for v in (*polar(cx, cy, R, a0), *polar(cx, cy, R, a1))),
                                              r=R, l=int(a1 - a0 > 180)))
    c.path(ring(cx, cy, R), t["bg"], t["line"], 7)
    c.path(arc(-90, 160), stroke=t["accent"], sw=7, pathLength=1,
           style="animation:fillup 9s ease-in-out infinite")
    # lid, cut from straight lines
    lid = [(cx - 6, cy - 34), (cx + 6, cy - 34), (cx + 13, cy - 12), (cx + 42, cy + 20), (cx - 42, cy + 20), (cx - 13, cy - 12)]
    c.path(poly(lid), t["raised"], t["text"], 1.8, stroke_linejoin="round")
    c.path(khatam(cx, cy - 42, 8), t["accent"], t["bg"], 1)
    c.path("".join(khatam(cx + i * 13, cy + 11, 6) for i in range(-2, 3)), stroke=t["accent_text"], sw=1.1)
    c.path(poly([(cx - 25, cy + 1), (cx + 25, cy + 1)], False), stroke=t["line2"], sw=1.2)
    dish = [(cx - 52, cy + 20), (cx + 52, cy + 20), (cx + 40, cy + 38), (cx - 40, cy + 38)]
    c.path(poly(dish), t["text"], t["text"], 1.8, stroke_linejoin="round")
    c.css.append("@keyframes fillup{0%,55%,92%,100%{stroke-dasharray:1;stroke-dashoffset:0}62%{stroke-dasharray:1;stroke-dashoffset:1}}")


def art_editor(c):
    """A page with one line lifted out of it, open for editing."""
    t = c.t
    x, y, w = W / 2 - 74, 22, 148
    c.path(poly([(x, y), (x + w - 22, y), (x + w, y + 22), (x + w, y + 146), (x, y + 146)]), t["raised"], t["line2"], 1.3)
    c.path(poly([(x + w - 22, y), (x + w - 22, y + 22), (x + w, y + 22)]), t["bg"], t["line2"], 1.3)
    for i, k in enumerate((.52, .86, .78, None, .82, .64, .8)):
        if k:
            c.rect(x + 18, y + 22 + i * 17, (w - 36) * k, 5, t["line2"])
    bx, by, bw, bh = x - 34, y + 60, w + 68, 30
    c.path(poly([(bx, by), (bx + bw, by), (bx + bw, by + bh), (bx, by + bh)]), t["bg"], t["accent_text"], 1.5)
    c.path("".join(khatam(px, py, 5) for px in (bx, bx + bw) for py in (by, by + bh)), t["accent"], t["bg"], 1)
    k = c.text(bx + 14, by + 20.5, "Edit me in place", 16, key="bold")
    c.rect(bx + 18 + k, by + 7, 2, 16, t["accent_text"], style="animation:blink 1.2s steps(1) infinite")
    c.css.append("@keyframes blink{50%{opacity:0}}")


TILES = {
    "noor": lambda t: card(t, "Noor", "A Quran companion with prayer times, a Qibla compass and shared reading circles.",
                           "React, TypeScript, Express", art_noor),
    "stock": lambda t: card(t, "Stock manager", "A Laravel API with a React dashboard for suppliers, entries, exits and low stock.",
                            "Laravel, React, Chart.js", art_stock),
    "calories": lambda t: card(t, "Calorie tracker", "Daily targets from Mifflin-St Jeor, and a food list that knows khobz and msemen.",
                               "Next.js, TypeScript, Zustand", art_tajine),
    "writeeditor": lambda t: card(t, "PDF editor", "Opens a PDF in the browser, masks a line and lets you type over it.",
                                  "React, PDF.js, jsPDF", art_editor),
}


# ---------------------------------------------------------------- wide cards

def wide(t, compact, title, body, tech, art, h=300):
    alt = f"{title}. {body} Built with {tech}."
    c = Canvas(400, 440, t, alt) if compact else Canvas(846, h, t, alt)
    c.panel(20)
    c.add('<g clip-path="url(#panel)">')
    c.tiling(47)
    if compact:
        c.fade("veil", [(0, .5 * t["pattern"]), (.55, 0)], 0, 0, 0, 1)
    else:
        c.fade("veil", [(.35, 0), (1, .6 * t["pattern"])])
    c.rect(0, 0, c.w, c.h, "url(#tiling)", mask="url(#veil)")
    if compact:
        art(c, 200, 130, .84)
    else:
        art(c, 612, h / 2, 1)
    c.add("</g>")
    if compact:
        words(c, 28, 292, 344, title, body, tech)
        c.text(28, 412, tech, 13, t["accent_text"], "mono")
        arrow(c, c.w - 34, 34)
    else:
        words(c, 40, 92, 322, title, body, tech, True)
        c.text(40, h - 40, tech, 14, t["accent_text"], "mono")
        arrow(c, c.w - 38, 38)
    return c


def art_leaf(c, cx, cy, k):
    """Leaf photo, sliding kernel, shrinking feature maps, 38 answers."""
    t = c.t
    c.add(f'<g transform="translate({n(cx)} {n(cy)}) scale({k})">')
    c.glow("g")
    c.path(ring(-104, 0, 150), "url(#g)")
    # the photo
    x, y, s = -194, -90, 180
    c.path(poly([(x, y), (x + s, y), (x + s, y + s), (x, y + s)]), t["bg"], t["line2"], 1.2)
    leaf = "M-178 74C-190 -10 -130 -76 -30 -74C-26 26 -88 92 -178 74Z"
    c.path(leaf, t["tint"], t["accent_text"], 1.6)
    veins = "M-178 74L-30 -74"
    for q, l in ((.2, 34), (.36, 48), (.52, 52), (.68, 42), (.82, 24)):
        vx, vy = -178 + 148 * q, 74 - 148 * q
        veins += f"M{n(vx)} {n(vy)}v{n(-l)}M{n(vx)} {n(vy)}h{n(l)}"
    c.path(veins, stroke=t["accent_text"], sw=1.2)
    for lx, ly, r in ((-116, -20, 7), (-86, 24, 9), (-74, -34, 5)):
        c.path(khatam(lx, ly, r), t["bg"], t["accent_text"], 1.2)
    grid = "".join(f"M{x + i * 22.5} {y}v{s}M{x} {y + i * 22.5}h{s}" for i in range(1, 8))
    c.path(grid, stroke=t["line2"], sw=.7, opacity=.55)
    # the kernel, resting on the lesion it cares about
    c.path("M-104 0h45v45h-45z", t["accent"], t["accent"] if t["name"] == "dark" else t["accent_text"], 2.2, fill_opacity=.16,
           style="animation:scan 12s steps(1) infinite")
    hops = [(-4, -4), (-2, -4), (0, -4), (1.98, -4), (-4, -2), (-2, -2), (0, -2), (1.98, -2), (-4, 0), (-2, 0)]
    c.css.append("@keyframes scan{" + "".join(
        f"{i * 6}%{{transform:translate({n(a * 22.5)}px,{n(b * 22.5)}px)}}" for i, (a, b) in enumerate(hops)) + "60%,100%{transform:none}}")
    # feature maps: smaller and deeper
    fx = 16
    for size, depth in ((92, 3), (62, 4), (36, 5)):
        for d in range(depth):
            ox = fx + d * 7
            c.path(poly([(ox, -size / 2 + 8), (ox + 14, -size / 2 - 6), (ox + 14, size / 2 - 6), (ox, size / 2 + 8)]),
                   t["raised"], t["accent_text"] if d == depth - 1 else t["line2"], 1.1)
        fx += depth * 7 + 17
    # 38 classes, one answer
    lit = 15
    for i in range(38):
        sx, sy = 172 + (i % 4) * 15, -70 + (i // 4) * 15.5
        c.star(sx, sy, 7 if i == lit else 5.4, t["accent"] if i == lit else "none", t["accent_text"] if i == lit else t["line2"], 1.1,
               style="animation:answer 12s linear infinite" if i == lit else None)
    c.css.append("@keyframes answer{0%,58%{opacity:.15}62%,100%{opacity:1}}")
    c.add("</g>")


def art_core(c, cx, cy, k):
    """The portfolio's neural core: a lattice sphere with one orbit."""
    t = c.t
    c.add(f'<g transform="translate({n(cx)} {n(cy)}) scale({k})">')
    c.glow("g")
    c.path(ring(0, 0, 190), "url(#g)")
    R = 104
    pts = []
    N = 64
    for i in range(N):
        yy = 1 - 2 * (i + .5) / N
        rr, th = (1 - yy * yy) ** .5, i * pi * (3 - 5 ** .5)
        px, pz = rr * cos(th), rr * sin(th)
        py, pz = yy * cos(.45) - pz * sin(.45), yy * sin(.45) + pz * cos(.45)
        pts.append((px * R, py * R, pz))
    near, far = "", ""
    for i, a in enumerate(pts):
        for b in pts[i + 1:]:
            if ((a[0] - b[0]) / R) ** 2 + ((a[1] - b[1]) / R) ** 2 + (a[2] - b[2]) ** 2 < .30:
                seg = poly([a[:2], b[:2]], False)
                if a[2] + b[2] > 0:
                    near += seg
                else:
                    far += seg
    c.path(far, stroke=t["line2"], sw=.8, opacity=.7)
    tilt = 'transform="rotate(-18)"'
    c.path("M-172 0A172 46 0 0 1 172 0", stroke=t["line2"], sw=1.2, transform="rotate(-18)")
    c.path(near, stroke=t["accent_text"], sw=1.1, opacity=.75)
    for i, (x, y, z) in enumerate(pts):
        if z > 0:
            hot = i % 9 == 4
            c.star(x, y, 6.5 if hot else round(2.4 + z * 1.8), t["accent"] if hot else t["text"], t["bg"], 1,
                   style=f"animation:fire 6s {i % 7 * .8:.1f}s ease-in-out infinite" if hot else None)
    c.path("M-172 0A172 46 0 0 0 172 0", stroke=t["accent_text"], sw=1.4, transform="rotate(-18)")
    for (code, key), x in zip((("EN", "monob"), ("FR", "monob"), ("ع", "arabic")), (-118, 0, 118)):
        y = 46 * (1 - (x / 172) ** 2) ** .5
        c.add(f"<g {tilt}>")
        c.path(khatam(x, y, 17), t["bg"], t["accent_text"], 1.4)
        c.text(x, y + (4.6 if key != "arabic" else 3), code, 13 if key != "arabic" else 17, key=key, anchor="middle")
        c.add("</g>")
    c.css.append("@keyframes fire{0%,100%{opacity:1}50%{opacity:.35}}")
    c.add("</g>")


def plantvillage(t, compact):
    return wide(t, compact, "Plant disease detection",
                "Reads a leaf photo and names the disease. MobileNet transfer learning on the 38 classes of PlantVillage.",
                "Python, TensorFlow, Streamlit", art_leaf)


def aedev(t, compact):
    return wide(t, compact, "AEDEV portfolio",
                "A portfolio built around an interactive neural core, written in three languages.",
                "Next.js, Three.js, Framer Motion", art_core)
