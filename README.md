# Harness Docs

The official docs of popular AI coding-agent harnesses — Claude Code, Codex, Gemini CLI, Antigravity, OpenCode, Pi, Oh My Pi, Hermes Agent, Aider, Qwen Code — mirrored into **one searchable GitHub Pages site**, re-synced every 6 hours.

- `mirror/<harness>/` — exact upstream copy (the files exactly as each project publishes them), plus a `_manifest.json` with source URLs, SHA-256 hashes and the upstream commit. Commit history here *is* the docs changelog for every harness.
- The site — built with [Zensical](https://zensical.org) (from the Material for MkDocs team): one tab per harness, shared search, light/dark mode, a source link on every page.

## Set up (5 minutes)

1. Create an empty GitHub repo (e.g. `harness-docs`) and push this folder:
   ```bash
   cd harness-docs
   git init -b main && git add -A && git commit -m "Initial commit"
   git remote add origin git@github.com:<you>/harness-docs.git
   git push -u origin main
   ```
2. **Settings → Pages → Build and deployment → Source: GitHub Actions.**
3. **Settings → Actions → General → Workflow permissions: Read and write.** (The sync job commits refreshed docs back to `mirror/`.)
4. **Actions → Sync docs & deploy → Run workflow.** The first run fetches every harness (a few minutes), commits `mirror/`, builds and deploys. The site appears at `https://<you>.github.io/harness-docs/`.

After that it runs on its own every 6 hours, and on every push to `main`.

## How it works

```
sources.yaml ──► scripts/sync.py ──► mirror/<slug>/      (exact copy, committed)
                                        │
                 scripts/build.py ◄─────┘
                    │  MDX/Mintlify/Starlight/Docusaurus → Zensical Markdown
                    │  site-absolute links → relative links
                    │  nav from llms.txt order or folder tree, front page
                    ▼
                 build/docs + build/zensical.toml ──► zensical build ──► GitHub Pages
```

Two kinds of source (see `sources.yaml`):

| Type | Used for | How |
|---|---|---|
| `git` | Gemini CLI, Pi, Oh My Pi, Aider, Qwen Code | Sparse-clones the docs folder from the upstream repo; copies `.md/.mdx` and images. |
| `llms` | Claude Code, Codex, Antigravity, OpenCode, Hermes | Reads the site's `llms.txt`, downloads each page's Markdown twin (`<url>.md`). Falls back to converting the HTML only when no Markdown twin exists (marked on the page). |

If a source fails (site down, repo moved), its previous mirror is kept and the rest of the site still deploys. The workflow log shows `x <slug> failed`.

## Add or change a harness

Add an entry to `sources.yaml`:

```yaml
  goose:
    name: Goose
    vendor: Block
    homepage: https://block.github.io/goose/docs
    license: Apache-2.0
    type: git
    repo: block/goose
    ref: main
    path: documentation/docs
```

or, for a site with an `llms.txt`:

```yaml
  cursor:
    name: Cursor
    vendor: Anysphere
    homepage: https://cursor.com/docs
    license: "© Anysphere (not openly licensed)"
    type: llms
    index: https://cursor.com/llms.txt
    include: [https://cursor.com/docs/]
    strip: https://cursor.com/docs/
```

Push; the next run picks it up. Set `enabled: false` to pause one.

## Run locally

```bash
pip install -r requirements.txt
python scripts/sync.py            # or: python scripts/sync.py pi gemini-cli
python scripts/build.py
cd build && zensical serve        # http://localhost:8000
```

## Prior art

Built after looking at existing single-harness and multi-harness mirrors: [ericbuess/claude-code-docs](https://github.com/ericbuess/claude-code-docs) (the original auto-synced Claude Code mirror), [mrkhachaturov/agent-harness-docs](https://github.com/mrkhachaturov/agent-harness-docs) (its multi-harness fork: Claude Code, Codex, Cursor, OpenCode, Pi), [thevibeworks/claude-code-docs](https://github.com/thevibeworks/claude-code-docs) and [chenrui333/codex-docs](https://github.com/chenrui333/codex-docs). Those target local files for agents to read; this one adds a browsable, searchable site across all harnesses.

## License

Tooling (scripts, theme, workflow): MIT — see `LICENSE`.
Mirrored docs belong to their authors under their own terms — see `NOTICE.md`.
