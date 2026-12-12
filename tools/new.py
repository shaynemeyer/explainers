#!/usr/bin/env python3
"""Start a new explainer.

    python3 tools/new.py <slug> --title "Title" --category cloud/aws/ecs [--tags a,b] [--also-in x/y ...]

Creates src/<slug>/explainer.json (as a draft) and a placeholder src/<slug>/page.html.
"""
import argparse
import json
import re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"


def paths(tree, parent=None):
    for key, node in tree.items():
        p = f"{parent}/{key}" if parent else key
        yield p
        yield from paths(node.get("children", {}), p)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("slug")
    ap.add_argument("--title", required=True)
    ap.add_argument("--category", required=True)
    ap.add_argument("--tags", default="")
    ap.add_argument("--also-in", action="append", default=[], help="repeat, or comma-separate, for several topics")
    a = ap.parse_args()
    also_in = [c for v in a.also_in for c in v.split(",") if c]

    if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", a.slug):
        raise SystemExit("slug must be lowercase words joined by hyphens, e.g. deploying-to-ecs")
    tax = json.loads((SRC / "taxonomy.json").read_text())
    known = set(paths(tax["categories"]))
    for c in [a.category, *also_in]:
        if c not in known:
            raise SystemExit(f"unknown topic '{c}'. Add it to src/taxonomy.json first. Known topics:\n  " + "\n  ".join(sorted(known)))
    tags = [t for t in a.tags.split(",") if t]
    unknown = [t for t in tags if t not in tax.get("tags", {})]
    if unknown:
        raise SystemExit(f"unknown tag(s) {unknown}. Add them to the tags list in src/taxonomy.json first.")

    d = SRC / a.slug
    if d.exists():
        raise SystemExit(f"src/{a.slug} already exists")
    d.mkdir(parents=True)
    meta = {
        "title": a.title,
        "summary": "One or two sentences shown on cards and in search.",
        "category": a.category,
        "also_in": also_in,
        "tags": tags,
        "related": [],
        "sequence": 1,
        "author": "Shayne Meyer",
        "written_with": "Claude Opus 5.5",
        "date": date.today().isoformat(),
        "draft": True,
    }
    (d / "explainer.json").write_text(json.dumps(meta, indent=2) + "\n")
    (d / "page.html").write_text(f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{a.title}</title>
</head>
<body>
<h1>{a.title}</h1>
<p>Replace this file with the explainer page.</p>
</body>
</html>
""")
    print(f"created src/{a.slug}/explainer.json (draft) and src/{a.slug}/page.html")
    print('next: write page.html, fill in explainer.json, remove "draft", run python3 tools/build.py')


if __name__ == "__main__":
    main()
