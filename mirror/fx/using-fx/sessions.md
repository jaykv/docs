---
title: "Sessions"
description: "Return to a conversation, recover interrupted work, and manage context."
canonical_url: https://fx.sh/docs/using-fx/sessions
markdown_url: https://fx.sh/docs/using-fx/sessions.md
latest_stable: v0.0.21
---

# Sessions

fx saves conversations in `~/.fx/sessions/`. Start a new conversation with `fx`, or pick up where you left off in this workspace with `fx -c`.

| Goal | Command |
| --- | --- |
| Start a new session | `fx` |
| Continue remembered session | `fx -c` |
| Open the session picker | `fx -r` |
| List saved sessions | `fx sessions` |
| Inspect the latest session | `fx session last` |
| Fork the latest session | `fx session fork last` |

Bare `fx resume` was removed and exits with code 2. Use `fx --resume` or `fx session resume`.

## Resume a conversation

Run `fx -r` from your terminal or `/resume` inside fx to search saved conversations, sorted newest first. Press `tab` to switch between this workspace and all workspaces.

If you resume a session saved in another folder, fx asks whether to restart there or move it into the current workspace. If the original folder is gone, fx opens it here right away.

When fx exits mid-response, resuming resends the interrupted turn and restores your unsent draft. Long conversations compact automatically at the context threshold; see [context compaction](https://fx.sh/docs/using-fx/context-compaction.md).

## Fork a conversation

Run `/fork` inside a saved session after the current response finishes, or run `fx session fork last` from your terminal without locking the original. Your source session stays unchanged.

By default, `/fork` branches from the latest finished turn, or you can pick an earlier prompt to edit it in the new fork.

## Session titles

fx generates a title from your first usable prompt. Run `/rename` with a title to set one manually, or run bare `/rename` to generate a new title from recent messages.

For busy-session shortcuts, live session inspection, crash recovery, durable drafts, JSON output, and older-session conversion, read the [sessions reference](https://fx.sh/docs/using-fx/sessions/reference.md).

---

[Browse all fx documentation](https://fx.sh/llms.txt)
