#!/usr/bin/env python3
"""Draw every SVG in assets/ from data/*.json. Usage: python scripts/build_assets.py"""
import json
from pathlib import Path

from forge import brand, panels, projects
from forge.theme import THEMES

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"


def main():
    gh = json.loads((ROOT / "data/github.json").read_text())
    stack = json.loads((ROOT / "data/stack.json").read_text())
    stack.pop("_note", None)
    made = set()

    def save(t, name, canvas):
        p = OUT / t["name"] / f"{name}.svg"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(canvas.render(), encoding="utf-8")
        made.add(p)

    for t in THEMES:
        for compact in (False, True):
            sfx = "-compact" if compact else ""
            save(t, "hero" + sfx, brand.hero(t, compact))
            for slug, label, lit in (("work", "Selected work", 2), ("about", "About", 4), ("stack", "Stack", 6), ("year", "The year", 8)):
                save(t, f"divider-{slug}{sfx}", brand.divider(t, compact, label, lit))
            save(t, "about" + sfx, panels.about(t, compact))
            save(t, "astrolabe" + sfx, panels.astrolabe(t, compact, gh))
            save(t, "languages" + sfx, panels.languages(t, compact, gh))
            save(t, "project-plantvillage" + sfx, projects.plantvillage(t, compact))
            save(t, "project-aedev" + sfx, projects.aedev(t, compact))
            save(t, "closing" + sfx, brand.closing(t, compact))
        for name, techs in stack.items():
            save(t, "stack-" + name.split()[0].lower(), panels.stack(t, name, techs))
        for slug, fn in projects.TILES.items():
            save(t, f"project-{slug}", fn(t))
        for label in ("Portfolio", "LinkedIn", "Email", "Instagram"):
            save(t, f"link-{label.lower()}", brand.link_tile(t, label, None))
    for p in OUT.rglob("*.svg"):
        if p not in made:
            p.unlink()
    print(f"{len(made)} files, {sum(p.stat().st_size for p in made) / 1024:.0f} KB, "
          f"largest {max((p.stat().st_size, p.name) for p in made)}")


if __name__ == "__main__":
    main()
