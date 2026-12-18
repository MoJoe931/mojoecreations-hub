#!/usr/bin/env python3
"""Create /go/<slug>/index.html for every slug in /go/links.json so pretty
links like https://mojoecreations.com/go/<slug> return HTTP 200 on GitHub Pages.
Each page is a copy of /go/index.html. Run after editing links.json."""
import json, shutil
from pathlib import Path
GO = Path(__file__).resolve().parent
links = json.loads((GO / "links.json").read_text())["links"]
made = 0
for slug in links:
    d = GO / slug
    d.mkdir(exist_ok=True)
    shutil.copyfile(GO / "index.html", d / "index.html")
    made += 1
# remove stale slug folders no longer in links.json
removed = 0
for d in GO.iterdir():
    if d.is_dir() and d.name not in links:
        shutil.rmtree(d)
        removed += 1
print(f"{made} slug pages in sync, {removed} stale removed")
