---
title: "Subagents reference"
description: "Tool schema, parameters, limits, status states, lifecycle rules, Ultrafast inheritance, and access rules for subagents."
canonical_url: https://fx.sh/docs/capabilities/subagents/reference
markdown_url: https://fx.sh/docs/capabilities/subagents/reference.md
latest_stable: v0.0.21
---

# Subagents reference

[Subagents](https://fx.sh/docs/capabilities/subagents.md) / Subagents reference

Subagents run independent work inside a session alongside their parent in the same workspace. Use this reference for messaging behavior, status diagnostics, lifecycle rules, Ultrafast inheritance, access rules, limits, and the `subagent` tool contract.

## Messaging and live inspection

Message a new name to start a subagent, or an open name to continue it (for example, `Start a subagent named reviewer to check the parser tests.`). The parent can keep working, end its turn, call `status`, or call `wait`.

Working subagents read new messages at their next step, such as after a tool call finishes. When a subagent isn't running a turn, messages queue and enter its next turn together. Reports, stop notices, and user-typed messages bypass the 64-message agent queue limit.

Subagents can't read attached images directly; naming `[Image #1]` substitutes its saved file path. Typing while the parent waits ends the `wait` call so the parent answers you first.

Subagents persist on resume and stay hidden from `fx sessions` and `fx -r`. Legacy single-task subagents from earlier fx versions can't take messages.

Inspect live subagents and transcripts from your terminal (see [running sessions](https://fx.sh/docs/using-fx/sessions/reference.md#see-whats-running) for all options):

```bash
fx sessions --live
fx sessions --live --json
fx session your-session-id/reviewer
fx session your-session-id/reviewer/helper
```

## Status and quiet commands

For working subagents, `status` reports the current tool call and its **tool-call** elapsed time (such as `in Waiting for npm test for 4m12s`), waiting count, last outcome, `report` rule, and purpose. Possible states are `working`, `idle`, `waiting for an approval`, `waiting for the user's answer`, `interrupted`, `finished`, and `refuses messages until fx restarts`.

After 2 minutes (120 seconds) without command output, fx notifies the parent when that wait ends, once per quiet spell and without stopping the command (see [background commands](https://fx.sh/docs/capabilities/tools/reference.md#background-commands)):

```text
fx: my command `npm test` has had no output for 2m5s. It may still be working, or it may be hung. Message me to check on it, or stop me.
```

Active commands report `still active (using CPU)`, `still active (writing files)`, or `still active (using CPU and writing files)`. Notices wake `wait`. Recognized secrets, such as `OPENAI_API_KEY=` values and bearer tokens, appear as `[redacted]` in notices and `status`.

## Reports and diagnostics

When work ends, its report joins a working parent's next step or starts an idle parent's next turn. In ACP editors, every report starts a new turn.

| `report` | Fires when |
| --- | --- |
| `final` | Parent- or child-started work completes or cancels, plus `failed`, `interrupted`, and `lost`. |
| `every_turn` | Any turn ends, including turns you start on its screen. |
| `never` | Only `failed`, `interrupted`, and `lost` (such as a crash). |

Change the timing when messaging, for example `Start a subagent named watcher that reports after every turn.` Terminal rows show the end state (`reviewer finished`, `reviewer failed`, or interrupted) or `Message from reviewer`, and `ctrl+o` expands the full text. Both are framed as untrusted agent output, not user instructions.

Reports set `started_by: "user"` on user turns and `cause` (`user_stop`, `fx_quit`, or `user_close`) on cancellation. Direct messages from user turns also set `started_by: "user"`.

Messages to `"parent"` include fx-written `user_typed` entries (newest last, UTF-8 truncated) so the parent can verify your exact words.

Failed reports include the provider or runtime error (up to 256 bytes, persisted across restarts) and any partial result. When paused on a failed request or waiting on you, fx sends only a fixed reason (`Out of credits`, `an MCP server asks for input`, or `an MCP server asks to sign in`), leaving out question text, field values, and URLs.

## Questions, approvals, and screen controls

Subagents never ask you questions directly. They message `"parent"`, which answers or opens its own question box and relays your reply to start the next turn. Nested subagents behave the same way across the terminal, `fx ask`, and ACP editors.

For tool approvals, fx notifies the parent to call `approve` or `deny`. Calling `approve` checks that exact call under parent permissions; if that check refuses, fails, or can't run, fx denies it.

In the terminal, prompts also show on the subagent's screen, or on its instance's screen while off screen (named, oldest first). Switching moves them back, and answering on screen resolves them so later parent calls see they're no longer waiting.

Off-screen footer states show `reviewer needs approval · main ↓` for a waiting approval, `reviewer needs you · main ↓` when input is needed (such as out of credits), or `1 subagent working · main ↓` for the active count.

Open the [agent list](https://fx.sh/docs/using-fx/instances.md#switch-between-instances) with `down` (from an empty composer), `ctrl+x`, or `/agents`. Rows sit under their instance, titled from their first task, with nested subagents indented beneath their parent. While working, each row shows **turn** elapsed time (paused while waiting on you), such as `working 4m12s`. Check `status` when you want the current tool-call duration.

| Key | Action |
| --- | --- |
| `up` / `down` | Preview each conversation in place (clears and prints). Off-screen agents keep streaming, and resumed subagents show saved history before running again. |
| `enter` | Stay and type. The footer shows `reviewer · done ↓`, `reviewer · failed ↓`, or `reviewer · stopped ↓`, clearing during active turns. |
| `esc` | Return to the agent the list opened on. |

### Per-subagent settings

On a subagent's screen, typed messages stay local; the parent sees the turn only under `every_turn` or on failure. Press `esc` twice to stop its turn. For parent work, unread parent messages drop and the parent receives the count. Sending an image or `$skill` while working ends the turn so your prompt runs next, and parent work counts as done.

Provider, model, reasoning effort, fast mode, Ultrafast mode, and permission mode changes apply to that subagent only. The exception is `/permissions reset`, which resets the **root instance** to `ask` and clears its session grants while leaving the subagent's own override unchanged.

Session commands (`/resume`, `/new`, `/fork`, `/clear`, `/reset`, and `/close`) work only on the instance screen.

## Keep, stop, and exit behavior

Each turn, the parent gets a roster of each subagent's state, last outcome, and purpose (the first line of `instructions` or the first task). Spawning lists idle subagents, and reports note when one is idle. The parent reuses context, closes finished ones, and asks you with suggestions when unsure.

Sending `message` after `stop`, even in the same reply, queues it for the next turn (for example, `Stop reviewer and have it review auth.zig.`).

Owed reports stay saved and arrive in order on resume. When fx exits mid-turn:

| Exit cause | Effect on resume |
| --- | --- |
| Closed window, `SIGHUP`, `SIGTERM`, outside `SIGINT`, upgrade restart, or `/quit` past the 750 ms handover window (2-second budget) | Auto-continues the turn (with saved admission) and suppresses the cancelled report. |
| Explicit `/quit` within 750 ms (or no saved admission) | Marks as `cancelled` (`fx_quit`) and reports on resume. |
| Crash | Marks as `interrupted` (or `lost` if unlogged) and owes a report. |

Closing stops the turn, drops queued messages, and deletes the subagent and its children permanently so they're absent on resume. Highlight it in the agent list, press `delete` (`backspace`), then press `delete` again (any other key keeps it). If it's on screen when closed (manually or by the parent), fx shows the row above it. If you close a subagent running parent work, fx notifies the parent. Messaging a closed name starts fresh.

### Start another conversation

`/new`, `/clear`, `/reset`, `/resume`, and `/fork` cancel running subagents without a report and print the stopped count. Running `/close` on an instance also stops its subagents without a report.

Subagents, history, and owed reports stay in the session you left; reopen it with `fx --resume` (`fx -r`). `/fork` can also [copy them into the fork](https://fx.sh/docs/using-fx/sessions.md#fork-a-conversation).

## Profiles and models

An [agent profile](https://fx.sh/docs/configure-fx/agent-profiles.md) sets tools, MCP servers, permission mode, model, effort, and instructions. fx lists available profiles for the parent, and every subagent receives its name and parent regardless of profile (for example, `Have a subagent in the reviewer profile check the new tests.`).

### Choose a model

Set `model` and `effort` per subagent. For example, keep [GPT-6 Astra](https://vercel.com/ai-gateway/models/gpt-6-astra) in `main` and ask: `Have a subagent use Kimi K3 to implement this plan. Return the changes and test results for review.`

Selections persist across messages. Run `fx models ls --json` for exact catalog IDs (see [models](https://fx.sh/docs/configure-fx/models.md)):

```bash
fx models ls --json
```

Output includes `kind`, `count`, `ids`, and `models` entries such as `{"id":"moonshotai/kimi-k3","name":"Kimi K3","efforts":["low","high","max"],"fast":true,"ultrafast":false}`.

## Ultrafast inheritance

New subagents inherit the parent turn's [Ultrafast request](https://fx.sh/docs/configure-fx/models/reference.md#ultrafast-mode). The model must advertise Ultrafast pricing through AI Gateway, and changing models doesn't bypass that check.

Resumed subagents keep their saved preference. Turning Ultrafast off explicitly on a child keeps it off, and a parent with Ultrafast off blocks saved child opt-in. Turn it off with `/ultrafast off`, `--no-ultrafast`, or `FX_ULTRAFAST=0`.

Subagent requests bill separately and can incur Ultrafast prices (see [usage and costs](https://fx.sh/docs/using-fx/usage-and-costs.md)).

## Access

In `main`, a subagent inherits parent tools, MCP servers, and permission mode, following `ask` and `auto` changes at its next tool call. Named profiles supply their own tools and MCP servers, and run in the stricter of profile mode and parent mode. Screen overrides win over both (see [per-subagent settings](#per-subagent-settings)).

"Don't ask again" approvals save as session grants on the top-level instance, shared by `main` and its subagents. Other [instances](https://fx.sh/docs/using-fx/instances.md) keep separate lists (see [session grants](https://fx.sh/docs/configure-fx/permissions/reference.md#session-grants)).

Subagents spawn children unless their profile omits `subagent`. Grandchildren report to their parent and can't spawn further subagents. Give concurrent file-editing subagents separate areas to avoid conflicts.

## `subagent` tool reference

Send one flat JSON object (`additional_properties: false`). Unsupported fields for `action` return `unknown_field`.

### Actions

| `action` | Required | Optional | Behavior |
| --- | --- | --- | --- |
| `message` | `agent`, `message` | `instructions`, `report`, `model`, `effort`, `profile` | Start or message; returns right away. |
| `wait` | None | `agent` (ignored) | Block until any subagent reports or messages. |
| `status` | None | `agent` | List open subagents (or one) and state. |
| `stop` | `agent` | None | End turn; drop unread and queued messages (returns count); no report. |
| `close` | `agent` or `agents` | None | Stop, drop queue, and delete subagents and children; no report. |
| `approve` | `agent` | None | Allow waiting approval once under parent authority. |
| `deny` | `agent` | `message` | Refuse waiting approval; `message` gives reason. |

### Parameters

| Parameter | Type | Default | Required | Constraints |
| --- | --- | --- | --- | --- |
| `action` | `string` | None | Yes | `message`, `wait`, `status`, `stop`, `close`, `approve`, `deny`. |
| `agent` | `string` | None | By action | 1 to 64 chars (`a-z`, `0-9`, `_`, `-`; starts alphanumeric). `"parent"` for `message` only. |
| `agents` | `string[]` | None | `close`* | 1 to 256 child names (deduplicated, ordered). Excludes `agent` (`conflicting_fields`). |
| `message` | `string` | None | `message` | 1 to 65,536 bytes (64 KiB), valid text, no NUL. |
| `instructions` | `string` | `""` | No | 1 to 65,536 bytes, no NUL. Creation or idle only (`child_busy`). |
| `report` | `string` | `final` | No | `final`, `every_turn`, `never`. Omit to keep the current rule. |
| `model` | `string` | Profile or parent | No | Creation only. 1 to 1,024 bytes; no control chars or edge spaces. |
| `effort` | `string` | Profile or parent | No | Creation only. One word, 1 to 64 chars (`a-z`, `A-Z`, `0-9`, `-`, `_`, `.`). |
| `profile` | `string` | `main` | No | Creation only. 1 to 64 chars (`a-z`, `0-9`, `-`, `_`). |

\*Pass either `agent` or `agents` (passing both returns `conflicting_fields`). Setting `model`, `effort`, or `profile` after creation returns `override_after_create`. Messaging `"parent"` allows only `action`, `agent`, and `message` (`invalid_parent_message`).

```json
{"action":"message","agent":"reviewer","message":"Review parser tests; do not edit files.","instructions":"Read-only reviewer.","report":"final","model":"moonshotai/kimi-k3","effort":"high","profile":"reviewer"}
```

```json
{"action":"deny","agent":"reviewer","message":"Skip package installs during review."}
```

```json
{"action":"close","agents":["reviewer","watcher"]}
```

### Limits

| Limit | Value |
| --- | --- |
| Open subagents per session | 256 (never auto-closed) |
| Nesting depth | 2 levels (grandchildren omit `subagent`) |
| Subagent queue | 64 queued (`queue_full`); 64 unread in-turn (`feedback_capacity`) |
| Parent queue | 64 combined across subagents (`queue_full`) |
| Pending approvals per host | 64 |
| `user_typed` capture | Last 8 turn lines, 2,048 bytes max each |
| Quiet-command notice | 2 minutes (120 seconds) without output |

---

[Browse all fx documentation](https://fx.sh/llms.txt)
