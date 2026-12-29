#!/usr/bin/env python3
"""Create /go/<slug>/index.html for every slug in /go/links.json so pretty
links like https://mojoecreations.com/go/<slug> return HTTP 200 on GitHub Pages.
Each page is a copy of /go/index.html. Run after editing links.json.

Since Dec 29, 2026 each slug page also gets static social preview tags
(og:title, og:description, og:image, og:url, twitter:card=summary_large_image)
from /go/og.json, because link-preview crawlers (Bluesky, Facebook, etc.) do
not run JavaScript. Pages stay noindex, nofollow. A slug missing from og.json
falls back to the site-wide preview (logo image)."""
import html, json, shutil
from pathlib import Path

GO = Path(__file__).resolve().parent
ROOT = GO.parent
SITE = "https://mojoecreations.com"
links = json.loads((GO / "links.json").read_text())["links"]
og_file = GO / "og.json"
og = json.loads(og_file.read_text())["pages"] if og_file.exists() else {}
template = (GO / "index.html").read_text()

MARK_START = "  <!-- social preview: written by go/sync_pages.py from go/og.json -->\n"
MARK_END = "  <!-- /social preview -->\n"


def image_size(path):
    try:
        from PIL import Image
        with Image.open(ROOT / path.lstrip("/")) as im:
            return im.size
    except Exception:
        return None


def preview_block(slug):
    meta = og.get(slug, {})
    title = meta.get("title") or "Mojoe Creations"
    if "Mojoe Creations" not in title:
        title = f"{title} | Mojoe Creations"
    desc = meta.get("description") or "Original shirts, prints, books and free printables by Mojoe D of Mojoe Creations."
    image = meta.get("image") or "/assets/og-image.jpg"
    if not (ROOT / image.lstrip("/")).exists():
        image = "/assets/og-image.jpg"
    e = lambda s: html.escape(s, quote=True)
    lines = [
        f'<meta name="description" content="{e(desc)}" />',
        '<meta property="og:type" content="website" />',
        '<meta property="og:site_name" content="Mojoe Creations" />',
        f'<meta property="og:url" content="{SITE}/go/{slug}/" />',
        f'<meta property="og:title" content="{e(title)}" />',
        f'<meta property="og:description" content="{e(desc)}" />',
        f'<meta property="og:image" content="{SITE}{image}" />',
    ]
    size = image_size(image)
    if size:
        lines.append(f'<meta property="og:image:width" content="{size[0]}" />')
        lines.append(f'<meta property="og:image:height" content="{size[1]}" />')
    lines += [
        f'<meta property="og:image:alt" content="{e(meta.get("title") or "Mojoe Creations")}" />',
        '<meta name="twitter:card" content="summary_large_image" />',
        f'<meta name="twitter:title" content="{e(title)}" />',
        f'<meta name="twitter:description" content="{e(desc)}" />',
        f'<meta name="twitter:image" content="{SITE}{image}" />',
    ]
    block = MARK_START + "".join(f"  {l}\n" for l in lines) + MARK_END
    page = template
    # product-specific <title> as well (still noindex)
    import re
    page = re.sub(r"<title>.*?</title>", f"<title>{e(title)}</title>", page, count=1, flags=re.S)
    return page.replace("</head>", block + "</head>", 1)


made = 0
for slug in links:
    d = GO / slug
    d.mkdir(exist_ok=True)
    (d / "index.html").write_text(preview_block(slug))
    made += 1
# remove stale slug folders no longer in links.json
removed = 0
for d in GO.iterdir():
    if d.is_dir() and d.name not in links:
        shutil.rmtree(d)
        removed += 1
missing = [s for s in links if s not in og]
print(f"{made} slug pages in sync, {removed} stale removed, {len(missing)} without og.json entry (site fallback)")
if missing:
    print("  fallback:", ", ".join(missing))
