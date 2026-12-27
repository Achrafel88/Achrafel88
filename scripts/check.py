#!/usr/bin/env python3
"""Fail the build if an asset would break on GitHub."""
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LIMIT = 80 * 1024
problems = []

files = {p.relative_to(ROOT).as_posix(): p for p in (ROOT / "assets").rglob("*.svg")}
for rel, p in files.items():
    src = p.read_text(encoding="utf-8")
    try:
        ET.fromstring(src)
    except ET.ParseError as e:
        problems.append(f"{rel}: not valid XML ({e})")
    if re.search(r"<script|<foreignObject|<image|@import|url\(http|href=\"(?!#)|\bon\w+=", src):
        problems.append(f"{rel}: uses something GitHub strips or blocks")
    if re.search(r"\bnan\b|\binf\b", src):
        problems.append(f"{rel}: broken number")
    if "<title" not in src:
        problems.append(f"{rel}: no title")
    if "@keyframes" in src and "prefers-reduced-motion" not in src:
        problems.append(f"{rel}: ignores reduced motion")
    if len(src) > LIMIT:
        problems.append(f"{rel}: {len(src) // 1024} KB is over the limit")
    twin = rel.replace("/dark/", "/light/") if "/dark/" in rel else rel.replace("/light/", "/dark/")
    if twin not in files:
        problems.append(f"{rel}: missing in the other theme")

readme = (ROOT / "README.md").read_text(encoding="utf-8")
used = set(re.findall(r"/main/(assets/[\w./-]+)", readme))
problems += [f"README.md links to missing {u}" for u in sorted(used - set(files))]
problems += [f"README.md: image without alt text: {t[:90]}" for t in re.findall(r"<img[^>]*>", readme) if not re.search(r'alt="[^"]+"', t)]

if problems:
    sys.exit("\n".join(problems))
print(f"{len(files)} assets are fine, {len(used)} used in README.md.")
