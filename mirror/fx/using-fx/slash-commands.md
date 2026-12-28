---
title: "Slash commands"
description: "Reference for commands inside the interactive shell."
canonical_url: https://fx.sh/docs/using-fx/slash-commands
markdown_url: https://fx.sh/docs/using-fx/slash-commands.md
latest_stable: v0.0.21
---

# Slash commands

Type `/` in fx to browse and filter interactive commands. For terminal commands, see [CLI commands](https://fx.sh/docs/using-fx/cli.md).

Filtering ignores case and matches command names, aliases, individual words, and ordered letters (so `/mdl` finds `/model`), ranking exact matches and prefixes first. After a command and a space, the menu suggests known arguments such as `auto` for `/permissions` or a server name for `/mcp show`. In `/help`, filtering also searches descriptions and categories.

## Sessions and shell

| Command | Description |
| --- | --- |
| `/help` | Show interactive help. |
| `/clear` / `/new` | Start a fresh conversation and keep background processes running. |
| `/reset` | Start a fresh conversation and stop workspace background processes. |
| `/resume` | Open the saved-session picker. |
| `/fork` | Start a new conversation from the current finished turn as it is, or from before a chosen prompt (loading that prompt in the composer to edit). See [fork a conversation](https://fx.sh/docs/using-fx/sessions.md#fork-a-conversation). |
| `/rename [title]` | Rename the current conversation. Without a title, fx generates one from its newest messages. |
| `/launch [profile]` | Start another fx [instance](https://fx.sh/docs/using-fx/instances.md), optionally in an [agent profile](https://fx.sh/docs/configure-fx/agent-profiles.md), and switch to it. |
| `/close` | Close the current instance. Closing the last one exits fx. |
| `/agents` | List open agents and switch to one. |
| `/compact` | Summarize older conversation context. |
| `/shell reload` | Reload shell startup configuration and clear remembered command approvals. |
| `/quit` | Exit fx. `/exit` is an alias. |

See [sessions](https://fx.sh/docs/using-fx/sessions.md) for saving, recovery, and compaction.

## Account, model, and runtime

| Command | Description |
| --- | --- |
| `/provider` | Choose a provider and how to connect, such as `/provider google` or `/provider google api-key`. [Custom connections](https://fx.sh/docs/configure-fx/custom-model-connections.md) from `~/.fx/settings.json` appear after built-in providers; selecting one switches and saves right away (picking the first declared model if none is saved), or keeps the current provider with a warning or error when no model is declared or saved, or when credentials are unavailable. `/setup` was removed (`/setup was removed; use /provider`). |
| `/login` | Open the provider picker to sign in. |
| `/logout [vercel\|google\|codex\|grok] [--disconnect]` | Sign out of the active or named provider. With `google`, `--disconnect` also revokes fx's access on your Google Account. |
| `/model [id-or-query] [effort] [speed]` | Choose a model, reasoning effort, and speed, or pass a model ID or query with optional inline effort and speed (such as `/model openai/gpt-6-astra xhigh ultrafast`; speed is `normal`, `fast`, or `ultrafast` when supported). |
| `/effort [level]` | Choose the reasoning effort for the current model, or pass a level such as `high`. |
| `/fast [on\|off]` | Toggle Fast mode, or turn it on or off on models that support it. |
| `/ultrafast [on\|off\|status]` | Enable, disable, or inspect the higher-priced [Ultrafast request](https://fx.sh/docs/configure-fx/models/reference.md#ultrafast-mode). With no argument, shows status without changing it. |
| `/permissions [ask\|auto\|full-access\|reset]` | Show the permission mode, rules, and session grants in a panel, or change the mode. `reset` returns to `ask` and clears session grants. |
| `/allowlist` | Inspect or change [persistent permission rules](#persistent-permission-rules). |

Use `/permissions full-access` to disable fx permission checks. `/permissions full access` and the legacy `/permissions yolo` are also accepted. See [permissions](https://fx.sh/docs/configure-fx/permissions.md) for permission rules and modes.

### Saved permission rules

Save an exact allow or deny rule for the current saved conversation, or remove one by ID:

```text
/permissions remember allow|deny tool-name arguments-json
/permissions revoke rule-id
```

Both commands prompt for confirmation. The `/permissions` panel lists saved rules and their IDs. See [rules saved with a conversation](https://fx.sh/docs/configure-fx/permissions/reference.md#rules-saved-with-a-conversation) for an example.

### Persistent permission rules

`/allowlist` alone lists the allow rules in effect from `~/.fx/settings.json`. Use these forms to view or change them:

```text
/allowlist view [effective|workspace|global]
/allowlist [workspace|global] add command|tool|url|web-fetch-domain pattern
/allowlist [workspace|global] remove command|tool|url|web-fetch-domain pattern
/allowlist [workspace|global] reset commands|tools|urls|web-fetch-domains|all
```

`add` saves an allow rule to the current workspace unless you pass `global`. Quote patterns that contain spaces, such as `/allowlist global add command "git status"`. Only `global` and `workspace` are accepted (plus `effective` for `view`); the older scope words `local` and `user` were removed. See [persistent rules](https://fx.sh/docs/configure-fx/permissions.md#persistent-rules) for matching rules.

## Inspection and settings

| Command | Description |
| --- | --- |
| `/status` | Show the session ID, model, workspace, and permissions in a panel. |
| `/stats` | Show terminal rendering counters for this fx process: bytes of terminal output, redraws, debounced resizes, footer updates, and stream chunks. For usage and spend, use `/usage`. |
| `/usage` | Show your provider's usage and spend: AI Gateway reports (including Token Pass when active), or your Google AI Ultra, Codex, or Grok plan usage. |
| `/credits` | Show the AI Gateway credit balance and active Token Pass credit. `/balance` is an alias. |
| `/settings` | Open settings. Takes no arguments (the old `startup-scrollback` option was retired; passing any argument returns `usage: /settings`). |
| `/statusline [context\|session\|workspace]` | Choose which fields appear in the footer, or toggle the named field. |
| `/sound [on\|off\|max]` | Turn sounds and terminal bells on or off, or toggle them with no argument. `max` adds interaction sounds. |
| `/theme [name]` | Show the current theme and available choices, or switch to a theme and save it to `~/.fx/settings.json`. See [themes](https://fx.sh/docs/configure-fx/themes.md). |
| `/version` | Show the installed version. |

## Tools and local data

| Command | Description |
| --- | --- |
| `/image image-path` | Attach an image. `/img` is an alias. |
| `/images [clear]` | List pending images, or remove them with `clear`. |
| `/paste` | Attach a clipboard image when supported. |
| `/mcp [command]` | Connect and manage [MCP](https://fx.sh/docs/capabilities/mcp.md) servers. See [interactive MCP commands](#interactive-mcp-commands). |
| `/trust` | Trust this folder's `.mcp.json` servers, including ones added later. See [project configuration and trust](https://fx.sh/docs/capabilities/mcp.md#project-configuration-and-trust). |
| `/skills [command]` | Browse and manage [skills](https://fx.sh/docs/capabilities/skills.md) with `list`, `show`, `install`, `create`, `remove`, and `path`. `add` is an alias of `install`. |
| `/workspace [list\|add dir-path\|remove dir-path\|clear]` | Manage saved additional directories. With no argument, opens them in a list. |
| `/undo` | Undo the most recent tracked file operation. |
| `/copy [all\|target]` | Copy the latest assistant response (`all` or no argument) or a named target from recent replies. |
| `/feedback` | Open the fx feedback form. |
| `/trace` | Create and copy a private diagnostic trace. |

See [additional workspaces](https://fx.sh/docs/configure-fx/additional-workspaces.md) for directory access and [share feedback](https://fx.sh/docs/using-fx/share-feedback.md) for diagnostics.

### Undo tracked file changes

Repeat `/undo` to undo earlier changes made by fx's file tools. Shell commands and edits made outside those tools aren't tracked.

## Interactive MCP commands

Run these inside fx. They accept the same arguments and print the same text as [`fx mcp`](https://fx.sh/docs/using-fx/cli.md#mcp-management). For setup and examples, see [MCP](https://fx.sh/docs/capabilities/mcp.md).

```text
/mcp
/mcp list
/mcp show server-name
/mcp add [--global | --project] [--no-login] [--header KEY=VALUE]... server-name server-url
/mcp add [--global | --project] [--env KEY=VALUE]... server-name -- command [args...]
/mcp add [--global | --project] [--no-login] slack
/mcp remove [--global | --project] server-name
/mcp login [--no-browser] server-name
/mcp logout server-name
/mcp approve server-name
/mcp approve --all
/mcp reject server-name
```

`fx mcp call` has no `/mcp` form because it runs only inside commands started by fx's `shell` tool. `/mcp` alone opens the server menu; see [MCP keyboard shortcuts](https://fx.sh/docs/using-fx/keyboard-shortcuts.md#mcp) for its keys.

`/mcp add` signs in to a remote server that requires login unless you pass `--no-login`, and `/mcp login` signs in while you keep working and notifies you when finished. `--project` reads or writes the project's `.mcp.json` instead of `~/.fx/mcp.json`; when both files define a name, `remove` asks for `--global` or `--project`.

---

[Browse all fx documentation](https://fx.sh/llms.txt)
