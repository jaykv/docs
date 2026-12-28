---
title: "Context compaction"
description: "Understand when fx compacts a conversation and what it keeps."
canonical_url: https://fx.sh/docs/using-fx/context-compaction
markdown_url: https://fx.sh/docs/using-fx/context-compaction.md
latest_stable: v0.0.21
---

# Context compaction

Compaction replaces older conversation history with a shorter handoff so long sessions stay within the model's context window. fx runs it automatically at 80% of remaining usable input after subtracting fixed instructions and tool definitions, or when you run `/compact`.

```bash
/compact
```

| Mode | Trigger | Default | Cancel |
| --- | --- | --- | --- |
| Automatic | Fills `auto_compact_percent`% of remaining usable input | 80% (10 to 80) | `esc` twice while running |
| Manual (fx-side) | `/compact` between prompts | Runs right away | `esc` twice while running |
| Manual (provider) | `/compact` between prompts | Next message | `esc` once while scheduled |
| Overflow retry | Overflow before text or tool call | 1 retry | `esc` twice while running |

Manual `/compact` runs below the threshold, starts no prompt, and skips empty history. If you send a prompt while compaction is running, fx queues it and returns it to the composer if it exits before delivery.

Claude 4.6+ and GPT-6+ through AI Gateway support provider compaction; other models run compaction in fx, and every run counts toward your model usage.

## Threshold

Set `auto_compact_percent` (`10` to `80`, default `80`) in `~/.fx/settings.json` to compact earlier; project `.fx.json` files can't override it.

## What stays intact

fx keeps up to 4 recent turns unchanged and refreshes [project instructions](https://fx.sh/docs/configure-fx/project-instructions.md) (`AGENTS.md`) after compacting. On a [subagent's screen](https://fx.sh/docs/capabilities/subagents.md#switch-to-a-subagent), `/compact` compacts and saves only that subagent's session.

Original history stays on disk and is never deleted. fx switches to the compacted view only after saving the checkpoint, so a failed run leaves your earlier context unchanged, and [Full detail](https://fx.sh/docs/using-fx/keyboard-shortcuts.md#full-detail) loads earlier turns one compaction at a time.

Read the [context compaction reference](https://fx.sh/docs/using-fx/context-compaction/reference.md) for the threshold formula, `FX_AUTO_COMPACT_PERCENT`, token budgets, `read_tool_result` archives, provider compaction, fallback models, and status messages.

---

[Browse all fx documentation](https://fx.sh/llms.txt)
