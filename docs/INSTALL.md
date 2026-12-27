# Install

The repository `Achrafel88/Achrafel88` already exists and is empty, so nothing gets overwritten.

## 1. Push the files

Unzip the package, open a terminal in the `Achrafel88` folder, then run:

```bash
git init -b main
git config user.email "125829667+Achrafel88@users.noreply.github.com"
git add .
git commit -m "New profile"
git remote add origin https://github.com/Achrafel88/Achrafel88.git
git push -u origin main
```

The branch must be called `main`, because the image links in `README.md` point to it.
The repository must be public.

## 2. Let the workflow write

1. Open **Settings > Actions > General** in the repository.
2. Under **Workflow permissions**, choose **Read and write permissions** and save.
3. Open the **Actions** tab, choose **Redraw profile**, then **Run workflow**.

No personal token is needed. The workflow uses the one GitHub Actions provides.

## 3. Look at it

Open <https://github.com/Achrafel88>. Image changes can take about five minutes to appear, because GitHub caches raw files.

## Change something

| To change | Edit |
| --- | --- |
| Technologies and their stars | `data/stack.json` |
| Terminal text | `SESSION` in `scripts/forge/panels.py` |
| Project cards | `scripts/forge/projects.py`, and the links in `README.md` |
| Tagline, closing panel | `scripts/forge/brand.py` |
| Colours | `scripts/forge/theme.py` |

When you change words inside an image, update its `alt` text in `README.md` too.

To redraw on your computer (Python 3.10 or later):

```bash
pip install -r scripts/requirements.txt
python scripts/build_assets.py
python scripts/check.py
```

If you push the change without redrawing, the workflow redraws for you.

## If something looks wrong

- **Images are missing:** check that the branch is `main` and the repository is public.
- **The workflow fails on "Commit if something changed":** repeat step 2.
- **The data stopped updating:** GitHub pauses scheduled workflows after 60 days without repository activity. Open the Actions tab and enable it again.
