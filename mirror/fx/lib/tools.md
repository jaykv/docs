---
title: "Tools"
description: "Give the agent JavaScript functions to call."
canonical_url: https://fx.sh/docs/lib/tools
markdown_url: https://fx.sh/docs/lib/tools.md
latest_stable: v0.0.21
---

# Tools

Define a tool with a name, a description the model reads, an input schema, and an `execute` function. Here, the agent can look up a product by its code:

```js
import { createFxAgent } from 'libfx'

const products = new Map([['FX-1', { name: 'Desk lamp', stock: 12 }]])

const agent = createFxAgent({
  instructions: 'Use lookup to answer questions about product availability.',
  tools: [{
    name: 'lookup',
    description: 'Look up a product by code.',
    inputSchema: {
      type: 'object',
      properties: { code: { type: 'string' } },
      required: ['code'],
      additionalProperties: false,
    },
    idempotent: true,
    async execute(input) {
      if (typeof input.code !== 'string') throw new Error('A product code is required')
      return products.get(input.code) ?? { error: 'Product not found' }
    },
  }],
})

const turn = agent.session().prompt('Is FX-1 in stock?')
for await (const event of turn) {
  if (event.type === 'text_delta') process.stdout.write(event.delta)
}
await agent.close()
```

Tool names are 1 to 64 letters, digits, `_`, or `-`. `tools` can also be an object keyed by tool name.

## What a call receives

`execute(input, context)` receives the model's input and a context object. When the model writes a number, integer, boolean, array, or object argument as JSON text, such as `"40"` for a field that `inputSchema` types as an integer, `input` holds it as that type. Every other value arrives as the model wrote it.

| Field | Type | Description |
| --- | --- | --- |
| `signal` | `AbortSignal` | Aborts when the turn is canceled. |
| `executionId` | `string` | The model's ID for the call. Stays the same if the call runs again after a crash. |
| `sessionId` | `string` | The session the call belongs to. |
| `context?` | `JsonValue` | Copy of the JSON passed as `context` to `agent.session()`, taken when you call it. |
| `observation?` | `FxToolObservation` | Present when [`observe`](https://fx.sh/docs/lib/api.md#instrumentation) is installed. Observes host-owned input waits, MCP calls, and child engines. |

`context` carries what your tool needs about the conversation, such as the signed-in user:

```js
agent.session(sessionId, { context: { userId } }).prompt('Show my open orders.')

// In the tool:
execute: (input, { context }) => orders.listOpen(context.userId)
```

libfx copies `context` when you call `agent.session()`, so changing your object afterward doesn't change what the session's turns store or what their tools receive. To pass a new value, call `agent.session()` again with it.

Your application validates input and authorizes each operation inside `execute()`. libfx orders the calls but grants nothing itself, and CLI permission prompts don't apply to libfx tools. Long-running tools should honor `signal`. Cancellation stops waiting for the result, though it can't undo work your code already did.

## Return a result

Return a string to send it as is, or any other value to send it as JSON. If your tool throws an error, it reaches the model as a failed tool result with the error's message so the model can recover.

The model receives up to 64 KiB of a result. Any longer string or JSON value reaches it as a failed tool result instead, so return a summary or one page of a large result.

To return images, return a tool result with base64 image data:

```js
return {
  type: 'libfx.tool-result',
  text: 'The rendered chart.',
  images: [{ type: 'image', mimeType: 'image/png', data: base64Png }],
}
```

Each tool result holds up to 8 images. Add `isError: true` to report it as a failure. Its `text` is cut to 64 KiB, with a note telling the model how long the original was.

Durable agents save each image a tool returns once with the session, the same way they store [prompt images](https://fx.sh/docs/lib/images.md#saved-images). If saving an image fails, libfx keeps it inline in the tool result so it isn't lost. That image still counts toward the session's image limit and leaves the conversation once it's among the oldest.

## Run calls together

On the native backend, calls from one model response run at the same time, up to 16 at once, unless a call's tool writes. Calls to a tool with `writes: true` never overlap other calls. Earlier calls finish before a writing call starts, and later calls wait for it. `writes` defaults to the opposite of `idempotent`, so a tool that isn't marked idempotent runs alone unless you set `writes: false`, and an idempotent tool that changes something needs `writes: true`. On WebAssembly, calls run one after another.

## Mark side effects

Because a crash can stop a turn during a tool call, every tool passed to `createFxAgent()` must set `idempotent`, or the agent throws. On `createFxEngine()`, `idempotent` defaults to `false`. Set `idempotent: true` on tools that are safe to run twice, such as lookups, so a cut-off call runs again when the turn continues. Set `idempotent: false` on everything else, so cut-off calls never run again on their own. Pass `executionId` to services that take an idempotency key. The [durability guide](https://fx.sh/docs/lib/durability/reference.md#tools-with-effects) covers how cut-off turns resume.

## Search the web

Add AI Gateway's web search, which runs at the provider instead of in your code:

```js
createFxAgent({ tools: [{ name: 'web_search', providerExecuted: true }] })
```

Its calls produce the same `tool_start` and `tool_end` events as your tools. `web_search` is the only provider tool.

## Connect existing tools

Use the [MCP adapter](https://fx.sh/docs/lib/mcp.md) to give the agent tools from an MCP server, and [skills](https://fx.sh/docs/lib/skills.md) for tools that come with instructions.

---

[Browse all fx documentation](https://fx.sh/llms.txt)
