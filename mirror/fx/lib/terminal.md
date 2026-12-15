---
title: "Terminal"
description: "Embed the fx terminal and connect storage, login, and workspace adapters."
canonical_url: https://fx.sh/docs/lib/terminal
markdown_url: https://fx.sh/docs/lib/terminal.md
latest_stable: v0.0.20
---

<span id="terminal-embedding" />

# Terminal

[WebAssembly](https://fx.sh/docs/lib/webassembly.md#embed-the-terminal) / Terminal

[`createFxTerminal()`](https://fx.sh/docs/lib/api.md#createfxterminal) runs the fx terminal in a web page using `fx-term.wasm`. The homepage and [try page](https://fx.sh/try) connect it to [wterm](https://wterm.dev) and its Ghostty core for output and keyboard input. The example below uses the SDK's xterm.js adapter; other renderers can implement the [`TerminalAdapter`](https://fx.sh/docs/lib/api.md#terminaladapter) contract.

Install `libfx` and check the [WebAssembly runtime requirements](https://fx.sh/docs/lib/webassembly.md#check-runtime-support) before loading the terminal.

```sh
npm install libfx@0.0.20
```

## Embed the terminal

Install xterm.js for the terminal interface:

```bash
npm install @xterm/xterm
```

In a browser project with a bundler, add this container and JavaScript:

```html
<div id="terminal" style="height: 600px"></div>
```

```js
import { Terminal } from '@xterm/xterm'
import '@xterm/xterm/css/xterm.css'
import { createFxTerminal, supportsJspi, xtermAdapter } from 'libfx/browser'

const container = document.querySelector('#terminal')

if (!(container instanceof HTMLElement)) {
  throw new Error('Missing #terminal element')
}

if (!supportsJspi()) {
  throw new Error('fx requires JSPI support')
}

const terminal = new Terminal()
terminal.open(container)

const runtime = await createFxTerminal({
  terminal: xtermAdapter(terminal),
})
await runtime.interactive

runtime.exited.then((exitCode) => {
  console.log(`fx exited with code ${exitCode}`)
})
```

Await `runtime.interactive` before sending input. It rejects if fx exits before the terminal becomes interactive. Use `write()` to send input, `resize()` to make fx read the adapter's `cols` and `rows` again, and `abort()` to stop fx and release the adapter subscriptions. The runtime does the same on its own whenever the adapter's `onResize` reports a new size. The `exited` promise resolves with fx's exit code when fx stops, and with `130` after `abort()`.

When input contains the `interruptKey` option's value, Ctrl+C (`\x03`) by default, fx also cancels the network request or workspace command that is running.

`createFxTerminal()` from `libfx/browser` loads only `fx-term.wasm`, resolved relative to the installed package. If your bundler does not serve that file, copy it to a public asset location and pass its URL string as `wasm`. `wasm` also accepts a `Response`, bytes, a compiled `WebAssembly.Module`, or a promise of one of those.

## Request Ultrafast

The embedded terminal uses the same [Ultrafast controls](https://fx.sh/docs/configure-fx/models.md#ultrafast-mode) as the native shell. It is off by default and uses higher OpenAI prices through AI Gateway; check model eligibility and pricing before sending a prompt.

Add model and process overrides to the terminal options from the example above:

```js
const runtime = await createFxTerminal({
  terminal: xtermAdapter(terminal),
  env: {
    FX_PROVIDER: 'gateway',
    FX_MODEL: 'openai/gpt-6-astra',
    FX_ULTRAFAST: '1',
  },
})
await runtime.interactive
```

Use your host's authentication flow before sending prompts. Inside the terminal, `/ultrafast off` and `/ultrafast on` control subsequent turns. `FX_ULTRAFAST=0` or `args: ['--no-ultrafast']` disables the launch request. The terminal verifies priced catalog support before its first Ultrafast completion request; you do not need to open the model menu first.

For a headless agent, use [`model.ultrafast`](https://fx.sh/docs/lib/models.md#enable-ultrafast) instead of terminal `env` settings.

## Connect host adapters

Add adapters to save terminal settings and conversations, complete login, or run commands through your application. These storage and login adapters belong to the terminal API. Headless agents use creation options and checkpoints; both APIs accept `fetch`.

<span id="choose-an-adapter" />

| Option | Description |
| --- | --- |
| `configStore` | Restore accepted model and mode settings. |
| `promptHistoryStore` | Preserve terminal input history. |
| `sessionStore` | Persist conversations. |
| `openUrl` and `oauthSessionStore` | Complete browser device login. |
| `workspace` | Add completion-only `shell.run` and `AGENTS.md` reads. |
| `clipboard` | Copy text the user selects in the composer. Defaults to `navigator.clipboard`; `null` turns copying off. |
| `fetch` | Control network requests. |

Pass `onEvent` to receive the terminal's diagnostics, such as `config.persist_error` or `history.append_error` when an adapter call fails.

## Config store

Use `configStore` to restore the active model and permission mode. fx saves two ids: `model`, the model ID, and `mode`, which is `ask`, `auto`, or `full-access`:

```js
const configStore = {
  get(id) {
    return localStorage.getItem(`fx.core.config.${id}`)
  },
  set(id, value) {
    localStorage.setItem(`fx.core.config.${id}`, value)
  },
}
```

`get(id)` returns a string or `null`. fx calls `set(id, value)` only after it accepts the new value.

## Prompt history store

Use `promptHistoryStore` to preserve terminal input history across page loads:

```ts
type PromptHistoryStore = {
  load(
    workspaceRoot: string,
    limit: number,
  ): string[] | Promise<string[]>
  append(
    workspaceRoot: string,
    value: string,
    timestampMs: number,
  ):
    | void
    | 'duplicate'
    | 'record_too_large'
    | Promise<void | 'duplicate' | 'record_too_large'>
  clear(workspaceRoot: string): void | Promise<void>
}
```

`load()` returns prompts from oldest to newest. Return `duplicate` when the latest stored prompt already matches, or `record_too_large` when the app declines to store it.

## Session store

Use `sessionStore` to persist conversations. Pass `args: ['--resume', 'last']` to `createFxTerminal()` to resume the conversation with the latest `updatedAtMs` value, or `args: ['--resume', id]` to resume a specific one.

```ts
type SessionStore = {
  load(id: string):
    | { bytes: Uint8Array; revision: string }
    | null
    | Promise<{ bytes: Uint8Array; revision: string } | null>
  commit(
    id: string,
    bytes: Uint8Array,
    expectedRevision: string | undefined,
  ): { revision: string } | Promise<{ revision: string }>
  list():
    | Array<{ id: string; updatedAtMs: number }>
    | Promise<Array<{ id: string; updatedAtMs: number }>>
  remove(id: string): void | Promise<void>
}
```

Store and return `bytes` unchanged. `commit()` receives `undefined` for the first revision and must return a new revision after every write.

If `expectedRevision` is stale, throw an error whose `code` is `FX_SESSION_REVISION_CONFLICT`. The conflict prevents the stale snapshot from overwriting the current record. For agent persistence, use [checkpoints](https://fx.sh/docs/lib/checkpoints.md), not this terminal store.

## Device login

`createFxTerminal()` supports browser device login through `openUrl` and `oauthSessionStore`. The user signs in to Vercel with `/login`, and `/logout` removes the saved login. Add both options to the terminal options from the first example:

```js
const runtime = await createFxTerminal({
  terminal: xtermAdapter(terminal),
  openUrl(url) {
    const opened = window.open(url, '_blank')
    if (opened) opened.opener = null
    return opened !== null
  },
  oauthSessionStore,
})
```

Return `false` from `openUrl()` when the app cannot open the verification page. fx prints the URL and verification code in the terminal either way. Don't pass `noopener` or `noreferrer` to `window.open()` here: with either feature, it returns `null` even when it opens the page.

The OAuth store uses the following contract:

```ts
type OAuthSessionStore = {
  load():
    | { bytes: Uint8Array; revision: string }
    | null
    | Promise<{ bytes: Uint8Array; revision: string } | null>
  commit(
    bytes: Uint8Array,
    expectedRevision: string | undefined,
  ): { revision: string } | Promise<{ revision: string }>
  remove(expectedRevision: string | undefined):
    | void
    | boolean
    | 'missing'
    | Promise<void | boolean | 'missing'>
}
```

Store the OAuth bytes without inspecting or logging them. Return `false` or `missing` when there is no record to remove. Reject a stale commit or removal with `FX_OAUTH_SESSION_REVISION_CONFLICT`.

## Browser workspace

The optional `workspace` adapter lets your app run commands for the terminal and supply its `AGENTS.md` instructions. It provides `shell.run` with the schema `{ action: 'run', command }` and returns the result when the command finishes. It does not provide native shell profiles, a TTY, or handles for interacting with running commands:

```ts
type WorkspaceAdapter = {
  info: {
    version: 1
    root: string
    cwd: string
    home: string
    gitAvailable: false
    ephemeral: true
  }
  permission: 'allow-sandboxed' | 'prompt'
  exec(input: {
    command: string
    cwd: string
    signal: AbortSignal
    timeoutMs: number
    outputLimitBytes: number
  }):
    | { stdout: string; stderr: string; exitCode: number }
    | Promise<{ stdout: string; stderr: string; exitCode: number }>
  readFile?(input: {
    path: string
    signal: AbortSignal
  }):
    | string
    | ArrayBuffer
    | ArrayBufferView
    | null
    | Promise<string | ArrayBuffer | ArrayBufferView | null>
}
```

`root`, `cwd`, and `home` must be normalized absolute paths without NUL bytes. Version 1 also requires:

- `cwd` equals `root`.
- `gitAvailable` is `false`.
- `ephemeral` is `true`.
- `permission` is `allow-sandboxed` or `prompt`.

With `allow-sandboxed`, fx runs commands without asking; your adapter enforces access restrictions. With `prompt`, fx applies its permission rules and active mode before calling the adapter.

`exec()` returns `{ stdout, stderr, exitCode }`. Commands are limited to 64 KiB of UTF-8, combined output previews to 64 KiB, and execution to 30 seconds. The adapter must stop work when its `AbortSignal` is cancelled. Without a workspace adapter, the WebAssembly terminal does not expose `shell.run`.

fx calls the optional `readFile()` to load project instructions, and only for absolute `AGENTS.md` paths inside `root` or `home`, such as `AGENTS.md` in `root` and `.fx/AGENTS.md` in `home`. Return the file as a string or UTF-8 bytes, or `null` when it doesn't exist. fx copies at most 1 MiB of a file and cancels a read after 10 seconds. Without `readFile()`, fx tells the model that the host cannot read instruction files.

The [try page](https://fx.sh/try) implements this adapter with an in-memory bash environment.

## Network requests

The SDK uses `globalThis.fetch` by default. Pass a `fetch` function to `createFxTerminal()` or `createFxAgent()` when your app needs to proxy requests, add authentication, or apply its own network policy. Browser Cross-Origin Resource Sharing (CORS) and Content Security Policy (CSP) rules still apply.

---

[Browse all fx documentation](https://fx.sh/llms.txt)
