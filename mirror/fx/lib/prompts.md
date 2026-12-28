---
title: "Prompts and streaming"
description: "Send prompts, read events, and continue a conversation."
canonical_url: https://fx.sh/docs/lib/prompts
markdown_url: https://fx.sh/docs/lib/prompts.md
latest_stable: v0.0.21
---

# Prompts and streaming

Each conversation is a session. Each `prompt()` starts a turn in that session, which streams events while it runs and ends with a result.

## Read the reply

```js
const turn = agent.session().prompt('Explain how a database index speeds up a query.')
for await (const event of turn) {
  if (event.type === 'text_delta') process.stdout.write(event.delta)
}
const result = await turn.result
console.log(result.stopReason, result.usage)
```

The turn runs whether or not you read its events, so you can await `turn.result` alone. Reading the events doesn't consume them, so several readers each get every event.

`result.stopReason` says how the turn ended, such as `end_turn`, `max_output_tokens`, or `cancelled`. Failed turns still resolve `result`, with the stop reason `error` and the reason in `result.error`. [`TurnResult`](https://fx.sh/docs/lib/api.md#turnresult-and-usage) lists every stop reason.

`prompt()` throws, and stores nothing, for input libfx refuses: an empty prompt, invalid image data, or input that with the session's `context` and settings exceeds 8 MiB of JSON. That last error has the code `FX_INPUT_TOO_LARGE`.

## Continue the conversation

Each session keeps earlier prompts, replies, and tool results. Save its ID and prompt it again from any process that creates the same agent:

```js
const { sessionId } = await turn.accepted

agent.session(sessionId).prompt('Give me an example.')
```

Calling `agent.session()` does no storage I/O until you use the session, and `turn.accepted` resolves once the prompt is stored. Each session runs one turn at a time, so a prompt sent while a turn runs waits behind it, even when it reaches another server. To add instructions to the running turn instead, use [steering](https://fx.sh/docs/lib/steering.md).

Each session can bring its own model, instructions, and tool context. They apply to the turns that session object starts:

```js
agent.session(sessionId, {
  model: { id: 'anthropic/claude-opus-5.5', effort: 'high' },
  instructions: 'You review pull requests.',
  context: { userId },
})
```

For a program with a single conversation, `agent.prompt()` prompts a session the agent opens for itself.

## Handle events

| Event | Description |
| --- | --- |
| `text_delta` | Piece of the reply |
| `reasoning_delta` | Reasoning text, when the model supplies it |
| `tool_start` | Tool call started |
| `tool_end` | Tool call completed or failed |
| `user_message` | Steering instructions entered the conversation |

[`TurnEvent`](https://fx.sh/docs/lib/api.md#turnevent) lists the fields.

## Stream to a browser

`turn.readable` is the turn as newline-delimited JSON, ready to return from a route. `session.stream(cursor)` returns the session's lines after `cursor` and stays open for new ones:

```js
// app/api/chat/route.js
import { agent } from '@/lib/agent'

export async function POST(request) {
  const sessionId = new URL(request.url).searchParams.get('sessionId') ?? undefined
  // Check that the caller may use this session.
  const turn = agent.session(sessionId).prompt(await request.text())
  return new Response(turn.readable)
}

export async function GET(request) {
  const params = new URL(request.url).searchParams
  const sessionId = params.get('sessionId')
  if (!sessionId) return new Response('sessionId is required', { status: 400 })
  // Same check as POST.
  return new Response(agent.session(sessionId).stream(Number(params.get('cursor') ?? 0)))
}
```

Each line is a JSON object. Besides the events above, a turn writes `turn_start`, which carries the `sessionId`, and `turn_end`, which carries the stop reason. Turns that stop at a function's time limit write `turn_yield`, and the process that continues a stopped turn writes `turn_resume`. Lines from `session.stream()` are numbered with a `cursor` from 1. When a client loses its connection, it calls `GET` with the last `cursor` it read, from any server, and continues after it. [`StreamLine`](https://fx.sh/docs/lib/api.md#streamline) lists every line.

## Avoid duplicate prompts

If a client might send the same request twice, give the prompt a `messageId`:

```js
agent.session(sessionId).prompt(text, { messageId: clientMessageId })
```

Prompts carrying an ID the session already accepted run nothing new and follow the original turn. Once that turn has started, `repeated: true` appears on `result` and on the `turn_end` line in `turn.readable`. If a retry arrives while the turn is still waiting to start, behind another turn or before its start is stored, libfx omits `repeated: true`. Reusing a steer's `messageId` rejects with `FX_MESSAGE_ID_IN_USE`.

## Stop a turn

Call `session.cancel()` to cancel only the running turn; queued prompts still run. Pass an `AbortSignal` as `signal` to cancel that prompt whether it's running or waiting. If `signal` is already aborted before the send begins, libfx stores nothing, yet `accepted` resolves and `result` resolves with `stopReason: 'cancelled'`. Cancellation can't undo tool actions that already finished.

libfx turns have no fixed model-step limit. Cancel turns that exceed your application's time or usage budget.

When your process is done, call `await agent.close()`. It waits for the turns this process is running, then releases their sessions. Once called, the agent and every session object it opened refuse new calls with `"fx agent is closed"`, even if another agent reopens the session.

---

[Browse all fx documentation](https://fx.sh/llms.txt)
