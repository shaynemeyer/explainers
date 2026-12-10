# Repository Instructions

## Language and Style

- **Use US English everywhere**: explainer prose, headings, anchor IDs, diagram labels, documentation, code identifiers and comments (`color`, `behavior`, `license`, `organization`, `labeled`, `gray`, `center`, etc.).
- Only preserve non-US spellings inside verbatim external quotes or external URLs.

## Git and Attribution

- **Never add AI attribution lines** (`Co-Authored-By`, `Claude-Session`, etc.) to git commit messages.
- Credit AI models on the website itself (`written_with` in each `explainer.json` and the site footer in `tools/build.py`), not in git history.
- Do not run `git commit` or `git push` unless explicitly requested.

## Building the Site

- After changing anything in `src/` or `tools/`, rebuild with:

  ```shell
  python3 tools/build.py --strict
  ```

- Never edit generated files (`index.html`, `<slug>/index.html`, `topics/`, `tags/`, `series/`, `browse/`, `search.json`, `404.html`) by hand. Edit `src/` and rebuild.

## Organizing Explainers

- Follow [TAXONOMY.md](TAXONOMY.md): one home `category`, optional `also_in` cross-listings, tags only from the vocabulary in `src/taxonomy.json`, series for reading order.
- Add new topics or tags to `src/taxonomy.json` rather than inventing them in an `explainer.json`.

## Writing Explainers

- Each `src/<slug>/page.html` is a complete, self-contained page. Diagrams are Mermaid (loaded from cdnjs, pinned version) or inline SVG.
- In Mermaid: never use `\n` in node labels (use a real line break inside the quotes), and never use `1.` `2.` list syntax in edge labels (use `(1)` `(2)`).
- Give every Mermaid diagram a "Copy Mermaid" button, as the existing explainers do.
- Wrap each part of the page in `<section id="...">` with an `<h2>`. The build turns these into the left "Contents" sidebar, so don't add a section nav of your own (any `<nav class="nav">` is removed from the built page).
- Cite sources in a "Learn more" section and a "Sources" footer line.

## Sourcing and Validation

Follow the same standard as the books repo: nothing is made up.

- Every factual claim gets a numbered citation (`[n]`, linking to `#ref-n`) to a numbered "References" list. Diagram captions list their sources too.
- Prefer primary sources: official docs, man pages, release notes, source code. Quote exact error messages from the source.
- Run commands yourself where possible and cite that as its own reference, saying what was checked, on what version and platform, and what was not checked.
- If a claim can't be backed by a reliable source, remove it or mark it **Unverified** on the page. Never present opinion or memory as fact.
- Before handing over: check every `[n]` resolves and every reference is cited, every link returns 200, and contrast passes WCAG 2.1 AA in light and dark themes.
- Run `python3 tools/check_quotes.py <slug>` to confirm every quoted phrase appears in a source it cites. It fetches the sources, so it runs by hand, not in the build or hook. Use quotation marks only for real quotes.
- `build.py --strict` enforces the first of these: it fails if a citation has no reference, a reference is never cited, references aren't numbered 1..n, or a page has no References list. Links and contrast still need checking by hand.

## Workflow for a New Explainer

Claude writes; the editor (the `author` in `explainer.json`) chooses the topic and reviews before publishing.

1. Scaffold it: `python3 tools/new.py <slug> --title "..." --category <path> [--tags a,b] [--also-in <path>]`. This creates a draft `explainer.json` and a placeholder `page.html`.
2. Research from primary sources (official docs, release notes) and record each one for "Learn more" and "Sources."
3. Write `page.html`, following the structure of an existing explainer.
4. Check that `written_with` names the model that wrote it (`new.py` fills in a default), then rebuild with `--strict` and fix every warning.
5. Hand it to the editor for review. Remove `"draft": true` only after the editor approves.
