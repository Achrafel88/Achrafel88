"""Hero, monogram, section dividers, link tiles and the closing panel."""
from math import cos, pi, radians, sin

from .geometry import (INNER, cut_panel, khatam, kite, lettering, monogram, n, polar, poly, ring,
                       star_polygon)
from .svg import Canvas, measure

TAG = ("Precise pieces.", "Intelligent wholes.")


def rosette(c, cx, cy, r):
    """The large turning star. Outer limb, two star polygons, monogram at the heart."""
    t = c.t
    c.glow("halo")
    c.path(ring(cx, cy, r * 1.45), "url(#halo)")
    # limb: 64 ticks, every eighth one long
    ticks = ""
    for i in range(64):
        a = i * 360 / 64
        ticks += poly([polar(cx, cy, r * (.93 if i % 8 == 0 else .965), a), polar(cx, cy, r, a)], False)
    c.path(ring(cx, cy, r) + ticks, stroke=t["line2"], sw=1)
    c.path(ring(cx, cy, r * .9), stroke=t["line"], sw=1)
    spin = lambda d, rev, inner: c.add(
        f'<g style="transform-origin:{n(cx)}px {n(cy)}px;animation:turn {d}s linear infinite{" reverse" if rev else ""}">{inner}</g>')
    spin(240, False, f'<path d="{star_polygon(cx, cy, r * .9, 16, 6)}" fill="none" stroke="{t["line2"]}" stroke-width="1"/>')
    spin(180, True, f'<path d="{star_polygon(cx, cy, r * .69, 16, 5)}" fill="none" stroke="{t["accent_text"]}" stroke-opacity=".42" stroke-width="1"/>')
    # eight outer pieces that light one after another
    for i in range(8):
        x, y = polar(cx, cy, r * .9, -90 + i * 45)
        c.path(khatam(x, y, r * .05), t["accent"], t["bg"], 1.5,
               style=f"animation:lamp 8s {i}s ease-in-out infinite both")
    gem(c, cx, cy, r * .47)
    mono(c, cx, cy, r * .34, max(r * .036, 3), draw=1.5)
    c.css.append("@keyframes turn{to{transform:rotate(360deg)}}@keyframes lamp{0%,30%,100%{opacity:.28}12%{opacity:1}}")


def gem(c, cx, cy, r):
    """The centre star: eight cut pieces that fly in and lock, each with a lit and a shaded facet."""
    t = c.t
    dark = t["name"] == "dark"
    lo, hi = ((9, 17, 27), (52, 88, 118)) if dark else ((205, 220, 231), (255, 255, 255))
    q = r * INNER
    c.path(khatam(cx, cy, r + 5, -90), t["bg"], style="animation:appear .5s .9s backwards")
    for i in range(8):
        a = -90 + i * 45
        facets = ""
        for side in (-1, 1):
            # light falls from the upper left
            lit = (1 + cos(radians(a + side * 34 + 128))) / 2
            col = "#" + "".join(f"{round(l + (h - l) * lit):02x}" for l, h in zip(lo, hi))
            facets += f'<path d="{poly([(cx, cy), polar(cx, cy, r, a), polar(cx, cy, q, a + side * 22.5)])}" fill="{col}"/>'
        ux, uy = polar(0, 0, r * .75, a)
        c.css.append(f".p{i}{{--x:{n(ux)}px;--y:{n(uy)}px;transform-origin:{n(cx + ux * .8)}px {n(cy + uy * .8)}px;"
                     f"animation:lock .9s {.2 + i * .09:.2f}s cubic-bezier(.2,.9,.25,1) backwards}}")
        c.add(f'<g class="p{i}">{facets}<path d="{kite(cx, cy, r, i)}" fill="none" stroke="{t["line2"]}" stroke-width=".8" stroke-linejoin="round"/></g>')
    c.path(khatam(cx, cy, r, -90), stroke=t["accent_text"], sw=1.8, pathLength=1, style="animation:cut 1.2s .9s ease-out backwards")
    # a dark well keeps the monogram readable over the facets
    c.path(khatam(cx, cy, r * .8, -90), t["bg"], t["line2"], 1, fill_opacity=.82, style="animation:appear .6s 1.2s backwards")
    c.css.append("@keyframes appear{from{opacity:0}}@keyframes lock{from{opacity:0;transform:translate(var(--x),var(--y)) rotate(70deg) scale(.6)}}")


