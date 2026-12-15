---
title: "Context compaction"
description: "Understand when fx compacts a conversation and what it keeps."
canonical_url: https://fx.sh/docs/using-fx/context-compaction
markdown_url: https://fx.sh/docs/using-fx/context-compaction.md
latest_stable: v0.0.20
---

# Context compaction

Compaction lets a long conversation continue by replacing older history with a shorter handoff.

## Automatic and manual compaction

fx compacts automatically when a model request reaches 80% of its usable input window, then continues the same prompt. The usable window excludes tokens reserved for the model's response.

Set `auto_compact_percent` to an integer from `10` to `80` in `~/.fx/settings.json` to start earlier. The default is `80`; this is a personal setting, not a project `.fx.json` field. The `FX_AUTO_COMPACT_PERCENT` environment variable overrides the setting, and fx refuses to start with a value outside that range.

If the provider reports a context overflow before returning text or a tool call, fx compacts and retries once, and the status line shows `Conversation too long · compacting, then retrying`. If the request is still too long, the shell waits with `Still too long after compacting · press Esc and shorten your message`. When a provider rejects a request with images as too large, fx first retries with fewer images; see [Request size](https://fx.sh/docs/capabilities/vision.md#request-size).

Run `/compact` between prompts to compact immediately:

```bash
/compact
```

This works below the automatic threshold and does not start another prompt. With no history to compact, fx makes no model request. On a [subagent's screen](https://fx.sh/docs/capabilities/subagents.md#switch-to-a-subagent), `/compact` compacts that subagent's conversation and saves the result in its session.

On a model made by OpenAI or Anthropic, through any provider, `/compact` first adds a note to the transcript: compaction can drop the model's saved thinking, so the next reply may miss some context. Press Esc to cancel the compaction before fx saves it, and the conversation stays as it was. The note isn't sent to the model, and a resumed session doesn't show it. Automatic compaction shows no note.

## While fx compacts

The status line shows how much of the summary the model has written so far, such as `• Compacting 66% (15s)`. It reads 0% while the model reads the conversation, stays below 100% until fx saves the summary, and shows 100% while fx saves it. The time counts from 0s for each compaction, whether it is automatic, after an overflow, or from `/compact`.

A turn's clock stops while fx compacts and goes on from where it stopped, so the time under a finished turn, such as `12s (↑34 ↓433)`, leaves out the compaction.

If fx stops before it delivers a prompt you sent while fx compacts, it comes back in the composer when you resume. See [Recover interrupted work](https://fx.sh/docs/using-fx/sessions.md#recover-interrupted-work).

When compaction succeeds, `✓ Context compacted (2m10s)` stays in the transcript with the time the status line showed last. A resumed session doesn't show this line. A cancelled, failed, or empty compaction shows its message in the status line instead.

## What fx keeps

fx keeps up to four of the newest turns unchanged and compacts everything older. It cuts only between complete tool steps, so each tool call stays with its result. The turns it keeps can use 40% of the room the conversation aims for right after compaction. That room is 20% of the usable input window, or half the compaction threshold when that is smaller, less the instructions and tool definitions that every request carries.

In the compacted part, each turn keeps your messages, including ones you sent while it ran, and the assistant's final reply word for word. The model writes notes for the rest: what the assistant did, why it made each tool call, and what the call showed. The notes also keep the session's rules, facts, decisions, and status as numbered entries that later compactions only add to. fx checks each note against the saved turns and tool calls and marks any claim it can't confirm, so the agent checks it before relying on it.

fx aims to keep the compacted conversation, with the turns it kept and the request's instructions, within half the compaction threshold. When the compacted text would go past that, fx shortens the longest messages and replies, and each shortened text names the saved turn that keeps it whole.

fx saves every compacted turn word for word as `M1`, `M2`, and so on, and every tool call with its result as `T1`, `T2`, and so on. The agent can open and search them with `read_tool_result`. From the second compaction on, fx saves the previous compaction whole as `L1`, `L2`, and so on, and the model writes one summary that stands in for all of them. The rules, status, and open entries that still apply carry over word for word.

## Provider compaction

With Claude 4.6 or later, or GPT-6 or later, through AI Gateway, the model's provider writes the compaction instead of fx. fx sends the provider the conversation exactly as the model saw it, and the provider returns a compaction block that stands in for the older turns. Later requests send that block, then the newest turns exactly as they were sent before, with the model's reasoning. Up to four of the newest turns follow the block, counting the turn in progress. fx cuts only at the start of a turn: when the cut would fall inside the turn in progress, fx compacts that turn too, and only the message that started it follows the block.

On these models, `/compact` doesn't compact at once. fx shows `Context will be compacted before your next message.` and compacts right before it sends that message, because only that request goes to the provider exactly as the conversation went before. Until then, Esc cancels it, and fx shows `Compaction cancelled. Try /compact again when ready.` While the provider writes its block, the number on the status line moves with the time it waits, not with written notes.

If the provider's compaction fails or returns no block, fx writes its own summary as described above and keeps no turns after it, because the reasoning of a kept turn is valid only after the conversation it came from. Compaction after a context overflow also uses fx's summary and keeps no turns.

A block works only with the model that wrote it. After you switch to another model, fx sends that model its own text of the compacted turns in place of the block: your messages, the assistant's final replies, and the tool call lines, word for word. fx saves the block with the session's checkpoint, so a resumed session sends the same block and turns. A [fork](https://fx.sh/docs/using-fx/sessions.md#fork-a-conversation) from a prompt after the compaction keeps the block too, and sends it only to the model that wrote it.

## Requests and saved history

Without provider compaction, automatic compaction asks the conversation's model for its notes in a request that repeats the pending conversation with the same instructions, tools, and settings, so the provider can reuse its prompt cache. `/compact`, compaction after a context overflow, and an automatic attempt that fails or doesn't fit send a separate request instead, with the model's reasoning turned off or at its lowest level. If that request fails or returns nothing, fx tries once more through AI Gateway with a model from another family: `openai/gpt-6-sol` when the conversation uses an Anthropic model, and `anthropic/claude-sonnet-5` otherwise. A large history may take several requests.

Compaction requests never use [Ultrafast](https://fx.sh/docs/configure-fx/models.md#ultrafast-mode). They count toward your provider usage and may add cost. See [Usage and costs](https://fx.sh/docs/using-fx/usage-and-costs.md#additional-model-requests).

Compaction does not delete the original conversation. [Full detail](https://fx.sh/docs/using-fx/keyboard-shortcuts.md#full-detail) loads earlier turns from the saved session, one compaction at a time. fx switches to the compacted context only after saving its checkpoint. If that fails, it keeps the previous context.

---

[Browse all fx documentation](https://fx.sh/llms.txt)
