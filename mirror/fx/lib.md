---
title: "Overview"
description: "Run the fx agent from JavaScript in Node.js or the browser."
canonical_url: https://fx.sh/docs/lib
markdown_url: https://fx.sh/docs/lib.md
latest_stable: v0.0.21
---

# Overview

`libfx` is the fx agent as a JavaScript library. Give it a model, instructions, and your own tools, and it runs the model loop, streaming, tool calls, retries, steering, and images. It's the same engine that runs fx in your terminal, shipped as a native addon in Node.js on macOS and Linux, and as WebAssembly everywhere else.

In Node.js, sessions are durable by default. libfx stores each prompt before accepting it and each step of a turn as it runs, so when a server crashes, a deploy replaces it, or a function reaches its time limit mid-reply, the next process continues the turn where it stopped. In the browser, `createFxAgent()` defaults to in-memory storage unless you pass a durable backend.

```js
import { createFxAgent } from 'libfx'

const agent = createFxAgent({ model: 'anthropic/claude-haiku-5.5' })

const turn = agent.session().prompt('What is an agent loop?')
for await (const event of turn) {
  if (event.type === 'text_delta') process.stdout.write(event.delta)
}

await agent.close()
```

## How it fits together

| Object | What it is | How long it lives |
| --- | --- | --- |
| Agent | Configuration: model, instructions, tools, provider, and where sessions live | As long as the server process |
| Session | One conversation | As long as its store keeps it |
| Turn | One prompt and everything the agent does to answer it | Until it ends |

Create the agent once, with the same options on every server, and open a session for each conversation. Any process with that agent can run, continue, or stream any of its sessions. An app can have [several agents](https://fx.sh/docs/lib/durability/reference.md#several-agents), each with its own name, model, and tools. For one conversation with no store, `createFxEngine()` runs the engine directly, and you can [save and restore checkpoints](https://fx.sh/docs/lib/checkpoints.md) yourself.

## What libfx can do

[Stream replies and tool activity](https://fx.sh/docs/lib/prompts.md) to a terminal or a browser and reconnect from any server. [Keep sessions running](https://fx.sh/docs/lib/durability.md) through crashes, deploys, and function timeouts, or [save a conversation and restore it](https://fx.sh/docs/lib/checkpoints.md) somewhere else.

Call your [JavaScript functions](https://fx.sh/docs/lib/tools.md) to query data, update records, or run commands, and connect [MCP tools](https://fx.sh/docs/lib/mcp.md) and [skills](https://fx.sh/docs/lib/skills.md). Send [images](https://fx.sh/docs/lib/images.md) to models with image input, and [steer a running turn](https://fx.sh/docs/lib/steering.md) with new instructions.

Choose from [supported providers](https://fx.sh/docs/lib/providers.md), including AI Gateway, Google's Gemini API, a user's Google AI Ultra plan (`googlePlan: true`), ChatGPT or Grok plans, and servers that speak the OpenAI Chat Completions API. Add [instrumentation](https://fx.sh/docs/lib/api.md#instrumentation) to observe model requests, tool calls, and session storage, or run the [fx terminal in a web page](https://fx.sh/docs/lib/terminal.md).

## Get started

Follow the [getting started guide](https://fx.sh/docs/lib/quick-start.md) to install libfx, connect a model, and send your first prompt. The [examples](https://fx.sh/docs/lib/examples.md) include Node.js, browser, Next.js, and Nuxt projects.

## Runtimes

- [Node.js](https://fx.sh/docs/lib/node.md): native addon, WebAssembly fallback, and server frameworks.
- [WebAssembly](https://fx.sh/docs/lib/webassembly.md): run the agent or the fx terminal in the browser.

## Version compatibility

These guides use libfx 0.0.21. To upgrade from 0.0.20, see [Migrating from 0.0.20](https://fx.sh/docs/lib/node/reference.md#migrating-from-0020). For earlier versions, see [Migrating from 0.0.19](https://fx.sh/docs/lib/node/reference.md#migrating-from-0019), [Migrating from 0.0.18](https://fx.sh/docs/lib/node/reference.md#migrating-from-0018), [Migrating from 0.0.17](https://fx.sh/docs/lib/node/reference.md#migrating-from-0017), [Migrating from 0.0.16](https://fx.sh/docs/lib/node/reference.md#migrating-from-0016), [Migrating from 0.0.15](https://fx.sh/docs/lib/node/reference.md#migrating-from-0015), and [Migrating from 0.0.14](https://fx.sh/docs/lib/node/reference.md#migrating-from-0014). In 0.0.13 and earlier, `createFxAgent()` created what is now `createFxEngine()`, covered in [Migrating from 0.0.13](https://fx.sh/docs/lib/node/reference.md#migrating-from-0013).

---

[Browse all fx documentation](https://fx.sh/llms.txt)
