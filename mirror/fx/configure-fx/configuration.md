---
title: "Configuration"
description: "Reference for fx settings, scopes, defaults, and environment variables."
canonical_url: https://fx.sh/docs/configure-fx/configuration
markdown_url: https://fx.sh/docs/configure-fx/configuration.md
latest_stable: v0.0.21
---

# Configuration

Configure fx through [`/settings`](https://fx.sh/docs/using-fx/slash-commands.md#inspection-and-settings), `fx config set`, `~/.fx/settings.json`, or a shared `.fx.json` file in your workspace root. Environment variables and CLI flags override saved values for a single run.

```bash
fx config set fast_mode on
```

| Scope | File or command | Use |
| --- | --- | --- |
| Personal | `~/.fx/settings.json` | Global preferences and per-workspace overrides. |
| Project | `.fx.json` (in workspace root) | Commit-safe project defaults (five allowed keys). |
| CLI | `fx config set`, `unset`, `get`, `list` | Edit personal keys; `set` and `unset` also clear matching [workspace entries](https://fx.sh/docs/configure-fx/configuration/reference.md#workspace-entries). |
| Validate | `fx doctor config` | Flag unknown, retired, or legacy keys and invalid proxy URLs. |

Boolean switches accept `true`, `false`, `on`, or `off`. Dedicated commands handle [permissions](https://fx.sh/docs/configure-fx/permissions.md), [models](https://fx.sh/docs/configure-fx/models.md), [themes](https://fx.sh/docs/configure-fx/themes.md), providers, and accounts, and `fx config` prints the right command when a key belongs elsewhere.

## Files and precedence

When multiple sources define a setting, fx resolves them from highest to lowest priority: CLI flags, environment variables, `fx ask --config`, [agent profiles](https://fx.sh/docs/configure-fx/agent-profiles.md), matching workspace entries in `~/.fx/settings.json`, global entries in `~/.fx/settings.json`, `.fx.json` in your workspace root, and built-in defaults.

`.fx.json` stays commit-safe and accepts only five shared keys. Keep personal settings, models, and permissions in `~/.fx/settings.json`, and configure [MCP servers](https://fx.sh/docs/capabilities/mcp.md) separately in `~/.fx/mcp.json` and `.mcp.json`.

## Example files

Put personal preferences in `~/.fx/settings.json` and restart fx after editing the file by hand:

```json
{
  "collapse_tool_calls": true,
  "session_titles": false
}
```

Put shared team defaults in `.fx.json` at the root of your workspace:

```json
{
  "max_agent_steps": 40,
  "max_tool_result_bytes": 131072
}
```

Run `fx doctor config` to catch typos, retired keys, or invalid proxy URLs. For every setting key, default, precedence rule, workspace-entry rule, environment variable, proxy and certificate option, and retired key, read the [configuration reference](https://fx.sh/docs/configure-fx/configuration/reference.md).

---

[Browse all fx documentation](https://fx.sh/llms.txt)
