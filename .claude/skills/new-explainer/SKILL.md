---
name: new-explainer
description: Scaffold, research, write and check a new explainer for this site. Use when the editor asks for a new explainer or names a backlog idea by number.
argument-hint: "[idea number or topic]"
hooks:
  PostToolUse:
    - matcher: "Edit|Write"
      hooks:
        - type: command
          command: 'python3 "${CLAUDE_PROJECT_DIR}"/tools/check_pages.py'
---

Write a new explainer for: $ARGUMENTS

1. If that is a number, read its row in `docs/ai-explainer-ideas.md` (or `docs/observability-explainer-ideas.md` if the editor says so). The row names the home topic and the main sources.
2. Choose a slug, a title, one home `category`, 3 to 8 tags and any `also_in`, using only topics and tags in `src/taxonomy.json` (rules in `TAXONOMY.md`). Then scaffold:
   `python3 tools/new.py <slug> --title "..." --category <path> --tags a,b --also-in <path>`
3. Research from primary sources: official docs, release notes, source code. Run commands yourself where you can. Give each source a numbered reference, and write down what you ran, on which version and platform, and what you did not check.
4. Write `src/<slug>/page.html` by copying the structure and CSS of the newest explainer in the same series. Use plenty of visuals: an SVG or Mermaid diagram in most sections, each Mermaid one with a "Copy Mermaid" button and each caption citing its sources. Mark any claim you can't source as **Unverified**.
5. A hook runs `tools/check_pages.py` after every edit. If it prints a warning, fix it before you go on.
6. Rebuild with `python3 tools/build.py --strict` and fix every warning. Check every link returns 200 and that contrast passes WCAG 2.1 AA in both themes.
   Run `python3 tools/check_quotes.py <slug>`: every "quoted phrase" must appear in a source it cites. Fix the quote or the citation. Don't put quotation marks around words that aren't a quote; reword them or use `<i>`.
7. Mark the idea **Draft** in the backlog and hand the page to the editor. Leave `"draft": true` until the editor approves.
