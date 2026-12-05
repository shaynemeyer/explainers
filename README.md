# Shayne Meyer's Visual Explainers

Short, visual deep dives into cloud, infrastructure and developer tooling, hosted on GitHub Pages at
[shaynemeyer.github.io/explainers](https://shaynemeyer.github.io/explainers/). The companion to
[the books site](https://shaynemeyer.github.io/books/).

| Explainer                        | Topic                                              | Series                        |
| -------------------------------- | -------------------------------------------------- | ----------------------------- |
| How Podman runs on Macs          | Infrastructure › Containers › Podman               | Podman under the hood, part 1 |
| How Podman runs on Windows       | Infrastructure › Containers › Podman               | Podman under the hood, part 2 |
| Docker to Podman                 | Infrastructure › Containers › Podman (also Docker) | Docker to Podman, part 1      |
| Docker Desktop to Podman Desktop | Infrastructure › Containers › Podman (also Docker) | Docker to Podman, part 2      |

## How the site fits together

```mermaid
flowchart TB
  subgraph SRC["src/ (what you edit)"]
    TAX["taxonomy.json
topics, series, tag vocabulary"]
    EJ["slug/explainer.json
title, topic, tags, related"]
    PH["slug/page.html
the explainer itself"]
  end
  B["tools/build.py"]
  subgraph OUT["generated (commit these)"]
    EP["slug/index.html
page + site header and footer"]
    IDX["index.html, topics/, tags/,
series/, browse/, 404.html"]
    SJ["search.json"]
  end
  TAX --> B
  EJ --> B
  PH --> B
  B --> EP
  B --> IDX
  B --> SJ
  A["assets/
site.css, site.js, fonts"] -. "used by" .-> EP
  A -. "used by" .-> IDX
```

## Layout

```
index.html                 home (generated)
<slug>/index.html          one folder per explainer (generated); URLs never include the topic,
                           so recategorizing doesn't break links
topics/…/index.html        one page per topic that has content (generated)
tags/…/index.html          one page per tag in use (generated)
series/…/index.html        one page per series (generated)
browse/index.html          every explainer, filterable by topic, tags and text (generated)
search.json                search index for assets/site.js (generated)
404.html                   (generated)
assets/
  site.css                 styles for the site pages
  explainer-chrome.css     the header bar and footer added to each explainer
  site.js                  search, browse filters, light/dark toggle
  favicon.svg
  fonts/                   Archivo, Source Serif 4, JetBrains Mono (SIL OFL, licenses included)
src/
  taxonomy.json            site settings, topic tree, series, tag vocabulary
  <slug>/explainer.json    metadata for one explainer
  <slug>/page.html         the explainer: a complete, self-contained HTML page
tools/
  build.py                 builds everything above from src/
  new.py                   starts a new explainer
TAXONOMY.md                how to pick topics, cross-listings, tags and series
.nojekyll                  tells GitHub Pages to serve files as they are
LICENSE                    MIT, for the code
LICENSE-content            CC BY 4.0, for the explainer content
```

## Build

Python 3.8 or later, standard library only:

```sh
python3 tools/build.py            # warns about unknown topics, tags or links
python3 tools/build.py --strict   # same, but exits non-zero on any warning
```

Preview locally with the same `/explainers/` path GitHub Pages uses (this serves the parent folder):

```sh
cd .. && python3 -m http.server 8000
# open http://localhost:8000/explainers/
```

## Add an explainer

1. Start it:
   ```sh
   python3 tools/new.py deploying-to-ecs --title "Deploying containers to ECS" --category cloud/aws/ecs
   ```
   This creates `src/deploying-to-ecs/explainer.json` (with `"draft": true`) and a placeholder `page.html`.
2. Replace `page.html` with the explainer: one self-contained HTML page with its own `<head>`, `<body>` and styles.
   The build adds the site header and footer; don't add them yourself.
3. Fill in `explainer.json` (see below), choosing the topic, tags and cross-listings with [TAXONOMY.md](TAXONOMY.md).
4. If it belongs in a series, add its slug to that series' `items` in `src/taxonomy.json`.
5. Remove `"draft": true`, run `python3 tools/build.py`, preview, and commit.

### explainer.json

```json
{
  "title": "Deploying containers to ECS",
  "summary": "One or two sentences shown on cards and in search.",
  "category": "cloud/aws/ecs",
  "also_in": ["infrastructure/containers"],
  "tags": ["containers", "networking", "deep-dive"],
  "related": ["docker-to-podman"],
  "sequence": 1,
  "author": "Shayne Meyer",
  "written_with": "Claude Opus 5.5",
  "date": "2026-12-05"
}
```

| Field              | Meaning                                                                       |
| ------------------ | ----------------------------------------------------------------------------- |
| `category`         | The one home topic: a path from `taxonomy.json`. Sets breadcrumbs.            |
| `also_in`          | Other topics where it's cross-listed. Optional.                               |
| `tags`             | From the vocabulary in `taxonomy.json`.                                       |
| `related`          | Slugs to suggest in the footer. Optional; the footer fills in by shared tags. |
| `date`, `sequence` | Newest first; `sequence` breaks ties on the same day.                         |
| `draft`            | `true` keeps it out of the build.                                             |

## Publish

In the GitHub repo: Settings → Pages → Build and deployment → Source: **Deploy from a branch**, branch `main`, folder `/ (root)`.

## License

- Explainer content (`src/*/page.html`, `src/*/explainer.json` and the generated pages): [CC BY 4.0](LICENSE-content)
- Code (`tools/`, `assets/*.css`, `assets/*.js`): [MIT](LICENSE)
- Fonts in `assets/fonts/`: SIL Open Font License, see the license files there
