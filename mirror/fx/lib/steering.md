---
title: "Steering"
description: "Send follow-up instructions while the agent works."
canonical_url: https://fx.sh/docs/lib/steering
markdown_url: https://fx.sh/docs/lib/steering.md
latest_stable: v0.0.21
---

# Steering

Call `session.steer()` to guide a running turn. While the model streams a response, text steering cuts it short and continues the turn with your instructions. While a tool call streams or a tool runs, steering waits for it to finish.

## Send a follow-up

```js
const session = agent.session(sessionId)
const turn = session.prompt('Review this change.')

// When the user sends another message mid-turn:
const { messageId } = await session.steer('Focus on the database migration first.', {
  messageId: 'focus-migration',
})
```

The `user_message` event marks when the instructions enter the conversation. Keep reading the same turn's events and await the same `turn.result`.

`steer()` works from any process that has the agent, not only the one running the turn. Repeated `messageId` values add nothing, and reusing a prompt's ID rejects with `FX_MESSAGE_ID_IN_USE`. The promise resolves once the steer is stored, and `user_message.id` identifies it when it joins a turn.

When a turn is waiting to start, steering joins that turn. When no turn runs or waits, steering becomes the next turn. Text steering sends guidance to the model; even a message such as `"stop it"` doesn't cancel the turn. Steers also accept the same input blocks as a [session prompt](https://fx.sh/docs/lib/api.md#promptinput-and-promptoptions), including base64 images. Steers with images or resources can't join a turn, so the running turn ends at its next safe point and the steer runs next.

The input, caller context, and session settings share the durable [8 MiB input limit](https://fx.sh/docs/lib/durability/reference.md#input-limits).

Messages sent with `prompt()` while a turn runs wait and run as the next turn instead of steering it.

## Steer an engine

Turns from `createFxEngine()` steer themselves with `turn.steer(input, id?)`, and you can withdraw a steer before the model sees it:

```js
const turn = engine.prompt('Review this change.')
const steer = turn.steer('Focus on the database migration first.', 'focus-migration') // id is optional

// If the user takes the message back:
const outcome = await turn.withdraw(steer.id) // 'withdrawn' or 'already_placed'
```

`steer.id` is available at once, holding the optional `id` you supplied or a generated one. The promise resolves to `{ id }` once the engine takes the steer at a boundary (and stores its acceptance when `persistence` is enabled), or to `{ id, withdrawn: true }` if `turn.withdraw()` cancels it first. If the turn ends, cancels, or aborts before taking the steer, the promise rejects with `"the turn ended before it took the steer"`.

In `v0.0.21`, don't await `turn.steer()` inside a tool's `execute()`. The turn accepts the steer only after the running tool finishes, so awaiting it inside the tool deadlocks.

Don't reuse a steer `id` in the same turn either. Passing an `id` already used by an earlier steer in that turn, whether open, taken, or withdrawn, rejects at once with `"Invalid or repeated input id"`. Steers refused before acceptance, such as when the queue is full, don't consume their `id`, and a later turn may reuse it.

An engine's steer takes text only. Each steer holds up to 64 KiB of text, and up to 64 steers, 1 MiB in total, can wait for the next model request.

---

[Browse all fx documentation](https://fx.sh/llms.txt)