def pulse(c, cx, cy, a, r0):
    """A wave of light leaves the star and crosses the wall, tile by tile."""
    t, waves = c.t, {}
    for j in range(-12, 13):
        for i in range(-16, 17):
            x, y = cx + i * a, cy + j * a
            d = (i * i + j * j) ** .5
            if -a < x < c.w + a and -a < y < c.h + a and d * a > r0:
                waves.setdefault(round(d), []).append((x, y))
    for k, spots in sorted(waves.items()):
        near = max(.12, 1 - k / 14)
        c.add(f'<g class="fx" opacity="0" style="--o:{near:.2f};animation:wave 9s {2.3 + k * .16:.2f}s ease-out infinite" '
              f'fill="{t["accent"]}" fill-opacity="{.42 if t["name"] == "dark" else .6}" stroke="{t["accent_text"]}" stroke-width="1">')
        for x, y in spots:
            c.add(f'<use href="#{c.stars.setdefault((round(a / 2, 2), 0), f"k{len(c.stars)}")}" x="{n(x)}" y="{n(y)}"/>')
        c.add("</g>")
    c.css.append("@keyframes wave{0%{opacity:0}2%{opacity:var(--o)}8%,100%{opacity:0}}")


def mono(c, cx, cy, h, sw, draw=0):
    t = c.t
    blue = t["accent"] if t["name"] == "dark" else t["accent_text"]
    for i, (d, col) in enumerate(zip(monogram(cx, cy, h), (t["text"], t["text"], blue))):
        c.path(d, stroke=col, sw=sw, pathLength=1,
               style=f"animation:cut .8s {draw + i * .22:.2f}s cubic-bezier(.65,0,.2,1) backwards")


def wordmark(c, x, y, h, gap=26):
    """ACHRAF, cut letter by letter, with a thread of light running through it."""
    t = c.t
    strokes, end = lettering("ACHRAF", x, y, h, gap)
    sw = h * .15
    for d, i in strokes:
        c.path(d, stroke=t["bg"], sw=sw + 12, style=f"animation:appear .5s {.8 + i * .13:.2f}s backwards")
    for d, i in strokes:
        c.path(d, stroke=t["text"], sw=sw, pathLength=1,
               style=f"animation:cut 1.1s {.15 + i * .13:.2f}s cubic-bezier(.65,0,.2,1) backwards")
    inlay = t["accent"] if t["name"] == "dark" else "#00D9FF"
    for d, i in strokes:
        c.path(d, stroke=inlay, sw=max(sw * .16, 1.5), pathLength=1, opacity=0, class_="fx",
               style=f"animation:thread 7s {1.6 + i * .32:.2f}s cubic-bezier(.5,0,.5,1) infinite")
    c.css.append(# dashes exist only inside the keyframes, so a still renderer draws solid letters
                 "@keyframes cut{from{stroke-dasharray:1;stroke-dashoffset:1}to{stroke-dasharray:1;stroke-dashoffset:0}}"
                 "@keyframes thread{0%{opacity:1;stroke-dasharray:.22 1.78;stroke-dashoffset:.22}"
                 "32%,100%{opacity:1;stroke-dasharray:.22 1.78;stroke-dashoffset:-1}}")
    return end


def shards(c, spots):
    """Dust from the chisel: small diamonds drifting upward."""
    for i, (x, y, s) in enumerate(spots):
        c.path(poly([(x, y - s), (x + s, y), (x, y + s), (x - s, y)]), c.t["accent_text"], opacity=.5, class_="fx",
               style=f"animation:drift {9 + i % 5 * 2}s {-i * 1.7:.1f}s linear infinite")
    c.css.append("@keyframes drift{0%{transform:translateY(26px);opacity:0}25%,60%{opacity:.7}100%{transform:translateY(-44px);opacity:0}}")


