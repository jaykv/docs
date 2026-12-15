---
title: "Durability"
description: "Keep sessions running through crashes, deploys, and function timeouts."
canonical_url: https://fx.sh/docs/lib/durability
markdown_url: https://fx.sh/docs/lib/durability.md
latest_stable: v0.0.20
---

# Durability

A libfx session outlives the process that runs it. When a server crashes, a deploy replaces it, or a function reaches its time limit in the middle of a reply, the next process that gets the session continues the turn where it stopped. Your code stays the same, with no recovery code to write.

```js
import { createFxAgent } from 'libfx'

export const agent = createFxAgent({ model: 'anthropic/claude-opus-5.5' })
```

```js
const turn = agent.session().prompt('Plan the migration.')
const { sessionId } = await turn.accepted

// Later, from any process:
agent.session(sessionId).prompt('Start with the schema.')
```

## How a turn survives

libfx writes three things as a session runs:

1. **The prompt, before it's accepted.** `turn.accepted` resolves once the prompt is stored, so a prompt the user saw as sent is never lost. A prompt that arrives while a turn runs is stored behind it. A prompt or steer whose input, with the session's `context` and settings, comes to more than 8 MiB of JSON is rejected with `FX_INPUT_TOO_LARGE` before anything is stored.
2. **Each step of the turn, as it happens.** Model responses and tool results are stored as they finish, so a continued turn doesn't repeat a model call it already paid for.
3. **The session's stream.** Every event a client sees is stored, so `session.stream(cursor)` can replay it to any server.

When the process running a turn dies, the next process that gets work for its session finds the turn open and continues it from the last stored step. The model is told the turn was interrupted, so it can check what happened before going on. One process runs a session's turns at a time. A process that was replaced while it ran is refused at its next write, so a session's history never mixes two writers.

## Where sessions live

libfx picks where to keep sessions from the environment:

| Where your code runs | Durability | Sessions live in |
| --- | --- | --- |
| Vercel | `vercel()` | Vercel's World, the store and queue behind Vercel Workflow |
| Node.js | `local()` | Files in `FX_SESSIONS_DIR`, or in `libfx/sessions` under the system's temporary directory |
| Browsers | `memory()` | The page's memory, for the life of the page |

To choose yourself, pass `durability`:

```js
import { createFxAgent, memory } from 'libfx'
import { local } from 'libfx/durable-local'

createFxAgent({ durability: local({ dir: '.fx/sessions' }) })
createFxAgent({ durability: memory() }) // nothing outlives the process
```

When a process dies, `local()` frees its sessions at once. `memory()` keeps sessions only in the process that created them, which suits tests and single-process tools.

`local()` keeps each line of a session's stream in a file of its own. An open `session.stream()` reader checks all of them every 100 ms, and each prompt reads them once, so a session with tens of thousands of lines costs CPU while it sits idle and takes longer to accept a prompt. For long sessions, such as one session per chat in a chat app, keep sessions in a database-backed World with `world()`, as [Your own store](#your-own-store) describes.

## On Vercel

Add one route, `app/api/libfx/route.js`:

```js
import { agent } from '@/lib/agent'

export const POST = agent.wakeHandler()
```

Then subscribe it to libfx's queue in `vercel.json`:

```json
{
  "functions": {
    "app/api/libfx/route.js": {
      "experimentalTriggers": [{ "type": "queue/v2beta", "topic": "__libfx_wkf_workflow_session", "retryAfterSeconds": 5 }]
    }
  }
}
```

The trigger makes the route private: it has no public URL, and only Vercel Queues can call it. Keep `wakeHandler()` on that route only.

libfx reaches AI Gateway with the deployment's OIDC token, so there is no key to set.

When no other invocation holds the session, `prompt()` runs the turn in the request that called it, so the first model request goes out without a queue hop, and the function stays alive for the turn after the route responds. Vercel Queues keeps a delivery for the stored input until after that request's time limit, so if the request dies mid-turn, the delivery continues the turn. Every other turn goes through Vercel Queues to this route.

