---
title: "Web search"
description: "Search current public information or read a known URL."
canonical_url: https://fx.sh/docs/capabilities/web-search
markdown_url: https://fx.sh/docs/capabilities/web-search.md
latest_stable: v0.0.21
---

# Web search

fx can search the public web for current information and return an answer with links to its sources. Web search needs [AI Gateway](https://fx.sh/docs/getting-started/authentication.md#model-providers), which searches with Exa. With Google, a ChatGPT or Grok subscription, or a custom connection, fx can't search the web, but it can still read a URL with `web_fetch`.

Ask fx to search when an answer depends on recent information or you want sources:

```bash
fx ask "What changed in the latest Zig release? Use official sources."
```

## Search or fetch

| Tool | Use |
| --- | --- |
| `web_search` | Research a question across public sources. |
| `web_fetch` | Read a public URL you provide. |

Ask for official sources when they matter. If you already know the page, include its URL so fx can read it directly.

Both tools access public pages only. They can't sign in, click controls, or read private pages. `web_fetch` refuses addresses on your machine or local network, such as `localhost`, and URLs that contain a username or password.

AI Gateway runs each search, so fx can't ask before one. Any `web_search` [permission rule](https://fx.sh/docs/configure-fx/permissions.md#persistent-rules) set to `ask` or `deny` turns web search off instead, except in `full-access` mode. Write `web_search` in permission rules and agent profiles, because fx ignores provider aliases such as `exa_search` that appear in traces. Strict [AI Gateway routing](https://fx.sh/docs/configure-fx/models/reference.md#ai-gateway-routing) (`provider_strict`) doesn't limit web search engines.

## Data and privacy

Search queries and fetched URLs leave your machine. fx records the activity in the local session, and searches may add cost. See [Data and privacy](https://fx.sh/docs/using-fx/data-and-privacy.md) and [Usage and costs](https://fx.sh/docs/using-fx/usage-and-costs.md).

---

[Browse all fx documentation](https://fx.sh/llms.txt)
