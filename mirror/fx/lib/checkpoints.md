---
title: "Save and restore"
description: "Save a conversation and continue it in a new agent."
canonical_url: https://fx.sh/docs/lib/checkpoints
markdown_url: https://fx.sh/docs/lib/checkpoints.md
latest_stable: v0.0.21
---

# Save and restore

Checkpoints store a conversation's history and usage as opaque bytes, up to 4 MiB. Store them unchanged and restore them into a new session or engine to copy or branch a conversation elsewhere; [durability](https://fx.sh/docs/lib/durability.md) handles keeping a running session alive.

## Start sessions from a conversation

`session.checkpoint()` reads a session's history without changing it. Pass those bytes to `createFxAgent()`, and every new session the agent opens starts from that history:

```js
const history = await agent.session(sessionId).checkpoint()

// Pass a distinct name (or separate durability) while `agent` is still open.
const forked = createFxAgent({ name: 'forked', checkpoint: history })
forked.session().prompt('Now try a different approach.')
```

This fits a conversation template or branching several directions from one point. Pass a distinct `name` (or separate `durability`) because omitting both shares the `'default'` name and store, which throws `FX_AGENT_NAME_IN_USE` while `agent` is still open with different options.

## Save an engine's conversation

`createFxEngine()` keeps one conversation in memory. Call `checkpoint()` between turns and save the bytes:

```js
import { createFxEngine } from 'libfx'
import { writeFile, readFile } from 'node:fs/promises'

const apiKey = process.env.AI_GATEWAY_API_KEY
if (!apiKey) throw new Error('Set AI_GATEWAY_API_KEY')
const options = { apiKey }

const engine = await createFxEngine(options)
const turn = engine.prompt('Explain a database index in one sentence.')
for await (const _ of turn) {}
await writeFile('conversation.fx', await engine.checkpoint())
await engine.close()

const restored = await createFxEngine({ ...options, checkpoint: await readFile('conversation.fx') })
const next = restored.prompt('Give me an example of that.')
for await (const event of next) {
  if (event.type === 'text_delta') process.stdout.write(event.delta)
}
await restored.close()
```

`checkpoint()` rejects while a turn runs. Restoring a checkpoint doesn't restore credentials, the model, instructions, or tools, so supply them again. Checkpoints record the libfx version, tool set, and model that saved them; when any of those differ, libfx still restores the checkpoint and sends a `checkpoint.mismatch` event to `onEvent` naming what changed.

## Record mid-run

To save an engine's conversation in your own storage while a turn runs, pass a `persistence` store to `createFxEngine()` instead of a checkpoint. The engine appends opaque records as it works, so a new engine on the same store can call `engine.resume()` to continue an open turn.

See the [Save and restore reference](https://fx.sh/docs/lib/checkpoints/reference.md) for the `Persistence` interface, mid-run lifecycle, and checkpoint and journal format compatibility.

---

[Browse all fx documentation](https://fx.sh/llms.txt)
