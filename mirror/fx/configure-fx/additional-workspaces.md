---
title: "Additional workspaces"
description: "Give fx access to additional directories while keeping one primary workspace."
canonical_url: https://fx.sh/docs/configure-fx/additional-workspaces
markdown_url: https://fx.sh/docs/configure-fx/additional-workspaces.md
latest_stable: v0.0.20
---

# Additional workspaces

Add another directory so fx can work across repositories, such as an app and its shared library.

<span id="save-directories-for-a-workspace" />

## Add a directory

From your project directory, run:

```bash
fx workspace add ../shared
```

The directory must already exist. fx remembers it for future runs from this project. Inside fx, use `/workspace add ../shared` when fx is idle.

<span id="what-an-additional-directory-contributes" />

The project where you start fx remains the primary workspace. Added directories share its [permissions](https://fx.sh/docs/configure-fx/permissions.md); their configuration, `AGENTS.md` files, and skills are not loaded.

You can add up to 16 directories. fx stores the list in your [workspace settings](https://fx.sh/docs/configure-fx/configuration.md#workspace-entries).

<span id="process-only-directories" />

## Add a directory for one run

```bash
fx --add-dir ../shared
```

Repeat `--add-dir` to add more directories. To start fx without the saved directories for this run:

```bash
fx --no-additional-dirs
```

These flags also work before `ask`, `acp`, `pr`, `issue`, and `session resume`, and alongside `--resume` and `--continue`.

<span id="remove-directory-access" />

## List or remove directories

| Command | Description |
| --- | --- |
| `fx workspace list` | Show additional directories and their availability. |
| `fx workspace remove ../shared` | Remove a saved directory. |
| `fx workspace clear` | Remove all saved directories for this project. |

Inside fx, use `/workspace list`, `/workspace remove ../shared`, or `/workspace clear`.

---

[Browse all fx documentation](https://fx.sh/llms.txt)
