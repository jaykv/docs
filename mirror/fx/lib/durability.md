---
title: "Durability"
description: "Keep sessions running through crashes, deploys, and function timeouts."
canonical_url: https://fx.sh/docs/lib/durability
markdown_url: https://fx.sh/docs/lib/durability.md
latest_stable: v0.0.21
---

# Durability

libfx sessions outlive the process that starts them. When a server crashes, a deploy replaces it, or a serverless function reaches its time limit mid-reply, the next process continues the turn from its last stored step without repeating finished model calls.

## Storage adapters

When you omit `durability`, libfx picks `vercel()` on Vercel, `local()` in Node.js, and `memory()` in browsers. Pass one of the four adapters when you want explicit storage:

| Adapter | Where sessions live |
| --- | --- |
| `memory()` | Process or page memory only, suited to tests and single-process runs |
| `local()` | Session files on local disk in Node.js |
| `vercel()` | Vercel's World, the store and queue behind Vercel Workflow |
| `world()` | External Workflow World you provide, such as Postgres |

## Run on Vercel

Create the agent once in `lib/agent.js` with `vercel()` from `libfx/durable-vercel`, then export `agent.wakeHandler()` from `app/api/libfx/route.js` so Vercel Queues can deliver and recover turns:

```js
// lib/agent.js
import { createFxAgent } from 'libfx'
import { vercel } from 'libfx/durable-vercel'

export const agent = createFxAgent({
  model: 'anthropic/claude-opus-5.5',
  durability: vercel(),
})
```

```js
// app/api/libfx/route.js
import { agent } from '@/lib/agent'

export const POST = agent.wakeHandler()
```

Subscribe `app/api/libfx/route.js` in `vercel.json` with the queue trigger shown in the [durability reference](https://fx.sh/docs/lib/durability/reference.md#on-vercel).

## Run locally

Pass `local()` from `libfx/durable-local` to pick a directory explicitly in Node.js, then pass the returned `sessionId` to continue the conversation from any process:

```js
import { createFxAgent } from 'libfx'
import { local } from 'libfx/durable-local'

export const agent = createFxAgent({ durability: local({ dir: '.fx/sessions' }) })

const turn = agent.session().prompt('Plan the migration.')
const { sessionId } = await turn.accepted
```

## Retries and resuming

Pass a `messageId` to `prompt()` or `steer()` so retrying an already accepted input runs nothing new; reusing a steer's ID for a prompt, or a prompt's ID for a steer, rejects with `FX_MESSAGE_ID_IN_USE`. Call [`session.resume()`](https://fx.sh/docs/lib/api.md#sessionresume) to continue a turn left open by a stopped process; its `result` resolves with `stopReason: 'idle'` when no turn is open.

For default storage directories, `vercel.json` trigger settings, multi-agent routing, tool `idempotent` rules, `world()` options, `onEvent` recovery events, and format compatibility, read the [durability reference](https://fx.sh/docs/lib/durability/reference.md).

---

[Browse all fx documentation](https://fx.sh/llms.txt)
