---
title: "Node.js reference"
description: "Entry points, backend packages, server bundling, diagnostics, and migration guides for libfx on Node.js."
canonical_url: https://fx.sh/docs/lib/node/reference
markdown_url: https://fx.sh/docs/lib/node/reference.md
latest_stable: v0.0.21
---

# Node.js reference

[Node.js](https://fx.sh/docs/lib/node.md) / Node.js reference

Subpaths, native addon packages, capability limits, server bundling, backend diagnostics, and migration guides for libfx on Node.js.

## Entry points

| Import | Description | Environment |
| --- | --- | --- |
| `libfx` | Entry point for the current environment | Node or browser |
| `libfx/node` | Native addon first, WebAssembly fallback | Node |
| `libfx/browser` | WebAssembly | Browser |
| `libfx/wasm` | Engine and terminal on WebAssembly, without packaged asset paths | Node or browser |
| `libfx/durable-local`, `libfx/durable-vercel`, `libfx/durable-world` | [Where sessions live](https://fx.sh/docs/lib/durability/reference.md#where-sessions-live) | Node |
| `libfx/chatgpt`, `libfx/grok` | [Sign-in for ChatGPT and Grok plans](https://fx.sh/docs/lib/providers.md) | Node |
| `libfx/mcp`, `libfx/skills`, `libfx/skills/node` | [MCP](https://fx.sh/docs/lib/mcp.md) and [skills](https://fx.sh/docs/lib/skills.md) adapters | Node or browser; `skills/node` in Node or Bun |

See [Choose an entry point](https://fx.sh/docs/lib/node.md#choose-an-entry-point) for CommonJS and TypeScript `moduleResolution: 'bundler'` setup.

## Native addon and WebAssembly

libfx ships native addons for Linux and macOS on x64 and arm64, one optional package per platform, so your package manager installs only the package for your host:

| Platform | Package |
| --- | --- |
| macOS on arm64 | `@libfx/libfx-darwin-arm64` |
| macOS on x64 | `@libfx/libfx-darwin-x64` |
| Linux on arm64 | `@libfx/libfx-linux-arm64-gnu` |
| Linux on x64 | `@libfx/libfx-linux-x64-gnu` |

| Capability | Native addon | WebAssembly |
| --- | --- | --- |
| Selection option | `backend: 'native'` (or default `'auto'`) | `backend: 'wasm'` (or fallback from `'auto'`) |
| Platforms | macOS and Linux (x64, arm64; Linux needs glibc 2.34 or later) | Any supported Node.js or Bun 1.4.2+ runtime, including Windows |
| JSPI or experimental flags | Not required | Requires [JSPI](https://fx.sh/docs/lib/webassembly.md#check-runtime-support) |
| Parallel tool calls | Can [run tool calls together](https://fx.sh/docs/lib/tools.md#run-calls-together) from one model response | Not supported |
| Supported surfaces | Agent engine only | Agent engine and `createFxTerminal()` |

Keep optional dependencies enabled when installing or deploying with the native backend. Because the packaged native addon implements only the agent engine, `createFxTerminal()` runs on WebAssembly. See [embed the terminal](https://fx.sh/docs/lib/webassembly.md#embed-the-terminal) for that API and [`AgentOptions`](https://fx.sh/docs/lib/api.md#agentoptions) to supply your own addon or WebAssembly asset.

## Server routes and Next.js

Create the agent once at module scope in a shared module such as `lib/agent.js`, and reuse it across every route:

```js
// lib/agent.js
import { createFxAgent } from 'libfx'

export const agent = createFxAgent({ model: 'anthropic/claude-opus-5.5', tools })
```

Return a session's stream from your route as shown in [stream to a browser](https://fx.sh/docs/lib/prompts.md#stream-to-a-browser). Don't create or close an agent per request, because the agent keeps running a turn after the response ends. On Vercel, add the queue route under [On Vercel](https://fx.sh/docs/lib/durability/reference.md#on-vercel).

By default on Node.js, `createFxAgent()` catches `SIGTERM`, finishes handing off active turns, and re-raises `SIGTERM`. Pass `handOffOnSigterm: false` and call `await agent.handOff({ within })` yourself when your own listener must run once.

Native agents support Next.js 15 with webpack and Next.js 16 with webpack or Turbopack, including standalone builds. The matching optional platform package supplies the native asset, so you don't need `serverExternalPackages` or manual file tracing. Include that package in the deployment and build on the target platform: standalone builds produced on macOS carry only the macOS addon and can't use the native backend on Linux. If you deploy WebAssembly in a standalone build, supply its `.wasm` assets yourself because the standalone tracer omits them.

## Handle a missing backend

Use [`getBackendInfo()`](https://fx.sh/docs/lib/node.md#choose-a-backend) to inspect whether the native addon or WebAssembly can load. It doesn't validate credentials or send a model request, though a remote WebAssembly asset may still require a fetch. Pass `surface: 'terminal'` to check terminal support.

When the package for your platform is missing, such as after `--omit=optional` or using a lockfile from another platform, `backend: 'auto'` falls back to WebAssembly. `getBackendInfo()` records the native attempt as `LIBFX_NATIVE_ARTIFACT_MISSING` with the missing package name, for example `the native addon package @libfx/libfx-linux-x64-gnu for linux-x64 is not installed`. Install that package or reinstall without `--omit=optional` to restore native execution.

`LIBFX_JSPI_REQUIRED` means the WebAssembly path needs JSPI. On Node.js versions that require a flag, launch with `node --experimental-wasm-jspi agent.mjs`. With `backend: 'native'`, `LIBFX_NATIVE_UNAVAILABLE` means the native addon can't serve the requested surface. The attempts array from [`getBackendInfo()`](https://fx.sh/docs/lib/api.md#getbackendinfo) distinguishes missing files, unsupported platforms, and other load failures.

## Migrating from 0.0.20

Update `libfx` in `package.json` to `0.0.21`. Three behavioral changes can break existing code:

- **Awaiting `turn.steer()` inside a tool deadlocks.** Engine turns accept a steer only after the running tool finishes, so await the returned promise outside `execute()`.
- **`turn.steer()` IDs can't be reused in the same turn.** Passing an `id` already used earlier in the same turn (open, taken, or withdrawn via `withdraw()`) rejects at once with `"Invalid or repeated input id"`.
- **Old session objects fail after `agent.close()`.** Calls through an agent's existing session objects fail with `"fx agent is closed"` even if another agent reopened the session. `agent.session()`, `agent.prompt()`, `session.prompt()`, `session.resume()`, and `session.stream()` throw synchronously; `session.steer()`, `session.cancel()`, `session.checkpoint()`, `agent.checkpoint()`, `agent.newSessionId()`, and the handler returned by `agent.wakeHandler()` reject asynchronously. The top-level `wakeHandler()` from `libfx` unregisters the closed agent and returns HTTP `503` when no route-taking agent remains.

In 0.0.21, `provider: 'google'` accepts `googlePlan: true` to run on a user's Google AI Ultra plan with an access token from your local app (see [Google AI Ultra plan](https://fx.sh/docs/lib/providers/reference.md#google-ai-ultra-plan)). `listModels()` also returns your team's AI Gateway virtual models, such as `vmc/<name>`. `agent.session()` is lazy and needs no storage access until first use.

`session.cancel()` cancels only the turn running when the cancel is stored; queued prompts still run unless you abort their `signal`. Prompts whose `signal` aborts before sending are never stored (`accepted` resolves and `result` is `cancelled`), and aborting a completed prompt's `signal` no longer cancels a later turn. Retries with the same `messageId` that join a running turn report `repeated: true` on both the result and the final stream event, and retry deduplication persists across checkpoints. On an engine turn, `steer()` rejects with `"the turn ended before it took the steer"` if the turn ends first and resolves to `{ id, withdrawn: true }` if withdrawn first; `engine.followUp()` rejects when no turn can start for it.

## Earlier migrations

### Migrating from 0.0.19

Update `libfx` to `0.0.20`. [`listModels()`](https://fx.sh/docs/lib/api.md#listmodels) also returns AI Gateway routers such as `vercel/auto` alongside language models, so callers expecting every ID to name a single model should accept routers too. There are no other API changes.

### Migrating from 0.0.18

Update `libfx` to `0.0.19`. This release adds [`turn.yield()`](https://fx.sh/docs/lib/api.md#turnyield), [`agent.handOff()`](https://fx.sh/docs/lib/api.md#agenthandoff), and the [Google provider](https://fx.sh/docs/lib/providers.md#google-gemini), and changes the default AI Gateway model from `spacexai/grok-4.7` to `google/gemini-4-neon` (pass `model` to keep your previous model). `hooks` is renamed to [`observe`](https://fx.sh/docs/lib/api.md#instrumentation) (`FxHooks` becomes `FxObserve`, and `context.observation.childHooks()` becomes `childObserve()`), with the old names deprecated. Passing both `observe` and `hooks` rejects asynchronously with a `TypeError` on `createFxEngine()`, while `createFxAgent()` returns without throwing synchronously and ends its first turn with `stopReason: 'error'` and a `TypeError`.

Turns hitting their step limit end with `stopReason: 'max_model_turns'` (previously `'refused'`), and turns that crash the engine three times fail with `code: 'crash_loop'` instead of resuming (`engine.resume()` returns `null`, and durable sessions end with `stopReason: 'error'`). On Node.js, `createFxAgent()` intercepts `SIGTERM`, hands off active turns, and re-raises `SIGTERM`; if your own listener must run once, set `handOffOnSigterm: false` and call `await agent.handOff({ within })` yourself. `maxDurationMs`, `pollMs`, and `leaseMs` cap at `2147483647` ms (about 24.8 days) and throw `TypeError` above that; omit `maxDurationMs` for no limit.

Credentialed requests (including AI Gateway keys and tokens) stop following redirects, ending the turn on error and rejecting sign-in calls with `LIBFX_REDIRECT_REFUSED`; custom `fetch` functions must preserve `redirect: 'manual'`. libfx trims whitespace around model IDs (blank IDs fall back to AI Gateway's default or fail on providers requiring a model), and `mcp.end` no longer emits `status: 'input_required'` because fx handles that round itself. Because `cancel()` is now recorded in the journal, libfx 0.0.18 throws `FxJournalVersionError` on those journals, so upgrade every process sharing a persistence store first.

### Migrating from 0.0.17

Update `libfx` to `0.0.18`. There are no API changes.

### Migrating from 0.0.16

Update `libfx` to `0.0.17`. `delegation` events no longer report a `yielded` phase. Engine turns stopped by `yieldAt` still resolve with `stopReason: 'yielded'`, while durable session `TurnResult` and `turn_end` events never report it. See [`TurnResult` and `Usage`](https://fx.sh/docs/lib/api.md#turnresult-and-usage).

### Migrating from 0.0.15

Update Node.js to `^20.19.0 || >=22.12.0` (including for `require('libfx')`). Native addons moved into optional per-platform packages; keep optional dependencies enabled or `backend: 'auto'` falls back to WebAssembly, which requires JSPI. Standalone builds carry only the build platform's addon (see [Server routes and Next.js](#server-routes-and-nextjs)). Upgrade every worker sharing a session store before starting new turns, because saved turns with context updates bumped journals and snapshots to version 4, which libfx 0.0.15 can't read (see [Compatibility](https://fx.sh/docs/lib/checkpoints/reference.md#compatibility)).

### Migrating from 0.0.14

Engines using `provider: 'codex'` or `'grok'` require an explicit model from that provider; durable agents can set it on the agent or each session (see [Providers](https://fx.sh/docs/lib/providers.md)). `prompt()` rejects empty prompts and invalid images before queuing or saving, and `resizeImage` checks apply to its output when the turn runs (see [supported images](https://fx.sh/docs/lib/images.md#supported-images)). Earlier versions can't open journals or snapshots with the saved-image references introduced in 0.0.15, while 0.0.15 reads earlier formats.

### Migrating from 0.0.13

In 0.0.13 and earlier, `createFxAgent()` created one in-memory conversation. Rename `await createFxAgent(options)` to `await createFxEngine(options)` to keep that behavior, or call `createFxAgent(options)` without `await` and use `agent.session().prompt()` for durable sessions. With durable agents, breaking out of a turn's event stream no longer cancels it, `cancel()` and `steer()` live on the session instead of the turn, and `persistence` and `sessionId` throw.

Three breaking changes apply: every tool passed to `createFxAgent()` must set `idempotent` to `true` or `false` (see [Tools with effects](https://fx.sh/docs/lib/durability/reference.md#tools-with-effects)), `writes` now defaults to the opposite of `idempotent` in `createFxEngine()` as well, and older versions fail with `FxJournalVersionError` on journals written by 0.0.14.

### Migrating from 0.0.7

The agent API changed in 0.0.8 and again in 0.0.14. To reach the 0.0.13 API, pass `apiKey` and `model` directly instead of through `env`, call `agent.prompt()` instead of `agent.createSession()` followed by `session.prompt()`, and supply tools and instructions again when restoring checkpoints. Then follow [Migrating from 0.0.13](#migrating-from-0013). For the old API, read the [0.0.7 SDK README](https://github.com/vercel-labs/fx/blob/cef08aa0f178537e552a931c7863dc4c1487e4a0/sdk/README.md).

---

[Browse all fx documentation](https://fx.sh/llms.txt)
