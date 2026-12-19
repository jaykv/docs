---
title: "API reference"
description: "Interfaces, options, methods, return types, and events for libfx."
canonical_url: https://fx.sh/docs/lib/api
markdown_url: https://fx.sh/docs/lib/api.md
latest_stable: v0.0.21
---

<span id="libfx-api-reference" />

# API reference

JavaScript API reference for `libfx@0.0.21`. Most interfaces below are exported as TypeScript types with an `Fx` prefix, such as `FxAgentOptions` for [AgentOptions](#agentoptions). A few have other names: [TerminalRuntime](#terminalruntime) is `FxTerminal`, [CustomProvider](#customprovider) is `FxCustomProviderDefinition`, and `Durability`, `Persistence`, and the types from `libfx/mcp`, `libfx/skills`, and the durability modules have no prefix. The declarations that ship in the package are the exact contract. Start with [Quick start](https://fx.sh/docs/lib/quick-start.md), or see [WebAssembly](https://fx.sh/docs/lib/webassembly.md) for browser setup.

## API index

**[Agent](#agent)**

| Function or method | Description | Returns |
| --- | --- | --- |
| [`createFxAgent(options?)`](#createfxagent) | Create the configuration sessions run under. | [`Agent`](#agent) |
| [`agent.session(id?, options?)`](#agentsession) | Open a session, or start a new one. | [`Session`](#session) |
| [`agent.newSessionId()`](#agentnewsessionid) | Create an id for a new session. | `Promise<string>` |
| [`agent.prompt(input, options?)`](#agentprompt) | Prompt a session the agent opens for itself. | [`Turn`](#turn) |
| [`agent.checkpoint()`](#agentcheckpoint) | Read that session's history. | `Promise<Uint8Array>` |
| [`agent.wakeHandler()`](#agentwakehandler) | Get the route handler for queue deliveries. | `(request) => Promise<Response>` |
| [`wakeHandler()`](#wakehandler) | Get one route handler for every agent in the process. | `(request) => Promise<Response>` |
| [`agent.handOff(options?)`](#agenthandoff) | Stop this process's turns at their next safe point, so another process continues them. | `Promise<void>` |
| [`agent.close()`](#agentclose) | Finish this process's turns and let their sessions go. | `Promise<void>` |

**[Session](#session)**

| Function or method | Description | Returns |
| --- | --- | --- |
| [`session.prompt(input, options?)`](#sessionprompt) | Queue a prompt as the session's next turn. | [`Turn`](#turn) |
| [`session.resume()`](#sessionresume) | Continue a turn a stopped process left open. | [`Turn`](#turn) |
| [`session.stream(cursor?)`](#sessionstream) | Read the session's lines after a cursor. | `ReadableStream<Uint8Array>` |
| [`session.steer(input, options?)`](#sessionsteer) | Add guidance to a running or waiting turn. | `Promise<{ messageId }>` |
| [`session.cancel()`](#sessioncancel) | Cancel the running turn. | `Promise<void>` |
| [`session.checkpoint()`](#sessioncheckpoint) | Read the session's history. | `Promise<Uint8Array>` |

**[Durability](#durability)**

| Function | Description | Returns |
| --- | --- | --- |
| [`memory(options?)`](#memory) | Keep sessions in this process. | `Durability` |
| [`local(options?)`](#local) | Keep sessions in files on this machine. | `Durability` |
| [`vercel(options?)`](#vercel) | Keep sessions in Vercel's World. | `Durability` |
| [`world(source, options?)`](#world) | Keep sessions in a World you supply. | `Durability` |

**[Engine](#engine)**

| Function or method | Description | Returns |
| --- | --- | --- |
| [`createFxEngine(options)`](#createfxengine) | Create one in-memory conversation. | [`Promise<Engine>`](#engine) |
| [`engine.prompt(input, options?)`](#engineprompt) | Start a turn. | [`EngineTurn`](#engineturn) |
| [`engine.resume(options?)`](#engineresume) | Continue the turn a stopped process left open. | [`EngineTurn`](#engineturn) or `null` |
| [`engine.followUp(input)`](#enginefollowup) | Queue text as its own turn. | `Promise<EngineTurn>` |
| [`engine.checkpoint()`](#enginecheckpoint) | Export the conversation. | `Promise<Uint8Array>` |
| [`engine.close()`](#engineclose) | Stop the engine. | `Promise<void>` |
| [`turn.steer(input, id?)`](#turnsteer) | Add guidance to an engine turn. | `Promise<{ id }>` |
| [`turn.withdraw(id)`](#turnwithdraw) | Take a steer back. | `Promise<string>` |
| [`turn.yield()`](#turnyield) | Stop an engine turn at its next safe point, to resume later. | `Promise<void>` |
| [`turn.cancel(options?)`](#turncancel) | Stop an engine turn. | `void` |

**[Adapters and terminal](#terminalruntime)**

| Function or method | Description | Returns |
| --- | --- | --- |
| [`createMcpAdapter(client, options?)`](#createmcpadapter) | Convert an MCP client's tools and context. | `Promise<McpAdapter>` |
| [`createSkillsAdapter(records)`](#createskillsadapter) | Convert loaded skill records. | `SkillsAdapter` |
| [`loadSkillFile(path, options?)`](#loadskillfile) | Read one skill file in Node or Bun. | `Promise<LoadedSkill>` |
| [`createFxTerminal(options)`](#createfxterminal) | Start the interactive terminal. | [`Promise<TerminalRuntime>`](#terminalruntime) |

**[Helpers](#helpers)**

| Function | Description | Returns |
| --- | --- | --- |
| [`listModels(options)`](#listmodels) | List AI Gateway's chat model ids. | `Promise<string[]>` |
| [`getBackendInfo(options?)`](#getbackendinfo) | Check backend availability in Node. | [`Promise<BackendInfo>`](#backendinfo) |
| [`supportsJspi()`](#supportsjspi) | Check WebAssembly JSPI support. | `boolean` |
| [`xtermAdapter(term)`](#xtermadapter) | Connect an xterm.js instance. | [`TerminalAdapter`](#terminaladapter) |
| [`encodeXtermKeyEvent(event)`](#encodextermkeyevent) | Encode special terminal keys. | `string \| null` |

See [Instrumentation](#instrumentation) for `observe`, `FxHookEvent`, and host-owned tracing.

## Imports

```js
import {
  createFxAgent,
  createFxEngine,
  createFxTerminal,
  memory,
  wakeHandler,
  listModels,
  createMemoryPersistence,
  FxFencedError,
  FxJournalVersionError,
  supportsJspi,
  xtermAdapter,
  encodeXtermKeyEvent,
} from 'libfx'

import { getBackendInfo } from 'libfx/node'
import { local } from 'libfx/durable-local'
import { vercel } from 'libfx/durable-vercel'
import { world } from 'libfx/durable-world'
import { startSignIn, finishSignIn } from 'libfx/chatgpt'
import { startDeviceSignIn, completeDeviceSignIn } from 'libfx/grok'
import { createMcpAdapter } from 'libfx/mcp'
import { createSkillsAdapter } from 'libfx/skills'
import { loadSkillFile } from 'libfx/skills/node'
```

`libfx` selects the Node or browser entry point for your environment. `libfx/node` uses the native addon when it's available; `libfx/browser` always uses WebAssembly. `libfx/wasm` exposes the WebAssembly layer directly: it exports `createFxEngine()` and `createFxTerminal()`, each of which needs an explicit `wasm` asset, but not `createFxAgent()` or `memory()`. `getBackendInfo()` and `wakeHandler()` are Node-only. CommonJS applications can use `require('libfx')` or `require('libfx/node')`.

The main entry points also export `fxSdkApiVersion`, currently `2`, and the Node and browser entry points `libfxApiVersion`, currently `3`. They identify API revisions, not the npm package version.

Shared notation below:

```ts
type MaybePromise<T> = T | Promise<T>
type Bytes = ArrayBuffer | ArrayBufferView
type Fetch = (input: string, init: RequestInit) => Promise<Response>
type JsonValue = string | number | boolean | null | JsonValue[] | { [key: string]: JsonValue }
```

## Agent

```ts
interface Agent {
  readonly name: string
  session(id?: string, options?: SessionOptions): Session
  newSessionId(): Promise<string>
  readonly sessionId: string | null
  prompt(input: SessionPromptInput, options?: PromptOptions): Turn
  checkpoint(): Promise<Uint8Array>
  wakeHandler(): (request: Request) => Promise<Response>
  handOff(options?: { within?: number }): Promise<void>
  close(): Promise<void>
}
```

An agent holds configuration, and its conversations live in its sessions. Create each agent once per process, with the same options on every server. `agent.name` is the agent's [name](#agentoptions), `'default'` unless you gave one.

### createFxAgent

```ts
createFxAgent(options?: AgentOptions): Agent
```

Returns at once, without network, file, or process access. The engine loads, and the durability starts, when a session runs its first turn. It throws a `TypeError` when:

- `options` isn't an object, or `durability` didn't come from `memory()`, `local()`, `vercel()`, or `world()`.
- `name` isn't 1 to 64 letters, digits, `.`, `_`, or `-`, starting with a letter or digit.
- A tool doesn't set `idempotent` to `true` or `false`. The error names the tool.
- `checkpoint` isn't bytes.
- `options` includes `persistence`, `checkpointAfterBytes`, or `sessionId`, which only [`createFxEngine()`](#createfxengine) takes, or `env`, which neither factory takes. libfx's internal `inputsDurable` and `toolContext` keys throw too.

It throws an error with `code: 'FX_AGENT_NAME_IN_USE'` when an agent in this process already has the same `name` on the same store with different options. `onEvent` doesn't count as an option for this check. See [Several agents](https://fx.sh/docs/lib/durability.md#several-agents).

Any other invalid option, a missing backend, or a setting the model doesn't support ends the first turn with `stopReason: 'error'`, with the reason in `error`.

```js
import { createFxAgent } from 'libfx'

const agent = createFxAgent({ model: 'anthropic/claude-haiku-5.5' })

const turn = agent.session().prompt('Explain how a database index speeds up a query.')
for await (const event of turn) {
  if (event.type === 'text_delta') process.stdout.write(event.delta)
}
const { stopReason, usage } = await turn.result
```

#### AgentOptions

```ts
interface ModelOptions {
  id: string
  effort?: string
  fast?: boolean
  ultrafast?: boolean
}

interface AgentOptions {
  name?: string
  model?: string | ModelOptions
  instructions?: string | string[]
  tools?: Tool[] | { [name: string]: Tool }
  durability?: Durability
  checkpoint?: Bytes
  apiKey?: string
  provider?: 'gateway' | 'google' | 'codex' | 'grok' | CustomProvider
  googlePlan?: boolean
  credentials?: (request: { provider: string; sessionId?: string }) => MaybePromise<ProviderCredentials | { apiKey: string } | { accessToken: string }>
  onCredentials?: (credentials: ProviderCredentials, info: { provider: string; sessionId?: string }) => MaybePromise<void>
  refreshLock?: (info: { provider: string; sessionId?: string }, refresh: () => Promise<void>) => Promise<unknown>
  fetch?: Fetch
  modelCatalog?: ModelCatalogEntry[] | { data: ModelCatalogEntry[] }
  resizeImage?: (image: { bytes: Uint8Array; mimeType: string }) => MaybePromise<{ bytes: Bytes; mimeType: string }>
  gatewayChatUrl?: string
  onEvent?: (event: DiagnosticEvent) => void
  observe?: FxObserve
  hooks?: FxObserve // deprecated: use observe
  // Node.js
  backend?: 'auto' | 'native' | 'wasm'
  nativeAddon?: string | URL | object | false
  wasm?: WasmSource
  handOffOnSigterm?: boolean | { within?: number }
}
```

| Option | Description | Default |
| --- | --- | --- |
| `name` | The agent's name, 1 to 64 letters, digits, `.`, `_`, or `-`, starting with a letter or digit. A session's turns run only on agents with the name of the agent that created it. See [Several agents](https://fx.sh/docs/lib/durability.md#several-agents). | `'default'` |
| `model` | Model id, or an object with `id`, `effort`, `fast`, and `ultrafast`. Spaces around an id are trimmed, and an id of only spaces names no model. See [Models](https://fx.sh/docs/lib/models.md). | On AI Gateway, fx's built-in model, `google/gemini-4-neon` |
| `instructions` | The system context. An array joins its entries with blank lines. At most 64 KiB of UTF-8. | None |
| `tools` | [Host tools](#hosttool) or [provider tools](#providertool), as an array or an object keyed by name. Each host tool sets `idempotent`. | None |
| `durability` | Where sessions live: [`memory()`](#memory), [`local()`](#local), [`vercel()`](#vercel), or [`world()`](#world). | `vercel()` on Vercel, `local()` in Node, `memory()` in browsers |
| `checkpoint` | Bytes from a checkpoint. Every new session starts from this history. | Empty history |
| `apiKey` | AI Gateway credential. | In Node, `AI_GATEWAY_API_KEY`, then the durability's [`gatewayKey()`](#world), which is the deployment's OIDC token on `vercel()`, then `VERCEL_OIDC_TOKEN`. None in browsers. |
| `provider` | `'google'`, `'codex'`, `'grok'`, or a [custom provider](#customprovider) instead of AI Gateway. | AI Gateway |
| `googlePlan` | With `provider: 'google'`, use a [Google AI Ultra plan](https://fx.sh/docs/lib/providers.md#google-gemini) instead of a Gemini API key. The local app supplies only `{ accessToken }` through `credentials` and handles renewal. | `false` |
| `credentials` | Returns the provider's credentials, called in whichever process runs the turn. Required for `'google'`, `'codex'`, and `'grok'`. | None |
| `onCredentials` | Receives credentials libfx refreshed, so you can save them. ChatGPT and Grok plans only. | None |
| `refreshLock` | Runs `refresh` while you hold a lock on the account. ChatGPT and Grok plans only. | None |
| `fetch` | Replaces `globalThis.fetch` for model and catalog requests. Preserve the supplied `signal`, and keep each request's `redirect: 'manual'`: a request with a credential never follows a redirect. | `globalThis.fetch` |
| `modelCatalog` | The Gateway catalog, so the agent makes no catalog request. | Fetched when needed |
| `resizeImage` | Prepares prompt images before they're sent. Doesn't run on tool images or reference-only blocks. | Images sent unchanged |
| `gatewayChatUrl` | See [Advanced testing](#advanced-testing). | The canonical Gateway URL |
| `onEvent` | Receives [diagnostics](#diagnosticevent), separately from model output. | None |
| `observe` | Receives [execution observations](#instrumentation) on native and WebAssembly backends. | Disabled |
| `hooks` | Deprecated name of `observe`, with the same shape and behavior. Passing both throws a `TypeError`. | Disabled |
| `backend` | Node only. `'native'` fails instead of falling back; `'wasm'` needs JSPI. | `'auto'` |
| `nativeAddon` | Node only. A custom addon module, path, or URL; `false` disables native loading. | The addon package for this platform |
| `wasm` | The WebAssembly asset to use instead of the packaged one. `createFxEngine()` from `libfx/wasm` requires it. | Packaged `fx-core.wasm` |
| `handOffOnSigterm` | Node.js `createFxAgent()` only. On `SIGTERM`, hand off this agent's turns with [`agent.handOff()`](#agenthandoff) before the process exits. `true` bounds the wait at 250 ms, `{ within }` sets the bound in milliseconds from 0 to 2147483647, and `false` turns it off. | `true` |

With `provider: 'google'`, `'codex'`, `'grok'`, or a custom provider, set a model from that provider on the agent or each session, because the built-in model is an AI Gateway id. An engine requires it at creation. See [Providers](https://fx.sh/docs/lib/providers.md).

Top-level `effort`, `fast`, and `ultrafast` are deprecated. They work with a string model or no model, and can't be mixed with a model object:

```ts
interface DeprecatedModelOptions {
  effort?: string
  fast?: boolean
  ultrafast?: boolean
}
```

### agent.session

```ts
agent.session(id?: string, options?: SessionOptions): Session

interface SessionOptions {
  model?: string | ModelOptions
  instructions?: string | string[]
  context?: JsonValue
}
```

Opens the session `id`, or starts a new one without it. Opening a session reads nothing; its first prompt does. Any other value, `null` included, throws a `TypeError`. It also throws for a `context` that isn't JSON, or a `model` or `instructions` the agent would refuse. The options apply to the turns this session object starts:

Context and session settings are copied when `agent.session()` is called. Changing the original objects afterward does not change what later prompts and steers store or pass to tools.

| Option | Description |
| --- | --- |
| `model` | Replaces the agent's whole model choice for these turns. |
| `instructions` | Replaces the agent's instructions for these turns. |
| `context` | JSON every tool call of these turns receives as `context`, copied when you call `session()`. Stored with each prompt and steer, along with the session settings. |

On `local()`, `vercel()`, and `world()`, `id` must be a Workflow run id: `wrun_` followed by 10 to 64 letters and digits. On `memory()`, it's 1 to 128 letters, digits, `.`, `_`, or `-`.

Anyone with a session's id can use the session, so check that the caller may before you open it.

### agent.newSessionId

```ts
agent.newSessionId(): Promise<string>
```

Creates an id the durability accepts, for a session that has no prompt yet.

### agent.prompt

```ts
agent.prompt(input: SessionPromptInput, options?: PromptOptions): Turn
```

Prompts a session the agent opens for itself, for code with one conversation. `agent.sessionId` holds that session's id once it's known.

### agent.checkpoint

```ts
agent.checkpoint(): Promise<Uint8Array>
```

Reads the history of the session `agent.prompt()` uses. See [session.checkpoint](#sessioncheckpoint).

### agent.wakeHandler

```ts
agent.wakeHandler(): (request: Request) => Promise<Response>
```

Returns the request handler a deployment mounts for queue deliveries, such as `export const POST = agent.wakeHandler()`. It delivers each turn to the agent in the process that the turn belongs to, which need not be this one. On `memory()`, which delivers in its own process, the handler responds with status 404. See [Durability on Vercel](https://fx.sh/docs/lib/durability.md#on-vercel).

### wakeHandler

```ts
wakeHandler(): (request: Request) => Promise<Response>
```

Returns one request handler for every durable agent in the process, from `libfx` in Node.js. Each delivery goes to the agent its turn belongs to, so one route and one queue trigger serve any number of agents. The route's module must import the module that creates the agents. With no agent in the process that takes deliveries from a route, the handler responds with status 503. See [Several agents](https://fx.sh/docs/lib/durability.md#several-agents).

### agent.handOff

```ts
agent.handOff(options?: { within?: number }): Promise<void>
```

Stops every turn this process runs at its next safe point, the moment before a model request after the turn's first, and sends new work to other processes. Resolves once this process has let go of its sessions. The next process continues each turn without telling the model, because nothing was interrupted. On `local()`, whose queue lives in its process, a handed-off turn continues at the session's next prompt or `resume()`.

With `within`, from 0 to 2147483647 milliseconds, a turn that reaches no safe point in that time is cut off as at a function's time limit, and `onEvent` receives `session.handoff`. When several calls give a bound, the earliest cut-off holds. Any other `within` throws a `TypeError`.

On Node.js, `createFxAgent()` calls `agent.handOff({ within: 250 })` by itself when the process gets `SIGTERM`, as Vercel sends before it stops an instance, then raises `SIGTERM` again, so the process ends as it would have without libfx. A `SIGTERM` listener of your own therefore runs a second time. For a listener that must run once, set `handOffOnSigterm: false`, call `await agent.handOff({ within })` from it, and end the process there. A container or daemon with a longer grace period can set `handOffOnSigterm: { within: 25_000 }`.

### agent.close

```ts
agent.close(): Promise<void>
```

Waits for the turns this process is running, then lets their sessions go. From the call on, the agent and every session it opened refuse new calls with an error whose message contains "agent is closed", and a handler from `wakeHandler()` rejects the same way when it's called. `handOff()` and another `close()` resolve. Closing an agent doesn't close MCP clients or World instances you created.

## Session

```ts
interface Session {
  readonly id: string | null
  prompt(input: SessionPromptInput, options?: PromptOptions): Turn
  resume(): Turn
  stream(cursor?: number): ReadableStream<Uint8Array>
  steer(input: SessionPromptInput, options?: { messageId?: string }): Promise<{ messageId: string }>
  cancel(): Promise<void>
  checkpoint(): Promise<Uint8Array>
}
```

`session.id` is `null` for a new session until the session is first used, as by its first prompt. Every method works from any process with the agent.

### session.prompt

```ts
session.prompt(input: SessionPromptInput, options?: PromptOptions): Turn
```

Queues `input` as the session's next turn and returns a view of it at once. A session runs one turn at a time; a prompt that arrives while a turn runs waits behind it.

An `input` that, with the session's `context` and settings, comes to more than 8 MiB of JSON throws a `RangeError` with `code: 'FX_INPUT_TOO_LARGE'`, and nothing is stored.

#### PromptInput and PromptOptions

```ts
type SessionPromptInput = string | Array<
  | { type: 'text'; text: string }
  | { type: 'image'; data: string; mimeType: ImageMimeType; sourceRef?: string }
  | { type: 'image'; mimeType: ImageMimeType; sourceRef: string }
  | { type: 'resource'; resource: { uri: string; text?: string } }
  | { type: 'resource'; uri: string; text?: string }
>

type ImageMimeType = 'image/png' | 'image/jpeg' | 'image/gif' | 'image/webp'

interface PromptOptions {
  messageId?: string
  signal?: AbortSignal
}
```

A session stores the prompt as JSON before it runs, so image `data` is a base64 string. `sourceRef` names a host-owned original; it doesn't grant access or fetch the image. For a resource, pass its text, under `resource` or on the block itself: the URI identifies it and grants no file access. A prompt needs text or an image, so one with only resources counts as empty. See [Images](https://fx.sh/docs/lib/images.md) for limits.

| Option | Description |
| --- | --- |
| `messageId` | The turn's id, so a retried request reaches the same turn. A prompt with an id the session already accepted runs nothing and follows that turn. Once that turn has started, its result and its `readable`'s `turn_end` have `repeated: true`; a repeat sent while the turn still waits to start follows the same turn without it. Same rule as `memory()` session ids. |
| `signal` | Cancels this prompt's turn when it aborts, whether it runs or still waits, and never a later turn. |

### session.resume

```ts
session.resume(): Turn
```

Continues a turn a stopped process left open. Its result has the stop reason `'idle'` when there was none, and `accepted` carries the resume request's id.

A turn that has crashed the engine three times isn't continued: fx sends no model request and runs no tool again, and the turn ends with `stopReason: 'error'` and `error.code: 'crash_loop'`. A yield, a hand-off, and a deadline cut-off aren't crashes, but a process that dies during the turn, such as on an unhandled `SIGTERM`, is.

### session.stream

```ts
session.stream(cursor?: number): ReadableStream<Uint8Array>
```

Returns the session's [lines](#streamline) after `cursor` as NDJSON, then stays open for new ones. Lines are numbered from 1 in their `cursor` field; `stream(0)`, the default, starts at the beginning. Pass the last `cursor` a client read to continue after it, on any server.

### session.steer

```ts
session.steer(input: SessionPromptInput, options?: { messageId?: string }): Promise<{ messageId: string }>
```

Stores guidance for a running or waiting turn. Text steering cuts a streamed response short and continues the turn; during a tool call it waits for the tool. A steer with images or resources can't join a turn, so the running turn ends at its next safe point and the steer runs next. With no running or waiting turn, the steer becomes the next turn. A steer is guidance for the model, whatever it says: one such as "stop it" doesn't cancel the turn; use [`session.cancel()`](#sessioncancel).

Resolves with its `messageId` once stored. Reusing a steer's id adds nothing; using a prompt's id rejects with `FX_MESSAGE_ID_IN_USE`. The input, context, and settings share the prompt's 8 MiB limit; oversized input rejects with `FX_INPUT_TOO_LARGE`, and nothing is stored. See [Steering](https://fx.sh/docs/lib/steering.md).

### session.cancel

```ts
session.cancel(): Promise<void>
```

Cancels the turn that runs when the cancel is stored, and only that turn: a prompt waiting behind it still runs next, once. To stop one prompt whether it runs or waits, abort the `signal` passed to its `prompt()`. The cancelled turn's result has the stop reason `'cancelled'`. Cancellation can't undo tool actions that already finished. The cancel is stored in the session's log, so a worker that finds it for the open turn ends that turn as cancelled, even after the process that took it stopped.

### session.checkpoint

```ts
session.checkpoint(): Promise<Uint8Array>
```

Reads the session's history as opaque bytes, without changing the session. Pass them as `checkpoint` to `createFxAgent()` or `createFxEngine()`.

## Turn

```ts
interface Turn extends AsyncIterable<TurnEvent> {
  readonly messageId: string | null
  readonly accepted: Promise<{ messageId: string; sessionId: string }>
  readonly result: Promise<TurnResult>
  readonly readable: ReadableStream<Uint8Array>
}
```

A view of one turn. Dropping it cancels nothing: the turn runs to the end whether or not anyone reads it. The view starts reading the session only once you use its events, `readable`, or `result`.

| Member | Description |
| --- | --- |
| `messageId` | The turn's id, which libfx chooses unless the prompt passed one. `null` on a resumed turn until known. |
| `accepted` | Resolves once the prompt is stored. A prompt whose signal aborts before libfx sends it is never stored: `accepted` still resolves with its ids, and `result` resolves with `stopReason: 'cancelled'`. |
| `result` | Resolves when the turn ends. |
| `readable` | The same turn as NDJSON, ready to return from a route. Each line is a [StreamLine](#streamline). |

### TurnEvent

```ts
type TurnEvent =
  | { type: 'text_delta'; delta: string }
  | { type: 'reasoning_delta'; delta: string }
  | { type: 'user_message'; text: string; id?: string }
  | { type: 'tool_start'; id: string; name: string; input?: JsonValue; inputPreview?: string; inputTruncated?: true }
  | { type: 'tool_end'; id: string; name: string; content?: string; isError: boolean }
```

| Event | Description | Fields |
| --- | --- | --- |
| `text_delta` | Append this text to the answer. | `delta` |
| `reasoning_delta` | Reasoning text, when the provider supplies it. | `delta` |
| `user_message` | Steering entered the conversation. `id` identifies the steer. | `text`, `id?` |
| `tool_start` | A tool call started. An input over 64 KiB of JSON arrives as `inputPreview`, with `inputTruncated: true`; the tool still gets the whole input. | `id`, `name`, `input?`, `inputPreview?`, `inputTruncated?` |
| `tool_end` | A tool call finished or failed. Match it to its start by `id`. | `id`, `name`, `content?`, `isError` |

A session's events also carry `epoch`, the lease epoch of the worker that wrote them.

### TurnResult and Usage

```ts
interface TurnResult {
  messageId: string
  stopReason: Exclude<StopReason, 'yielded'> | 'error' | 'unknown'
  usage?: Usage
  error?: { name: string; message: string; code?: string | number }
  epoch?: number
  repeated?: true
}

type StopReason = 'end_turn' | 'max_output_tokens' | 'max_model_turns' | 'refused' | 'cancelled' | 'yielded'

interface Usage {
  inputTokens?: number
  outputTokens?: number
  cacheReadTokens?: number
  cacheWriteTokens?: number
  reasoningTokens?: number
}
```

| Stop reason | Description |
| --- | --- |
| `end_turn` | The turn ended normally. |
| `max_output_tokens` | The response reached its output-token limit. |
| `max_model_turns` | The turn stopped at its step limit. libfx 0.0.18 and earlier reported this as `refused`. |
| `refused` | The provider refused the request. |
| `cancelled` | The turn was cancelled. |
| `error` | The turn failed. `error` says why. `error.code` is `'crash_loop'` when the turn crashed the engine three times and fx stopped it. |
| `unknown` | The process that ran it stopped before recording how it ended. |

Usage counts are present when the provider reported them, never filled with zero. `usage` is absent from a failure read from the session's log rather than from the turn's end. `epoch` is the lease epoch of the worker that wrote the turn's end.

### StreamLine

```ts
type StreamLine = (
  | (TurnEvent & { messageId: string })
  | { type: 'turn_start'; messageId: string; sessionId: string; input?: string }
  | { type: 'turn_resume'; messageId: string; sessionId: string }
  | { type: 'turn_yield'; messageId: string }
  | { type: 'turn_end'; messageId: string; stopReason: Exclude<StopReason, 'yielded'> | 'error' | 'unknown'; usage?: Usage; error?: { name: string; message: string; code?: string | number }; repeated?: true }
  | { type: 'idle'; requestId: string }
) & { epoch?: number; cursor?: number }
```

One JSON object per line of `session.stream()` and `turn.readable`. `turn_resume` marks a turn continuing after an interruption, and `turn_yield` a turn stopping for a function's time limit, to continue in the next invocation. Every line of `session.stream()` has a `cursor`. Readers hide a line whose `epoch` is lower than one before it.

## Durability

A durability says where an agent's sessions live. Pass one as `durability`; see [Durability](https://fx.sh/docs/lib/durability.md).

### memory

```ts
memory(options?: { maxDurationMs?: number; reserveMs?: number }): Durability
```

Keeps sessions in this process only; nothing outlives it. `maxDurationMs`, at most 2147483647, makes each delivery run as if its function stopped after that long, for testing time limits. `reserveMs`, default 30000, is how long before that deadline each delivery stops.

### local

From `libfx/durable-local`:

```ts
local(options?: { dir?: string; maxDurationMs?: number; reserveMs?: number }): Durability
```

Keeps sessions in files under `dir`. A session held by a process that died is free at once. `maxDurationMs` and `reserveMs` work as for `memory()`.

### vercel

From `libfx/durable-vercel`:

```ts
vercel(options?: { reserveMs?: number; leaseMs?: number }): Durability
```

Keeps sessions in Vercel's World, the store and queue behind Vercel Workflow. A function holds its session for as long as Vercel Queues keeps the turn's message for it, and renews nothing. A function that died frees its session when the queue delivers that message again, after the failed delivery releases it or the queue's hold on it runs out. When no other invocation holds the session, `prompt()` runs the turn in the request that called it.

| Option | Description | Default |
| --- | --- | --- |
| `reserveMs` | How long before the function's deadline each delivery stops. | `30000` |
| `leaseMs` | Renew a lease of this length in the session's log while a turn runs, every third of it, so a function that stopped frees its session this long after its last renewal. With it, every prompt goes through the queue. From 1000 to 2147483647. | None |

### world

From `libfx/durable-world`:

```ts
world(source: World | (() => MaybePromise<World>), options?: WorldOptions): Durability
```

Keeps sessions in a World you supply: its events, streams, and queue. libfx starts and closes a World it creates from a function; a World you pass stays yours. A World with `registerHandler` delivers to the agent in its own process; any other delivers over HTTP to [`agent.wakeHandler()`](#agentwakehandler) or [`wakeHandler()`](#wakehandler).

| Option | Description | Default |
| --- | --- | --- |
| `name` | The durability's name in errors. | `'world'` |
| `store` | The store the World keeps sessions in. Queue messages name it, so one route hands each delivery to the agents on its store, and on one store an agent name belongs to one set of options. Give each customer a store of its own. | `name` |
| `queueDurable` | The queue keeps a message until a delivery acknowledges it, across crashes. `prompt()` stores each prompt first either way. | `false` |
| `pollMs` | How often a waiting worker reads the session again, at most 2147483647. | `1000` |
| `queueLeases` | The queue keeps a message from every other delivery while one handles it, and delivers it again once that delivery's process is gone, as Vercel Queues does. Without liveness, a worker then holds its session for as long as its delivery runs, up to its deadline, and renews nothing; a worker with no deadline still renews its lease. The World must pass each handler the queue's `messageId` and delivery `attempt`. | `false` |
| `runInRequest` | With `queueLeases`, a prompt runs in the request that took it when no worker holds the session, and the queue keeps the prompt as a backstop until after that request's deadline. | `true` with `queueLeases` |
| `waitUntil` | Keeps the request alive until a turn it runs after its response settles, such as Vercel's `waitUntil` or Next's `after()`. | None |
| `leaseMs` | Without liveness, how long a lease lasts after its worker took or renewed it, renewed every third of it. From 1000 to 2147483647. | `15000` |
| `maxDurationMs` | Each delivery stops `reserveMs` before this, or before the World's `getRuntimeDeadline()`. At most 2147483647. | No limit |
| `reserveMs` | How long before the deadline each delivery stops. | `30000` |
| `holderInfo` | Returns what a worker puts in each lease it takes, for `alive()` to read. | None |
| `gatewayKey` | Returns the AI Gateway credential when the agent has no `apiKey` and `AI_GATEWAY_API_KEY` is unset. | None |
| `livenessKnown`, `alive` | With `livenessKnown: true`, `alive(lease)` answers whether a lease's holder still runs, so a crashed worker's session frees at once. | `false` |

## Providers

### ProviderCredentials

```ts
interface ProviderCredentials {
  accessToken: string
  refreshToken?: string
  accountId?: string
  expiresAt?: number // milliseconds since the epoch
}
```

A ChatGPT or Grok plan's credentials, from `credentials()` and the sign-in functions. With a `refreshToken`, libfx refreshes the access token near expiry and once after a rejection. `accountId` and `expiresAt` default to the access token's own claims.

### CustomProvider

```ts
interface CustomProvider {
  name: string
  baseUrl: string
  models?: Record<string, CustomProviderModel>
  modelDefaults?: CustomProviderModel
  titleModel?: string
  visionModel?: string
}

interface CustomProviderModel {
  contextWindow?: number
  maxOutputTokens?: number
  supportsToolUse?: boolean
  supportsVision?: boolean
  outputLimitField?: 'max_tokens' | 'max_completion_tokens'
  request?: Record<string, unknown>
  reasoningEfforts?: Record<string, Record<string, unknown>>
}
```

`modelDefaults` gives every model, including one `models` doesn't list, the fields it doesn't set itself. `titleModel` names sessions from their first prompt; without it, a session keeps the title taken from the prompt. `visionModel` reads images for a model that can't. `outputLimitField` names the request field that carries the output limit, `max_tokens` by default. `request` adds fields to every request body for the model, such as `{ temperature: 0.2 }`, and refuses a field libfx writes itself, such as `messages`. `reasoningEfforts` lists the model's effort levels in order, each with the request fields that choose it, such as `{ high: { reasoning_effort: 'high' } }`.

A server that speaks OpenAI Chat Completions. `name` starts with a letter, then letters, digits, `_`, or `-`, at most 64 characters, and isn't `gateway`, `google`, `codex`, or `grok`. Requests go to `{baseUrl}/chat/completions`, over HTTPS, or HTTP on `localhost`, `127.0.0.1`, or `[::1]`; a `baseUrl` with credentials, a query, or a fragment throws. `models` lists at most 256 models, and a model's `maxOutputTokens` must be less than its `contextWindow`. `credentials` returns `{ apiKey }`; omit it for a server that needs no key.

### Sign-in functions

`libfx/chatgpt` and `libfx/grok` export the same functions. Each step returns plain data, so a later request can finish it:

| Function | Description |
| --- | --- |
| `startSignIn()` | Start a sign-in where the user pastes back the address the provider opens. The result holds a secret, so keep it on the server. |
| `finishSignIn(signIn, address, options?)` | Finish it from the pasted address. Resolves to `ProviderCredentials`. |
| `startDeviceSignIn(options?)` | Start a device code sign-in: show `userCode` and `verificationUrl`. |
| `pollDeviceSignIn(device, options?)` | Check once. Credentials after the user entered the code, otherwise `null`. |
| `completeDeviceSignIn(device, options?)` | Wait until the user enters the code, polling at the provider's interval. |
| `refreshCredentials(credentials, options?)` | Refresh credentials yourself. Agents refresh on their own. |

`options` takes a `fetch` and a `signal`; the `fetch` must keep each request's `redirect: 'manual'`. Errors carry a `code`, such as `LIBFX_CHATGPT_SIGN_IN_EXPIRED` or `LIBFX_GROK_ACCOUNT_CHANGED`. A sign-in or refresh request that the server redirects rejects with `LIBFX_REDIRECT_REFUSED`, because it carries a secret. See [Providers](https://fx.sh/docs/lib/providers.md).

## Engine

```ts
interface Engine {
  readonly sessionId: string
  prompt(input: PromptInput, options?: EnginePromptOptions): EngineTurn
  resume(options?: ResumeOptions): EngineTurn | null
  followUp(input: string | { type: 'text'; text: string }[]): Promise<EngineTurn> & { id: string; accepted: Promise<{ id: string }> }
  checkpoint(): Promise<Uint8Array>
  close(): Promise<void>
}
```

One conversation in the memory of the process that runs it, with no queue and no session store. `engine.sessionId` is the id it uses for AI Gateway session affinity and prompt caching.

### createFxEngine

```ts
createFxEngine(options: EngineOptions): Promise<Engine>
```

Resolves once the engine has started and restored any checkpoint or persistence store. Invalid options, a missing backend, and settings the model doesn't support reject it.

#### EngineOptions

`EngineOptions` takes every [AgentOptions](#agentoptions) field except `name` and `durability`, plus:

| Option | Description | Default |
| --- | --- | --- |
| `apiKey` | AI Gateway credential. Required on AI Gateway. | None |
| `checkpoint` | Bytes to restore. Can't be combined with `persistence`. | New conversation |
| `persistence` | A [Persistence](#persistence) store that records the conversation as it runs. | None |
| `checkpointAfterBytes` | With `persistence`, record bytes after which a checkpoint is saved. | 1 MiB |
| `sessionId` | The id for AI Gateway session affinity: 1 to 255 letters, digits, `.`, `_`, or `-`. Give a restored conversation the id it had. | A new id |

### engine.prompt

```ts
engine.prompt(input: PromptInput, options?: EnginePromptOptions): EngineTurn

type PromptInput = string | Array<
  | { type: 'text'; text: string }
  | { type: 'image'; data: string | Bytes; mimeType: ImageMimeType; sourceRef?: string }
  | { type: 'image'; data: Blob; mimeType?: ImageMimeType; sourceRef?: string }
  | { type: 'image'; mimeType: ImageMimeType; sourceRef: string }
  | { type: 'resource'; resource: { uri: string; text?: string } }
  | { type: 'resource'; uri: string; text?: string }
>

interface EnginePromptOptions {
  signal?: AbortSignal
  turnId?: string
  onAmbiguous?: OnAmbiguous
  yieldAt?: number
}
```

Starts a turn and returns it at once. Only one prompt runs at a time. An engine prompt also takes raw bytes and a `Blob` or `File` for images; raw bytes are copied before `prompt()` returns. `turnId`, 1 to 128 letters, digits, `.`, `_`, or `-`, lets a retried prompt continue or answer the same turn when the engine has a journal. Retrying the most recently ended turn with the same ID returns that turn, including after cancellation, without running its tools again. `prompt()` throws for malformed input, a closed engine, or another running prompt.

`yieldAt` works with `persistence` and is a time in milliseconds since the epoch. Once it has passed, the turn stops before its next model request with the stop reason `'yielded'`. The persistence store keeps the turn open, and the next `resume()` continues it without telling the model it was interrupted.

### engine.resume

```ts
engine.resume(options?: ResumeOptions): EngineTurn | null

interface ResumeOptions {
  signal?: AbortSignal
  onAmbiguous?: OnAmbiguous
  yieldAt?: number
}

type OnAmbiguous = (call: { executionId: string; name: string; input: unknown }) => 'rerun' | undefined
```

Continues the turn the last process left open in the persistence store, or the next held follow-up; `null` when there is none. `onAmbiguous` is called once for each tool call the turn left running. Return `'rerun'` to run it again under the same `executionId`; otherwise the model hears that it may have run. `yieldAt` works as for [`engine.prompt()`](#engineprompt). A resumed turn first sends, as `text_delta`, the reply the stopped process had started.

When the turn has crashed the engine three times, `resume()` doesn't continue it: fx sends no model request and runs no tool again, the stream sends fx's notice as text, the stream and `result` reject with an error whose `code` is `'crash_loop'`, and a later `resume()` returns `null`. Each resume counts the crash it resumes from.

### engine.followUp

```ts
engine.followUp(input: string | { type: 'text'; text: string }[]): Promise<EngineTurn> & { id: string; accepted: Promise<{ id: string }> }
```

Queues text to run as its own turn once the current turn ends, or at once when none is running. `accepted` resolves once it's stored. When no turn can start for it, because `close()` began, the core exited, or a journal write failed, it rejects with that error, and so does `accepted` unless a journal stored it already.

### engine.checkpoint

```ts
engine.checkpoint(): Promise<Uint8Array>
```

Returns the conversation as opaque, versioned bytes, up to 4 MiB, while no prompt runs. It rejects during a turn or after close. Restore it with `createFxEngine({ checkpoint })` and supply credentials, model, instructions, and tools again. See [Save and restore](https://fx.sh/docs/lib/checkpoints.md).

### engine.close

```ts
engine.close(): Promise<void>
```

Cancels a running turn and waits for the engine to exit. Repeated calls are safe.

### EngineTurn

```ts
interface EngineTurn extends AsyncIterable<TurnEvent> {
  readonly id: string | null
  readonly result: Promise<{ stopReason: StopReason; usage: Usage }>
  steer(input: string | { type: 'text'; text: string }[], id?: string): Promise<{ id: string; withdrawn?: true }> & { id: string }
  withdraw(id: string): Promise<'withdrawn' | 'already_placed'>
  yield(): Promise<void>
  cancel(options?: { reason?: 'handoff' }): void
}
```

An engine turn has one event consumer. Breaking out of its iterator cancels the turn. A turn stopped by [`yieldAt`](#engineprompt) or [`turn.yield()`](#turnyield) resolves with `stopReason: 'yielded'`. Read the events even when you only need the result, because a slow reader pauses output instead of growing an unbounded queue.

### turn.steer

While the model streams a reply, steering cuts it short, keeps the text written so far, and continues the turn with your instructions. While a tool call streams or a tool runs, steering waits for it to finish. Each steer holds up to 64 KiB of UTF-8 text; up to 64 steers, 1 MiB in total, can wait. The returned promise carries the steer's `id` at once. It resolves to `{ id }` once the turn takes the steer, and with `persistence` once its acceptance is stored too, or to `{ id, withdrawn: true }` when you withdrew it first. When the turn ends first, as a cancel or an abort ends it, the model never saw the steer, and it rejects with "the turn ended before it took the steer". A steer sent while a tool runs waits for that tool, so don't await it inside the tool. An `id` names one steer of the turn: reusing the `id` of an earlier steer in the turn rejects at once with "Invalid or repeated input id".

### turn.withdraw

Takes a steer back before the model sees it. Resolves to `'withdrawn'`, or `'already_placed'` when it's too late.

### turn.yield

```ts
turn.yield(): Promise<void>
```

Stops the turn at its next safe point, the save before a model request after the turn's first, as [`yieldAt`](#engineprompt) does, but at any time. The turn resolves with `stopReason: 'yielded'`, the persistence store keeps it open, and the next `resume()` continues it without telling the model it was interrupted. The promise resolves once fx has the request, not when the turn stops; keep reading the events and await `turn.result`. Calling it again returns the same promise. It needs `persistence`; without it, `yield()` throws a `TypeError`.

```js
const turn = engine.prompt('Summarize the open issues.')
setTimeout(() => turn.yield(), 10_000)
for await (const event of turn) {
  if (event.type === 'text_delta') process.stdout.write(event.delta)
}
const { stopReason } = await turn.result
if (stopReason === 'yielded') {
  // Later, in this process or another one on the same store:
  const resumed = engine.resume()
}
```

### turn.cancel

Requests cancellation without waiting. It aborts model requests and the `signal` passed to tools; keep reading the events and await `turn.result` to see it finish. `{ reason: 'handoff' }` stores nothing more, so the next engine on the same persistence store continues the turn. A handoff needs `persistence`; without it, `cancel()` throws a `TypeError`.

With `persistence`, a cancel goes into the journal ahead of the turn's end: on the native backend as soon as you call it, and on WebAssembly when the turn next sees it. `turn.result` says `cancelled` only once the turn's records are stored. If the process stops after the cancel is stored and before the turn's end is, `resume()`, or `prompt()` with that turn's `turnId`, ends the turn as `cancelled` without a model request, a tool rerun, or an `onAmbiguous` call. A new `prompt()` ends it as cancelled too. A cancel that comes after the turn yielded ends the turn first; when fx can't end it then, the result says `yielded` and the turn stays open. libfx 0.0.18 and earlier fail with `FxJournalVersionError` on a journal that holds a cancel.

### Persistence

```ts
interface Persistence {
  load(): Promise<{
    checkpoint?: { data: Bytes; through: string }
    journal?: Iterable<{ cursor: string; data: Bytes }> | AsyncIterable<{ cursor: string; data: Bytes }>
    head?: string | null
  }>
  append(input: {
    expected: string | null
    idempotencyKey: string
    data: Uint8Array
    barrier: boolean
    marks?: JournalMark[]
  }): Promise<{ cursor: string }>
  saveCheckpoint?(input: { through: string; data: Uint8Array }): Promise<void>
  marks?: boolean
}

type JournalMark = { start: string } | { end: true } | { yield: true } | { accepted: string } | { step: string }
```

A store for one conversation's records. libfx writes opaque bytes, and the store never parses them. `load()` resolves to `{}` for a new conversation. A store that keeps entries of its own after the last record returns `head`, the cursor the next `append()` names as `expected`; it defaults to the last record's cursor, or the checkpoint's `through`. `append()` rejects with `FxFencedError` when `expected` isn't the last stored cursor.

The engine sends one `append()` at a time. `barrier` is `true` when libfx waits for the record before it goes on, such as before a tool call with effects, or before a turn's `result` resolves. A store may resolve a record with `barrier: false` before it's durable, if it keeps records in order and resolves a barrier only once it and every record before it are durable. Set `marks: true` to receive each record's `marks`, which say where turns start, yield, and end, and which inputs a turn took, so the store can track turns without reading records. Other marks may appear; keep or ignore them.

`createMemoryPersistence()` returns a reference store that also exposes its `records` and `checkpoint`. See [Record as it runs](https://fx.sh/docs/lib/checkpoints.md#record-as-it-runs).

## HostTool

```ts
interface HostTool {
  name: string
  description: string
  inputSchema: Record<string, JsonValue>
  execute(input: unknown, context: ToolContext): MaybePromise<unknown>
  idempotent?: boolean
  writes?: boolean
}
```

| Field | Description |
| --- | --- |
| `name` | 1 to 64 letters, digits, `_`, or `-`, unique in the agent. In an object keyed by name, the key is the name, and a `name` that differs from it throws. |
| `description` | What the model reads to decide when to call it. |
| `inputSchema` | A JSON Schema object for the input. |
| `execute` | Runs one call. Validate and authorize inside it. |
| `idempotent` | Required by `createFxAgent()`. `true` when running a call twice is safe, so a call cut off by a crash runs again; `false` when it isn't, so a cut-off call never runs again on its own. A durable agent starts an `idempotent: true` call that doesn't write as soon as the model asks for it, while it saves the call. On an engine, it defaults to `false`. |
| `writes` | Calls don't overlap others: one starts after every earlier call in the response finishes. Defaults to the opposite of `idempotent`. |

A string result is sent as is, and any other value as JSON. A thrown error becomes a failed tool result carrying its message. The model reads at most 64 KiB of a result's text: a string or JSON result over that reaches it as a failed tool result instead, and a [ToolResult](#toolresult)'s `text` is cut short with a note.

### ToolContext

```ts
interface ToolContext {
  signal: AbortSignal
  executionId: string
  sessionId: string
  context?: JsonValue
  observation?: FxToolObservation
}
```

`signal` aborts when the turn is cancelled. `executionId` is the model's id for the call, the same when the call runs again after a crash. `context` is a copy of the JSON passed to [`agent.session()`](#agentsession), taken when you called it.

When `observe` is installed, `context.observation` provides `wait(request, effect)` to observe a host-owned approval or question and `childObserve()` to link a host-created child engine. `childHooks()`, its old name, still works and is deprecated. Observation does not make permission decisions: always run the host effect, even when `observation` is absent.

### ToolResult

```ts
interface ToolResult {
  type: 'libfx.tool-result'
  text: string
  images: Array<{ type: 'image'; mimeType: string; data?: string; sourceRef?: string }>
  isError?: boolean
}
```

Returns images: base64 `data`, or a host-owned `sourceRef` with no `data`. Up to 8 images, each with at most 5 MiB of base64 data, in at most 8 MiB serialized. Tool images don't take raw bytes or Blobs and don't run `resizeImage`. Models without image input receive an omission notice.

### ProviderTool

```ts
interface ProviderTool {
  name: 'web_search'
  providerExecuted: true
}
```

AI Gateway's web search, run at the provider. libfx supplies its schema; omit `execute`. Its calls produce the same `tool_start` and `tool_end` events as host tools. `web_search` is the only provider tool.

## TerminalRuntime

```ts
interface TerminalRuntime {
  interactive: Promise<void>
  exited: Promise<number>
  write(data: string | Uint8Array): void
  resize(): void
  abort(): void
}
```

| Member | Description |
| --- | --- |
| `interactive` | Resolves after the terminal reaches its input loop and the adapter's optional `drain()` finishes. Rejects if fx exits before then or draining fails. |
| `exited` | Resolves with the exit code. An explicit abort uses `130`. |
| `write(data)` | Sends text or bytes as input. Ctrl+C in string input also cancels host effects; it doesn't stop the runtime. |
| `resize()` | Wakes fx to read the adapter's current `cols` and `rows`. It takes no dimensions. |
| `abort()` | Stops the runtime and releases its data, key, and resize subscriptions. Returns at once; await `exited` for the code. |

### createFxTerminal

```ts
createFxTerminal(options: TerminalOptions): Promise<TerminalRuntime>
```

Starts the interactive fx terminal. The packaged terminal uses WebAssembly in Node and browsers and needs JSPI. Await `runtime.interactive` before sending input.

#### TerminalOptions

```ts
interface TerminalOptions {
  terminal: TerminalAdapter
  env?: Record<string, string>
  args?: string[]
  fetch?: Fetch
  onEvent?: (event: DiagnosticEvent) => void
  interruptKey?: string
  clipboard?: { writeText(text: string): unknown } | null
  openUrl?: (url: string) => unknown
  workspace?: WorkspaceAdapter
  configStore?: ConfigStore
  promptHistoryStore?: PromptHistoryStore
  sessionStore?: SessionStore
  oauthSessionStore?: OAuthSessionStore
  wasm?: WasmSource
  // Node.js
  backend?: 'auto' | 'native' | 'wasm'
  nativeAddon?: string | URL | object | false
}
```

| Option | Description | Default |
| --- | --- | --- |
| `terminal` | UI adapter for input, output, and size. | Required |
| `env` | Terminal environment, including `AI_GATEWAY_API_KEY` when you supply a credential directly. | `{}` |
| `args` | CLI arguments, such as `['--resume', 'last']`. | `[]` |
| `fetch` | Host HTTP transport for the terminal's sign-in, model, and usage requests. Keep each request's `redirect: 'manual'`: these requests carry a credential or a sign-in code, so fx takes a redirect as a refused or failed request. | `globalThis.fetch` |
| `interruptKey` | String input containing this key also cancels running host effects. `''` turns it off. | `'\x03'` (Ctrl+C) |
| `clipboard` | Where copies go. `null` turns copying off. | `navigator.clipboard` |
| `openUrl` | Opens a URL; return `false` when it wasn't opened. | Not supplied |
| `wasm` | Terminal WebAssembly asset; required with `libfx/wasm`. | Packaged `fx-term.wasm` |
| `backend` | Node only. The package has no native terminal, so `'native'` fails. | `'auto'` |
| Stores and `workspace` | Optional terminal host integrations below. | Not supplied |

Store methods can return their value directly or in a promise. The declarations type the stores as `unknown` and the workspace as `FxWorkspace`. See [Terminal](https://fx.sh/docs/lib/terminal.md) for method signatures and revision rules:

| Interface | Contract |
| --- | --- |
| `ConfigStore` | [`get(id)` and `set(id, value)`](https://fx.sh/docs/lib/terminal.md#config-store) |
| `PromptHistoryStore` | [`load`, `append`, and `clear`](https://fx.sh/docs/lib/terminal.md#prompt-history-store) |
| `SessionStore` | [`load`, `commit`, `list`, and `remove`](https://fx.sh/docs/lib/terminal.md#session-store) |
| `OAuthSessionStore` | [`load`, `commit`, and `remove`](https://fx.sh/docs/lib/terminal.md#device-login) |
| `WorkspaceAdapter` | [`info`, `permission`, `exec`, and `readFile`](https://fx.sh/docs/lib/terminal.md#browser-workspace) |

These stores belong to the terminal. They don't configure an agent.

### TerminalAdapter

```ts
interface TerminalAdapter {
  readonly cols: number
  readonly rows: number
  write(bytes: Uint8Array): void
  onData(callback: (data: string | Uint8Array) => void): (() => void) | void
  onResize(callback: () => void): (() => void) | void
  onKeyData?(callback: (data: string | Uint8Array) => void): (() => void) | void
  drain?(): unknown
}
```

Subscription methods return unsubscribe functions. Keep the dimensions current before emitting a resize. Use `drain()` when your UI needs to flush pending output before the terminal counts as interactive. `xtermAdapter()` handles all of this for xterm.js.

## McpAdapter

### createMcpAdapter

From `libfx/mcp`:

```ts
createMcpAdapter(client: McpClient, options?: McpAdapterOptions): Promise<McpAdapter>

interface McpAdapterOptions {
  serverName?: string
  propagateCorrelation?: boolean
  prefix?: string
  resources?: string[]
  prompts?: Array<string | { name: string; arguments?: Record<string, string> }>
}

interface McpAdapter {
  tools: HostTool[]
  instructions: string
  close(): Promise<void>
}
```

`McpClient` is your connected MCP TypeScript SDK v1 client. It must implement `listTools()` and `callTool(params, resultSchema?, options?)`. The `resources` option also needs `readResource({ uri })`, and `prompts` needs `getPrompt({ name, arguments? })`.

| Option | Description | Default |
| --- | --- | --- |
| `prefix` | Prefix for the tool names the model sees: letters, digits, `_`, and `-`. | `''` |
| `serverName` | Local server identity in hook events. | Client's reported server name, or `null` |
| `propagateCorrelation` | Adds an opaque UUID in `_meta["libfx/correlationId"]` and emits `mcp.request` for it. Does not request progress notifications. | `false` |
| `resources` | Resource URIs whose text joins the instructions. | `[]` |
| `prompts` | Prompt names, or name and arguments objects, whose text joins the instructions. | `[]` |

Creation lists the tools, following up to 64 pages, and fetches the requested context. More than 64 pages, invalid or repeated cursors, duplicate tool names, or instructions over 64 KiB fail creation. The model sees each tool's name with `prefix` added, any other character replaced with `_`, and cut to 64 characters, with a suffix such as `_2` when two names collide. Calls to the client keep the original tool names. Cancellation reaches the client's third `callTool` argument as `{ signal }`. Results have the same 64 KiB text limit as other [host tool](#hosttool) results, and a result with images is sent as a [ToolResult](#toolresult). Every tool comes with `idempotent: false`; set it to `true` on a tool you know is safe to run twice. `adapter.close()` calls `client.close()` once, if the client has it; close the agent first.

## SkillsAdapter

### createSkillsAdapter

From `libfx/skills`, also re-exported by `libfx/skills/node`:

```ts
createSkillsAdapter(records: SkillRecord[]): SkillsAdapter

interface SkillRecord {
  name: string
  description?: string
  instructions: string
  resources?: Array<{ uri: string; text: string }>
  tools?: Tool[]
}

interface SkillsAdapter {
  instructions: string
  tools: Tool[]
}
```

Combines up to 64 loaded records into instructions and a tool array. Skill names must be unique. Resource text is included as given; this function doesn't fetch resources or read files. Invalid records, duplicate names, or combined instructions over 64 KiB throw. Spread the result into `createFxAgent({ ...skills })`.

### loadSkillFile

From `libfx/skills/node`, for Node or Bun:

```ts
loadSkillFile(path: string, options?: LoadSkillFileOptions): Promise<LoadedSkill>

interface LoadSkillFileOptions {
  readFile?: (path: string, encoding: 'utf8') => MaybePromise<string>
  resources?: Array<{ uri: string; text: string }>
  tools?: Tool[]
}

interface LoadedSkill extends SkillRecord {
  description: string
  resources: Array<{ uri: string; text: string }>
  tools: Tool[]
}
```

Reads one file as UTF-8 with Node's `readFile`, or the function you supply. It reads simple `name: value` and `description: value` frontmatter and returns the rest as instructions, with the `resources` and `tools` you pass. Without a name, it uses the file name without `.md`, so a `SKILL.md` without one is named `SKILL`. Without a description, `description` is `''`. It isn't a general YAML parser, and it doesn't scan directories or load referenced files. File errors and unterminated frontmatter reject the promise.

## Helpers

### listModels

```ts
listModels(options: { apiKey: string; fetch?: Fetch }): Promise<string[]>
```

Returns AI Gateway's chat model ids, sorted and unique, from one catalog request: its language models, its routers, such as `vercel/auto`, and your team's virtual models, such as `vmc/<name>`. It works without creating an agent or loading an engine. Rejects on invalid options, a failed HTTP response, malformed catalog data, or a catalog over 4 MiB or 10,000 entries.

### getBackendInfo

Node only, from `libfx` or `libfx/node`:

```ts
getBackendInfo(options?: {
  surface?: 'agent' | 'terminal'
  backend?: 'auto' | 'native' | 'wasm'
  nativeAddon?: string | URL | object | false
  wasm?: WasmSource
}): Promise<BackendInfo>
```

`surface` defaults to `'agent'` and `backend` to `'auto'`. The asset options mean the same as for the factories. No credentials are needed. Unknown options reject with a `TypeError`.

#### BackendInfo

```ts
interface BackendInfo {
  surface: 'agent' | 'terminal'
  backend: 'native' | 'wasm-jspi' | 'unavailable'
  attempts: Array<{
    backend: 'native' | 'wasm-jspi'
    available: boolean
    reason: null | { code: string; message: string; causeCode?: string | number }
  }>
}
```

Attempts appear in selection order and stop at the first available backend. A successful attempt has `reason: null`. Expected loading failures resolve with an unavailable result instead of rejecting.

| Reason code | Description |
| --- | --- |
| `LIBFX_UNSUPPORTED_PLATFORM` | libfx has no native addon for this platform and architecture. |
| `LIBFX_NATIVE_ARTIFACT_MISSING` | The addon package for this platform isn't installed, or the native file is absent. The message names a missing package. |
| `LIBFX_NATIVE_LOAD_FAILED` | Node couldn't load the addon. |
| `LIBFX_NATIVE_API_MISMATCH` | The addon's API revision is incompatible. |
| `LIBFX_NATIVE_SURFACE_MISSING` | The addon doesn't implement the requested agent or terminal. |
| `LIBFX_NATIVE_DISABLED` | `nativeAddon: false` turned native loading off. |
| `LIBFX_JSPI_UNAVAILABLE` | The runtime has no JSPI support. |
| `LIBFX_WASM_LOAD_FAILED` | The WebAssembly asset couldn't load or compile. |

The probe loads the native module or compiles WebAssembly. It doesn't start an engine, validate credentials, or make a model request, though a remote WebAssembly asset can still cause a fetch.

### supportsJspi

```ts
supportsJspi(): boolean
```

Checks for `WebAssembly.Suspending` and `WebAssembly.promising` without loading WebAssembly. Check it before creating a browser agent or terminal; the native Node agent doesn't need JSPI.

### xtermAdapter

```ts
xtermAdapter(term: import('@xterm/xterm').Terminal): TerminalAdapter
```

Wraps an xterm.js terminal and forwards input, output, size, and resize notifications. It installs a key handler for fx's key encodings when xterm supports that hook, and leaves Meta+C and Meta+X to xterm.js while it has a selection. While xterm.js has mouse tracking off, a plain left click without a drag reaches fx as a mouse click. You still open and dispose of the xterm.js instance.

### encodeXtermKeyEvent

```ts
encodeXtermKeyEvent(event: KeyboardEvent): string | null
```

Returns an escape sequence for Shift+Enter, and for Meta+Backspace, Meta+arrow keys, and Meta+A, C, X, or Z, with or without Shift. Returns `null` for keys it doesn't handle, events other than keydown, and Alt or Ctrl combinations, meaning the terminal should handle the key normally.

## Instrumentation

Pass `observe` to `createFxAgent()` or `createFxEngine()` to observe execution on native and WebAssembly backends. `hooks` is the old name of this option, with the same shape and behavior; it still works and is deprecated, and passing both throws a `TypeError`. libfx does not load a tracing library; your host owns event export, redaction, and how events become spans.

```ts
import { createFxAgent } from 'libfx'

const agent = createFxAgent({
  observe: {
    onEvent(event) {
      console.log(event.type, event.executionId)
    },
    onError(error) {
      console.error('Instrumentation callback failed', error)
    },
  },
})
```

### FxObserve

```ts
interface FxObserve {
  captureContent?: boolean
  onEvent(event: FxHookEvent): void | Promise<void>
  onError?(error: unknown): void | Promise<void>
  parent?: { rootSessionId: string; sessionId: string; turnId: string; callId: string }
}
```

`captureContent` defaults to `false`. Turn it on only when you need messages, instructions, tool arguments and results, input prompts and answers, or schemas. These can contain sensitive application data, so redact them before export. Each event has a shared 64 KiB text budget, at most 128 collection entries, and at most 8 KiB per tool input schema. `contentTruncated` marks omissions. JSON text may be a prefix after truncation; an input schema remains complete JSON or `null`. Credentials, headers, raw image bytes, and opaque provider replay state are not fields in the hook protocol.

Callbacks run in delivery order, but their promises are not awaited. Throws and rejected promises go to `observe.onError`; failures in either callback do not interrupt or retry agent work. A slow synchronous callback still delays delivery. Hooks are best-effort observations, not a durable or exactly-once export stream. Existing `onEvent` diagnostics and turn events stay separate.

`FxHooks` is a deprecated alias of `FxObserve`.

For a host-created child engine, pass `context.observation.childObserve()` as its `observe` to retain the parent relationship. Hook metadata does not authorize a child session to run another engine's host tools.

### FxHookEvent

The exported `FxHookEvent` type is a discriminated union with `type` and `data`. Its envelope includes protocol `version: 1`, epoch-millisecond `timestamp`, `sessionId`, `rootSessionId`, and parent or durable-work identities where present. `turnId` identifies the logical turn; `executionId` is fresh for each prompt or resume. Session-scoped journal receipts have `null` turn and execution ids.

| Events | What they observe |
| --- | --- |
| `turn.start`, `turn.end`, `step.start`, `step.end` | Execution and step boundaries; `turn.end.data.handoff` marks an explicit host handoff |
| `model.start`, `model.end` | Model calls, including calls for compaction, review, vision, and titles; `purpose` identifies the kind |
| `model.admitted`, `model.output_start` | Provider admission and the first output |
| `tool.start`, `tool.end`, `tool.result` | Tool execution and acceptance into the conversation; `tool.result` is not a storage receipt |
| `permission.start`, `permission.end` | Permission evaluation, separate from whether human input is requested |
| `wait.start`, `wait.end` | Actual approvals, questions, MCP forms, and MCP URL requests, paired by request id |
| `mcp.start`, `mcp.end`, `mcp.request` | Server, remote tool or action, owning fx call, and correlation when enabled. `mcp.end` no longer reports the deprecated `input_required` status, because fx answers that round itself |
| `delegation` | Child session and work identity, including dispatch, completion, replay, failure, cancellation, and feedback. `createFxAgent()` and `createFxEngine()` sessions have no subagent tool, so they never emit it |
| `journal.restore`, `journal.commit`, `journal.error` | Restored position, successful append cursor and sequence range, or storage failure |

Join a tool to its model call through `model.end.data.toolCalls`, not its name or UI events. Replayed saved results do not emit a fresh tool execution; an authorized rerun reports `rerun: true` with the original call id. Title-model events can arrive after `turn.end`. Use the declarations shipped in the package for the full event payloads.

## DiagnosticEvent

`onEvent` receives runtime diagnostics, separately from turn events. The exported types are `FxAgentEvent` for agents, `FxEngineEvent` for engines, and `FxTerminalEvent` for terminals:

```ts
interface DiagnosticEvent {
  type: string
  timestamp: number
  [detail: string]: unknown
}
```

`timestamp` comes from `performance.now()`, not the Unix epoch. The callback runs synchronously, and errors it throws are ignored.

| Event | Additional fields |
| --- | --- |
| `runtime.start`, `runtime.ready` | Terminal events include `surface: 'terminal'`. |
| `runtime.exit` | `code`; terminal events also include `surface`. |
| `transport.start` | `attempt`, `method`, `endpoint`, `model` |
| `transport.response` | `attempt`, `status`, `elapsedMs`, `requestId`, `generationId`, `model`, `provider` |
| `transport.activity` | `attempt`, `chunkBytes`, `totalBytes`; at most once per 250 ms while a response streams |
| `transport.error` | `attempt`, `elapsedMs`, `error` |
| `transport.retry` | `attempt`, `nextAttempt`, `elapsedMs`, `error` |
| `permission.request`, `permission.resolve` | `request`; or `optionId`: a permission request from the core and the answer libfx sent |
| `journal.open`, `journal.append`, `journal.error` | `events`, `checkpoint`, `turns`, `resumable`; `events`, `barrier`; or `error`: what the engine loaded from its persistence store and appended to it |
| `checkpoint.save`, `checkpoint.error` | `through`, `bytes`; or `error`, `message` |
| `checkpoint.mismatch` | `sessionId`, `changed`, `saved`, `current`: a checkpoint saved under a different libfx version, tool set, or model loaded. |
| `session.deadline` | `sessionId`, `epoch`, `cutoffs`: a function's time limit stopped a turn. |
| `session.handoff` | `sessionId`, `epoch`, `cutoffs`: [`agent.handOff()`](#agenthandoff) cut off a turn that reached no safe point within its bound. |
| `session.fenced` | `sessionId`, `epoch`: another worker took the session over. |
| `session.forwarded` | `sessionId`, `agent`: a prompt for another agent's session reached this agent, which sent it on to `agent`. |
| `session.refused` | `reason`, `'unknown message'` or `'malformed message'`, with `sessionId` and `messageId` when the delivery named them: a queue delivery that named no input the session's log holds ran nothing. |
| `session.error`, `ui.error` | `sessionId`, `error`: a failed write or engine. |
| `output.backpressure` | `bufferedBytes`, `bufferedEvents` |
| `output.discarded` | `reason`, `bytes` |
| `acp.send`, `acp.receive` | `message`, the protocol payload |
| `terminal.resize`, `terminal.size` | `cols`, `rows` |
| `terminal.cleanup_error` | `source`, `error` |
| `clipboard.copy`, `clipboard.copy_error` | `length`; or `error`: a terminal copy to `clipboard` |
| `config.restore`, `config.changed` | `configId`, `value`; `config.changed` also has `source`: a terminal setting read from or saved to `configStore` |
| `config.restore_error`, `config.persist_error` | `configId`, `error` |
| `history.restore`, `history.append`, `history.clear` | `workspaceRoot`; `history.restore` also has `count`: `promptHistoryStore` calls that succeeded |
| `history.restore_error`, `history.append_error`, `history.clear_error` | `workspaceRoot`, `error` |

Diagnostics never contain credentials or raw headers. Protocol messages can contain prompts, instructions, tool content, and checkpoint data.

## Errors

| Operation | Failure behavior |
| --- | --- |
| `createFxAgent` | Throws a `TypeError` for the cases [createFxAgent](#createfxagent) lists, such as a malformed `name` or a tool without `idempotent`, and for a `maxDurationMs`, `pollMs`, `leaseMs`, or hand-off bound over 2147483647. A conflicting configuration under the same name on the same store throws `FX_AGENT_NAME_IN_USE`. Other invalid options, backend failures, and unsupported model settings end the first turn with `stopReason: 'error'`. |
| `wakeHandler`, `agent.wakeHandler` | A delivery for a name no agent in the process has fails with an `FX_NO_AGENT` error naming it, so the queue delivers it again. With no agent in the process that takes deliveries from a route, `wakeHandler()` responds with status 503. |
| `session.prompt`, `agent.prompt` | Throw before storing or queuing an empty prompt or invalid image input, including malformed base64, mismatched image types, or too many or oversized images. `FX_INPUT_TOO_LARGE` means input, context, and settings exceed 8 MiB of JSON. With `resizeImage`, image content and size checks apply to its output when the turn runs; a failure ends the turn with `stopReason: 'error'` and the reason in `error`. |
| `session.steer` | Rejects oversized input with `FX_INPUT_TOO_LARGE`, or reuse of a prompt's id with `FX_MESSAGE_ID_IN_USE`. |
| `createFxEngine`, `createFxTerminal` | Reject on invalid options, an unavailable backend, an asset failure, or an initialization failure. |
| `engine.prompt` | Throws for invalid input, a closed engine, or a concurrent prompt. |
| Engine turn iteration and `turn.result` | Reject on transport, decoding, or runtime failure, and with `code: 'crash_loop'` for a turn that crashed the engine three times. Cancellation resolves with `stopReason: 'cancelled'`. |
| `turn.yield` | Throws a `TypeError` without `persistence`. |
| `engine.checkpoint` | Rejects during a turn, after close, or if export fails. |
| `createFxEngine` with `checkpoint` or `persistence` | Rejects with `FxJournalVersionError`, `code: 'FX_JOURNAL_VERSION'`, for a checkpoint or journal written by a newer libfx, and with `FX_JOURNAL_INVALID` or `FX_JOURNAL_TOO_LARGE` for a journal it can't open. |
| `Persistence.append` | A rejected append stops the turn: `turn.result` rejects with `FX_JOURNAL_APPEND_FAILED`, the store's error as its `cause`, and later prompts throw the same error. |
| `listModels` | Rejects on invalid options, HTTP errors, malformed data, or size limits. |
| `getBackendInfo` | Rejects on invalid options; expected loading failures come back in `attempts`. |
| Host tool callback | A thrown error is sent to the model as a failed tool result. |
| Redirects | A model, catalog, sign-in, or refresh request that carries a credential doesn't follow a redirect. A model request ends the turn with an error, and the sign-in functions reject with `LIBFX_REDIRECT_REFUSED`. |

On Node, creation can report `LIBFX_JSPI_REQUIRED` when no native backend can be used and JSPI is unavailable, or, with `backend: 'native'`, `LIBFX_NATIVE_UNAVAILABLE` when the addon can't load or doesn't provide the requested agent or terminal. These differ from the reason codes of `getBackendInfo()`. The native addon runs at most 64 engines at once in a process; another fails with `LIBFX_NATIVE_LIMIT`, unless `backend: 'auto'` can use WebAssembly instead.

Unsupported model settings fail with `LIBFX_MODEL_UNSUPPORTED_EFFORT`, `LIBFX_MODEL_UNSUPPORTED_FAST`, or `LIBFX_MODEL_UNSUPPORTED_ULTRAFAST`. The error `createFxEngine()` rejects with also has `model` and `capability` fields. An older native addon without Ultrafast support rejects an explicit `ultrafast` option with `LIBFX_NATIVE_CAPABILITY_UNAVAILABLE`, as does one without support for the requested Google, Codex, Grok, or custom provider; the automatic backend can fall back to a WebAssembly build that supports it.

## Advanced testing

`gatewayChatUrl?: string` sends model requests to a local Gateway-compatible HTTP server for testing. It isn't a general provider base URL; for another server, use a [custom provider](#customprovider). It doesn't change `listModels()`.

The only accepted destinations are the canonical Gateway URL and HTTP on `localhost`, `127.0.0.1`, or `[::1]` with an explicit port. URLs with embedded credentials or fragments are rejected. To proxy requests, provide `fetch` and preserve cancellation.

---

[Browse all fx documentation](https://fx.sh/llms.txt)
