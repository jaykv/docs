---
title: "Stability"
description: "What changes between fx releases, and what auto mode lets fx do without asking."
canonical_url: https://fx.sh/docs/stability
markdown_url: https://fx.sh/docs/stability.md
latest_stable: v0.0.21
---

# Stability

fx is experimental. Its releases are numbered 0.0.x, and any release can change or remove commands, flags, settings, saved-data formats, and the libfx API. Each release's entry in the [changelog](https://fx.sh/changelog) lists the changes that need action from you under **Breaking Changes**.

fx also starts in `auto` permission mode, so it does most work without asking you first. Read [Auto mode](#auto-mode) before you give it a task in a directory you can't restore.

## What can change between releases

Renamed commands, flags, and settings have no guaranteed deprecation window. Some old names stay accepted as compatibility aliases, such as `direct` and `toolbox` for `tool_placement`. Others are removed in a single release and exit with an error naming the replacement:

```text
fx: fx setup was removed; use fx login vercel --api-key
```

fx converts conversations saved by earlier versions the first time you open them. Read [sessions from earlier versions](https://fx.sh/docs/using-fx/sessions/reference.md#sessions-from-earlier-versions) for details.

Newer libfx releases can save sessions and checkpoints that older versions can't open. When several workers share a session store, upgrade all of them before they start new turns. See [checkpoint compatibility](https://fx.sh/docs/lib/checkpoints/reference.md#compatibility).

## Control updates

fx installs updates in the background while it's open. To stay on one release, [install that release](https://fx.sh/docs/getting-started/installation.md#other-install-options) and turn off automatic updates:

```bash
fx config set auto_upgrade false
```

The `dev` channel follows changes as they merge, before they reach a release. See [development releases](https://fx.sh/docs/getting-started/installation.md#use-development-releases).

## Auto mode

In `auto` mode, fx reads and edits project files, searches, and runs recognized commands such as tests, builds, and dependency installs without asking. It sends other actions, such as unrecognized shell commands and MCP tool calls, to a review model first. That reviewer holds an action only for prompt injection or harm to your machine, so it doesn't block deleting code or tests, pushing branches, or running scripts fx wrote.

System instructions also tell fx to commit, push, or open a pull request only on a chat request or a grant in your own `~/.fx/AGENTS.md`; repository files and scoped rules can't grant this. In every mode including `full-access`, file tools require your approval before editing [protected control files](https://fx.sh/docs/configure-fx/permissions/reference.md#protected-control-files) such as `~/.fx/mcp.json`, `~/.fx/agents/`, and trust or permission keys in `~/.fx/settings.json`. [Auto mode](https://fx.sh/docs/configure-fx/permissions/reference.md#auto-mode) lists what runs directly and what gets reviewed.

The fx CLI doesn't run commands in a sandbox, and shell commands run with your user account's access. `/undo` reverts changes made by fx's file tools while leaving shell commands and external services intact, so keep work you care about in version control.

To approve each action yourself, switch to `ask` mode:

```bash
/permissions ask
```

fx saves that choice for later sessions. To use `ask` for one session, start fx with `fx --ask`. Read [changing permission modes](https://fx.sh/docs/configure-fx/permissions.md#change-the-mode) for the other modes and allow or deny rules.

## Report a problem

Run `/feedback` to open the fx issue form, or read [Share feedback](https://fx.sh/docs/using-fx/share-feedback.md) for traces and recordings that help reproduce a problem.

---

[Browse all fx documentation](https://fx.sh/llms.txt)
