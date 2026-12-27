"""Khatam geometry: the eight-point star, its tiling, and lettering cut from it."""
from math import cos, pi, sin, radians

INNER = cos(pi / 4) / cos(pi / 8)  # inner/outer radius of the {8/2} star


def n(v):
    s = f"{v:.2f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def poly(pts, close=True):
    return "M" + "L".join(f"{n(x)} {n(y)}" for x, y in pts) + ("Z" if close else "")


def polar(cx, cy, r, deg):
    a = radians(deg)
    return cx + r * cos(a), cy + r * sin(a)


def khatam_pts(cx, cy, r, rot=0):
    return [polar(cx, cy, r if i % 2 == 0 else r * INNER, rot + i * 22.5) for i in range(16)]


def khatam(cx, cy, r, rot=0):
    return poly(khatam_pts(cx, cy, r, rot))


def kite(cx, cy, r, i, rot=-90):
    """One of the eight pieces a khatam is cut into."""
    a = rot + i * 45
    q = r * INNER
    return poly([(cx, cy), polar(cx, cy, q, a - 22.5), polar(cx, cy, r, a), polar(cx, cy, q, a + 22.5)])


def star_polygon(cx, cy, r, p, q, rot=-90):
    """Every chord of the {p/q} star polygon, as one path."""
    v = [polar(cx, cy, r, rot + 360 * i / p) for i in range(p)]
    return "".join(poly([v[i], v[(i + q) % p]], False) for i in range(p))


def ring(cx, cy, r):
    return f"M{n(cx - r)} {n(cy)}a{n(r)} {n(r)} 0 1 0 {n(2 * r)} 0a{n(r)} {n(r)} 0 1 0 {n(-2 * r)} 0"


def cut_panel(x, y, w, h, c=14):
    """A panel whose corners are cut at 45 degrees, like a tile."""
    return poly([(x + c, y), (x + w - c, y), (x + w, y + c), (x + w, y + h - c),
                 (x + w - c, y + h), (x + c, y + h), (x, y + h - c), (x, y + c)])


# Lettering on a 100-unit-high grid. Only 0, 45 and 90 degree strokes,
# the same three directions a khatam is made of. (width, [polylines])
C = 26
E = 107.5  # open stems run half a stroke further, so they end level with the bars
LETTERS = {
    "A": (68, [[(0, E), (0, C), (C, 0), (68 - C, 0), (68, C), (68, E)], [(0, 62), (68, 62)]]),
    "C": (62, [[(62, 0), (C, 0), (0, C), (0, 100 - C), (C, 100), (62, 100)]]),
    "H": (66, [[(0, -7.5), (0, E)], [(66, -7.5), (66, E)], [(0, 50), (66, 50)]]),
    "R": (66, [[(0, E), (0, 0), (42, 0), (66, 24), (66, 34), (42, 58), (0, 58)],
               [(30, 58), (66, 94), (66, E)]]),
    "F": (60, [[(60, 0), (0, 0), (0, E)], [(0, 50), (50, 50)]]),
}


def lettering(word, x, y, h, gap=26):
    """Return [(path, letter_index)] for `word`, plus the total width."""
    k, out = h / 100, []
    for i, ch in enumerate(word):
        w, strokes = LETTERS[ch]
        for s in strokes:
            out.append((poly([(x + px * k, y + py * k) for px, py in s], False), i))
        x += (w + gap) * k
    return out, x - gap * k


def monogram(cx, cy, h):
    """AE in one move: the right leg of the A is the spine of the E."""
    k = h / 100
    x0, y0 = cx - 55 * k, cy - 50 * k
    P = lambda *pts: poly([(x0 + a * k, y0 + b * k) for a, b in pts], False)
    return [P((0, 105.5), (0, 30), (30, 0), (110, 0)),
            P((56, 0), (56, 100), (110, 100)),
            P((-5.5, 54), (100, 54))]
