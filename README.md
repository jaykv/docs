# Stack Docs

Unofficial mirrors of the official docs for the tools in a developer's stack, published at **https://jaykv.github.io/docs/**. (This site was called Agent Docs until December 2026.)

The tools are grouped into **sections**, set at the top of `sources.yaml`:

- **Coding agents**: AI agents that read and write code for you (Claude Code, Codex, Antigravity, OpenCode, Pi, Oh My Pi, Hermes Agent, Aider, fx).
- **Agent workspaces**: terminals and apps for running and watching coding agents (T3 Code, Herdr, Tern).

Each tool gets **its own site in its own folder**, styled after its original docs, with its own search (or search across all of them). The front page lists the tools section by section, and a bar across the top of every page jumps to any tool (grouped the same way) and to its changelog; it slides away while you scroll down and comes back when you scroll up.

The site **works with no internet** (it's made to be dropped into an air-gapped network): fonts, images and videos are stored with it, and nothing loads from another site. Links in the docs that point elsewhere are kept as they are, marked ↗, and drawn dotted when that site doesn't answer from your network.

**For AI agents**, everything is also plain Markdown: start at [`/llms.txt`](https://jaykv.github.io/docs/llms.txt).

| Tool | Section | Folder | Original built with | Docs pulled from |
|---|---|---|---|---|
| Claude Code | Coding agents | `/claude-code/` | Mintlify | `llms.txt` (Markdown pages) |
| Codex | Coding agents | `/codex/` | Astro (OpenAI) | `llms.txt` |
| Antigravity | Coding agents | `/antigravity/` | Astro Starlight | `llms.txt` |
| OpenCode | Coding agents | `/opencode/` | custom | `llms.txt` |
| Pi | Coding agents | `/pi/` | custom (CSS modules) | repo `packages/coding-agent/docs` |
| Oh My Pi | Coding agents | `/oh-my-pi/` | custom (Tailwind) | `llms.txt` |
| Hermes Agent | Coding agents | `/hermes/` | Fumadocs | `llms.txt` |
| Aider | Coding agents | `/aider/` | Jekyll just-the-docs | repo `aider/website/docs` |
| fx | Coding agents | `/fx/` | Next.js (Vercel) | `llms.txt` |
| T3 Code | Agent workspaces | `/t3code/` | Astro (Blume) | repo `docs/user` |
| Herdr | Agent workspaces | `/herdr/` | Astro Starlight | repo `docs/next/website/src/content/docs` |
| Tern | Agent workspaces | `/tern/` | mdBook | repo `docs/src` (sidebar from its `SUMMARY.md`, figures from Stencil's CDN by the repo's asset list) |

Everything re-syncs once a day (09:17 UTC), and on every push to `main`.

## Download the whole site

Every deploy also packages the complete static site (every tool + front page) as **`agent-docs-site.zip`** (the file keeps its old name, so scripts that download it by name keep working):

- latest release: [releases/latest](https://github.com/jaykv/docs/releases/latest), direct file: https://github.com/jaykv/docs/releases/latest/download/agent-docs-site.zip
- one release per day, tagged `site-YYMMDD` by UTC date (e.g. `site-261213`), so a script can pull a known name: https://github.com/jaykv/docs/releases/download/site-261213/agent-docs-site.zip. A later build the same day updates that day's release in place (the tag moves to the new commit and the zip is replaced). Only the newest 10 days are kept: [all releases](https://github.com/jaykv/docs/releases)

Unzip and serve it with any static server, e.g. `python3 -m http.server -d agent-docs 8000`.

## How it works

```
sources.yaml
   │
   ├─ scripts/sync.py        → mirror/<slug>/*.md        exact upstream Markdown (committed)
   ├─ scripts/navscrape.mjs  → mirror/<slug>/_nav.json   the official sidebar + header tabs, copied
   ├─ scripts/media.py       → mirror/<slug>/_media/     images and videos from other sites, saved
   ├─ scripts/brand.py       → mirror/<slug>/_brand/     the official favicon and logo, saved
   ├─ scripts/changelogs.py  → changelogs/<slug>.json    release notes, one entry per version
   │
   └─ scripts/site.py        → out/<slug>/…              one static site per agent, themes/<slug>/
                               out/index.html            front page
      pagefind (per folder)  → out/<slug>/pagefind/      that agent's own search index
      scripts/check.py       → out/check.json            broken links, missing files, leftover markup
```

- **Content**: `mirror/` holds the docs exactly as each project publishes them. `scripts/mdx.py` turns Mintlify/Starlight/Docusaurus components (callouts, tabs, steps, cards) into plain Markdown at build time.
- **Navigation**: the sync job opens each official site in Chrome, opens every collapsed group and copies the sidebar tree and header tabs, so ours keeps the same order and grouping. Pages that exist in the mirror but not in the official sidebar go under **More pages**; sidebar links to pages we don't mirror go to the original site (marked ↗).
- **mdBook (Tern)**: the sidebar is the book's own `SUMMARY.md`, read by `sync.py` (no browser). Files the pages pull in with `{{#include}}` are kept in `mirror/<slug>/_includes/` and put back at build time. The book's figures aren't in git: `assets_manifest` names the repo's list of them (sha256, size, path), and each is downloaded from `assets_url` and checked against its hash.
- **Missing pieces**: pages the official sidebar links to but `llms.txt` leaves out are mirrored too. Where a Markdown twin drops a component's data (Codex's `<ConfigTable>` flag tables), the tables are read from the rendered page into `mirror/<slug>/_fills.json` and put back at build time; Codex's per-surface blocks (App / Web / CLI / IDE) become tabs. Codex screenshots whose picture is a build-time import (`<CodexScreenshot>`) are found on the rendered page by their alt text (`html_images`), and `<VideoPlayer>` components and links to video files play as videos, all from saved copies.
- **Changelogs**: [`/changelog/`](https://jaykv.github.io/docs/changelog/) has every agent's release notes, with a version list, a "Jump to" menu and newer/older links (or `j`/`k`). Each comes from where its makers publish it, set under `changelog:` in `sources.yaml`: GitHub releases (Codex, OpenCode, Oh My Pi, Hermes), a changelog file in the repo (Pi, Aider) or the changelog page this repo already mirrors (Claude Code, Antigravity). `scripts/changelogs.py` splits them into one entry per version in `changelogs/<slug>.json`.
- **Caching**: each sync asks for every page where it was found last time, with the last `ETag`/`Last-Modified` (kept in an Actions cache, not the repo), so unchanged pages come back as `304`s; git sources are skipped when `git ls-remote` shows the same commit. A sidebar is only re-read when that agent's page list changes, or once it's a week old. A run that finds nothing new commits nothing and publishes no release. Run the workflow by hand with **fresh** ticked to ignore all of this.
- **Themes**: `themes/<slug>/` (template, CSS, fonts) on top of `themes/_shared/` (layout, search modal, copy buttons, TOC highlight, dark mode, mobile menu). Each header shows the agent's own logo (see Favicons and logos); proprietary fonts aren't copied, the nearest open fonts are used.
- **Search**: Pagefind, one index per agent, opened with the search box, <kbd>Ctrl</kbd>/<kbd>⌘</kbd>+<kbd>K</kbd> or <kbd>/</kbd>. A switch in the search box searches every agent at once; the front page's box does too (press Enter when no agent name matches).
- **Offline**: `scripts/vendor_fonts.py` copies each theme's web fonts into `themes/<slug>/assets/fonts/` (run it again after changing a theme's fonts). `scripts/media.py` (in the sync job) saves every image and video the docs load from other sites into `mirror/<slug>/_media/`, and the build points pages at those copies. "Open original" buttons are gone; each page's footer shows its original address, with a Copy button.
- **For agents**: every page has a Markdown copy at `<agent>/<page>.md` (`<agent>/index.md` for the first page), plus a "Copy page" button that copies it for pasting into an agent. `/llms.txt` lists the agents; `<agent>/llms.txt` lists every page with its summary; `<agent>/llms-full.txt` is all of them in one file. Changelogs: `/changelog/llms.txt` explains them, `/changelog/<agent>/llms.txt` lists every release, and each release is its own file, e.g. `/changelog/antigravity/antigravity-cli-v1.5.16.md`, with YAML front matter naming the `newer` and `older` files. `latest.md`, `<product>-latest.md` and `versions.json` sit beside them. All links are relative, so it works wherever the site is hosted.
- **Favicons and logos**: `scripts/brand.py` (in the sync job, weekly, or with **fresh**) saves each agent's official favicon and header logo into `mirror/<slug>/_brand/`, from the selectors under `brand:` in `sources.yaml`. The build puts the favicon on the top bar and the logo in the theme's header, light and dark; an agent whose logo couldn't be saved keeps its text title, and `themes/_shared/hbar/fav/` is the fallback icon.
- **Anchors**: `html_anchors: true` in `sources.yaml` reads each page's heading ids from the rendered page (only when its Markdown changed) into `mirror/<slug>/_anchors.json`, so links written against the original ids (`#delivery-mechanisms`) still land on the right heading.

## Checking the site

`scripts/check.py` checks a built folder or the live site: broken links and missing files (errors), empty pages, leftover MDX/Liquid/converter markup and images still loaded from other sites (warnings), and links whose `#anchor` only matches by spelling (info). The build job runs it and puts the summary on the run page; after each deploy the `verify` job waits until the live `build.json` names the new commit, then checks the live site and compares it with the build.

```bash
python scripts/check.py out                                # everything
python scripts/check.py out hermes aider                   # some agents
python scripts/check.py out --save before.json             # keep a baseline ...
python scripts/check.py out --since before.json            # ... and show only what changed
python scripts/check.py https://jaykv.github.io/docs/      # the live site
```

## Checking the look against the originals

`.github/workflows/shots.yml` runs after every deploy: it screenshots each page pair in `screens.yaml` (the official page and ours), records the original's fonts, colours and sizes, and force-pushes side-by-side images to the **`shots`** branch (`<slug>-<n>-compare.png`). Tune `themes/<slug>/assets/theme.css` until the pairs match.

## Add a tool

1. Add it to `sources.yaml` (`type: llms` with an `index`, or `type: git` with `repo`/`path`), plus `section`, `theme`, `site_base` and `nav_start`. Put it next to the other entries of its section (or add a new section under `sections:`).
2. Copy a theme folder from `themes/` that's closest, and add a pair to `screens.yaml`.
3. Push. The workflow syncs, copies the sidebar, builds, deploys and screenshots.

## Run locally

```bash
pip install -r requirements.txt
python scripts/sync.py pi            # fetch one agent (or all, with no argument)
python scripts/media.py pi           # save the images it loads from other sites
python scripts/changelogs.py         # release notes for /changelog/ (set GITHUB_TOKEN for GitHub releases)
python scripts/site.py --out out     # build every site
python scripts/check.py out          # check it
npx pagefind --site out --glob "pi/**/*.html" --output-subdir pi/pagefind
python -m http.server -d out 8000    # http://localhost:8000
```

## License

Tooling (scripts, themes, workflows): MIT, see `LICENSE`. Mirrored docs belong to their authors under their own terms, see `NOTICE.md`.