| When | What happens |
| --- | --- |
| A turn gets within 30 seconds of the function's time limit | libfx stops the turn, and the next invocation continues it. `onEvent` gets `session.deadline`. |
| Vercel sends the function `SIGTERM` before it stops the instance | libfx hands the process's turns off with [`agent.handOff({ within: 250 })`](https://fx.sh/docs/lib/api.md#agenthandoff), and the next invocation continues them without telling the model. A turn that reaches no safe point in 250 ms is cut off, and `onEvent` gets `session.handoff`. Set `handOffOnSigterm` to change the bound or turn it off. |
| The function's process exits mid-turn | Vercel runs the same delivery again about a second later, and that invocation continues the turn. |
| A function stops without its process exiting | It holds the session until Vercel Queues' hold on the message runs out, up to five minutes. A prompt sent to the session meanwhile continues the turn at that function's time limit, if that comes sooner. |
| A function that only stalled wakes up after that | It's refused at its next write. `onEvent` gets `session.fenced`. |

A step that always outlasts the function would be cut off forever, so after the time limit cuts off the same step three times in a row, the next invocation stops running it. A cut-off tool call is reported to the model as possibly partly run, and a cut-off model request ends the turn as `cancelled`. The session's next prompt runs as usual.

`vercel()` from `libfx/durable-vercel` takes two options. `reserveMs` changes the 30-second margin before the time limit. `leaseMs` bounds the case of a function that stops without exiting: the function renews a lease of that length on its session every third of it, and the session frees that long after the last renewal. With `leaseMs`, every prompt goes through the queue instead of running in the request.

```js
import { vercel } from 'libfx/durable-vercel'

createFxAgent({ durability: vercel({ reserveMs: 60_000, leaseMs: 15_000 }) })
```

## Several agents

An app can have more than one durable agent, each with its own model, instructions, and tools. Give each one a name of 1 to 64 letters, digits, `.`, `_`, or `-`, starting with a letter or digit:

```js
export const support = createFxAgent({ name: 'support', instructions: 'Answer billing questions.' })
export const coding = createFxAgent({ name: 'coding', model: 'anthropic/claude-opus-5.5', tools })
```

A session belongs to the agent that created it, and its turns run only on an agent with that name. A prompt sent through another agent, such as `coding.session(supportSessionId).prompt()`, still runs on `support`, and the sending agent's `onEvent` gets `session.forwarded`. An agent created without a name is named `default`.

- Agents with the same name are copies of one agent, such as one on each server, and take turns running its sessions. In one process, every agent with a name on a store must have the same options: creating one with different options throws `FX_AGENT_NAME_IN_USE`. libfx compares every option except `onEvent`: plain objects and arrays by value, and functions, such as a tool's `execute`, by identity. In Node, agents created without a name or a durability share the name `default` and the default store, so an app that serves several customers gives each customer's agent its own name. Unnamed browser agents use separate in-memory stores. Create an agent once, at module scope, or close it when you're done with it.
- Keep names stable. A session keeps the name it was created with, so renaming an agent leaves its sessions with no agent to run them.
- A process that gets a turn for a name it has no agent for refuses it with an `FX_NO_AGENT` error naming the agent, and the queue delivers it again.
- Agents share sessions through their durability. Give agents that share sessions the same durability, or none: agents created without one share the default.
- One route takes the deliveries for every World in the process and hands each to the agent of its name on the store it names. A World's store is its `store` option, or its name, and each `local()` folder is a store of its own. An app that serves several customers gives each customer a store of its own, and never shares one store between customers who must not reach each other's sessions.

On Vercel, one route serves every agent. Mount `wakeHandler()` from `libfx`, and import the module that creates your agents, so a function that only receives queue messages has them:

```js
// app/api/libfx/route.js
import { wakeHandler } from 'libfx'
import '@/lib/agents'

export const POST = wakeHandler()
```

The `vercel.json` trigger stays the same. If the route's function creates no agent that takes deliveries from a route, the handler responds with status 503.

### Separate customers

