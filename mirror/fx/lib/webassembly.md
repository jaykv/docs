---
title: "WebAssembly"
description: "Run a libfx agent in the browser through WebAssembly."
canonical_url: https://fx.sh/docs/lib/webassembly
markdown_url: https://fx.sh/docs/lib/webassembly.md
latest_stable: v0.0.21
---

# WebAssembly

Run the fx agent in the browser with your own interface, or use the [fx terminal](#embed-the-terminal). Both run through WebAssembly.

For a complete HTML page and server route, start with the [browser example](https://fx.sh/docs/lib/examples.md#browser-agent). On Node.js, use the [native SDK](https://fx.sh/docs/lib/node.md).

```sh
npm install libfx@0.0.21
```

## Check runtime support

The WebAssembly build needs [JavaScript Promise Integration (JSPI)](https://v8.dev/blog/jspi). Call `supportsJspi()` before you create the agent so you can show an unsupported-browser message instead of failing during startup. Node.js 24.20.0 and later enable JSPI by default. Earlier Node.js 24 releases need `--experimental-wasm-jspi`, while the native Node.js agent doesn't need JSPI.

## Run a headless agent

In a browser project with a bundler, this example asks for a key and streams a reply to the console:

```js
import { createFxAgent, supportsJspi } from 'libfx/browser'

if (!supportsJspi()) {
  throw new Error('fx requires JSPI support')
}

const agent = createFxAgent({ apiKey: window.prompt('AI Gateway API key') ?? undefined })

const turn = agent.session().prompt('Explain closures in two sentences.')
for await (const event of turn) {
  if (event.type === 'text_delta') console.log(event.delta)
}
const { stopReason, usage } = await turn.result
console.log(stopReason, usage)
```

Browsers have no environment variables, so pass `apiKey`. The key entered here goes directly to AI Gateway. Keep a shared application key on the server and proxy requests through your backend, as the browser example does.

By default, a browser agent keeps its sessions in the page's memory, and they end with the page. To keep a browser conversation, save its [checkpoint](https://fx.sh/docs/lib/checkpoints.md), or run the agent on your server and [stream it](https://fx.sh/docs/lib/prompts.md#stream-to-a-browser) to the page.

Import the factories you use from `libfx/browser`. Importing it does no work until you create an agent or a terminal, so a server-rendered client component can import it. Agent and terminal code are separate. Agents and engines load `fx-core.wasm`, terminals load `fx-term.wasm`, and the browser entry point resolves each file relative to the installed package.

Bundlers copy these files differently. Next.js copies only the files your client code uses into the build. Vite 8 copies both unless you set `build.rolldownOptions.experimental.lazyBarrel` to `true`, though a browser still downloads only the file your app uses. esbuild copies neither. If your bundler doesn't serve the file you need, copy it to a public asset directory and pass its URL as [`wasm`](https://fx.sh/docs/lib/api.md#agentoptions).

If a CDN serves the `.wasm` files, for example through Next.js's `assetPrefix`, it must send `Content-Type: application/wasm` so the browser can compile while it downloads. Otherwise libfx downloads the whole file before compiling it. When the files come from a different origin than the page, the response also needs CORS headers, such as `Access-Control-Allow-Origin`, or the browser blocks the request.

## Save conversations and add tools

Use [checkpoints](https://fx.sh/docs/lib/checkpoints.md) to save and restore a conversation. Add [JavaScript tools](https://fx.sh/docs/lib/tools.md), [MCP tools](https://fx.sh/docs/lib/mcp.md), and [skills](https://fx.sh/docs/lib/skills.md) when you create the agent.

An embedded agent doesn't inherit the CLI's shell, filesystem, or stored credentials. Its tools run in your application and have only the access you give them.

## WebAssembly runtime limits

WebAssembly can't start native processes or reach a native keychain or filesystem. Tool calls run one after another, and each agent keeps its own memory and conversations. When agents reuse the same source URL or object, the SDK compiles the module once.

## Embed the terminal

`createFxTerminal()` runs the fx terminal using `fx-term.wasm`. It handles prompts and output through a terminal interface instead of a UI you build around agent events.

Follow the [web terminal guide](https://fx.sh/docs/lib/terminal.md) to connect xterm.js, save sessions, and add login and workspace adapters.

---

[Browse all fx documentation](https://fx.sh/llms.txt)
