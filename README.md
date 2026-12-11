# Harness Docs

Unofficial mirrors of the official docs for popular AI coding-agent harnesses, published at **https://jaykv.github.io/docs/**.

Each harness gets **its own site in its own folder**, styled after its original docs, with **search that covers only that harness**. The front page links to each one.

| Harness | Folder | Original built with | Docs pulled from |
|---|---|---|---|
| Claude Code | `/claude-code/` | Mintlify | `llms.txt` (Markdown pages) |
| Codex | `/codex/` | Astro (OpenAI) | `llms.txt` |
| Antigravity | `/antigravity/` | Astro Starlight | `llms.txt` |
| OpenCode | `/opencode/` | custom | `llms.txt` |
| Pi | `/pi/` | custom (CSS modules) | repo `packages/coding-agent/docs` |
| Oh My Pi | `/oh-my-pi/` | custom (Tailwind) | `llms.txt` |
| Hermes Agent | `/hermes/` | Fumadocs | `llms.txt` |
| Aider | `/aider/` | Jekyll just-the-docs | repo `aider/website/docs` |

Everything re-syncs every 6 hours.

## Download the whole site

Every deploy also packages the complete static site (all harnesses + front page) as **`harness-docs-site.zip`**:

- latest release: [releases/latest](https://github.com/jaykv/docs/releases/latest), direct file: https://github.com/jaykv/docs/releases/latest/download/harness-docs-site.zip
- any earlier build: [all releases](https://github.com/jaykv/docs/releases), one per built commit, tagged `site-<UTC date>-<time>-<commit>` (e.g. `site-20261211-0344-bd12ba2`), or
- from the site itself: https://jaykv.github.io/docs/harness-docs-site.zip

Unzip and serve it with any static server, e.g. `python3 -m http.server -d harness-docs 8000`.

## How it works

```
sources.yaml
   │
   ├─ scripts/sync.py        → mirror/<slug>/*.md        exact upstream Markdown (committed)
   ├─ scripts/navscrape.mjs  → mirror/<slug>/_nav.json   the official sidebar + header tabs, copied
   │
   └─ scripts/site.py        → out/<slug>/…              one static site per harness, themes/<slug>/
                               out/index.html            front page
      pagefind (per folder)  → out/<slug>/pagefind/      that harness's own search index
```

- **Content**: `mirror/` holds the docs exactly as each project publishes them. `scripts/mdx.py` turns Mintlify/Starlight/Docusaurus components (callouts, tabs, steps, cards) into plain Markdown at build time.
- **Navigation**: the sync job opens each official site in Chrome, opens every collapsed group and copies the sidebar tree and header tabs, so ours keeps the same order and grouping. Pages that exist in the mirror but not in the official sidebar go under **More pages**; sidebar links to pages we don't mirror go to the original site (marked ↗).
- **Missing pieces**: pages the official sidebar links to but `llms.txt` leaves out are mirrored too. Where a Markdown twin drops a component's data (Codex's `<ConfigTable>` flag tables), the tables are read from the rendered page into `mirror/<slug>/_fills.json` and put back at build time; Codex's per-surface blocks (App / Web / CLI / IDE) become tabs.
- **Changelogs**: [`/changelog/`](https://jaykv.github.io/docs/changelog/) has every harness's release notes, with a version list, a "Jump to" menu and newer/older links (or `j`/`k`). Each comes from where its makers publish it, set under `changelog:` in `sources.yaml`: GitHub releases (Codex, OpenCode, Oh My Pi, Hermes), a changelog file in the repo (Pi, Aider) or the changelog page this repo already mirrors (Claude Code, Antigravity). `scripts/changelogs.py` splits them into one entry per version in `changelogs/<slug>.json`.
- **Caching**: each sync asks for every page where it was found last time, with the last `ETag`/`Last-Modified` (kept in an Actions cache, not the repo), so unchanged pages come back as `304`s; git sources are skipped when `git ls-remote` shows the same commit. A sidebar is only re-read when that harness's page list changes, or once it's a week old. A run that finds nothing new commits nothing and publishes no release. Run the workflow by hand with **fresh** ticked to ignore all of this.
- **Themes**: `themes/<slug>/` (template, CSS, fonts) on top of `themes/_shared/` (layout, search modal, copy buttons, TOC highlight, dark mode, mobile menu). Logos and proprietary fonts aren't copied; the nearest open fonts are used.
- **Search**: Pagefind, one index per harness, opened with the search box, <kbd>Ctrl</kbd>/<kbd>⌘</kbd>+<kbd>K</kbd> or <kbd>/</kbd>.

## Checking the look against the originals

`.github/workflows/shots.yml` runs after every deploy: it screenshots each page pair in `screens.yaml` (the official page and ours), records the original's fonts, colours and sizes, and force-pushes side-by-side images to the **`shots`** branch (`<slug>-<n>-compare.png`). Tune `themes/<slug>/assets/theme.css` until the pairs match.

## Add a harness

1. Add it to `sources.yaml` (`type: llms` with an `index`, or `type: git` with `repo`/`path`), plus `theme`, `site_base` and `nav_start`.
2. Copy a theme folder from `themes/` that's closest, and add a pair to `screens.yaml`.
3. Push. The workflow syncs, copies the sidebar, builds, deploys and screenshots.

## Run locally

```bash
pip install -r requirements.txt
python scripts/sync.py pi            # fetch one harness (or all, with no argument)
python scripts/changelogs.py         # release notes for /changelog/ (set GITHUB_TOKEN for GitHub releases)
python scripts/site.py --out out     # build every site
npx pagefind --site out --glob "pi/**/*.html" --output-subdir pi/pagefind
python -m http.server -d out 8000    # http://localhost:8000
```

## License

Tooling (scripts, themes, workflows): MIT, see `LICENSE`. Mirrored docs belong to their authors under their own terms, see `NOTICE.md`.
