---
title: "Node.js"
description: "Run libfx with a native addon or WebAssembly in Node.js."
canonical_url: https://fx.sh/docs/lib/node
markdown_url: https://fx.sh/docs/lib/node.md
latest_stable: v0.0.21
---

# Node.js

The Node.js entry point runs the agent through a native addon and falls back to WebAssembly when native execution is unavailable.

## Install

Use Node.js 20.19 or later in the 20.x line, or Node.js 22.12 or later (`^20.19.0 || >=22.12.0`):

```sh
npm install libfx@0.0.21
```

Bun runs libfx the same way as Node.js, requiring Bun 1.4.2 or later for the WebAssembly backend. Follow the [getting-started guide](https://fx.sh/docs/lib/quick-start.md) to connect a model and run your first prompt.

## Choose an entry point

Import from `libfx` in ESM or call `require('libfx')` in CommonJS. With TypeScript's `moduleResolution: 'bundler'`, add `'node'` to `customConditions` to load Node.js types, or import Node-only exports such as `wakeHandler` and `getBackendInfo` directly from `libfx/node`.

For the full list of subpaths covering durability, provider sign-in, MCP, and skills, see [entry points](https://fx.sh/docs/lib/node/reference.md#entry-points) in the Node.js reference.

## Choose a backend

`backend: 'auto'` is the default. It tries the packaged native addon first and loads WebAssembly only when native execution is unavailable. Set `backend: 'native'` to fail if the addon can't load, or `backend: 'wasm'` to run WebAssembly only.

Native addons ship as optional packages for Linux and macOS on x64 and arm64; Windows and installs without optional dependencies fall back to WebAssembly. Call `getBackendInfo()` to inspect whether the native addon or WebAssembly can load:

```js
import { getBackendInfo } from 'libfx'

const info = await getBackendInfo({ surface: 'agent', backend: 'auto' })
console.log(info.backend)
console.log(info.attempts)
```

For platform package names, capability differences, and diagnostic error codes, see the [Node.js reference](https://fx.sh/docs/lib/node/reference.md#native-addon-and-webassembly).

## Server routes and shutdown

Create the agent once at module scope, reuse it across routes, and return a session's stream as shown in [stream to a browser](https://fx.sh/docs/lib/prompts.md#stream-to-a-browser); leave the agent open after the response ends because turns can keep running. On Node.js, `createFxAgent()` intercepts `SIGTERM` to hand off active turns before re-raising the signal, and the [Node.js reference](https://fx.sh/docs/lib/node/reference.md#server-routes-and-nextjs) covers Next.js bundling, Vercel queue routes, and custom shutdown.

## Upgrading from 0.0.20

> **Breaking changes in 0.0.21**
>
> - Awaiting `turn.steer()` inside a tool `execute()` handler deadlocks.
> - Reusing a `turn.steer()` `id` in the same turn rejects with `"Invalid or repeated input id"`.
> - Old session objects fail with `"fx agent is closed"` after `agent.close()`.

See [Migrating from 0.0.20](https://fx.sh/docs/lib/node/reference.md#migrating-from-0020) for the full 0.0.21 details and earlier migrations back to 0.0.7.

Continue with [Prompts and streaming](https://fx.sh/docs/lib/prompts.md), [Durability](https://fx.sh/docs/lib/durability.md), [Tools](https://fx.sh/docs/lib/tools.md), [Models](https://fx.sh/docs/lib/models.md), [Providers](https://fx.sh/docs/lib/providers.md), [Save and restore](https://fx.sh/docs/lib/checkpoints.md), [MCP](https://fx.sh/docs/lib/mcp.md), and [Skills](https://fx.sh/docs/lib/skills.md).

---

[Browse all fx documentation](https://fx.sh/llms.txt)
