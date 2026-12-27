"""A tiny SVG canvas. Text is shaped with HarfBuzz and drawn as outlines, so it looks
the same on every device and needs no font inside GitHub's image sandbox."""
from functools import lru_cache
from html import escape
from pathlib import Path

import uharfbuzz as hb
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

from .geometry import cut_panel, khatam, kite, n

FONTS = Path(__file__).resolve().parent.parent / "fonts"
FACES = {
    "sans": "InstrumentSans-Medium", "bold": "InstrumentSans-SemiBold",
    "mono": "JetBrainsMono-Regular", "monob": "JetBrainsMono-SemiBold",
    "arabic": "ReemKufi-SemiBold",
}


@lru_cache(None)
def face(key):
    path = FONTS / f"{FACES[key]}.ttf"
    tt = TTFont(path)
    font = hb.Font(hb.Face(hb.Blob.from_file_path(str(path))))
    return tt.getGlyphSet(), tt.getGlyphOrder(), tt["head"].unitsPerEm, font, tt.getBestCmap()


@lru_cache(None)
def shape(key, s):
    _, _, _, font, cmap = face(key)
    missing = [c for c in s if ord(c) not in cmap]
    if missing:
        raise ValueError(f"{FACES[key]} has no glyph for {missing} in {s!r}")
    buf = hb.Buffer()
    buf.add_str(s)
    buf.guess_segment_properties()
    hb.shape(font, buf, {"liga": False, "calt": False} if key != "arabic" else {})
    return [(i.codepoint, p.x_advance, p.x_offset, p.y_offset)
            for i, p in zip(buf.glyph_infos, buf.glyph_positions)]


@lru_cache(None)
def outline(key, gid):
    gs, order, *_ = face(key)
    pen = SVGPathPen(gs, ntos=lambda v: str(round(v)))
    gs[order[gid]].draw(pen)
    return pen.getCommands()


def measure(s, size, key="sans", track=0):
    return sum(g[1] for g in shape(key, s)) * size / face(key)[2] + track * max(len(s) - 1, 0)


