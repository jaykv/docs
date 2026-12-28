---
title: "Durability reference"
description: "Storage defaults, Vercel queue setup, multi-agent routing, tool idempotency, world() options, and recovery events for libfx."
canonical_url: https://fx.sh/docs/lib/durability/reference
markdown_url: https://fx.sh/docs/lib/durability/reference.md
latest_stable: v0.0.21
---

# Durability reference

[Durability](https://fx.sh/docs/lib/durability.md) / Durability reference

libfx persists prompts, turn steps, and session streams according to the storage, routing, recovery, and compatibility rules below.

## How a turn survives

libfx saves three records as a session runs:

| Record | When saved | Behavior |
| --- | --- | --- |
| Prompt | Before accepting it | `turn.accepted` resolves once the prompt is stored, and prompts sent while a turn runs queue behind it. Inputs exceeding 8 MiB of JSON fail with `FX_INPUT_TOO_LARGE` before anything is written. |
| Turn steps | As each step finishes | Model responses and tool results are saved as they complete, so resumed turns don't repeat finished model calls. |
| Session stream | For every client-visible event | Every event a client sees is saved, so `session.stream(cursor)` can replay it from any server. |

When the active process dies, the next process handling the session finds the open turn and continues it from the last stored step. libfx tells the model the turn was interrupted so it can check what happened before continuing. Only one process runs a session's turns at a time; any replaced process is refused at its next write, keeping two writers from mixing history.

## Where sessions live

When you omit `durability` from `createFxAgent()`, libfx picks a store from the runtime:

| Runtime | Default durability | Sessions live in |
| --- | --- | --- |
| Vercel | `vercel()` | Vercel's World, the store and queue behind Vercel Workflow |
| Node.js | `local({ dir })` | Files in `FX_SESSIONS_DIR`, or `libfx/sessions` under `os.tmpdir()` |
| Browsers | `memory()` | Page memory, for the life of the page |

Pass `durability` to choose a store yourself:

```js
import { createFxAgent, memory } from 'libfx'
import { local } from 'libfx/durable-local'

createFxAgent({ durability: local({ dir: '.fx/sessions' }) })
createFxAgent({ durability: memory() }) // nothing outlives the process
```

Calling `local()` directly without `dir` ignores `FX_SESSIONS_DIR` and uses `WORKFLOW_LOCAL_DATA_DIR`, or `.workflow-data` in the current working directory. When a process dies, `local()` frees its sessions at once. `memory()` keeps sessions only inside the process that created them, which fits tests and single-process tools.

`local()` writes each line of a session's stream to its own file. Open `session.stream()` readers scan those files every 100 ms, and each prompt reads them once, so sessions with tens of thousands of lines spend CPU while idle and take longer to accept prompts. For long-lived sessions such as one session per chat, use a database-backed World as shown in [Your own store](#your-own-store).

## On Vercel

Add one route at `app/api/libfx/route.js`:

```js
import { agent } from '@/lib/agent'

export const POST = agent.wakeHandler()
```

Subscribe it to libfx's queue in `vercel.json`:

```json
{
  "functions": {
    "app/api/libfx/route.js": {
      "experimentalTriggers": [{ "type": "queue/v2beta", "topic": "__libfx_wkf_workflow_session", "retryAfterSeconds": 5 }]
    }
  }
}
```

This trigger makes the route private with no public URL; only Vercel Queues can call it. Keep `wakeHandler()` on that route alone.

libfx reaches AI Gateway with the deployment's OIDC token, so you don't need to set an API key.

When no other invocation holds the session, `prompt()` runs the turn inside the calling request to skip a queue hop, and the function stays alive until the turn finishes after the response returns. Vercel Queues keeps a delivery for the stored input until after that request's time limit, so that delivery continues the turn if the request dies mid-turn. Every other turn goes through Vercel Queues to this route.

| When | What happens |
| --- | --- |
| The turn reaches 30 seconds before the function's time limit | libfx stops the turn, and the next invocation continues it. `onEvent` receives `session.deadline`. |
| Vercel sends `SIGTERM` before stopping the instance | libfx hands off active turns with [`agent.handOff({ within: 250 })`](https://fx.sh/docs/lib/api.md#agenthandoff), and the next invocation continues them without telling the model. Turns that miss a safe point within 250 ms are cut off, and `onEvent` receives `session.handoff`. Set `handOffOnSigterm` to change the bound or turn it off. |
| The function's process exits mid-turn | Vercel runs the same delivery again about a second later, and that invocation continues the turn. |
| The function stalls without exiting | That invocation holds the session until Vercel Queues' hold on the message expires, up to five minutes. Any prompt sent meanwhile continues the turn at that function's time limit if it arrives sooner. |
| That stalled function wakes up later | Its next write is refused, and `onEvent` receives `session.fenced`. |

After the time limit cuts off the same step three times in a row, the next invocation stops retrying it so the step can't loop forever. Cut-off tool calls are reported to the model as possibly partly run, and cut-off model requests end the turn as `cancelled`. Later prompts run as usual.

`vercel()` from `libfx/durable-vercel` accepts `reserveMs` to adjust the 30-second margin before the time limit, and `leaseMs` to bound functions that stall without exiting. With `leaseMs` set, the function renews a lease every third of that interval, frees the session that long after the last renewal, and sends every prompt through the queue. See [`vercel()`](https://fx.sh/docs/lib/api.md#vercel) for valid ranges.

```js
import { vercel } from 'libfx/durable-vercel'

createFxAgent({ durability: vercel({ reserveMs: 60_000, leaseMs: 15_000 }) })
```

## Several agents

An app can run multiple durable agents, each with its own model, instructions, and tools. Give each agent a name of 1 to 64 letters, digits, `.`, `_`, or `-`, starting with a letter or digit:

```js
export const support = createFxAgent({ name: 'support', instructions: 'Answer billing questions.' })
export const coding = createFxAgent({ name: 'coding', model: 'anthropic/claude-opus-5.5', tools })
```

Each session belongs to the agent that created it, and its turns run only on an agent with that name. Prompts sent through another agent, such as `coding.session(supportSessionId).prompt()`, still run on `support`, and the sending agent's `onEvent` receives `session.forwarded`. Unnamed agents default to `default`.

Agents sharing a name on the same store act as copies of one agent, such as one on each server. Within one process, every copy must share the same options or `createFxAgent()` throws `FX_AGENT_NAME_IN_USE`. libfx skips `onEvent` (plus `handOffOnSigterm` on Node.js, and `name` and `durability` themselves), compares plain objects and arrays by value up to nesting depth 32, compares `ArrayBufferView` values such as `Uint8Array` checkpoints by bytes, and compares functions and other objects by identity. In Node.js, unnamed agents without `durability` share `default` on the default store; unnamed browser agents get separate in-memory stores. Create each agent once at module scope, or close it when you're done.

Keep agent names stable. Each session keeps the name it started with, so renaming an agent leaves its existing sessions with no agent to run them. Any process that receives a turn for an unknown name refuses it with `FX_NO_AGENT`, and the queue delivers it again. Agents share sessions through their durability, so pass the same durability to collaborating agents or omit it to share the default.

One route takes deliveries for every World in the process and sends each to the named agent on the named store. Each World's store comes from its `store` option or its `name`, and each `local()` directory is its own store. Apps serving multiple customers must give each customer a separate store so customers can't reach each other's sessions.

On Vercel, mount `wakeHandler()` from `libfx` and import the module that creates your agents so queue-only invocations register them. Under TypeScript's `moduleResolution: 'bundler'`, import `wakeHandler` from `libfx/node` or add `'node'` to `customConditions` in your [entry-point setup](https://fx.sh/docs/lib/node.md#choose-an-entry-point).

```js
// app/api/libfx/route.js
import { wakeHandler } from 'libfx'
import '@/lib/agents'

export const POST = wakeHandler()
```

The `vercel.json` trigger stays the same. If the function creates no agent that accepts route deliveries, `wakeHandler()` responds with HTTP `503`.

### Separate customers

Queue messages identify the agent, store, session, and input to run. libfx reads the input and its caller context from the session's log and ignores the delivery body. Deliveries naming an unknown or unreadable input run nothing and emit `session.refused`. That stops a delivery from inventing input or changing its context, though it doesn't replace authentication on a queue route.

### Input limits

Each durable prompt or steer, including its caller context and session settings, must fit within 8 MiB of JSON. libfx rejects larger inputs with `FX_INPUT_TOO_LARGE` before saving anything: `prompt()` throws, and `steer()` rejects. The error is a `RangeError` with `bytes` and `limit` properties.

## Tools with effects

When a process stops during a tool call, libfx can't tell whether the call finished, so each tool must declare `idempotent`. `createFxAgent()` refuses any tool that omits it:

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

When a turn continues, interrupted calls to `idempotent: true` tools run again. Calls to `idempotent: false` tools never rerun on their own; libfx tells the model they may have partly run so it can check first or ask the user. Calls that finished before the process stopped keep their results.

`executionId` stays the same each time a call runs, so using it as a payment idempotency key prevents duplicate refunds. That lets `refund_order` set `idempotent: true` alongside `writes: true` to mark that it changes state.

Tools marked `idempotent: true` without `writes: true`, such as `get_order`, start while libfx saves the call. Every other tool waits until its call is saved.

Tools from an [MCP adapter](https://fx.sh/docs/lib/mcp.md) default to `idempotent: false`, so libfx never reruns them. Set `idempotent: true` if you know an MCP tool is safe to run twice.

## Session IDs

On `local()`, `vercel()`, and `world()`, session IDs are Workflow run IDs: `wrun_` followed by 10 to 64 letters and digits. Take the ID from `turn.accepted`, or create one before the first prompt with `await agent.newSessionId()`. libfx refuses other IDs with a `TypeError`. On `memory()`, IDs are 1 to 128 letters, digits, `.`, `_`, or `-`.

libfx doesn't know who is calling. Anyone with a session's ID can prompt, steer, cancel, stream, or checkpoint it, so check that the caller may use a session before you open it.

## What a session stores

Sessions store the conversation: prompts and their images, model output, tool calls, and their results. With each prompt and steer, libfx also stores the caller's `context` and the session's settings, meaning the `model` and `instructions` passed to `agent.session()`, so keep secrets out of `context`. libfx doesn't store the agent's model, instructions, credentials, tools, MCP clients, or skills. Pass those same options on every server that creates the agent.

Context and session settings are copied when `agent.session()` is called. Changing the original objects afterward doesn't affect later inputs or their tool context.

If a saved checkpoint uses a supported format from a different libfx version, tool set, or model, it still loads and emits `checkpoint.mismatch` through `onEvent`. In `v0.0.21`, libfx supports journal format version 7 and checkpoint format version 5, writing the lowest version each record needs. Older workers fail with `FxJournalVersionError` on newer formats, so upgrade every worker sharing a session store before starting new turns. See [Compatibility](https://fx.sh/docs/lib/checkpoints/reference.md#compatibility) for the version history.

## Watch recovery

`onEvent` receives session events alongside engine events:

| Event | Meaning |
| --- | --- |
| `session.deadline` | The function's time limit stopped a turn. `cutoffs` counts how many times in a row it stopped the same step. |
| `session.handoff` | `agent.handOff()` or `SIGTERM` cut off a turn that didn't reach a safe point in time. `cutoffs` counts how many times in a row that step was cut off. |
| `session.fenced` | Another process took over the session, so this one stopped writing. |
| `session.forwarded` | One agent received a prompt for another agent's session and sent it on. `agent` names the target agent. |
| `session.refused` | The queue delivery named an input the session never stored, or no readable input, so nothing ran. `reason` is `unknown message` or `malformed message`. |
| `session.error` | Storing a session or running its engine failed. |
| `ui.error` | Writing a line to the session's stream failed. `error` names the error. |
| `checkpoint.mismatch` | libfx loaded a checkpoint saved under a different version, tool set, or model. |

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

Worlds that deliver queue messages over HTTP need `agent.wakeHandler()`, or `wakeHandler()` for several agents, at the path they post to. Workflow's Postgres World 5.0.2 posts every message to `/.well-known/workflow/v1/flow` on your app. That path is public, so check that each request comes from your World's queue before calling the handler. libfx runs only inputs its sessions already stored, though a forged request can still wake a session. Start any World you pass in before the agent's first prompt and close it after `agent.close()`; libfx doesn't start or close it.

On Worlds supporting Workflow's in-band writer fence, the World itself refuses writes from a replaced worker before storing anything. libfx discovers that capability with no configuration. Without it, libfx detects the replaced worker after its write, and the session's log ignores what that worker wrote.

To keep customers apart, give each customer's World its own `store` label, such as `world(acmeSessions, { store: 'acme' })`. Deliveries reach only agents on the store they name, and agent names are unique per store.

The `store` label does not create a database namespace or authorize access to a session. Configure separate underlying World stores for customers who must not share sessions, then give them matching labels.

`world()` accepts options for behavior libfx can't inspect on the World itself:

| Option | Default | Meaning |
| --- | --- | --- |
| `name` | `'world'` | Durability name reported in errors |
| `store` | `name` | Store label used for routing and agent-name uniqueness; give each customer one |
| `queueDurable` | `false` | Keeps queue messages across crashes until acknowledged (`prompt()` stores input first either way) |
| `queueLeases` | `false` | Holds a message exclusively while one delivery runs, as Vercel Queues does; requires the World to pass `messageId` and `attempt` |
| `runInRequest` | `true` with `queueLeases` | Runs idle prompts inside the calling request with the queue kept as a backstop; requires `queueLeases` |
| `waitUntil` | none | Keeps the request alive while a turn finishes after the response settles, such as Vercel's `waitUntil` or Next.js `after()` |
| `gatewayKey` | none | Fallback AI Gateway credential in Node.js when `apiKey` and `AI_GATEWAY_API_KEY` are unset |

See [`world()`](https://fx.sh/docs/lib/api.md#world) for exact types, valid ranges, and timing or liveness options (`leaseMs`, `pollMs`, `maxDurationMs`, `reserveMs`, `livenessKnown`, `alive`, and `holderInfo`).

For one conversation in one process with a store you write yourself, pass `persistence` to `createFxEngine()`. See [Record as it runs](https://fx.sh/docs/lib/checkpoints/reference.md#record-as-it-runs).

---

[Browse all fx documentation](https://fx.sh/llms.txt)
