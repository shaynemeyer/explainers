#!/usr/bin/env python3
"""Check every explainer page's citations and metadata, drafts included.

    python3 tools/check_pages.py

Importing build already checks published pages (citations, topics, tags,
related links) but skips drafts, so this also runs check_citations on each
draft's page.html. The new-explainer hooks in Claude Code and Kiro call it
after each edit. Exits 2 when anything is wrong, with the warnings on stderr,
so the agent sees them.
"""
import contextlib
import os
import sys

with open(os.devnull, "w") as quiet, contextlib.redirect_stdout(quiet):
    import build

for page in sorted(build.SRC.glob("*/page.html")):
    if page.parent.name not in build.BY_SLUG:
        build.check_citations(page.parent.name, page.read_text())
sys.exit(2 if build.WARN else 0)
