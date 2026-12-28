---
title: "API reference"
description: "Interfaces, options, methods, return types, and events for libfx."
canonical_url: https://fx.sh/docs/lib/api
markdown_url: https://fx.sh/docs/lib/api.md
latest_stable: v0.0.21
---

# API reference

JavaScript API reference for `libfx@0.0.21`. Requires Node.js `^20.19.0 || >=22.12.0`, and browsers or WebAssembly runtimes require JSPI. The API revision constants (distinct from the npm package version) are `libfxApiVersion = 3` for the agent API and `fxSdkApiVersion = 2` for the engine and WebAssembly SDK.

Start with the [getting started guide](https://fx.sh/docs/lib/quick-start.md) or the [WebAssembly guide](https://fx.sh/docs/lib/webassembly.md). The shipped `.d.ts` and `.d.cts` files are the exact contract.

## Subpath exports

| Subpath | Target | Exports and notes |
| --- | --- | --- |
| `libfx` | Node (`node.js`/`node.cjs`) or browser (`browser.js`) | Auto-selected; supports CJS `require('libfx')`. |
| `libfx/node` | Node (`node.js`/`node.cjs`) | 15 values (native addon when available); `require('libfx/node')` supported. Adds `getBackendInfo`, `wakeHandler`, `FxNodeBackendOptions`, `FxNodeWasmSource`, `FxBackend*`, `handOffOnSigterm`. |
| `libfx/browser` | Browser/default (`browser.js`) | Lazy barrel; Wasm only. 13 values (no `getBackendInfo` or top-level `wakeHandler`). Exports `FxBrowserBackendOptions`. |
| `libfx/wasm` | Wasm (`fx-sdk.js`) | 10 values: `createFxEngine`, `createFxTerminal`, plus 8 shared helpers (`createMemoryPersistence`, `encodeXtermKeyEvent`, `FxFencedError`, `FxJournalVersionError`, `fxSdkApiVersion`, `listModels`, `supportsJspi`, `xtermAdapter`). `wasm` required; no `createFxAgent`, `memory`, `wakeHandler`, `getBackendInfo`, or `libfxApiVersion`. |
| `libfx/durable-local` | Node (`durable/local.mjs`) | `local` (`Durability`, `LocalOptions`). |
| `libfx/durable-vercel` | Node (`durable/vercel.mjs`) | `vercel` (`Durability`, `VercelOptions`). |
| `libfx/durable-world` | Any (`durable/world.mjs`) | `world` (`Durability`, `World`, `WorldLease`, `WorldSource`, `WorldOptions`). |
| `libfx/chatgpt` | Any (`chatgpt-sign-in.js`) | 6 async ChatGPT/Codex sign-in helpers (`Chatgpt*`). |
| `libfx/grok` | Any (`grok-sign-in.js`) | 6 async Grok sign-in helpers (`Grok*`). |
| `libfx/mcp` | Any (`mcp.js`) | `createMcpAdapter` (`McpClient`, `McpAdapterOptions`, `McpAdapter`). |
| `libfx/skills` | Any (`skills.js`) | `createSkillsAdapter` (`SkillRecord`, `SkillResource`, `SkillsAdapter`). |
| `libfx/skills/node` | Node/Bun (`skills-node.js`) | `loadSkillFile` (`LoadSkillFileOptions`, `LoadedSkill`) + `libfx/skills`. |

```ts
import { createFxAgent, memory, type FxAgentOptions, type FxTurnResult } from 'libfx'

const options: FxAgentOptions = { model: 'anthropic/claude-haiku-5.5', durability: memory() }
const agent = createFxAgent(options)
const turn = agent.session().prompt('Explain how a database index speeds up a query.')
for await (const e of turn) if (e.type === 'text_delta') process.stdout.write(e.delta)
const { stopReason, usage }: FxTurnResult = await turn.result
```

Most core types start with `Fx`. The table below lists the unprefixed names and headings whose exported TypeScript names differ.

| Group | Names |
| --- | --- |
| Main entries | `Durability`, `MemoryOptions` (absent from `libfx/wasm`), `JournalRecord`, `JsonObject`, `JsonValue`, `MemoryPersistence`, `Persistence`, `PersistenceLoadResult` |
| Subpaths | `Chatgpt*`, `Grok*`, `Mcp*`, `Skill*`, `LoadSkillFileOptions`, `LoadedSkill`, `LocalOptions`, `VercelOptions`, `World*` |
| Renamed headings | [TerminalRuntime](#terminalruntime) exports `FxTerminal`, [CustomProvider](#customprovider) exports `FxCustomProviderDefinition`, and `WorkspaceAdapter` exports `FxWorkspace`. `FxJournalMark` is internal to `sdk/types/libfx.d.cts` and is not exported. |

## Shared types

```ts
type MaybePromise<T> = T | Promise<T>
type JsonValue = string | number | boolean | null | readonly JsonValue[] | JsonObject
type JsonObject = { readonly [key: string]: JsonValue | undefined } // undefined keys dropped on serialize
type FxJsonSchema = { readonly [key: string]: any }
type FxBytes = ArrayBuffer | ArrayBufferView
type FxFetch = (input: string, init: RequestInit) => Promise<Response>
type FxWasmModule = WebAssembly.Module // `never` if TS lib omits WebAssembly.Module
type FxWasmSource = string | Response | FxBytes | FxWasmModule | Promise<Response | FxBytes | FxWasmModule>
type FxNodeWasmSource = string | URL | Response | FxBytes | FxWasmModule | Promise<string | Response | FxBytes | FxWasmModule>
interface FxModelCatalogEntry { id: string; [key: string]: unknown }
interface FxErrorSummary { name: string; message: string; code?: string | number }
```

`libfx/browser` and `libfx/wasm` export `FxWasmSource`. `libfx` and `libfx/node` export `FxNodeWasmSource`, which adds `URL` and `Promise<string>` for HTTP and HTTPS URLs, and do not export `FxWasmSource`.

## API index

| Symbol | Summary | Returns |
| --- | --- | --- |
| [`createFxAgent(options?)`](#createfxagent) | Create agent (no I/O). | [`Agent`](#agent) |
| [`agent.session(id?, options?)`](#agentsession) | Open/start session. | [`Session`](#session) |
| [`agent.newSessionId()`](#agentnewsessionid) | Create valid session id. | `Promise<string>` |
| [`agent.prompt(input, options?)`](#agentprompt) | Prompt default session. | [`Turn`](#turn) (`FxTurn`) |
| [`agent.checkpoint()`](#agentcheckpoint) | Default session history. | `Promise<Uint8Array>` |
| [`agent.wakeHandler()`](#agentwakehandler) | Queue-delivery handler. | `(req) => Promise<Response>` |
| [`wakeHandler()`](#wakehandler) | All-agent handler (Node). | `(req) => Promise<Response>` |
| [`agent.handOff(options?)`](#agenthandoff) | Yield active turns. | `Promise<void>` |
| [`agent.close()`](#agentclose) | Drain and release sessions. | `Promise<void>` |
| [`session.prompt(input, options?)`](#sessionprompt) | Queue next turn. | [`Turn`](#turn) (`FxTurn`) |
| [`session.resume()`](#sessionresume) | Continue open turn. | [`FxResumeTurn`](#turn) |
| [`session.stream(cursor?)`](#sessionstream) | NDJSON lines after `cursor`. | `ReadableStream<Uint8Array>` |
| [`session.steer(input, options?)`](#sessionsteer) | Steer running/waiting turn. | `Promise<FxSteered>` |
| [`session.cancel()`](#sessioncancel) | Cancel running turn. | `Promise<void>` |
| [`session.checkpoint()`](#sessioncheckpoint) | Session history bytes. | `Promise<Uint8Array>` |
| [`memory(options?)`](#memory) | In-process durability. | `Durability` |
| [`local(options?)`](#local) | Local file durability. | `Durability` |
| [`vercel(options?)`](#vercel) | Vercel World durability. | `Durability` |
| [`world(source, options?)`](#world) | Custom `World` durability. | `Durability` |
| [`createFxEngine(options)`](#createfxengine) | In-memory session. | [`Promise<Engine>`](#engine) |
| [`engine.prompt(input, options?)`](#engineprompt) | Start turn. | [`FxEngineTurn`](#engineturn) |
| [`engine.resume(options?)`](#engineresume) | Resume open turn/follow-up. | `FxEngineTurn \| null` |
| [`engine.followUp(input)`](#enginefollowup) | Queue text turn. | `FxFollowUp` |
| [`engine.checkpoint()`](#enginecheckpoint) | Export bytes (`<= 4 MiB`). | `Promise<Uint8Array>` |
| [`engine.close()`](#engineclose) | Cancel and stop engine. | `Promise<void>` |
| [`turn.steer(input, id?)`](#turnsteer) | Steer engine turn. | `FxSteer` |
| [`turn.withdraw(id)`](#turnwithdraw) | Withdraw queued steer. | `Promise<'withdrawn' \| 'already_placed'>` |
| [`turn.yield()`](#turnyield) | Yield at safe point. | `Promise<void>` |
| [`turn.cancel(options?)`](#turncancel) | Cancel or hand off turn. | `void` |
| [`createMcpAdapter(client, options?)`](#createmcpadapter) | Adapt MCP SDK v1 client. | `Promise<McpAdapter>` |
| [`createSkillsAdapter(records)`](#createskillsadapter) | Combine skill records. | `SkillsAdapter` |
| [`loadSkillFile(path, options?)`](#loadskillfile) | Read `SKILL.md` (Node/Bun). | `Promise<LoadedSkill>` |
| [`createFxTerminal(options)`](#createfxterminal) | Interactive terminal. | `Promise<FxTerminal>` |
| [`createMemoryPersistence()`](#persistence) | In-memory `Persistence`. | `MemoryPersistence` |
| [`listModels(options)`](#listmodels) | Gateway chat model ids. | `Promise<string[]>` |
| [`getBackendInfo(options?)`](#getbackendinfo) | Probe backends (Node). | `Promise<FxBackendInfo>` |
| [`supportsJspi()`](#supportsjspi) | Check JSPI support. | `boolean` |
| [`xtermAdapter(term)`](#xtermadapter) | Wrap xterm.js. | `FxTerminalAdapter` |
| [`encodeXtermKeyEvent(event)`](#encodextermkeyevent) | Encode terminal keys. | `string \| null` |

Also see [Sign-in functions](#sign-in-functions) (`libfx/chatgpt`, `libfx/grok`) and [Instrumentation](#instrumentation) (`observe`, `FxHookEvent`).

## Agent

```ts
interface FxAgent {
  readonly name: string
  session(id?: string, options?: FxSessionOptions): FxSession
  newSessionId(): Promise<string>
  readonly sessionId: string | null
  prompt(input: FxSessionPromptInput, options?: FxPromptOptions): FxTurn
  checkpoint(): Promise<Uint8Array>
  wakeHandler(): (request: Request) => Promise<Response>
  handOff(options?: { within?: number }): Promise<void>
  close(): Promise<void>
}
```

Create each agent once per process with identical options across servers. `agent.name` defaults to `'default'`.

### `createFxAgent`

`createFxAgent(options?: FxNodeAgentOptions | FxBrowserAgentOptions): FxAgent`

Returns synchronously with no I/O; the engine and durability layer initialize on first use. Throws `TypeError` synchronously in these cases:

- `options` is not an object, or `durability` did not come from `memory()`, `local()`, `vercel()`, or `world()`.
- `name` fails `/^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$/` (1 to 64 characters).
- Any host tool omits boolean `idempotent` (the error names the tool), or `checkpoint` is not `FxBytes`.
- Node `handOffOnSigterm` is not `boolean | { within?: number }` with `within` in `0..2147483647`.
- `options` includes `persistence`, `checkpointAfterBytes`, `sessionId` (engine-only), `env` (rejected by both factories), or internal `inputsDurable` or `toolContext`.

Throws `FX_AGENT_NAME_IN_USE` when another agent in the same process uses the same `name` and store with different options (`onEvent` is ignored). Mixing omitted durability with an explicit matching factory, such as `local({ dir: FX_SESSIONS_DIR })`, defers `FX_AGENT_NAME_IN_USE` to an async rejection on first use. Read the [multi-agent setup guide](https://fx.sh/docs/lib/durability/reference.md#several-agents) when running more than one agent in a process.

Other invalid options (including passing both `observe` and `hooks`), missing backends, or unsupported model settings end the first turn with `stopReason: 'error'`.

#### `AgentOptions`

```ts
type FxEffort = 'default' | 'low' | 'medium' | 'high' | 'xhigh' | (string & {})
interface FxModelOptions { id: string; effort?: FxEffort; fast?: boolean; ultrafast?: boolean }
type FxModelChoice =
  | { model: FxModelOptions; effort?: never; fast?: never; ultrafast?: never }
  | { model?: string; /** @deprecated */ effort?: FxEffort; /** @deprecated */ fast?: boolean; /** @deprecated */ ultrafast?: boolean }
```

`FxAgentOptions` combines `FxSharedOptions<FxAgentEvent>`, `FxModelChoice`, and provider variants. `FxNodeAgentOptions` adds the Node-only options below.

| Option | Type | Default | Description |
| --- | --- | --- | --- |
| `name?` | `string` | `'default'` | Agent identity. Turns run only on agents with a matching name. |
| `model?` | `string \| FxModelOptions` | `google/gemini-4-neon` (Gateway) | Trims whitespace. Passing `''` throws `TypeError`, and `'   '` names no model. Setting `ultrafast: true` disables `fast`. See [Models](https://fx.sh/docs/lib/models.md). |
| `instructions?` | `string \| readonly string[]` | None | System context. Arrays join with blank lines. Maximum `64 KiB` UTF-8. |
| `tools?` | `FxAgentTools` | None | Array or keyed map of [host](#hosttool) and [provider](#providertool) tools. Host tools require `idempotent`. |
| `durability?` | `Durability` | `vercel()` when `VERCEL` is set, `local({ dir })` in Node, `memory()` in browsers | See [`local()`](#local) for the default Node directory. |
| `checkpoint?` | `FxBytes` | Empty | Initial history for new sessions. |
| `apiKey?` | `string` | Node: `AI_GATEWAY_API_KEY`, `gatewayKey()`, `VERCEL_OIDC_TOKEN`; browser: None | AI Gateway credential. |
| `provider?` | `'gateway' \| 'google' \| 'codex' \| 'grok' \| FxCustomProviderDefinition` | `'gateway'` | Non-Gateway providers require a provider model. See [Providers](https://fx.sh/docs/lib/providers.md). |
| `googlePlan?` | `boolean` | `false` | With `provider: 'google'`, selects the [Google AI Ultra plan](https://fx.sh/docs/lib/providers.md#google-gemini). `credentials` must return only `{ accessToken }` (`apiKey` and `refreshToken` are forbidden). Your host owns OAuth and renewal; libfx never reads saved CLI logins or falls back to an API key. |
| `credentials?` | `(req) => MaybePromise<FxProviderCredentials \| FxApiKeyCredentials \| FxGooglePlanCredentials>` | None | Receives `req: { provider: string; sessionId?: string }`. Required for `'google'`, `'codex'`, and `'grok'`. |
| `onCredentials?` | `(creds, info) => MaybePromise<void>` | None | Saves refreshed credentials for `'codex'` and `'grok'`. |
| `refreshLock?` | `(info, refresh) => Promise<unknown>` | None | Locks an account during refresh and calls `credentials()` again inside the lock for `'codex'` and `'grok'`. |
| `fetch?` | `FxFetch` | `globalThis.fetch` | Custom HTTP fetch. Preserve `signal` and `redirect: 'manual'`. |
| `modelCatalog?` | `readonly FxModelCatalogEntry[] \| { readonly data: readonly FxModelCatalogEntry[] }` | Fetched | Preloaded Gateway catalog. Skips `/coding-agent/v1/models`. |
| `resizeImage?` | `(img: { bytes: Uint8Array; mimeType: string }) => MaybePromise<FxResizedImage>` | Unchanged | Runs on prompt images only, skipping tool images and `sourceRef`-only blocks. `FxResizedImage` is `{ bytes: FxBytes; mimeType: string }`. |
| `gatewayChatUrl?` | `string` | Canonical Gateway URL | Test-only endpoint override. See [Advanced testing](#advanced-testing). |
| `onEvent?` | `(event: FxAgentEvent) => void` | None | Runtime [diagnostics](#diagnosticevent), separate from turn output. |
| `observe?` | `FxObserve` | Disabled | [Instrumentation](#instrumentation) on native and WebAssembly. |
| `hooks?` | `FxObserve` | Disabled | Deprecated alias of `observe`. Passing both ends the first turn with `stopReason: 'error'` (`TypeError`). |
| `wasm?` | `FxNodeWasmSource \| FxWasmSource` | Packaged `fx-core.wasm` | Custom WebAssembly asset (`FxNodeWasmSource` in Node, `FxWasmSource` in browsers). |
| `backend?` | `FxBackendChoice` | `'auto'` | Node only. Accepts `'auto'`, `'native'`, or `'wasm'`. `'native'` never falls back; `'wasm'` requires JSPI. |
| `nativeAddon?` | `string \| URL \| false \| object` | Platform addon | Node only. Custom native addon object, path, URL, or `false`. |
| `handOffOnSigterm?` | `boolean \| { within?: number }` | `true` (`250` ms) | Node `createFxAgent()` only. `{ within }` accepts `0..2147483647` ms; `false` disables automatic hand-off. |

### `agent.session`

`agent.session(id?: string, options?: FxSessionOptions): FxSession`

Opens `id` or starts a new session with no I/O. Throws `TypeError` for a non-string `id` (including `null`), non-JSON `context`, or invalid `model` or `instructions`. Options are copied when called, so later mutations have no effect, and they apply to turns started through this handle.

| Option | Type | Default | Description |
| --- | --- | --- | --- |
| `model?` | `string \| FxModelOptions` | Agent `model` | Replaces the agent's entire model choice for this handle. |
| `instructions?` | `string \| readonly string[]` | Agent `instructions` | Replaces the agent's instructions for this handle. |
| `context?` | `JsonValue` | None | Stored with each prompt and steer and passed to tools. `null` becomes `undefined` in `FxToolContext`. |

Session IDs use `wrun_` followed by 10 to 64 alphanumeric characters on `local()`, `vercel()`, and `world()`, and 1 to 128 characters matching `[A-Za-z0-9._-]` on `memory()`. Anyone holding an ID can access the session, so authorize callers before calling `agent.session()`.

### `agent.newSessionId`

`agent.newSessionId(): Promise<string>`

Returns a durability-valid ID for an empty session.

### `agent.prompt`

`agent.prompt(input: FxSessionPromptInput, options?: FxPromptOptions): FxTurn`

Prompts the agent's default session. Its ID appears on `agent.sessionId` once known.

### `agent.checkpoint`

`agent.checkpoint(): Promise<Uint8Array>`

Exports the history of the default session used by `agent.prompt()`. Uses the same behavior as [`session.checkpoint()`](#sessioncheckpoint).

### `agent.wakeHandler`

`agent.wakeHandler(): (request: Request) => Promise<Response>`

Returns an HTTP queue-delivery handler for route exports such as `export const POST = agent.wakeHandler()`. Each request routes to its owning agent in this process, even if that is a different agent instance. Returns HTTP `404` on `memory()`. See [Durability on Vercel](https://fx.sh/docs/lib/durability/reference.md#on-vercel).

### `wakeHandler`

`wakeHandler(): (request: Request) => Promise<Response>`

Node only. Returns a shared handler for every durable agent in the process; import the module that creates your agents from the route handler. Returns HTTP `503` when no route-receiving agent is registered. The [shared-route durability example](https://fx.sh/docs/lib/durability/reference.md#several-agents) shows how to wire multiple agents through one endpoint.

### `agent.handOff`

`agent.handOff(options?: { within?: number }): Promise<void>`

Stops active turns at their next safe point (before a model request after the first), routes new work elsewhere, and resolves once sessions are released. The next worker resumes silently. Because `local()` uses an in-process queue, resumption on `local()` runs on the next `prompt()` or `resume()`.

Passing `within` (`0..2147483647` ms, otherwise `TypeError`) forces a cutoff and emits `session.handoff`. When called multiple times, the earliest cutoff wins.

With the default `handOffOnSigterm: true`, Node runs `agent.handOff({ within: 250 })` on `SIGTERM` and re-raises `SIGTERM`, so user listeners run twice. For a single-run listener, set `handOffOnSigterm: false`, await `handOff()`, and exit. Containers with longer shutdown grace periods can pass `{ within: 25_000 }`.

### `agent.close`

`agent.close(): Promise<void>`

Waits for this process's active turns, then releases their sessions. Afterward, the agent and its sessions refuse new calls with `'fx agent is closed'` (contains `'agent is closed'`).

Handlers created by `agent.wakeHandler()` reject the same way, even if another agent has reopened the session. The top-level `wakeHandler()` unregisters the closed agent and routes deliveries to remaining agents, or returns HTTP `503`.

Calling `handOff()` and repeated `close()` calls resolve. `agent.close()` does not close caller-owned MCP clients or `World` instances.

## Session

```ts
interface FxSession {
  readonly id: string | null
  prompt(input: FxSessionPromptInput, options?: FxPromptOptions): FxTurn
  resume(): FxResumeTurn
  stream(cursor?: number): ReadableStream<Uint8Array>
  steer(input: FxSessionPromptInput, options?: FxSteerOptions): Promise<FxSteered>
  cancel(): Promise<void>
  checkpoint(): Promise<Uint8Array>
}
```

`session.id` is `null` until first use. Every method works from any process running the agent.

### `session.prompt`

`session.prompt(input: FxSessionPromptInput, options?: FxPromptOptions): FxTurn`

Queues `input` and returns an `FxTurn` immediately (one active turn at a time; later prompts wait). Throws `RangeError` (`code: 'FX_INPUT_TOO_LARGE'`) and stores nothing if `input` plus session `context` and settings exceeds 8 MiB of JSON.

#### `PromptInput` and `PromptOptions`

```ts
interface FxTextBlock { type: 'text'; text: string }
type FxResourceBlock = { type: 'resource'; resource: { uri: string; text?: string } } | { type: 'resource'; uri: string; text?: string }
type FxSessionImageBlock = { type: 'image'; data: string; mimeType: string; sourceRef?: string } | { type: 'image'; data?: undefined; mimeType: string; sourceRef: string }
type FxSessionPromptInput = string | readonly (FxTextBlock | FxSessionImageBlock | FxResourceBlock)[]
interface FxPromptOptions { messageId?: string; signal?: AbortSignal }
```

Session prompts store as JSON, so image `data` must be base64. The runtime accepts PNG, JPEG, GIF, and WebP, though `mimeType` is typed as `string`. `sourceRef` and resource `uri` are identifiers only; libfx does not fetch them or read files. Every prompt needs text or an image because resource-only input counts as empty. See [Images](https://fx.sh/docs/lib/images.md).

| Option | Type | Default | Description |
| --- | --- | --- | --- |
| `messageId?` | `string` | Generated | 1 to 128 characters matching `[A-Za-z0-9._-]`. Retrying a prompt's ID follows that turn (`repeated: true` appears on `result` and `readable`'s `turn_end` once started, and is omitted while queued). Reusing a steer's ID writes nothing and rejects `accepted` and `result` with `TypeError` (`code: 'FX_MESSAGE_ID_IN_USE'`). |
| `signal?` | `AbortSignal` | None | Cancels this prompt's turn (running or queued) when aborted. Never affects later turns. |

### `session.resume`

`session.resume(): FxResumeTurn`

Continues a turn left open by a stopped process, returning a view with `messageId: string | null` and `result: Promise<FxTurnResult | FxIdleResult>`. When the session is idle, `result` resolves to `{ stopReason: 'idle', usage: FxUsage }` with no `messageId`, and `accepted` holds the resume request ID (`res_...`).

```ts
import { createFxAgent, memory } from 'libfx'

const agent = createFxAgent({ durability: memory() })
const out = await agent.session('s-idle').resume().result
if (out.stopReason !== 'idle') console.log(out.messageId, out.stopReason)
```

After 3 engine crashes, the turn stops with `stopReason: 'error'` and `error.code: 'crash_loop'`, making no further model or tool calls. Yields, hand-offs, and deadline cut-offs do not count as crashes; abrupt exits such as an unhandled `SIGTERM` do.

### `session.stream`

`session.stream(cursor?: number): ReadableStream<Uint8Array>`

Returns an NDJSON stream of [`FxStreamLine`](#streamline) objects after the 1-based `cursor` (default `0`). The stream stays open for new lines written from any server.

### `session.steer`

`session.steer(input: FxSessionPromptInput, options?: FxSteerOptions): Promise<FxSteered>`

`FxSteerOptions` is `{ messageId?: string }` and `FxSteered` is `{ messageId: string }`. Text steering cuts a streaming reply short and continues the turn, waiting for any running tool call to finish first.

Image and resource steers cannot join an active turn; the running turn ends at its next safe point and the steer runs next. If the session is idle, the steer starts a new turn.

Steering supplies guidance only ("stop it" does not cancel a turn; call [`session.cancel()`](#sessioncancel)). The promise resolves to `{ messageId }` once stored. Reusing a steer's ID is a no-op, while reusing a prompt's ID rejects with `FX_MESSAGE_ID_IN_USE`. Shares the 8 MiB `FX_INPUT_TOO_LARGE` limit. See [Steering](https://fx.sh/docs/lib/steering.md).

### `session.cancel`

`session.cancel(): Promise<void>`

Cancels only the currently running turn (`stopReason: 'cancelled'`). Queued prompts still run once; abort a prompt's `signal` to cancel that prompt specifically. Finished tools cannot be undone. Cancellation is recorded in the log so a later worker also ends the turn as cancelled.

### `session.checkpoint`

`session.checkpoint(): Promise<Uint8Array>`

Reads session history as opaque bytes without mutating the session. Pass the bytes to `createFxAgent()` or `createFxEngine()`.

## Turn

```ts
type FxSessionTurnEvent = FxTurnEvent & { epoch?: number }
interface FxAccepted { messageId: string; sessionId: string }
interface FxTurnView<Result> extends AsyncIterable<FxSessionTurnEvent> {
  readonly accepted: Promise<FxAccepted>
  readonly result: Promise<Result>
  readonly readable: ReadableStream<Uint8Array>
}
interface FxTurn extends FxTurnView<FxTurnResult> { readonly messageId: string }
interface FxResumeTurn extends FxTurnView<FxTurnResult | FxIdleResult> { readonly messageId: string | null }
```

Dropping a view cancels nothing. Reading begins only when you consume the async iterator, `readable` (NDJSON `FxStreamLine`), or `result`.

If `signal` aborts before sending, nothing is stored, `accepted` still resolves with IDs, and `result` resolves with `stopReason: 'cancelled'`.

### `TurnEvent`

```ts
type FxTurnEvent =
  | { type: 'text_delta'; delta: string }
  | { type: 'reasoning_delta'; delta: string }
  | { type: 'user_message'; text: string; id?: string }
  | { type: 'tool_start'; id: string; name: string; input?: JsonValue; inputTruncated?: undefined; inputPreview?: undefined }
  | { type: 'tool_start'; id: string; name: string; input?: undefined; inputTruncated: true; inputPreview: string }
  | { type: 'tool_end'; id: string; name: string; content?: string; isError: boolean }
```

`text_delta` and `reasoning_delta` carry assistant and provider-supplied reasoning chunks. `user_message` reports steering inserted into the turn, with `id` identifying the steer.

`tool_start` and `tool_end` match by `id`. Tool JSON input over 64 KiB arrives as `inputPreview` with `inputTruncated: true`, while the tool itself receives the full arguments. Durable iterators yield `FxSessionTurnEvent`, which adds the writing worker's lease epoch as `epoch?: number`.

### `TurnResult` and `Usage`

```ts
type FxStopReason = 'end_turn' | 'max_output_tokens' | 'max_model_turns' | 'refused' | 'cancelled' | 'yielded'
interface FxUsage { inputTokens?: number; outputTokens?: number; cacheReadTokens?: number; cacheWriteTokens?: number; reasoningTokens?: number }
interface FxTurnResult { messageId: string; stopReason: Exclude<FxStopReason, 'yielded'> | 'error' | 'unknown'; usage?: FxUsage; error?: FxErrorSummary; epoch?: number; repeated?: true }
interface FxIdleResult { stopReason: 'idle'; usage: FxUsage }
```

| Stop reason | Meaning |
| --- | --- |
| `'end_turn'` | Turn completed normally. |
| `'max_output_tokens'` | Reached the output token limit. |
| `'max_model_turns'` | Reached the model step limit (reported as `'refused'` in libfx `<= 0.0.18`). |
| `'refused'` | Provider refused the request. |
| `'cancelled'` | Turn was cancelled by `cancel()` or an aborted `signal`. |
| `'error'` | Turn failed; inspect `error` (`code: 'crash_loop'` after 3 crashes). |
| `'unknown'` | Worker stopped before writing the turn end record. |
| `'idle'` | Returned only in `FxIdleResult` when `session.resume()` finds no open turn. Omits `messageId`. |

`FxUsage` omits unreported counts and never fills them with zero. `usage` is absent on failures read from the session log. `epoch` is the writing worker's lease epoch.

### `StreamLine`

```ts
type FxStreamLine = (
  | (FxTurnEvent & { messageId: string })
  | { type: 'turn_start'; messageId: string; sessionId: string; input?: string }
  | { type: 'turn_resume'; messageId: string; sessionId: string }
  | { type: 'turn_yield'; messageId: string }
  | { type: 'turn_end'; messageId: string; stopReason: Exclude<FxStopReason, 'yielded'> | 'error' | 'unknown'; usage?: FxUsage; error?: FxErrorSummary; repeated?: true }
  | { type: 'idle'; requestId: string }
) & { epoch?: number; cursor?: number }
```

One JSON object per line of `session.stream()` and `turn.readable`. `turn_resume` marks continuation; `turn_yield` marks a deadline pause. Every `session.stream()` line has `cursor` (`turn.readable` omits it on `turn_end` for an already-ended turn). Readers hide lines with lower `epoch` than an earlier line.

## Durability

Pass a `Durability` value to `createFxAgent({ durability })`. See [Durability](https://fx.sh/docs/lib/durability.md). The factories themselves validate timing options synchronously and throw `TypeError` before you reach `createFxAgent()`: `reserveMs` and `maxDurationMs` must be non-negative safe integers, `maxDurationMs` and `pollMs` must be `<= 2147483647`, `pollMs` must be `>= 1`, and `leaseMs` must be in `1000..2147483647`.

### `memory`

`memory(options?: MemoryOptions): Durability`

In-process durability only (`MemoryOptions` is `{ maxDurationMs?: number; reserveMs?: number }`). `maxDurationMs` (default unlimited) simulates a per-delivery timeout, and `reserveMs` (default `30000`) stops that many milliseconds before the deadline.

### `local`

`local(options?: LocalOptions): Durability`

Imported from `libfx/durable-local` (`LocalOptions` is `{ dir?: string; maxDurationMs?: number; reserveMs?: number }`). Stores sessions on disk using the bundled Workflow local World, checks PID and host liveness so dead processes' sessions free immediately, and sets `pollMs: 250` (overriding `world()`'s default of `1000`).

When you call `local()` without `dir`, `@workflow/world-local` defaults to `process.env.WORKFLOW_LOCAL_DATA_DIR || '.workflow-data'` in `cwd`. When you omit `durability` in Node `createFxAgent()` outside Vercel, libfx calls `local({ dir })` with `process.env.FX_SESSIONS_DIR || resolve(tmpdir(), 'libfx', 'sessions')`.

### `vercel`

`vercel(options?: VercelOptions): Durability`

Imported from `libfx/durable-vercel` (`VercelOptions` is `{ reserveMs?: number; leaseMs?: number }`). Uses Vercel's World (store and Queues). With `leaseMs` omitted, Vercel Queues holds the lease with no log renewals; a dead function's session frees when its message redelivers, and `prompt()` runs inline when idle. `reserveMs` defaults to `30000`. Setting `leaseMs` (`1000..2147483647`) renews a log lease every third of `leaseMs` and routes every prompt through the queue.

### `world`

`world(source: WorldSource, options?: WorldOptions): Durability`

Imported from `libfx/durable-world`, where `WorldSource` is `World | (() => MaybePromise<World>)` and `WorldLease` is `Readonly<Record<string, unknown>>`. Adapts a Workflow-compatible `World` with `events`, `streams`, `queue`, and `createQueueHandler` (and optional `registerHandler`, `getRuntimeDeadline`, `getDeploymentId`, `createRunId`, `start`, `close`, and `specVersion`). Factory-created `World` instances are started and closed by libfx, while passed instances remain caller-owned. `registerHandler` delivers in-process; otherwise deliveries arrive over HTTP at `agent.wakeHandler()` or `wakeHandler()`.

| Option | Type | Default | Description |
| --- | --- | --- | --- |
| `name?` | `string` | `'world'` | Label included in error messages. |
| `store?` | `string` | `name` | Queue store ID for routing and agent-name uniqueness (use one per customer). |
| `queueDurable?` | `boolean` | `false` | Retains messages across crashes until acknowledged (`prompt()` stores input first). |
| `pollMs?` | `number` | `1000` | Waiting-worker poll interval in milliseconds (`1..2147483647`). |
| `queueLeases?` | `boolean` | `false` | Exclusive delivery until exit (passes `messageId` and `attempt`). Without liveness, holds the lease until the deadline without renewal; workers with no deadline renew. |
| `runInRequest?` | `boolean` | `true` when `queueLeases` is `true` | Runs idle prompts inline with a delayed queue backstop past the deadline. |
| `waitUntil?` | `(work: Promise<void>) => void` | None | Keeps the request alive after the response settles, such as Vercel `waitUntil` or Next.js `after()`. |
| `leaseMs?` | `number` | `15000` | Lease duration in milliseconds without liveness, renewed every third (`1000..2147483647`). |
| `maxDurationMs?` | `number` | Unlimited | Stops `reserveMs` before this duration or `getRuntimeDeadline()` (`<= 2147483647`). |
| `reserveMs?` | `number` | `30000` | Milliseconds before the deadline to stop. |
| `holderInfo?` | `() => Record<string, unknown>` | None | Metadata attached to each lease for `alive()`. |
| `gatewayKey?` | `() => MaybePromise<string>` | None | Fallback Gateway key when `apiKey` and `AI_GATEWAY_API_KEY` are unset. |
| `livenessKnown?` | `boolean` | `false` | Set to `true` when providing an `alive` callback. |
| `alive?` | `(lease: WorldLease) => boolean \| null` | None | Required when `livenessKnown` is `true`. Return `true` if alive, `false` if dead (freed immediately), or `null` if unknown. |

## Providers

Provider variants: `FxGatewayProvider`, `FxGoogleProvider`, `FxGooglePlanProvider`, `FxCodexProvider`, `FxGrokProvider`, `FxCustomProvider`.

### `ProviderCredentials`

```ts
interface FxProviderCredentials { accessToken: string; refreshToken?: string; accountId?: string; expiresAt?: number } // expiresAt: epoch ms
interface FxApiKeyCredentials { apiKey: string }
interface FxGooglePlanCredentials { accessToken: string; apiKey?: never; refreshToken?: never }
```

With `refreshToken`, libfx refreshes ChatGPT/Grok tokens within 5 minutes of `expiresAt` (`refreshSkewMs = 300_000`) and once after a rejection. `accountId` and `expiresAt` default to the access token's claims.

### `CustomProvider`

Exported as `FxCustomProviderDefinition` and `FxCustomProviderModel` (OpenAI Chat Completions only; no `protocol` field):

```ts
interface FxCustomProviderDefinition {
  name: string; baseUrl: string; models?: Record<string, FxCustomProviderModel>
  modelDefaults?: FxCustomProviderModel; titleModel?: string; visionModel?: string
}
interface FxCustomProviderModel {
  contextWindow?: number; maxOutputTokens?: number; supportsToolUse?: boolean; supportsVision?: boolean
  outputLimitField?: 'max_tokens' | 'max_completion_tokens'
  request?: Record<string, unknown>; reasoningEfforts?: Record<string, Record<string, unknown>>
}
```

| Field | Rules |
| --- | --- |
| `name` | Starts with a letter, followed by `[A-Za-z0-9_-]`, maximum 64 characters. Cannot be `'gateway'`, `'google'`, `'codex'`, or `'grok'`. |
| `baseUrl` | Calls `{baseUrl}/chat/completions` over HTTPS, or over HTTP on `localhost`, `127.0.0.1`, or `[::1]`. Embedded credentials, queries, and fragments throw. |
| `models` | Up to 256 entries, each with `maxOutputTokens < contextWindow`. |
| `modelDefaults` | Fills unset fields for all models, including unlisted ones. `outputLimitField` defaults to `'max_tokens'`. |
| `request` | Merges extra request body fields and refuses fields fx writes, such as `messages`. |
| `reasoningEfforts` | Ordered effort levels mapped to body fields, such as `{ high: { reasoning_effort: 'high' } }`. Unlisted levels are omitted. |
| `titleModel`, `visionModel` | Accepted and forwarded by the JS SDK as `title_model` and `vision_model`, **but neither executes in headless `libfx`**. `createFxAgent()` and `createFxEngine()` use `.none` and `.journal` sinks (auto-titling and `/rename` never run), and `libfx` core builds with `builtin_tools = false` (no built-in `vision` tool). |

Pass `credentials` on `createFxAgent()` or `createFxEngine()` returning `{ apiKey }`, or omit it when the endpoint requires no key.

### Sign-in functions

`libfx/chatgpt` and `libfx/grok` export the same six `async` functions. Every step returns a `Promise`, so await all of them, including `startSignIn()`. Resolved values are plain data so a later request can complete sign-in.

| Function | Returns | Notes |
| --- | --- | --- |
| `startSignIn()` | `Promise<ChatgptSignIn \| GrokSignIn>` | Keep `verifier` secret on the server. |
| `finishSignIn(signIn, address, options?)` | `Promise<FxProviderCredentials>` | Accepts pasted redirect URL, query, or either wrapped in quotes/backticks. |
| `startDeviceSignIn(options?)` | `Promise<ChatgptDeviceSignIn \| GrokDeviceSignIn>` | Show `userCode` and `verificationUrl`. |
| `pollDeviceSignIn(device, options?)` | `Promise<FxProviderCredentials \| null>` | Single poll; `null` until authorized. |
| `completeDeviceSignIn(device, options?)` | `Promise<FxProviderCredentials>` | Polls every `intervalMs` until authorized or expired. |
| `refreshCredentials(credentials, options?)` | `Promise<FxProviderCredentials>` | Manual refresh (agents refresh automatically). |

`ChatgptRequestOptions` and `GrokRequestOptions` accept `{ fetch?: FxFetch; signal?: AbortSignal }`. Custom `fetch` implementations must preserve `redirect: 'manual'`.

| Type | Fields |
| --- | --- |
| `ChatgptSignIn` | `readonly { url, state, verifier }` (redirects to `localhost:1455`) |
| `GrokSignIn` | `readonly { url, state, verifier, redirectUri }` |
| `ChatgptDeviceSignIn` | `readonly { verificationUrl, userCode, deviceAuthId, intervalMs, expiresAt }` |
| `GrokDeviceSignIn` | `readonly { verificationUrl, userCode, deviceCode, intervalMs, expiresAt }` |

`ChatgptSignInErrorCode` defines 9 codes: `LIBFX_CHATGPT_SIGN_IN_INVALID_ADDRESS`, `LIBFX_CHATGPT_SIGN_IN_STATE_MISMATCH`, `LIBFX_CHATGPT_SIGN_IN_DENIED`, `LIBFX_CHATGPT_SIGN_IN_EXPIRED`, `LIBFX_CHATGPT_SIGN_IN_FAILED`, `LIBFX_CHATGPT_DEVICE_CODE_UNAVAILABLE`, `LIBFX_CHATGPT_DEVICE_CODE_EXPIRED`, `LIBFX_CHATGPT_REFRESH_FAILED`, and `LIBFX_REDIRECT_REFUSED`.

`GrokSignInErrorCode` defines 11 codes: `LIBFX_GROK_SIGN_IN_INVALID_ADDRESS`, `LIBFX_GROK_SIGN_IN_STATE_MISMATCH`, `LIBFX_GROK_SIGN_IN_DENIED`, `LIBFX_GROK_SIGN_IN_EXPIRED`, `LIBFX_GROK_SIGN_IN_FAILED`, `LIBFX_GROK_DEVICE_CODE_UNAVAILABLE`, `LIBFX_GROK_DEVICE_CODE_EXPIRED`, `LIBFX_GROK_ACCOUNT_UNAVAILABLE`, `LIBFX_GROK_ACCOUNT_CHANGED`, `LIBFX_GROK_REFRESH_FAILED`, and `LIBFX_REDIRECT_REFUSED`.

## Engine

```ts
interface FxEngine {
  readonly sessionId: string
  prompt(input: FxPromptInput, options?: FxEnginePromptOptions): FxEngineTurn
  resume(options?: FxResumeOptions): FxEngineTurn | null
  followUp(input: FxSteeringInput): FxFollowUp
  checkpoint(): Promise<Uint8Array>
  close(): Promise<void>
}
```

One in-memory conversation with no queue or session store. `engine.sessionId` is used for AI Gateway session affinity and prompt caching.

### `createFxEngine`

`createFxEngine(options: FxNodeEngineOptions | FxBrowserEngineOptions | FxWasmEngineOptions): Promise<FxEngine>`

Resolves once started and restored. Rejects on invalid options (including `TypeError` for `observe` + `hooks`), missing backend, or unsupported model settings.

#### `EngineOptions`

`FxEngineOptions` takes every [`AgentOptions`](#agentoptions) field except `name`, `durability`, and `handOffOnSigterm`. `tools` takes `FxTools` (`idempotent?: boolean`, default `false`). Non-Gateway providers require `model` at creation, and `libfx/wasm` requires `wasm: FxWasmSource`. `FxEngineStorage` makes `checkpoint` and `persistence` mutually exclusive:

| Option | Type | Default | Description |
| --- | --- | --- | --- |
| `apiKey?` | `string` | None | Required on `'gateway'`; unused on other providers. |
| `checkpoint?` | `FxBytes` | None | Checkpoint bytes to restore. Mutually exclusive with `persistence`. |
| `persistence?` | [`Persistence`](#persistence) | None | Persistence store. Mutually exclusive with `checkpoint`. |
| `checkpointAfterBytes?` | `number` | 1 MiB | Record bytes written before saving another checkpoint. Valid only with `persistence`. |
| `sessionId?` | `string \| null` | Generated | 1 to 255 characters matching `[A-Za-z0-9._-]`. Reuse the same value when restoring. |

### `engine.prompt`

```ts
type FxImageBlock =
  | { type: 'image'; data: Blob; mimeType?: string; sourceRef?: string }
  | { type: 'image'; data: string | FxBytes; mimeType: string; sourceRef?: string }
  | { type: 'image'; data?: undefined; mimeType: string; sourceRef: string }
type FxPromptBlock = FxTextBlock | FxImageBlock | FxResourceBlock
type FxPromptInput = string | readonly FxPromptBlock[]
interface FxEnginePromptOptions { signal?: AbortSignal; turnId?: string; onAmbiguous?: FxOnAmbiguous; yieldAt?: number }
```

Starts one turn immediately (one active prompt at a time). Throws on malformed input, a closed engine, or a concurrent prompt. Images accept base64 strings, raw `FxBytes` (copied before return), or `Blob` and `File` values.

| Option | Type | Default | Description |
| --- | --- | --- | --- |
| `signal?` | `AbortSignal` | None | Cancels this turn when aborted. |
| `turnId?` | `string` | None | 1 to 128 characters matching `[A-Za-z0-9._-]`. Enables idempotent retry with `persistence`; retrying the most recently ended turn (even after cancellation) returns it without rerunning tools. |
| `onAmbiguous?` | `FxOnAmbiguous` | None | Handles ambiguous in-flight tool calls on retry. |
| `yieldAt?` | `number` | None | Epoch milliseconds (requires `persistence`). Stops before the next model request once reached (`stopReason: 'yielded'`), keeping the turn open for `resume()` silently. |

### `engine.resume`

`engine.resume(options?: FxResumeOptions): FxEngineTurn | null`

`FxResumeOptions` is `{ signal?: AbortSignal; onAmbiguous?: FxOnAmbiguous; yieldAt?: number }` and `FxOnAmbiguous` is `(call: { executionId: string; name: string; input: unknown }) => 'rerun' | undefined | void`.

Continues the open turn or next held follow-up in `persistence`, or returns `null`. First replays previously streamed text as `text_delta`. `onAmbiguous` runs once per in-flight tool call: return `'rerun'` to repeat with the same `executionId`; otherwise the model is told it may have run.

After three engine crashes (each resume counts the crash it resumes from), `resume()` emits a notice, rejects the stream and `result` with `code: 'crash_loop'`, makes no model or tool calls, and returns `null` thereafter.

### `engine.followUp`

`engine.followUp(input: FxSteeringInput): FxFollowUp`

`FxSteeringInput` is `string | readonly FxTextBlock[]` and `FxFollowUp` is `Promise<FxEngineTurn> & { readonly id: string; readonly accepted: Promise<{ id: string }> }`.

Queues text as its own turn after the current turn ends, or immediately when idle. `accepted` resolves once stored. If no turn can start (due to `close()`, exit, or journal failure), both promises reject unless the follow-up is already stored in a journal.

### `engine.checkpoint`

`engine.checkpoint(): Promise<Uint8Array>`

Exports opaque versioned bytes (`<= 4 MiB`) while idle. Rejects during an active turn or after `close()`. Restore with `createFxEngine({ checkpoint })` and resupply credentials, model, instructions, and tools. See [Save and restore](https://fx.sh/docs/lib/checkpoints.md).

### `engine.close`

`engine.close(): Promise<void>`

Cancels any running turn and waits for exit. Calling `engine.close()` more than once is idempotent.

### `EngineTurn`

```ts
interface FxEngineTurnResult { stopReason: FxStopReason; usage: FxUsage }
type FxSteer = Promise<{ id: string; withdrawn?: true }> & { readonly id: string }
interface FxEngineTurn extends AsyncIterable<FxTurnEvent> {
  readonly id: string | null
  readonly result: Promise<FxEngineTurnResult>
  steer(input: FxSteeringInput, id?: string): FxSteer
  withdraw(id: string): Promise<'withdrawn' | 'already_placed'>
  yield(): Promise<void>
  cancel(options?: { reason?: 'handoff' }): void
}
```

`turn.steer`, `turn.withdraw`, `turn.yield`, and `turn.cancel` share `FxEngineTurn`. Each turn supports a single event consumer, and breaking out of iteration cancels the turn. Keep draining events even when awaiting `result`, because slow readers pause output so buffering stays bounded.

### `turn.steer`

`turn.steer(input: FxSteeringInput, id?: string): FxSteer`

Cuts a streaming reply short while keeping emitted text, then continues the turn. While a tool streams or runs, steering waits (never await `steer()` inside a tool). Limits are 64 KiB UTF-8 per steer, up to 64 queued steers, and 1 MiB total.

Exposes `readonly id` immediately. Resolves to `{ id }` once taken (and stored, when `persistence` is configured), or `{ id, withdrawn: true }` if withdrawn first. Rejects with `'the turn ended before it took the steer'` if the turn ends first.

Reusing a steer `id` in the same turn (whether open, taken, or withdrawn) rejects immediately with `'Invalid or repeated input id'`. Steers refused before acceptance, such as when the queue is full, do not consume their `id`. The next turn may reuse any `id`.

### `turn.withdraw`

`turn.withdraw(id: string): Promise<'withdrawn' | 'already_placed'>`

Cancels a queued steer before the model sees it.

### `turn.yield`

`turn.yield(): Promise<void>`

Stops at the next safe point (before a model request after the first), ending with `stopReason: 'yielded'` while keeping the turn open for `resume()`. Resolves once accepted; keep draining events and await `result`. Repeated calls return the same promise. Throws `TypeError` without `persistence`.

```ts
import { createFxEngine, createMemoryPersistence } from 'libfx'

const engine = await createFxEngine({ apiKey: process.env.AI_GATEWAY_API_KEY!, persistence: createMemoryPersistence() })
const turn = engine.prompt('Summarize the open issues.')
setTimeout(() => void turn.yield(), 10_000)
for await (const e of turn) if (e.type === 'text_delta') process.stdout.write(e.delta)
if ((await turn.result).stopReason === 'yielded') engine.resume()
```

### `turn.cancel`

`turn.cancel(options?: { reason?: 'handoff' }): void`

Non-blocking call that aborts model requests and tool `signal` instances. Passing `{ reason: 'handoff' }` stops writing so another engine can resume, and throws `TypeError` without `persistence`.

With `persistence`, `turn.cancel()` writes cancellation ahead of turn end (immediately on native; on the next poll in WebAssembly). `result` reports `'cancelled'` once stored. If the process stops before turn end, calling `resume()`, retrying `turnId`, or starting a new `prompt()` ends the turn as `'cancelled'` without rerunning tools or invoking `onAmbiguous`.

Cancelling after a yield ends the turn when possible; otherwise `result` stays `'yielded'`. libfx `<= 0.0.18` throws `FxJournalVersionError` on journals containing a cancel record.

### `Persistence`

```ts
interface JournalRecord { cursor: string; data: Uint8Array }
interface PersistenceLoadResult {
  checkpoint?: { data: FxBytes; through: string }
  journal?: Iterable<{ cursor: string; data: FxBytes }> | AsyncIterable<{ cursor: string; data: FxBytes }>
  head?: string | null
}
interface Persistence {
  load(): Promise<PersistenceLoadResult>
  append(input: { expected: string | null; idempotencyKey: string; data: Uint8Array; barrier: boolean; marks?: FxJournalMark[] }): Promise<{ cursor: string }>
  saveCheckpoint?(input: { through: string; data: Uint8Array }): Promise<void>
  marks?: boolean
}
```

Stores opaque bytes without parsing. `load()` resolves to `{}` when empty. `head` overrides the next `expected` cursor, defaulting to the last journal cursor or checkpoint `through`.

Reject `append()` with `FxFencedError` (`code: 'FX_FENCED'`) when `expected` is stale. The engine sends one `append()` call at a time. When `barrier` is `true`, wait for durability (such as before side-effecting tools or resolving `result`). When `barrier` is `false`, `append()` may resolve early as long as order is preserved and the next barrier flushes prior records.

Setting `marks: true` passes `FxJournalMark[]` (`{ start: string } | { end: true } | { yield: true } | { accepted: string } | { step: string }`; ignore unknown marks). **`FxJournalMark` is internal to `sdk/types/libfx.d.cts` and is not exported from any entry point.**

`createMemoryPersistence(): MemoryPersistence` adds `readonly records: Array<JournalRecord & { idempotencyKey: string }>` and `readonly checkpoint: { through: string; data: Uint8Array } | null`. See [Record as it runs](https://fx.sh/docs/lib/checkpoints/reference.md#record-as-it-runs).

## HostTool

```ts
interface FxHostTool<Input = any> {
  name: string; description: string; inputSchema: FxJsonSchema
  execute: (input: Input, context: FxToolContext) => unknown
  idempotent?: boolean; writes?: boolean; providerExecuted?: false
}
interface FxAgentHostTool<Input = any> extends FxHostTool<Input> { idempotent: boolean }
interface FxProviderTool { name: 'web_search'; providerExecuted: true; execute?: never }
type FxTool = FxHostTool | FxProviderTool
type FxAgentTool = FxAgentHostTool | FxProviderTool
type FxKeyedTool = (Omit<FxHostTool, 'name'> & { name?: string }) | (Omit<FxProviderTool, 'name'> & { name?: 'web_search' })
type FxAgentKeyedTool = (Omit<FxAgentHostTool, 'name'> & { name?: string }) | (Omit<FxProviderTool, 'name'> & { name?: 'web_search' })
type FxTools = readonly FxTool[] | { readonly [name: string]: FxKeyedTool }
type FxAgentTools = readonly FxAgentTool[] | { readonly [name: string]: FxAgentKeyedTool }
```

`name` must be 1 to 64 characters matching `[A-Za-z0-9_-]` and unique per agent. It is optional in keyed objects, and when provided it must match the key.

Validate inputs and authorize callers inside `execute`. Returned strings are sent as-is, `undefined` sends `'null'`, `FxToolResult` sends rich content, and other values are JSON-stringified. Thrown errors become failed tool results. The text limit is 64 KiB: oversized strings or JSON fail, while `FxToolResult.text` truncates with a note.

`idempotent` is required on `createFxAgent()` and defaults to `false` on `createFxEngine()`. Setting `idempotent: true` allows reruns after a crash and lets the tool start concurrently while saving when `!writes`. `writes` prevents overlapping calls within a single response and defaults to `!idempotent`.

### `ToolContext`

```ts
interface FxToolContext { signal: AbortSignal; executionId: string; sessionId: string; context?: JsonValue; observation?: FxToolObservation }
interface FxWaitRequest { kind: 'approval' | 'question' | 'mcp_form' | 'mcp_url'; externalId?: string | number; server?: string; prompt?: string; schemaJson?: string; questions?: { question: string; options?: { label: string; description?: string }[] }[] }
interface FxWaitResponse<T = unknown> { outcome: 'accepted' | 'denied' | 'cancelled' | 'failed' | 'timed_out'; answers?: string[]; value?: T }
interface FxToolObservation {
  wait<T>(request: FxWaitRequest, run: () => MaybePromise<FxWaitResponse<T>>): Promise<FxWaitResponse<T>>
  mcp<T>(identity: { server: string | null; tool: string; correlationId?: string }, run: (req: { correlationId: string | undefined }) => MaybePromise<T>): Promise<T>
  childObserve(): FxObserve
  /** @deprecated */ childHooks(): FxHooks
}
```

`signal` aborts on cancel; `executionId` stays identical across crash reruns; `context` is the snapshot copied by `agent.session()` (`null` becomes `undefined`). When `observe` is installed, `context.observation` exposes `wait()`, `mcp()` (used by `libfx/mcp`), and `childObserve()`. Observation does not make permission decisions: always run the host effect even when `observation` is absent.

### `ToolResult`

```ts
type FxToolImage = { type: 'image'; mimeType: string; data: string; sourceRef?: string } | { type: 'image'; mimeType: string; data?: undefined; sourceRef: string }
interface FxToolResult { type: 'libfx.tool-result'; text: string; images: readonly FxToolImage[]; isError?: boolean }
```

Up to 8 images (base64 `data` or `sourceRef`-only; no raw bytes/`Blob`, no `resizeImage`), `<= 5 MiB` base64 each, `<= 8 MiB` serialized total. Models without vision receive an omission notice.

### `ProviderTool`

`{ name: 'web_search', providerExecuted: true }`

Enables AI Gateway's provider-executed web search, the only supported provider tool. Omit `execute`. Standard `tool_start` and `tool_end` events still fire.

## TerminalRuntime

Exported as `FxTerminal`: `{ readonly interactive: Promise<void>; readonly exited: Promise<number>; write(data: string | Uint8Array): void; resize(): void; abort(): void }`.

`interactive` resolves after entering the input loop and finishing any optional `adapter.drain()`, and rejects on early exit or a drain error. `exited` resolves with the exit code (`130` on `abort()`).

`write(data)` sends text or bytes; `Ctrl+C` in string input also cancels host effects without stopping the runtime. `resize()` reads the current `adapter.cols` and `adapter.rows` (taking no arguments). `abort()` stops the runtime and unsubscribes immediately; await `exited` afterward.

### `createFxTerminal`

`createFxTerminal(options: FxNodeTerminalOptions | FxBrowserTerminalOptions | FxWasmTerminalOptions): Promise<FxTerminal>`

Starts the interactive terminal (`fx-term.wasm`; requires JSPI in Node and browsers). Await `runtime.interactive` before sending input.

#### `TerminalOptions`

`FxTerminalOptions` defines the shared terminal options. `FxNodeTerminalOptions` adds `backend` and `nativeAddon` for Node.

| Option | Type | Default | Description |
| --- | --- | --- | --- |
| `terminal` | [`FxTerminalAdapter`](#terminaladapter) | Required | Adapter providing I/O and terminal dimensions. |
| `env?` | `Readonly<Record<string, string>>` | `{}` | Environment map, such as `AI_GATEWAY_API_KEY`. |
| `args?` | `readonly string[]` | `[]` | CLI arguments, such as `['--resume', 'last']`. |
| `fetch?` | `FxFetch` | `globalThis.fetch` | Used for sign-in, model, and usage calls. Preserve `redirect: 'manual'`. |
| `onEvent?` | `(event: FxTerminalEvent) => void` | None | Terminal diagnostic callback. |
| `interruptKey?` | `string` | `'\x03'` (`Ctrl+C`) | Cancels host effects in string input; pass `''` to disable. |
| `clipboard?` | `{ writeText(text: string): unknown } \| null` | `navigator.clipboard` | Pass `null` to disable copying. |
| `openUrl?` | `(url: string) => unknown` | None | Opens a URL; return `false` if not opened. |
| `wasm?` | `FxNodeWasmSource \| FxWasmSource` | Packaged `fx-term.wasm` | Required on `libfx/wasm` (`FxWasmSource`). |
| `backend?` | `FxBackendChoice` | `'auto'` | Node only. No native terminal ships; `'native'` fails without a custom addon. |
| `nativeAddon?` | `string \| URL \| false \| object` | Platform addon | Node only. Custom addon object, path, URL, or `false`. |
| `workspace?` | `FxWorkspace` | None | Terminal-only browser workspace adapter (not accepted by agents). |
| `configStore?`, `promptHistoryStore?`, `sessionStore?`, `oauthSessionStore?` | `unknown` | None | Terminal-only persistence stores (not accepted by agents). |

Store and workspace contracts may be synchronous or asynchronous (see [Terminal](https://fx.sh/docs/lib/terminal.md)): [`ConfigStore`](https://fx.sh/docs/lib/terminal.md#config-store) (`get`, `set`), [`PromptHistoryStore`](https://fx.sh/docs/lib/terminal.md#prompt-history-store) (`load`, `append`, `clear`), [`SessionStore`](https://fx.sh/docs/lib/terminal.md#session-store) (`load`, `commit`, `list`, `remove`), [`OAuthSessionStore`](https://fx.sh/docs/lib/terminal.md#device-login) (`load`, `commit`, `remove`), and [`FxWorkspace`](https://fx.sh/docs/lib/terminal.md#browser-workspace) (`info`, `permission`, `exec` returning `FxWorkspaceExecResult`, `readFile`).

### `TerminalAdapter`

```ts
interface FxTerminalAdapter {
  readonly cols: number; readonly rows: number; write(bytes: Uint8Array): void
  onData(cb: (data: string | Uint8Array) => void): (() => void) | void
  onResize(cb: () => void): (() => void) | void
  onKeyData?(cb: (data: string | Uint8Array) => void): (() => void) | void
  drain?(): unknown
}
```

Subscriptions return optional unsubscribe callbacks. Update `cols` and `rows` before firing resize; `drain()` flushes output before `interactive` resolves.

## McpAdapter

### `createMcpAdapter`

`createMcpAdapter(client: McpClient, options?: McpAdapterOptions): Promise<McpAdapter>`

Imported from `libfx/mcp`.

```ts
interface McpAdapterOptions { serverName?: string; propagateCorrelation?: boolean; prefix?: string; resources?: readonly string[]; prompts?: readonly (string | { name: string; arguments?: Record<string, string> })[] }
interface McpAdapter { tools: FxAgentHostTool[]; instructions: string; close(): Promise<void> }
```

`McpClient` (MCP SDK v1) requires `listTools(params?)` and `callTool(params, resultSchema?, options?)`, plus `readResource({ uri })` when `resources` is set and `getPrompt({ name, arguments? })` when `prompts` is set. `getServerVersion()` and `close()` are optional.

| Option | Type | Default | Description |
| --- | --- | --- | --- |
| `serverName?` | `string` | `getServerVersion()?.name ?? null` | Server label reported in observation events. |
| `propagateCorrelation?` | `boolean` | `false` | Sends an opaque UUID in `_meta['libfx/correlationId']` and emits `mcp.request` (no progress notifications). |
| `prefix?` | `string` | `''` | Prepended to tool names using `[A-Za-z0-9_-]`. Other characters become `_`, truncated to 64 characters with `_2`-style suffixes on collision. Calls keep original names. |
| `resources?` | `readonly string[]` | None | Resource URIs fetched into `instructions` at creation. |
| `prompts?` | `readonly (string \| { name: string; arguments?: Record<string, string> })[]` | None | Prompts fetched into `instructions` at creation. |

Creation fails on `> 64` tool pages, invalid or repeated cursors, duplicate tool names, or combined `instructions > 64 KiB`. Tool calls forward `{ signal }` as `callTool`'s third argument, share the 64 KiB text limit, return images via `FxToolResult`, and default to `idempotent: false`. Calling `adapter.close()` calls `client.close()` once; close the agent first.

## SkillsAdapter

### `createSkillsAdapter`

`createSkillsAdapter(records: readonly SkillRecord[]): SkillsAdapter`

Imported from `libfx/skills` (and re-exported by `libfx/skills/node`).

```ts
interface SkillResource { uri: string; text: string }
interface SkillRecord { name: string; instructions: string; description?: string; resources?: readonly SkillResource[]; tools?: readonly FxAgentTool[] }
interface SkillsAdapter { instructions: string; tools: FxAgentTool[] }
```

Combines up to 64 records with no file or network reads. Throws on invalid records, duplicate names, or combined `instructions > 64 KiB`. Spread the result into `createFxAgent({ ...skills })`.

### `loadSkillFile`

`loadSkillFile(path: string, options?: LoadSkillFileOptions): Promise<LoadedSkill>`

Imported from `libfx/skills/node` (Node and Bun). `LoadSkillFileOptions` accepts `{ readFile?: (path: string, encoding: 'utf8') => MaybePromise<string>; resources?: readonly SkillResource[]; tools?: readonly FxAgentTool[] }`. `LoadedSkill` extends `SkillRecord` with required `description`, `resources`, and `tools`.

Reads one UTF-8 file with no directory scan and parses flat, single-line `name: value` and `description: value` frontmatter (not full YAML). Defaults `name` to the filename without `.md` (such as `SKILL`) and `description` to `''`. Rejects on I/O errors or unterminated frontmatter.

## Helpers

### `listModels`

`listModels(options: FxListModelsOptions): Promise<string[]>`

Accepts `{ apiKey: string; fetch?: FxFetch }`. Returns sorted, unique AI Gateway chat model IDs (language models, routers such as `vercel/auto`, and virtual models `vmc/<name>`) from one request without starting an engine. Rejects on invalid options, HTTP errors, redirects (`LIBFX_REDIRECT_REFUSED`), malformed data, or catalogs exceeding `4 MiB` or `10,000` entries.

### `getBackendInfo`

`getBackendInfo(options?: FxBackendInfoOptions): Promise<FxBackendInfo>`

Node only (`libfx` and `libfx/node`). Accepts `{ surface?: 'agent' | 'terminal'; backend?: FxBackendChoice; nativeAddon?: string | URL | false | object; wasm?: FxNodeWasmSource }`, defaulting to `surface: 'agent'` and `backend: 'auto'`.

Stops at the first available backend; expected load failures resolve with `available: false` and never reject. Rejects with `TypeError` on unknown options. Loads the native addon or compiles WebAssembly (remote WebAssembly URLs may fetch) without starting an engine or checking credentials.

#### `BackendInfo`

`FxBackendInfo` is `{ surface: 'agent' | 'terminal'; backend: 'native' | 'wasm-jspi' | 'unavailable'; attempts: FxBackendAttempt[] }`. Each `FxBackendAttempt` is `{ backend: 'native' | 'wasm-jspi'; available: true; reason: null }` or `{ backend: 'native' | 'wasm-jspi'; available: false; reason: FxBackendReason }`, where `FxBackendReason` is `{ code: FxBackendReasonCode; message: string; causeCode?: string | number }`.

| Code | Meaning |
| --- | --- |
| `LIBFX_UNSUPPORTED_PLATFORM` | No native addon exists for the current OS and architecture. |
| `LIBFX_NATIVE_ARTIFACT_MISSING` | Addon package or file is missing; the error message names the package. |
| `LIBFX_NATIVE_LOAD_FAILED` | Node failed to load the native addon. |
| `LIBFX_NATIVE_API_MISMATCH` | Native addon exposes an incompatible API revision. |
| `LIBFX_NATIVE_SURFACE_MISSING` | Native addon lacks the requested `agent` or `terminal` surface. |
| `LIBFX_NATIVE_DISABLED` | Caller passed `nativeAddon: false`. |
| `LIBFX_JSPI_UNAVAILABLE` | Runtime does not support JSPI. |
| `LIBFX_WASM_LOAD_FAILED` | WebAssembly module failed to load or compile. |

### `supportsJspi`

`supportsJspi(): boolean`

Checks for `WebAssembly.Suspending` and `WebAssembly.promising` without loading WebAssembly. Native Node agents do not need JSPI.

### `xtermAdapter`

`xtermAdapter(term: FxXtermLike): FxTerminalAdapter`

Wraps an xterm.js-compatible terminal (matching the structural `FxXtermLike` interface). Forwards I/O, dimensions, and resize events; leaves `Meta+C` and `Meta+X` to xterm.js during a selection; and sends plain left clicks (no drag) when mouse tracking is off. The caller still opens and disposes of the terminal.

### `encodeXtermKeyEvent`

`encodeXtermKeyEvent(event: FxKeyEventLike): string | null`

Encodes `Shift+Enter`, `Meta+Backspace`, `Meta+Arrow*`, and `Meta+A`, `C`, `X`, and `Z` (with or without `Shift`). Returns `null` for unhandled keys, non-`keydown` events, and `Alt` or `Ctrl` combinations.

## Instrumentation

Pass `observe` to `createFxAgent()` or `createFxEngine()` for semantic execution facts on native and WebAssembly. `hooks` is a deprecated alias (`FxHooks = FxObserve`). Your host owns export, redaction, and span mapping; libfx loads no tracing library.

Passing both `observe` and `hooks` does not throw synchronously: `createFxEngine()` rejects asynchronously with `TypeError`, while `createFxAgent()` returns an agent whose first turn ends with `stopReason: 'error'` (`TypeError: pass observe or hooks, not both; hooks is the old name of observe`).

```ts
import { createFxAgent } from 'libfx'

const agent = createFxAgent({
  observe: {
    onEvent: (event) => console.log(event.type, event.executionId),
    onError: (error) => console.error('Instrumentation callback failed', error),
  },
})
```

### `FxObserve`

```ts
interface FxObserve {
  captureContent?: boolean
  onEvent(event: FxHookEvent): void | Promise<void>
  onError?(error: unknown): void | Promise<void>
  parent?: { rootSessionId: string; sessionId: string; turnId: string; callId: string }
}
```

Setting `captureContent` (default `false`) includes bounded messages, instructions, tool arguments and results, input prompts and answers, and schemas. Redact captured data before exporting it. Budgets are 64 KiB for text, 128 collection entries, and 8 KiB per tool schema (`contentTruncated` flags omissions; JSON text may truncate, while schemas remain valid JSON or `null`). Credentials, headers, raw image bytes, and opaque provider replay state are never included.

Events are delivered in order, and returned promises are not awaited. Thrown errors and rejections route to `observe.onError` and never interrupt work, though slow synchronous callbacks still delay delivery. Delivery is best-effort with no durability or exactly-once guarantee.

Pass `context.observation.childObserve()` as a child engine's `observe` option to link parent metadata. Linking parent metadata grants no cross-engine tool authorization.

### `FxHookEvent`

Discriminated union (`type`, `data`). Envelope: `version: 1`, `timestamp` (epoch ms), `sessionId`, `rootSessionId`, `parentSessionId`, `sourceSessionId`, `workId`, optional `parentTurnId`/`parentCallId`, `turnId` (`null` on journal receipts), `executionId` (fresh per prompt/resume; `null` on journal receipts), `stepIndex` (1-based or `0`), `contentCaptured`, `contentTruncated`.

| Events | Observes |
| --- | --- |
| `turn.start`, `turn.end`, `step.start`, `step.end` | Boundaries; `turn.end.data.outcome` (`completed\|interrupted\|failed\|paused\|yielded\|cancelled\|fenced`), optional `handoff` |
| `model.start`, `model.end` | Model calls; `purpose`: `'agent' \| 'compaction' \| 'vision' \| 'title' \| 'permission_review' \| 'auxiliary'` |
| `model.admitted`, `model.output_start` | Provider admission and first output (`modelCallId`) |
| `tool.start`, `tool.end`, `tool.result` | Execution (`rerun`) and conversation acceptance (`tool.result` is not a storage receipt) |
| `permission.start`, `permission.end` | Permission evaluation, separate from prompting a human |
| `wait.start`, `wait.end` | Approvals, questions, MCP forms/URLs (`requestId`) |
| `mcp.start`, `mcp.end`, `mcp.request` | Server, tool, owning call, correlation (`'input_required'` deprecated, never emitted) |
| `delegation` | Subagent dispatch/outcome/feedback; never emitted by `createFxAgent()`/`createFxEngine()` |
| `journal.restore`, `journal.commit`, `journal.error` | Restored position, append cursor/seq range, or failure (`fenced`) |

Join tools to model calls via `model.end.data.toolCalls`. Replayed results emit no fresh tool execution; reruns set `rerun: true`. Title-model events can arrive after `turn.end` on non-headless hosts. Full payload types (`FxHookMessage`, `FxHookToolCall`) live in `sdk/types/libfx.d.cts`.

## DiagnosticEvent

`onEvent` receives `FxAgentEvent` (`FxEngineEvent | FxSessionEvent`), `FxEngineEvent`, or `FxTerminalEvent`. Every event has `type: string` and `timestamp: number` recorded with `performance.now()`. It is not a Unix epoch timestamp. Callbacks run synchronously, thrown errors are ignored, and events never contain credentials or raw headers.

| Event | Additional fields |
| --- | --- |
| `runtime.start`, `runtime.ready`, `runtime.exit` | `exit`: `code: number`; terminal adds `surface: 'terminal'` |
| `transport.start`, `transport.response` | `start`: `attempt`, `method`, `endpoint`, `model`; `response`: `attempt`, `status`, `elapsedMs`, `requestId`, `generationId`, `model`, `provider` |
| `transport.activity`, `transport.error`, `transport.retry` | `activity`: `attempt`, `chunkBytes`, `totalBytes` (`<= 1/250 ms`); `error`: `attempt`, `elapsedMs`, `error`; `retry` adds `nextAttempt` |
| `permission.request`, `permission.resolve` | `request`; `optionId` |
| `journal.open`, `journal.append`, `journal.error` | `open`: `events`, `checkpoint`, `turns`, `resumable`; `append`: `events`, `barrier`; `error`: `error: string` |
| `checkpoint.save`, `checkpoint.error` | `save`: `through`, `bytes`; `error`: `error: string`, `message: string` |
| `checkpoint.mismatch` | `sessionId`, `changed`, `saved`, `current: FxCheckpointMeta` (`libfxVersion` equals `String(fxSdkApiVersion)`, which is `'2'`, differing from npm version `'0.0.21'`) |
| `session.deadline`, `session.handoff`, `session.fenced`, `session.forwarded` | `sessionId`, `epoch` (`cutoffs` on deadline and handoff; `agent` on forwarded) |
| `session.refused` | `reason: 'unknown message' \| 'malformed message'`, optional `sessionId`, `messageId` |
| `session.error`, `ui.error` | `session.error`: `sessionId`, `error: FxErrorSummary` (includes `FX_HARNESS_STOPPED`); `ui.error`: `sessionId`, `error: string` |
| `output.backpressure`, `output.discarded` | `backpressure`: `bufferedBytes`, `bufferedEvents`; `discarded`: `reason: 'cancelled'`, `bytes` |
| `acp.send`, `acp.receive` | `message` (may include prompts, instructions, tool content, and checkpoint data) |
| `terminal.resize`, `terminal.size`, `terminal.cleanup_error` | `cols`, `rows`; `cleanup_error`: `source`, `error` |
| `clipboard.copy`, `clipboard.copy_error` | `length`; `error` |
| `config.restore`, `config.changed`, `config.restore_error`, `config.persist_error` | `configId`, `value` (`changed` adds `source`; error events report `configId` and `error`) |
| `history.restore`, `history.append`, `history.clear`, `history.restore_error`, `history.append_error`, `history.clear_error` | `workspaceRoot` (`restore` adds `count`; error events add `error`) |

## Errors

| Error class or `code` | Where and when |
| --- | --- |
| `TypeError` (timing) | Thrown synchronously in `memory()`, `local()`, `vercel()`, and `world()` for invalid `maxDurationMs`, `reserveMs`, `pollMs`, or `leaseMs` (before `createFxAgent()`). |
| `TypeError` (options, `observe` + `hooks`) | Thrown synchronously on [`createFxAgent`](#createfxagent) (including `handOffOnSigterm`), `agent.handOff`, `turn.yield`, and `turn.cancel({ reason: 'handoff' })`. Passing both `observe` and `hooks` rejects asynchronously on `createFxEngine()`, and ends the first turn with `stopReason: 'error'` on `createFxAgent()`. |
| `FX_AGENT_NAME_IN_USE` | Conflicting options for the same `name` and store (async rejection on first use when mixing omitted and explicit matching durability). |
| `FX_NO_AGENT` | Delivery matches no `name` and `store` in the process (queue retries). Top-level `wakeHandler()` returns HTTP `503` if no route-receiving agent exists. |
| `FX_INPUT_TOO_LARGE` | `RangeError`: `session.prompt` or `agent.prompt` (sync) or `session.steer` (reject) exceeds 8 MiB of JSON with `context` and settings. `prompt` also throws before queuing on an empty prompt, malformed base64, mismatched MIME type, or too many or oversized images (`resizeImage` checks run at turn time and end the turn with `stopReason: 'error'`). |
| `FX_MESSAGE_ID_IN_USE` | `TypeError`: `session.prompt` reusing a steer's `messageId` (rejects `accepted` and `result`, stores nothing) or `session.steer` reusing a prompt's `messageId`. |
| `FxFencedError` (`FX_FENCED`) | Stale `Persistence.append` `expected` cursor (check `error.code === 'FX_FENCED'` across realms). |
| `FX_JOURNAL_APPEND_FAILED` | Rejected `Persistence.append` stops the turn (`cause` holds the store error); later prompts throw it. |
| `FxJournalVersionError` (`FX_JOURNAL_VERSION`) | `createFxEngine` loading a checkpoint or journal from a newer libfx version. |
| `FX_JOURNAL_INVALID`, `FX_JOURNAL_TOO_LARGE`, `FX_JOURNAL_IMAGE_MISSING` | Corrupt or out-of-order journal; `persistence` journal or checkpoint `> 4 MiB` or `> 1,024` turns; missing or mismatched journal image. |
| Plain `Error` (`code: undefined`) | Direct `createFxEngine({ checkpoint })` with `checkpoint > 4 MiB` (`'libfx checkpoint is too large'`). |
| `FX_HARNESS_STOPPED` | Caught internally by the durable runtime and emitted via `onEvent` as `session.error.error.code` (never thrown). |
| `FX_STEER_WITHDRAWN` | Internal engine code converted by `turn.steer()` into `{ id, withdrawn: true }`. |
| `FX_SESSION_REVISION_CONFLICT`, `FX_OAUTH_SESSION_REVISION_CONFLICT` | Terminal store revision conflicts ([Terminal](https://fx.sh/docs/lib/terminal.md)). |
| `crash_loop` | Turn crashed the engine 3 times (`stopReason: 'error'` on session; rejects stream and `result` on engine). |
| `LIBFX_REDIRECT_REFUSED` | Credentialed redirect refused on `listModels()`, `libfx/chatgpt`, or `libfx/grok` (model requests end the turn with an error). |
| `LIBFX_JSPI_REQUIRED`, `LIBFX_NATIVE_UNAVAILABLE` | Node creation: no native addon and no JSPI, or `backend: 'native'` failed (distinct from `FxBackendReasonCode`). |
| `LIBFX_NATIVE_CAPABILITY_UNAVAILABLE` | Older native addon lacks explicit `ultrafast`, `googlePlan: true`, or `'google'`, `'codex'`, `'grok'`, or custom provider (`backend: 'auto'` falls back to WebAssembly). |
| `LIBFX_MODEL_UNSUPPORTED_EFFORT`, `LIBFX_MODEL_UNSUPPORTED_FAST`, `LIBFX_MODEL_UNSUPPORTED_ULTRAFAST`, `LIBFX_MODEL_METADATA_*` | Unsupported model setting (`createFxEngine` attaches `model` and `capability`). Under `backend: 'auto'`, `LIBFX_MODEL_UNSUPPORTED_FAST`, `LIBFX_MODEL_UNSUPPORTED_EFFORT`, and `LIBFX_MODEL_METADATA_*` rethrow; `LIBFX_MODEL_UNSUPPORTED_ULTRAFAST` attempts WebAssembly fallback when JSPI is available. |
| Low-level N-API codes | `LIBFX_INVALID_ARGUMENT`, `LIBFX_NATIVE_LIMIT` (64 engines per process; `auto` falls back to WebAssembly), `LIBFX_NATIVE_BACKPRESSURE`, `LIBFX_NATIVE_CLOSED`, `LIBFX_NATIVE_OOM`, `LIBFX_NATIVE_THREAD`, `LIBFX_NATIVE_IO`, `LIBFX_NAPI`. |

## Advanced testing

`gatewayChatUrl?: string` directs model requests to a local Gateway-compatible HTTP server (does not affect `listModels()`). For other servers, use a [custom provider](#customprovider).

Accepted URLs: canonical `https://ai-gateway.vercel.sh/v4/ai/language-model`, legacy `https://ai-gateway.vercel.sh/v3/ai/language-model`, or HTTP on `localhost`, `127.0.0.1`, `[::1]` with an explicit port. Embedded credentials and fragments are rejected. To proxy requests, supply `fetch` and preserve cancellation.

---

[Browse all fx documentation](https://fx.sh/llms.txt)
