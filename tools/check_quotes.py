#!/usr/bin/env python3
"""Check that quoted phrases on an explainer page appear in the sources they cite.

    python3 tools/check_quotes.py <slug> [<slug> ...]

For every "quoted phrase" in a paragraph, list item, table cell or caption,
fetch the URL of each reference cited in that same block and look for the
phrase in the page text. A phrase passes if any cited source contains it.
Quotes whose cited references have no URL (local runs) are skipped.

Rendered pages don't always hold the text, so the checker also reads the raw
file behind a github.com blob URL (or a tree URL's README.md), since GitHub
loads file text with scripts, and any raw.githubusercontent.com Markdown file
a page links to (the OpenSearch docs link their source this way).
Hyphens, dashes, curly quotes, case and whitespace are ignored.

Fetched pages are cached in the system temp folder. Exits 1 if any quote is
missing from its sources.
"""
import hashlib
import html
import re
import sys
import tempfile
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent / "src"
CACHE = Path(tempfile.gettempdir()) / "explainers-quote-cache"
BLOCKS = {"p", "li", "td", "figcaption"}
SKIP = {"pre", "svg", "script", "style"}
MIN_LEN = 8


class Blocks(HTMLParser):
    """Collect the text and cited reference numbers of each prose block."""

    def __init__(self):
        super().__init__()
        self.blocks, self.refs = [], {}
        self.stack, self.skip, self.code = [], 0, None
        self.ref_id, self.divs = None, []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in SKIP:
            self.skip += 1
        if tag == "li" and (a.get("id") or "").startswith("ref-"):
            self.ref_id = a["id"][4:]
            self.refs[self.ref_id] = ""
            return
        if tag == "div":
            self.divs.append("callout" in (a.get("class") or "").split())
        if tag in BLOCKS or (tag == "div" and self.divs[-1]):
            self.stack.append({"text": "", "cites": set()})
        if tag == "code":
            self.code = ""
        if tag == "a" and "ref" in (a.get("class") or "").split() and self.stack:
            self.stack[-1]["cites"].add(a.get("href", "").removeprefix("#ref-"))

    def handle_endtag(self, tag):
        if tag in SKIP:
            self.skip -= 1
        if tag == "li" and self.ref_id:
            self.ref_id = None
            return
        if tag == "code" and self.code is not None:
            text = self.code if '"' not in self.code else " [code] "
            self.code = None
            self._add(text)
        is_callout = tag == "div" and self.divs and self.divs.pop()
        if (tag in BLOCKS or is_callout) and self.stack:
            self.blocks.append(self.stack.pop())

    def handle_data(self, data):
        if self.ref_id:
            self.refs[self.ref_id] += data
        elif self.skip:
            return
        elif self.code is not None:
            self.code += data
        else:
            self._add(data)

    def _add(self, text):
        if self.stack:
            self.stack[-1]["text"] += text


def normalize(text):
    """Fold case, quotes, dashes and whitespace so formatting doesn't matter."""
    text = html.unescape(text)
    text = text.translate(str.maketrans({"\u2018": "'", "\u2019": "'", "\u201c": '"', "\u201d": '"',
                                          "\u2011": " ", "\u2013": " ", "\u2014": " ", "-": " ", "\u00a0": " "}))
    text = re.sub(r"[`*_]", "", text)
    return re.sub(r"\s+", " ", text).strip().casefold()


def strip_html(raw):
    """Return the visible text of an HTML document."""
    raw = re.sub(r"(?s)<(script|style)\b.*?</\1>", " ", raw)
    return re.sub(r"<[^>]+>", " ", raw)


def fetch(url):
    """Fetch a URL once, caching the body on disk."""
    CACHE.mkdir(exist_ok=True)
    path = CACHE / hashlib.sha256(url.encode()).hexdigest()
    if not path.exists():
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=30) as r:
            path.write_bytes(r.read())
    return path.read_text(errors="replace")


def github_raw(url):
    """Return the raw.githubusercontent.com URL for a GitHub blob or tree URL, or None."""
    m = re.match(r"https://github\.com/([^/]+/[^/]+)/(blob|tree)/([^#?]+)", url)
    if not m:
        return None
    repo, kind, rest = m.groups()
    return f"https://raw.githubusercontent.com/{repo}/{rest}" + ("/README.md" if kind == "tree" else "")


def source_texts(url):
    """Yield normalized texts for a URL: the page, its raw GitHub file, then linked raw Markdown."""
    raw = fetch(url)
    yield normalize(strip_html(raw))
    if github_raw(url):
        yield normalize(fetch(github_raw(url)))
    for md in dict.fromkeys(re.findall(r"https://raw\.githubusercontent\.com/[^\"'\s]+\.md", raw)):
        yield normalize(fetch(md))


def ref_urls(refs):
    """Map reference number to the last URL in its text, if any."""
    out = {}
    for n, text in refs.items():
        urls = re.findall(r"https?://\S+", text)
        out[n] = urls[-1].rstrip(".,;)") if urls else None
    return out


def check(slug):
    """Return a list of (quote, cited refs) whose quote wasn't found."""
    parser = Blocks()
    parser.feed((SRC / slug / "page.html").read_text())
    urls = ref_urls(parser.refs)
    missing, checked, local = [], 0, 0
    for block in parser.blocks:
        for quote in re.findall(r'"([^"]+)"', block["text"]):
            if len(quote) < MIN_LEN:
                continue
            cites = sorted(block["cites"], key=int)
            web = [urls[n] for n in cites if urls.get(n)]
            if cites and not web:
                local += 1
                continue
            checked += 1
            needle = normalize(quote).rstrip(".,;:")
            if not any(needle in text for url in web for text in source_texts(url)):
                missing.append((quote, cites))
    print(f"{slug}: {checked} quotes checked, {local} skipped (local-run refs only), {len(missing)} not found")
    return missing


def main():
    """Check each slug given on the command line."""
    failed = False
    for slug in sys.argv[1:]:
        for quote, cites in check(slug):
            failed = True
            print(f'  NOT FOUND: "{quote}" in refs {", ".join(cites) or "(none cited)"}')
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