Queue messages identify the agent, store, session, and input to run. libfx reads the input and its caller context from the session's log, not from the delivery body. A delivery that names an input the session's log doesn't hold, or names no input libfx can read, runs nothing and emits `session.refused`. This prevents a delivery from inventing input or changing its context; it does not replace authentication on a queue route.

### Input limits

A durable prompt or steer, including its caller context and session settings, must fit within 8 MiB of JSON. libfx rejects a larger input with `FX_INPUT_TOO_LARGE` before saving it: `prompt()` throws the error, and `steer()` rejects with it. The error is a `RangeError` whose `bytes` and `limit` give the input's size and the limit.

## Tools with effects

When a process stops during a tool call, libfx can't know whether the call finished, so each tool says whether it's safe to run twice. `createFxAgent()` refuses a tool that doesn't set `idempotent`:

```js
const byId = { type: 'object', properties: { id: { type: 'string' } }, required: ['id'] }

const tools = [
  {
    name: 'get_order',
    description: 'Look up an order.',
    inputSchema: byId,
    idempotent: true,
    execute: ({ id }) => orders.get(id),
  },
  {
    name: 'refund_order',
    description: 'Refund an order.',
    inputSchema: byId,
    idempotent: true,
    writes: true,
    execute: ({ id }, { executionId }) =>
      payments.refund(id, { idempotencyKey: executionId }),
  },
]
```

When the turn continues, a call to an `idempotent: true` tool runs again. A call to any other tool never runs twice on its own: the model hears that it may have partly run, so it can check before trying again or ask the user. A call that finished before the process stopped keeps its result.

`executionId` stays the same each time a call runs, so a payment service that uses it as an idempotency key never refunds twice. That makes `refund_order` safe to mark `idempotent: true`, with `writes: true` because it changes something.

A tool marked `idempotent: true` without `writes: true`, such as `get_order`, starts as soon as the model asks for it, while libfx saves the call. Every other tool starts only once its call is saved.