def hero(t, compact):
    alt = "ACHRAF. Precise pieces. Intelligent wholes. Achraf El Hasnaoui, full-stack developer working in data and AI, Beni Mellal, Morocco."
    c = Canvas(400, 560, t, alt) if compact else Canvas(846, 440, t, alt)
    c.panel(20)
    cx, cy, R, a = (200, 168, 146, 42) if compact else (636, 220, 200, 48)
    # the wall is laid out from the star, so every tile lines up with its centre
    c.tiling(a, ox=cx - a / 2, oy=cy - a / 2)
    c.add('<g clip-path="url(#panel)">')
    if compact:
        c.fade("veil", [(0, .5 * t["pattern"]), (.55, .25), (.8, 0)], 0, 0, 0, 1)
        c.rect(0, 0, c.w, c.h, "url(#tiling)", mask="url(#veil)")
        c.fade("sky", [(0, .55), (.5, .4), (.66, 0)], 0, 0, 0, 1)
        c.add('<g mask="url(#sky)">')
        pulse(c, cx, cy, a, R * .5)
        c.add("</g>")
        rosette(c, cx, cy, R)
        shards(c, [(40, 150, 2.5), (62, 250, 1.8), (30, 330, 2), (376, 330, 2.4), (330, 372, 1.6), (90, 60, 1.6)])
        c.add("</g>")
        wordmark(c, 33, 346, 62)
        c.text(28, 456, TAG[0], 25, key="bold", track=-.3)
        c.text(28, 486, TAG[1], 25, t["accent_text"], key="bold", track=-.3)
        c.text(28, 524, "Full-stack, data and AI. Beni Mellal, Morocco", 14.5, t["muted"])
    else:
        c.fade("veil", [(0, 0), (.42, .12), (1, t["pattern"])])
        c.rect(0, 0, c.w, c.h, "url(#tiling)", mask="url(#veil)")
        c.add('<g mask="url(#veil)">')
        pulse(c, cx, cy, a, R * .5)
        c.add("</g>")
        rosette(c, cx, cy, R)
        shards(c, [(60, 330, 2), (170, 70, 1.8), (300, 380, 2.4), (412, 60, 2), (430, 300, 3), (470, 390, 1.8),
                   (505, 110, 2.4), (770, 400, 2.2), (815, 90, 2.6), (820, 300, 1.8), (380, 230, 1.5), (240, 300, 1.6)])
        c.add("</g>")
        w = c.text(48, 68, "ACHRAFEL88", 14, t["muted"], "mono", track=3.2)
        c.text(48 + w + 22, 69, "أشرف", 22, t["accent_text"], "arabic")
        wordmark(c, 54, 112, 84, 25)
        c.text(48, 270, TAG[0], 34, key="bold", track=-.6)
        c.text(48, 311, TAG[1], 34, t["accent_text"], key="bold", track=-.6)
        c.path(poly([(48, 352), (72, 352)], False), stroke=t["accent_text"], sw=2)
        c.text(48, 382, "Achraf El Hasnaoui", 16, key="bold")
        c.text(48, 405, "Full-stack, data and AI. Beni Mellal, Morocco", 15, t["muted"])
    return c


