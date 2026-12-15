---
title: "Steering"
description: "Send follow-up instructions while the agent works."
canonical_url: https://fx.sh/docs/lib/steering
markdown_url: https://fx.sh/docs/lib/steering.md
latest_stable: v0.0.20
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

A `user_message` event marks when the instructions enter the conversation. Keep reading the same turn's events and await the same `turn.result`.

`steer()` works from any process that has the agent, not only the one running the turn. A repeated `messageId` adds nothing; reusing a prompt's id rejects with `FX_MESSAGE_ID_IN_USE`. The promise resolves once the steer is stored, and `user_message.id` identifies it when it joins a turn.

When a turn is waiting to start, steering joins that turn. When no turn runs or waits, steering becomes the next turn. A steer can also take the same input blocks as a [session prompt](https://fx.sh/docs/lib/api.md#promptinput-and-promptoptions), including base64 images. A steer with images or resources cannot join a turn: the running turn ends at its next safe point, and the steer runs next.

The input, caller context, and session settings share the durable [8 MiB input limit](https://fx.sh/docs/lib/durability.md#input-limits).

A message sent with `prompt()` while a turn runs doesn't steer it: it waits and runs as the next turn.

## Steer an engine

A turn from `createFxEngine()` steers itself, and can take a steer back before the model sees it:

```js
const turn = engine.prompt('Review this change.')
const steer = turn.steer('Focus on the database migration first.')

// If the user takes the message back:
const outcome = await turn.withdraw(steer.id) // 'withdrawn' or 'already_placed'
```

`steer.id` is available at once, and the promise resolves to `{ id }` once the engine accepts the steer. An engine's steer takes text only. Each steer holds up to 64 KiB of text, and up to 64 steers, 1 MiB in total, can wait for the next model request.

---

[Browse all fx documentation](https://fx.sh/llms.txt)