Tools from an [MCP adapter](https://fx.sh/docs/lib/mcp.md) are marked `idempotent: false`, so libfx never reruns them. If you know an MCP tool is safe to run twice, you can set its `idempotent` to `true`.

## Session ids

On `local()`, `vercel()`, and `world()`, a session id is a Workflow run id: `wrun_` followed by 10 to 64 letters and digits. Take it from `turn.accepted`, or create one before the first prompt with `await agent.newSessionId()`. libfx refuses any other id with a `TypeError`. On `memory()`, an id is any 1 to 128 letters, digits, `.`, `_`, or `-`.

libfx doesn't know who is calling. Anyone with a session's id can prompt, steer, cancel, stream, or checkpoint the session, so check that the caller may use a session before you open it.

## What a session stores

A session stores the conversation: prompts and their images, model output, tool calls, and their results. With each prompt and steer it also stores the caller's `context` and the session's settings, the `model` and `instructions` passed to `agent.session()`, so keep secrets out of `context`. It doesn't store the agent's model, instructions, credentials, tools, MCP clients, or skills. Every process passes those when it creates the agent, so create the agent with the same options on every server.

Context and session settings are copied when `agent.session()` is called. Changing the original objects afterward does not change later inputs or their tool context.

If a session's saved checkpoint uses a supported format but came from a different libfx version, tool set, or model, it still loads, and `onEvent` gets a `checkpoint.mismatch` event naming what changed. Before upgrading a shared session store to 0.0.16, update every worker: 0.0.15 cannot read saved turns containing the new context updates. See [Compatibility](https://fx.sh/docs/lib/checkpoints.md#compatibility).

## Watch recovery

`onEvent` receives the session events beside the model's output:

| Event | Meaning |
| --- | --- |
| `session.deadline` | The function's time limit stopped a turn. `cutoffs` counts how many times in a row it stopped the same step. |
| `session.fenced` | Another process took over the session, so this one stopped writing. |
| `session.forwarded` | A prompt for another agent's session reached this agent, which sent it on. `agent` names the session's agent. |
| `session.refused` | A queue delivery named an input the session never stored, or no input libfx can read, so nothing ran. `reason` is `unknown message` or `malformed message`. |
| `session.error` | Storing a session or running its engine failed. |
| `ui.error` | Writing a line to the session's stream failed. `error` names the error. |
| `checkpoint.mismatch` | A checkpoint saved under a different libfx version, tool set, or model loaded. |

## Your own store

To keep sessions somewhere else, pass a [Workflow World](https://workflow-sdk.dev/worlds) to `world()` from `libfx/durable-world`. With Workflow's Postgres World:

```js
import { createWorld } from '@workflow/world-postgres'
import { createFxAgent } from 'libfx'
import { world } from 'libfx/durable-world'

const sessions = createWorld({
  connectionString: process.env.DATABASE_URL,
  namespace: 'libfx',
  jobPrefix: 'libfx_',
})
await sessions.start()

export const agent = createFxAgent({
  durability: world(sessions, { name: 'postgres', queueDurable: true }),
})
```

A World that delivers queue messages over HTTP needs `agent.wakeHandler()`, or `wakeHandler()` for several agents, at the address it posts to. Workflow's Postgres World 5.0.2 posts every message to `/.well-known/workflow/v1/flow` on your app. That address is public, so check that each request comes from your World's queue before you call the handler. libfx runs only inputs its sessions already stored, but a forged request can still wake a session. A World you create stays yours: libfx doesn't start or close it, so start it before the agent's first prompt and close it after `agent.close()`.

On a World with Workflow's in-band writer fence, the World itself refuses a write from a worker that another worker replaced, and stores nothing of it. libfx finds the fence in the World's capabilities, so there's nothing to configure. On a World without it, libfx detects the replaced worker after its write, and the session's log ignores what that worker wrote.

To keep customers apart, give each customer's World a store of its own with `store`, such as `world(acmeSessions, { store: 'acme' })`. A delivery reaches only agents on the store it names, and on one store an agent name belongs to one set of options.

The `store` label does not create a database namespace or authorize access to a session. Configure separate underlying World stores for customers who must not share sessions, then give them matching labels.

`world()` takes options for what libfx can't learn from the World itself:

| Option | Default | Meaning |
| --- | --- | --- |
| `name` | `'world'` | The durability's name in errors |
| `store` | `name` | The store the World keeps sessions in. Queue messages name it, so a delivery reaches only the agents on its store. Give each customer a store of its own |
| `queueDurable` | `false` | The queue keeps a message until a delivery acknowledges it, across crashes. `prompt()` stores each prompt first either way |
| `queueLeases` | `false` | The queue keeps a message from every other delivery while one handles it, and delivers it again once that delivery's process is gone, as Vercel Queues does. A worker then holds its session for as long as its delivery runs, and renews nothing. The World must pass each handler the queue's `messageId` and delivery `attempt` |
| `runInRequest` | `true` with `queueLeases` | A prompt runs in the request that took it when no worker holds the session, and the queue keeps the prompt as a backstop until after that request's deadline. Requires `queueLeases` |
| `waitUntil` | none | Keeps the request alive until a turn it runs after its response settles, such as Vercel's `waitUntil` or Next's `after()` |
| `leaseMs` | `15000` | How long a lease lasts after its worker took or renewed it. At least `1000` |
| `pollMs` | `1000` | How often a waiting worker reads the session again |
| `maxDurationMs` | none | Each delivery stops `reserveMs` before this, or before the World's own deadline |
| `reserveMs` | `30000` | How long before the deadline each delivery stops |
| `livenessKnown`, `alive` | `false` | `alive(lease)` answers whether a lease's holder still runs, so a crashed worker's session frees at once. `livenessKnown: true` requires `alive` |
| `holderInfo` | none | Returns what a worker puts in each lease it takes, such as its process id, for `alive()` to read |
| `gatewayKey` | none | Returns the AI Gateway credential in Node.js when the agent has no `apiKey` and `AI_GATEWAY_API_KEY` isn't set |

For one conversation in one process with a store you write yourself, use `createFxEngine()` with a `persistence` store instead. See [Save and restore](https://fx.sh/docs/lib/checkpoints.md#record-as-it-runs).

---

[Browse all fx documentation](https://fx.sh/llms.txt)