class Canvas:
    def __init__(self, w, h, theme, title, desc=""):
        self.w, self.h, self.t = w, h, theme
        self.title, self.desc = title, desc
        self.out, self.defs, self.css, self.glyphs = [], [], [], {}
        self.stars = {}
        self.gutter = 0  # transparent strip under small tiles, so stacked rows do not touch

    def add(self, s):
        self.out.append(s)

    def path(self, d, fill="none", stroke=None, sw=1, **kw):
        a = f' fill="{fill}"'
        if stroke:
            a += f' stroke="{stroke}" stroke-width="{n(sw)}"'
        for k, v in kw.items():
            if v is not None:
                a += f' {k.rstrip("_").replace("_", "-")}="{n(v) if isinstance(v, float) else v}"'
        self.add(f'<path d="{d}"{a}/>')

    def star(self, x, y, r, fill="none", stroke=None, sw=1, rot=0, **kw):
        """A khatam drawn once in <defs> and placed as often as needed."""
        ref = self.stars.setdefault((round(r, 2), rot), f"k{len(self.stars)}")
        a = f' fill="{fill}"' + (f' stroke="{stroke}" stroke-width="{n(sw)}"' if stroke else "")
        a += "".join(f' {k.rstrip("_").replace("_", "-")}="{v}"' for k, v in kw.items() if v is not None)
        self.add(f'<use href="#{ref}" x="{n(x)}" y="{n(y)}"{a}/>')

    def rect(self, x, y, w, h, fill, **kw):
        self.path(f"M{n(x)} {n(y)}h{n(w)}v{n(h)}h{n(-w)}z", fill, **kw)

    def text(self, x, y, s, size, fill=None, key="sans", anchor="start", track=0, cls=None):
        """Draw a line of text and return its width."""
        fill = fill or self.t["text"]
        width = measure(s, size, key, track)
        x -= {"start": 0, "middle": width / 2, "end": width}[anchor]
        k = size / face(key)[2]
        pen, uses = 0, []
        for gid, adv, dx, dy in shape(key, s):
            d = outline(key, gid)
            if d:
                ref = self.glyphs.setdefault((key, gid), (f"g{len(self.glyphs)}", d))[0]
                yy = f' y="{round(dy)}"' if dy else ""
                uses.append(f'<use href="#{ref}" x="{round(pen + dx)}"{yy}/>')
            pen += adv + track / k
        c = f' class="{cls}"' if cls else ""
        self.add(f'<g{c}><g fill="{fill}" transform="matrix({k:.5f} 0 0 {-k:.5f} {n(x)} {n(y)})">{"".join(uses)}</g></g>')
        return width

    def panel(self, c=14):
        """Background tile: cut corners, hairline edge."""
        self.path(cut_panel(.5, .5, self.w - 1, self.h - 1, c), self.t["bg"], self.t["line"], 1)
        self.defs.append(f'<clipPath id="panel"><path d="{cut_panel(1, 1, self.w - 2, self.h - 2, c)}"/></clipPath>')

    def tiling(self, a, pid="tiling", sw=1, color=None, ox=0, oy=0):
        """Star-and-cross zellige as a repeating pattern of period `a`."""
        r = a / 2
        self.defs.append(
            f'<pattern id="{pid}" width="{n(a)}" height="{n(a)}" x="{n(ox)}" y="{n(oy)}" patternUnits="userSpaceOnUse">'
            f'<path d="{khatam(r, r, r)}{khatam(r, r, r * .5, 22.5)}" fill="none" stroke="{color or self.t["line2"]}" stroke-width="{n(sw)}"/></pattern>')

    def fade(self, mid, stops, x1=0, y1=0, x2=1, y2=0):
        s = "".join(f'<stop offset="{o}" stop-color="#fff" stop-opacity="{v}"/>' for o, v in stops)
        self.defs.append(
            f'<linearGradient id="{mid}-g" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{s}</linearGradient>'
            f'<mask id="{mid}" maskUnits="userSpaceOnUse" x="0" y="0" width="{self.w}" height="{self.h}">'
            f'<rect width="{self.w}" height="{self.h}" fill="url(#{mid}-g)"/></mask>')

    def glow(self, gid, color=None, opacity=None):
        o = self.t["glow"] if opacity is None else opacity
        c = color or self.t["accent"]
        self.defs.append(
            f'<radialGradient id="{gid}"><stop stop-color="{c}" stop-opacity="{o}"/>'
            f'<stop offset=".5" stop-color="{c}" stop-opacity="{round(o * .3, 3)}"/>'
            f'<stop offset="1" stop-color="{c}" stop-opacity="0"/></radialGradient>')

    def star8(self, cx, cy, r, lit, sw=1):
        """A khatam cut in eight pieces, `lit` of them set."""
        t = self.t
        for i in range(8):
            on = i < lit
            self.path(kite(cx, cy, r, i), t["accent"] if on else "none",
                      t["bg"] if on and t["name"] == "dark" else t["accent_text"] if on else t["line2"], sw,
                      stroke_linejoin="round")

    def render(self):
        t = self.t
        glyphs = "".join(f'<path id="{i}" d="{d}"/>' for i, d in self.glyphs.values())
        glyphs += "".join(f'<path id="{i}" d="{khatam(0, 0, r, rot)}"/>' for (r, rot), i in self.stars.items())
        css = ""
        if self.css:
            # Every element is drawn in its finished state. Motion only plays on top of it,
            # so a renderer without CSS animation, or a reader who prefers less motion,
            # still gets the complete picture.
            css = "<style>" + "".join(self.css) + \
                  "@media(prefers-reduced-motion:reduce){*{animation:none!important}.fx{display:none}}</style>"
        d = f"<desc>{escape(self.desc)}</desc>" if self.desc else ""
        h = self.h + self.gutter
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{h}" viewBox="0 0 {self.w} {h}" '
                f'role="img" aria-labelledby="t"><title id="t">{escape(self.title)}</title>{d}'
                f'<defs>{glyphs}{"".join(self.defs)}</defs>{css}{"".join(self.out)}</svg>\n')