def divider(t, compact, label, lit):
    """Section heading. The star gains two pieces per section until it is whole."""
    c = Canvas(400, 64, t, label) if compact else Canvas(846, 72, t, label)
    y = c.h / 2
    c.star8(22, y, 19, lit)
    w = c.text(54, y + 8, label, 24, key="bold", track=-.3)
    x0, step = 54 + w + 24, 16
    c.fade("run", [(0, 1), (1, .0)])
    k = int((c.w - x0) // step)
    c.add('<g mask="url(#run)">')
    for i in range(k):
        c.star(x0 + 8 + i * step, y + .5, 8, "none", t["line2"])
    c.add("</g>")
    return c


def link_tile(t, label, icon):
    c = Canvas(144, 48, t, label)
    c.path(cut_panel(.75, .75, 142.5, 46.5, 9), t["bg"], t["line2"], 1.5)
    c.path(khatam(24, 24, 9.5), stroke=t["accent_text"], sw=1.5)
    c.path(khatam(24, 24, 3.6), t["accent_text"])
    c.text(44, 29.5, label, 15.5, key="bold")
    return c


def closing(t, compact):
    alt = "One tile is missing. It could be your project. Write to contact.achrafelhasnaoui@gmail.com"
    c = Canvas(400, 430, t, alt) if compact else Canvas(846, 320, t, alt)
    c.panel(20)
    a = 57 if not compact else 50
    gx, gy = (a / 2 + 2, 6) if not compact else (0, 5)
    cols, rows = int(c.w // a + 2), int(c.h // a + 2)
    hole = (11, 2) if not compact else (5, 2)
    c.add('<g clip-path="url(#panel)">')
    for j in range(rows):
        for i in range(cols):
            x, y = gx + i * a, gy + j * a
            # quiet zone for the words, fading in toward the wall
            f = (x - 420) / 200 if not compact else (238 - y) / 120
            f = min(max(f, 0), 1)
            if (i, j) == hole or f <= 0:
                continue
            tone = (i * i * 3 + j * 5 + i * j * 2 + j * j * i) % 7
            fill = t["raised"] if tone else t["tint"]
            o = None if f == 1 else n(f)
            c.star(x, y, a / 2, fill, t["line2"], opacity=o)
            c.star(x, y, a * .25, "none", t["accent_text"] if tone == 0 else t["line2"], rot=22.5, opacity=o)
    hx, hy = gx + hole[0] * a, gy + hole[1] * a
    c.glow("void", opacity=.55)
    c.path(ring(hx, hy, a * 1.25), "url(#void)", style="animation:breathe 5s ease-in-out infinite")
    c.path(khatam(hx, hy, a / 2), t["bg"], t["accent"] if t["name"] == "dark" else t["accent_text"], 1.8, stroke_dasharray="4 3")
    # the loose tile: rests beside its place, and now and then tries it
    lx, ly = hx - a * 1.55, hy + a * .86
    piece = (f'<path d="{khatam(lx, ly, a / 2 - 1)}" fill="{t["accent"]}" stroke="{t["bg"]}" stroke-width="2"/>'
             f'<path d="{khatam(lx, ly, a * .25, 22.5)}" fill="none" stroke="#080B12" stroke-opacity=".55" stroke-width="1.2"/>')
    c.add(f'<g transform="rotate(14 {n(lx)} {n(ly)})"><g style="transform-origin:{n(lx)}px {n(ly)}px;animation:offer 9s ease-in-out infinite">{piece}</g></g>')
    r = radians(-14)
    dx, dy = hx - lx, hy - ly
    ux, uy = dx * cos(r) - dy * sin(r), dx * sin(r) + dy * cos(r)
    c.css.append("@keyframes breathe{50%{opacity:.45}}"
                 f"@keyframes offer{{0%,34%,100%{{transform:none}}52%,74%{{transform:translate({n(ux)}px,{n(uy)}px) rotate(-14deg)}}}}")
    c.add("</g>")
    x = 28 if compact else 48
    y = 296 if compact else 122
    s = 29 if compact else 38
    c.text(x, y, "One tile is missing.", s, key="bold", track=-.6)
    c.text(x, y + s * 1.2, "It could be yours.", s, t["accent_text"], key="bold", track=-.6)
    c.text(x, y + s * 1.2 + 38, "Bring the project. I will cut the piece.", 16, t["muted"])
    c.text(x, y + s * 1.2 + 66, "contact.achrafelhasnaoui@gmail.com", 14.5 if compact else 15, t["text"], "monob" if not compact else "mono")
    return c
