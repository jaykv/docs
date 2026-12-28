---
title: "Context compaction reference"
description: "Threshold formulas, token budgets, archives, provider compaction, fallbacks, and saved history rules for fx."
canonical_url: https://fx.sh/docs/using-fx/context-compaction/reference
markdown_url: https://fx.sh/docs/using-fx/context-compaction/reference.md
latest_stable: v0.0.21
---

# Context compaction reference

[Context compaction](https://fx.sh/docs/using-fx/context-compaction.md) / Context compaction reference

Exact trigger formulas, token budgets, status messages, provider compaction behavior, and fallback rules for fx context compaction.

## Automatic and manual compaction

Automatic compaction compares conversation tokens against usable input (context window minus reserved output) left after fixed instructions and tool definitions:

```text
(request - fixed) / (usable - fixed) >= auto_compact_percent / 100
```

With `usable` at 100,000, `fixed` at 20,000, and 80%, compaction runs at 84,000 tokens (the 20,000 fixed tokens plus 80% of the remaining 80,000). If `fixed` is unmeasured or `>= usable`, fx checks `request >= usable * auto_compact_percent / 100`.

Set `auto_compact_percent` (10 to 80, default 80) in `~/.fx/settings.json` or `FX_AUTO_COMPACT_PERCENT`. Project `.fx.json` files can't set this option, and out-of-range values fail startup:

```json
{
  "auto_compact_percent": 60
}
```

If a request overflows before returning text or a tool call, fx compacts and retries once, showing `Conversation too long · compacting, then retrying`. When it's still too long, fx waits with `Still too long after compacting · press Esc and shorten your message`. Image-size rejections retry with fewer images first (see [request size](https://fx.sh/docs/capabilities/vision/reference.md#request-size)).

Manual `/compact` runs below the threshold, starts no prompt, and skips the request when history is empty. On a [subagent's screen](https://fx.sh/docs/capabilities/subagents.md#switch-to-a-subagent), it compacts and saves only that subagent's session.

On OpenAI or Anthropic models through any provider, `/compact` adds a transcript note warning that saved thinking may be dropped. That note says `"Press Esc to cancel."`, though active compaction requires pressing `esc` twice. The note stays hidden from the model and disappears after resume, and automatic compaction omits it.

## While fx compacts

While compaction runs, the status line shows `• Compacting 66% (15s)`, reporting `0%` while reading, below `100%` while writing, and `100%` while saving (or elapsed wait time for provider compaction). The timer resets to `0s` each time, and the turn clock pauses during compaction so finished-turn time (such as `12s (↑34 ↓433)`) excludes it.

Prompts sent mid-compaction queue and return to the composer if fx exits before delivery (see [recover interrupted work](https://fx.sh/docs/using-fx/sessions/reference.md#recover-interrupted-work)). When compaction finishes, fx prints `✓ Context compacted (2m10s)`, which is hidden after resume. Cancelled, failed, and empty compactions show in the status line only.

## What fx keeps

Post-compaction target room is `min(20% of usable, threshold / 2)` minus fixed tokens, floored at 25% of that target (unmeasured `fixed` reserves 50%). Up to 4 of the newest turns stay unchanged within 40% of that room, cut only between complete tool steps.

For compacted turns, user messages (including mid-turn follow-ups) and final assistant replies stay verbatim. Model notes cover intermediate work, tool calls, and results, along with numbered append-only rules, facts, decisions, and status. fx verifies those notes against saved records and marks unconfirmed claims.

Compacted text, kept turns, and fixed tokens target `threshold / 2`, with the same 25% floor (unmeasured `fixed` defaults to 25%). Overflow shortens the longest messages and replies, tagging each with its saved turn ID.

fx archives turns as `M1` onward, tool calls and results as `T1` onward, and prior compactions (from the second onward) as `L1` onward. Prior compactions fold into one summary while active rules, status, and open entries stay verbatim. After compacting, fx also refreshes [project instructions](https://fx.sh/docs/configure-fx/project-instructions.md) (`AGENTS.md`).

The agent reads archived entries through `read_tool_result` using `handle` (such as `"T12"`) or `search` with 1 to 3 phrases:

```json
{
  "search": ["migration error", "schema version"]
}
```

## Provider compaction

Claude 4.6+ and GPT-6+ through AI Gateway support provider compaction, which produces a model-native compaction block.

| Aspect | fx-side | Provider (Claude 4.6+, GPT-6+ via AI Gateway) |
| --- | --- | --- |
| Output | Summary notes and verbatim text | Provider compaction block |
| `/compact` timing | Runs right away | Before next message (`Context will be compacted before your next message.`) |
| Cancel `/compact` | `esc` twice while running | `esc` once while idle (`Compaction cancelled. Try /compact again when ready.`) |
| Kept turns | Up to 4, cut between tool steps | Up to 4 (including the active turn), cut at turn start only |
| Kept reasoning | Replaced by notes | Preserved with exact turns |
| Model switch | Summary stays usable | Replaced by verbatim messages, final replies, and tool-call lines |
| Failure or overflow | Keeps earlier context | Falls back to fx summary, keeping 0 turns |

If a provider cut falls inside the active turn, fx compacts that turn too and keeps only its starting message. Fallback and overflow keep 0 turns because reasoning is valid only after the exact prior conversation. Blocks stay in the checkpoint across resume and later [forks](https://fx.sh/docs/using-fx/sessions.md#fork-a-conversation), and work only with the model that wrote them.

## Requests and saved history

Automatic fx-side compaction appends to the pending conversation with the same instructions, tools, and settings to reuse the prompt cache. Manual `/compact`, overflow, and failed or non-fitting automatic runs send a separate request with reasoning off (`none`) or at its lowest level.

History exceeding one summary request's input budget splits across consecutive requests, oldest first. Overflowed summary requests retry up to 3 times at 75% size.

If a separate summary request fails or returns empty, AI Gateway retries once on another family. Token Pass applies only when your team's pass covers both models.

| Primary model | Fallback model |
| --- | --- |
| Anthropic (`anthropic/*`) | `openai/gpt-6-sol` |
| Other standard Gateway | `anthropic/claude-sonnet-5` |
| Token Pass `zai/*` | `deepseek/deepseek-v4.1-flash` |
| Other Token Pass | `zai/glm-5.3` |

Compaction never uses [Ultrafast](https://fx.sh/docs/configure-fx/models/reference.md#ultrafast-mode) and counts toward usage and cost (see [additional model requests](https://fx.sh/docs/using-fx/usage-and-costs/reference.md#additional-model-requests)).

fx never deletes original history, and [Full detail](https://fx.sh/docs/using-fx/keyboard-shortcuts.md#full-detail) loads earlier turns one compaction at a time. fx switches context only after saving the checkpoint, so failure keeps earlier context intact. Reopening a failed-compaction cycle over 20 MiB loads only the newest 20 MiB of turns while keeping older turns on disk.

---

[Browse all fx documentation](https://fx.sh/llms.txt)
