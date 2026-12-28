---
title: "Working with fx"
description: "Send a prompt, steer fx, and review the result."
canonical_url: https://fx.sh/docs/using-fx/working-with-fx
markdown_url: https://fx.sh/docs/using-fx/working-with-fx.md
latest_stable: v0.0.21
---

# Working with fx

Start `fx` in a project and send a prompt.

## Send a prompt

```text
Fix the search box losing its value when I go back, and add a regression test.
```

Type `@` to mention a file or folder, or use `/image <path>` (alias `/img`) to attach an image. Any image file you mention is attached too.

Typing `@` alone lists your recent files first, then `AGENTS.md` and `CLAUDE.md`. As you type, suggestions rank exact names, name prefixes, and whole-word matches ahead of scattered letters. You can include a file's containing folder in the search, and highlighted letters mark the match. The picker shows up to 10 rows when the terminal has room. Press Enter to mention the selected item, or Tab to open a folder and search inside it.

## Steering

Send a follow-up prompt while fx works to steer it:

- While responding, fx stops the reply and continues with your follow-up.
- While a shell command runs, fx moves it to the background and continues with your follow-up.
- While another tool or context compaction runs, fx applies the follow-up when that step finishes.

Backgrounded commands keep running so fx can still check on or stop them. Pressing `escape` twice during that turn stops any commands fx moved to the background.

Follow-ups that include an image or a [skill](https://fx.sh/docs/capabilities/skills.md) end the current turn instead and run as the next one. While a follow-up waits for a tool or compaction, press `up` in an empty composer to take it back and edit it.

Press `escape` twice to interrupt. File changes and commands that already ran remain in place.

## Review the result

Press `ctrl+o` to open Full detail, which shows the conversation and complete command output. Press `ctrl+o` or `escape` to close it.

`/undo` reverts the latest file operation made with fx's file tools. It doesn't undo shell commands or changes to external services.

## Input shortcuts

Press `shift+enter` to start a new line, or `up` on the first line of your draft to recall an earlier prompt. [Keyboard shortcuts](https://fx.sh/docs/using-fx/keyboard-shortcuts.md) lists every shortcut.

## Pick up later

Run `fx -c` in the same workspace to resume its remembered session, or see [Sessions](https://fx.sh/docs/using-fx/sessions.md) for other ways to resume.

fx saves your unsent draft in the composer and restores it after a crash, close, or restart. If fx stops before delivering a prompt you sent during a tool or compaction, it returns to the composer when you resume. When fx can't send a prompt, edit or retry it without retyping. See [Recover interrupted work](https://fx.sh/docs/using-fx/sessions/reference.md#recover-interrupted-work).

To delegate part of a task, use [subagents](https://fx.sh/docs/capabilities/subagents.md). To run several conversations in one terminal, use [instances](https://fx.sh/docs/using-fx/instances.md).

---

[Browse all fx documentation](https://fx.sh/llms.txt)
