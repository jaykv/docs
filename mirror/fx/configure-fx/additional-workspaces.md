---
title: "Additional workspaces"
description: "Give fx access to additional directories while keeping one primary workspace."
canonical_url: https://fx.sh/docs/configure-fx/additional-workspaces
markdown_url: https://fx.sh/docs/configure-fx/additional-workspaces.md
latest_stable: v0.0.21
---

# Additional workspaces

Add another directory so fx can work across repositories, such as an app and its shared library.

## Add a directory

From your project directory, run:

```bash
fx workspace add ../shared
```

The directory must already exist. fx remembers it for future runs from this project. Inside fx, use `/workspace add ../shared` when fx is idle.

The project where you start fx stays the primary workspace. Added directories share its [permissions](https://fx.sh/docs/configure-fx/permissions.md). fx doesn't load their `.fx.json` configuration or skills, and it skips their `AGENTS.md` files at startup and in non-git folders. When a tool call accesses a path inside an added git repository and can read it without prompting, fx loads that repository's `AGENTS.md` files on demand as scoped rules, ignoring any repository rooted at your home directory. See [Project instructions](https://fx.sh/docs/configure-fx/project-instructions.md) for how scoped rules apply.

You can add up to 16 directories. fx stores them under `additional_directories` in your [workspace settings](https://fx.sh/docs/configure-fx/configuration/reference.md#workspace-entries).

## Add a directory for one run

```bash
fx --add-dir ../shared
```

Repeat `--add-dir` to add more directories. To start fx without the saved directories for this run:

```bash
fx --no-additional-dirs
```

These flags also work before `ask`, `acp`, `pr`, `issue`, and `session resume`, and alongside `--resume` and `--continue`.

## List or remove directories

| Command | Description |
| --- | --- |
| `fx workspace list` | Show additional directories and their availability. |
| `fx workspace remove ../shared` | Remove a saved directory. |
| `fx workspace clear` | Remove all saved directories for this project. |

Running `fx workspace` without a subcommand defaults to `list`, and `fx workspace` accepts `--json`. Inside fx, use `/workspace list`, `/workspace remove ../shared`, or `/workspace clear`.

---

[Browse all fx documentation](https://fx.sh/llms.txt)
