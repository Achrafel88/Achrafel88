# Design notes

## One shape

Everything comes from the khatam, the eight-point star at the centre of Moroccan zellige.

- **Lettering.** ACHRAF and the AE monogram are drawn, not typed. They use only the directions a khatam is made of: 0, 45 and 90 degrees. In the monogram, the right leg of the A is the spine of the E.
- **Hero.** Eight cut pieces fly in and lock into the star. Then a pulse of light crosses the wall, one ring of tiles at a time. The wall is laid out from the star's centre, so every tile lines up with it.
- **Panels.** Corners are cut at 45 degrees, like tiles.
- **Section headings.** The star gains two of its eight pieces per section and is whole at the last one.
- **Closing panel.** One tile is missing from the wall.

## Data

- **Stack.** One star is one public repository whose manifest or imports use the technology. The list is in `data/stack.json`.
- **Astrolabe.** One turn is one year. The angle is the date, the ring is the weekday (Sunday inside, Saturday outside) and the size is the number of contributions. The thin line joins active days in order. It is left out above 90 active days, where it would become noise.
- **Languages.** 100 tiles, one per percent of code size. Repositories with committed libraries are skipped (`SKIP_LANGUAGES` in `scripts/fetch_data.py`).

`data/github.json` ships with a snapshot from 27 December 2026: contributions from the public profile, languages measured from the repositories. The workflow replaces it with GitHub's own figures, so the language split may shift slightly on the first run.

## GitHub's limits

- `README.md` has no CSS or JavaScript. Motion lives inside the SVG files.
- Text is converted to outlines, because GitHub blocks web fonts inside images. Every image has a title and alt text.
- Images are drawn in their finished state and motion plays on top, so the still version is complete. Motion stops for readers who ask for less of it.
- Wide panels have a separate phone version below 768 px. Small tiles wrap from two columns to one.
- Electric blue is too pale for text on a light background, so the light theme uses a darker blue for words and thin lines.

## Security

- The workflow uses only the temporary token GitHub gives each run, limited to writing this repository's contents.
- Actions are pinned to full commit hashes and Python packages to file hashes.
- `scripts/check.py` rejects any SVG with scripts or outside links.

## Structure

```
README.md
assets/dark, assets/light    generated, do not edit by hand
data/github.json             written by the workflow
data/stack.json              edited by hand
scripts/fetch_data.py        reads the GitHub API
scripts/build_assets.py      draws every SVG
scripts/check.py             stops a broken build
scripts/forge/               geometry, colours, canvas, panels
scripts/fonts/               Instrument Sans, JetBrains Mono, Reem Kufi (OFL)
.github/workflows/profile.yml
```
