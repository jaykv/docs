---
title: "Permissions"
description: "Control tool execution with modes, rules, and session grants."
canonical_url: https://fx.sh/docs/configure-fx/permissions
markdown_url: https://fx.sh/docs/configure-fx/permissions.md
latest_stable: v0.0.21
---

# Permissions

Run `/permissions` in the interactive shell to inspect or change what fx can run. fx controls file edits, shell commands, and out-of-workspace access through a permission mode (`auto` by default), persistent rules, conversation rules, and session grants.

```bash
/permissions
```

## Modes

| Mode | Behavior |
| --- | --- |
| `ask` | Prompt before unresolved sensitive calls. |
| `auto` | Run routine work directly and review other actions. Default. |
| `full-access` | Skip persistent rules (including `deny`) and reviews. Shown as **full access**. |

Even in `full-access`, file tools still ask before editing [protected control files](https://fx.sh/docs/configure-fx/permissions/reference.md#protected-control-files).

In `auto` mode, fx runs routine project work and recognized commands directly, sends unrecognized commands and MCP calls to a reviewer, and holds actions that look like prompt injection or machine harm.

## Change the mode

`/permissions` opens a panel above the composer; press `esc` to close it without adding to the conversation. Press `shift+tab` to cycle modes, or switch directly:

```bash
/permissions ask
```

```bash
/permissions auto
```

```bash
/permissions full-access
```

Switching modes saves `permission_mode` in `~/.fx/settings.json` for later sessions. Run `/permissions reset` to return to `ask` and clear session grants.

For a single run, pass `--permission-mode`, `--ask`, `--auto`, or `--full-access` to an interactive session or `fx ask`, or set `FX_PERMISSION_MODE`. [Agent profiles](https://fx.sh/docs/configure-fx/agent-profiles/reference.md#permission-mode) can also set a starting mode.

## Prompts and grants

When fx asks for approval, you can allow a call once, deny it, or grant it for the running instance. In a saved session, `/permissions remember` saves an exact rule that carries across resumes and forks.

## Persistent rules

Store rules under `permission` in `~/.fx/settings.json`, globally or inside a workspace entry. Project `.fx.json` files can't define them.

Rules use wildcard matching (`*` and `?`), and the last match wins, so put broad rules first. Values are `allow`, `deny`, or `ask`:

```json
{
  "permission": {
    "*": "ask",
    "bash": { "git *": "allow", "git push *": "deny" },
    "edit": { "*": "deny", "docs/*": "allow" }
  }
}
```

Read the [permissions reference](https://fx.sh/docs/configure-fx/permissions/reference.md) for the full list of protected control files, auto-mode review rules and reviewer models, `/allowlist`, `web_fetch` host rules, saved conversation rules, session grants, and `fx permissions --json`.

---

[Browse all fx documentation](https://fx.sh/llms.txt)
