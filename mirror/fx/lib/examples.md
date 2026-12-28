---
title: "Examples"
description: "Build with libfx in Node.js, the browser, Next.js, and Nuxt."
canonical_url: https://fx.sh/docs/lib/examples
markdown_url: https://fx.sh/docs/lib/examples.md
latest_stable: v0.0.21
---

# Examples

Four small applications built with libfx. Each includes source, a live demo, and a prompt you can copy with the code and setup instructions.

The source lives in the [fx examples](https://github.com/vercel-labs/fx/tree/1790ba8e60805e815050114481c3110f260ab7d0/examples) (`v0.0.21`). The `v0.0.21` examples pin published libfx 0.0.18 and use Node.js 24. Each uses `createFxEngine()` for one conversation. Follow the dependency version included with each example. For local runs, configure the [SDK model connection](https://fx.sh/docs/lib/quick-start.md#connect-a-model) described in the setup instructions.

## Node.js readline chat

This command-line chat runs on Node.js with [libfx](https://fx.sh/docs/lib/node.md). It keeps the conversation open for follow-up questions and prints replies as they arrive. The live demo is a single-prompt web UI backed by a Node.js handler.

> Build a Node.js readline chat with libfx. Keep one agent for the conversation, stream text to stdout, and close it on exit. Use the files below as a starting point.

# Node.js readline chat

[Source](https://github.com/vercel-labs/fx/tree/1790ba8e60805e815050114481c3110f260ab7d0/examples/node-chat) · [Live demo](https://fx-demo-node-chat.vercel.app)

Use Node.js 24. Save the files at the paths shown below, including examples/shared.

Create examples/node-chat/.env.local with your server-side AI_GATEWAY_API_KEY.

```sh
cd examples/node-chat
npm install
npm run chat
```

### examples/node-chat/package.json

```json
{
  "name": "fx-demo-node-chat",
  "private": true,
  "type": "module",
  "scripts": {
    "chat": "node --env-file-if-exists=.env.local chat.mjs",
    "dev": "node --env-file-if-exists=.env.local server.mjs"
  },
  "dependencies": {
    "libfx": "0.0.18"
  },
  "engines": {
    "node": "24.x"
  }
}
```

### examples/node-chat/chat.mjs

```js
import { createInterface } from 'node:readline'
import { stdin, stdout } from 'node:process'
import { createFxEngine } from 'libfx'

const agent = await createFxEngine({
  apiKey: process.env.AI_GATEWAY_API_KEY,
  model: 'openai/gpt-4.1-nano',
})
const input = createInterface({ input: stdin, output: stdout, prompt: 'You: ' })

try {
  input.prompt()
  for await (const prompt of input) {
    if (prompt.trim() === '/exit') break
    if (!prompt.trim()) { input.prompt(); continue }
    stdout.write('Agent: ')
    const turn = agent.prompt(prompt)
    for await (const event of turn) {
      if (event.type === 'text_delta') stdout.write(event.delta)
    }
    await turn.result
    stdout.write('\n\n')
    input.prompt()
  }
} finally {
  input.close()
  await agent.close()
}
```

### examples/node-chat/handler.mjs

```js
import { createFxEngine } from 'libfx'
import { model } from '../shared/model.mjs'
import { errorResponse, gatewayFetch, readPrompt } from '../shared/gateway.mjs'

export async function POST(request) {
  try {
    const prompt = await readPrompt(request)
    const agent = await createFxEngine({ apiKey: process.env.AI_GATEWAY_API_KEY, model, fetch: gatewayFetch })
    async function* reply() {
      try {
        const turn = agent.prompt(prompt, { signal: request.signal })
        for await (const event of turn) {
          if (event.type === 'text_delta') yield event.delta
        }
        await turn.result
      } finally {
        await agent.close()
      }
    }
    return new Response(ReadableStream.from(reply()).pipeThrough(new TextEncoderStream()), {
      headers: { 'content-type': 'text/plain; charset=utf-8', 'cache-control': 'no-store' },
    })
  } catch (error) {
    return errorResponse(error)
  }
}
```

### examples/node-chat/server.mjs

```js
import { createServer } from 'node:http'
import { readFile } from 'node:fs/promises'
import { Readable } from 'node:stream'
import { pipeline } from 'node:stream/promises'
import { POST } from './handler.mjs'

const html = await readFile(new URL('./index.html', import.meta.url))
const replyReader = await readFile(new URL('../shared/read-reply.mjs', import.meta.url))
createServer(async (incoming, outgoing) => {
  if (incoming.method === 'GET' && incoming.url === '/read-reply.mjs') {
    outgoing.writeHead(200, { 'content-type': 'text/javascript; charset=utf-8' }).end(replyReader)
    return
  }
  if (incoming.method === 'GET' && incoming.url === '/') {
    outgoing.writeHead(200, { 'content-type': 'text/html; charset=utf-8' }).end(html)
    return
  }
  if (incoming.method !== 'POST' || incoming.url !== '/api/chat') {
    outgoing.writeHead(404).end('Not found')
    return
  }
  const controller = new AbortController()
  outgoing.on('close', () => controller.abort())
  try {
    const request = new Request('http://localhost/api/chat', {
      method: 'POST', headers: incoming.headers, body: Readable.toWeb(incoming),
      duplex: 'half', signal: controller.signal,
    })
    const response = await POST(request)
    outgoing.writeHead(response.status, Object.fromEntries(response.headers))
    await pipeline(Readable.fromWeb(response.body), outgoing)
  } catch {
    outgoing.destroy()
  }
}).listen(Number(process.env.PORT ?? 3000))
```

### examples/node-chat/index.html

```html
<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Node.js agent · fx examples</title>
<main>
  <h1>Node.js agent</h1>
  <p>A native libfx agent. Each request starts a new conversation.</p>
  <form>
    <label for="prompt">Prompt</label><br>
    <textarea id="prompt" name="prompt" rows="3" cols="30" required maxlength="2000">Explain closures in two sentences.</textarea><br>
    <button id="send" disabled>Send</button> <button id="stop" type="button" disabled>Stop</button>
  </form>
  <p role="status" id="status"></p>
  <label for="reply">Reply</label><br>
  <textarea id="reply" rows="12" cols="30" readonly></textarea>
  <p><a href="https://github.com/vercel-labs/fx/blob/87eea42e5e9c52e2ee40abeb6656d9f346fbbfb4/examples/README.md#run-an-example">Code and setup</a></p>
</main>
<script type="module">
  import { readReply } from '/read-reply.mjs'

  const form = document.querySelector('form')
  const send = document.querySelector('#send')
  const stop = document.querySelector('#stop')
  const reply = document.querySelector('#reply')
  const status = document.querySelector('#status')
  let request = null
  form.addEventListener('submit', async (event) => {
    event.preventDefault()
    // Aborting the fetch closes the connection, which cancels the agent's turn on the server.
    const controller = new AbortController()
    request = controller
    send.disabled = true
    stop.disabled = false
    reply.value = ''
    status.textContent = 'Replying…'
    try {
      const response = await fetch('/api/chat', {
        method: 'POST', headers: { 'content-type': 'application/json' },
        body: JSON.stringify({ prompt: new FormData(form).get('prompt') }),
        signal: controller.signal,
      })
      if (!response.ok) throw new Error(response.status === 429 ? 'Request limit reached. Try again later.' : await response.text())
      for await (const text of readReply(response)) reply.value += text
      status.textContent = 'Reply complete.'
    } catch (error) {
      status.textContent = controller.signal.aborted ? 'Stopped.' : error.message
    } finally {
      request = null
      send.disabled = false
      stop.disabled = true
    }
  })
  stop.addEventListener('click', () => request?.abort())
  send.disabled = false
</script>
</html>
```

### examples/shared/model.mjs

```js
export const model = 'openai/gpt-4.1-nano'
```

### examples/shared/gateway.mjs

```js
import { model } from './model.mjs'

function fail(status, message) {
  throw Object.assign(new Error(message), { status })
}

export async function readJson(request) {
  const reader = request.body?.getReader()
  if (!reader) fail(400, 'Send a JSON request body.')
  const chunks = []
  let size = 0
  try {
    while (true) {
      const { value, done } = await reader.read()
      if (done) break
      size += value.byteLength
      if (size > 32768) {
        await reader.cancel()
        fail(413, 'This conversation is too long. Start a new one.')
      }
      chunks.push(value)
    }
  } finally {
    reader.releaseLock()
  }
  const bytes = new Uint8Array(size)
  let offset = 0
  for (const chunk of chunks) {
    bytes.set(chunk, offset)
    offset += chunk.byteLength
  }
  try { return JSON.parse(new TextDecoder().decode(bytes)) }
  catch { fail(400, 'Send valid JSON.') }
}

export async function readPrompt(request) {
  const body = await readJson(request)
  const prompt = typeof body?.prompt === 'string' ? body.prompt.trim() : ''
  if (!prompt || prompt.length > 2000) fail(400, 'Enter a prompt of 1–2,000 characters.')
  return prompt
}

// All public examples share this transport policy; the agent code stays in each example.
export async function gatewayFetch(input, init) {
  const request = new Request(input, init)
  const url = new URL(request.url)
  const catalog = url.pathname === '/coding-agent/v1/models' && request.method === 'GET'
  const generation = url.pathname === '/v4/ai/language-model' && request.method === 'POST'
  if (url.origin !== 'https://ai-gateway.vercel.sh' || url.search || (!catalog && !generation)) {
    fail(404, 'Unknown model endpoint.')
  }
  const key = process.env.AI_GATEWAY_API_KEY
  if (!key) fail(503, 'The demo is not configured yet.')
  let body
  if (generation) {
    const input = await readJson(request)
    const prompt = input?.prompt
    if (!Array.isArray(prompt) || !prompt.length || prompt.length > 40) fail(400, 'Invalid conversation.')
    for (const message of prompt) {
      if (!message || !['system', 'user', 'assistant'].includes(message.role)) fail(400, 'Only text messages are supported.')
      if (message.role === 'system' && typeof message.content === 'string') continue
      if (!Array.isArray(message.content) || !message.content.every(
        (part) => part?.type === 'text' && typeof part.text === 'string',
      )) fail(400, 'Only text messages are supported.')
    }
    body = JSON.stringify({ prompt, maxOutputTokens: 512 })
  }
  const headers = new Headers({ authorization: `Bearer ${key}`, 'content-type': 'application/json' })
  if (generation) {
    headers.set('ai-language-model-id', model)
    headers.set('ai-language-model-streaming', 'true')
  }
  for (const name of ['ai-gateway-protocol-version', 'ai-language-model-specification-version']) {
    const value = request.headers.get(name)
    if (value) headers.set(name, value)
  }
  return fetch(new Request(url, {
    method: request.method, headers, body, redirect: 'error',
    signal: AbortSignal.any([request.signal, AbortSignal.timeout(30000)]),
  }))
}

export function errorResponse(error) {
  const status = Number.isInteger(error?.status) ? error.status : 502
  return new Response(status < 500 ? error.message : 'The demo could not respond. Try again shortly.', {
    status, headers: { 'content-type': 'text/plain; charset=utf-8', 'cache-control': 'no-store' },
  })
}
```

### examples/shared/read-reply.mjs

```js
export async function* readReply(response) {
  const reader = response.body.getReader()
  const decoder = new TextDecoder()
  let finished = false
  try {
    while (!finished) {
      const { value, done } = await reader.read()
      finished = done
      const text = decoder.decode(value, { stream: !done })
      if (text) yield text
    }
  } finally {
    if (!finished) await reader.cancel().catch(() => {})
    reader.releaseLock()
  }
}
```

For public deployment, keep the shared demo key on the server and configure an API key budget and per-IP request limits. The shared transport bounds model requests; it does not implement your application’s authentication.

## Browser agent

Run a chat in the browser with libfx and [WebAssembly](https://fx.sh/docs/lib/webassembly.md), using plain HTML with no CSS or UI framework. Use the free demo tokens or enter your own AI Gateway key to connect directly.

> Build a browser agent with libfx and WebAssembly using plain HTML without CSS. Use the free-token proxy by default. Let visitors enter an AI Gateway API key to connect directly, without sending their key to the proxy or saving it. Start a new conversation when the key changes. Use the files below as a starting point.

# Browser agent

[Source](https://github.com/vercel-labs/fx/tree/1790ba8e60805e815050114481c3110f260ab7d0/examples/browser-agent) · [Live demo](https://fx-demo-browser-agent.vercel.app)

Use Node.js 24. Save the files at the paths shown below, including examples/shared.

Enter your AI Gateway API key in the page to connect directly. No server key is needed. To run the free-token proxy locally instead, set AI_GATEWAY_API_KEY in .env.local and use npx vercel dev.

```sh
cd examples/browser-agent
npm install
npm run dev
```

### examples/browser-agent/package.json

```json
{
  "name": "fx-demo-browser-agent",
  "private": true,
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "vite build"
  },
  "dependencies": {
    "libfx": "0.0.18"
  },
  "devDependencies": {
    "vite": "8.2.4"
  },
  "engines": {
    "node": "24.x"
  }
}
```

### examples/browser-agent/index.html

```html
<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Browser agent · fx examples</title>
<main>
  <h1>Browser agent</h1>
  <p>libfx runs in this browser through WebAssembly. Reload to start a new conversation.</p>
  <label for="api-key">AI Gateway API key (optional)</label><br>
  <input id="api-key" type="password" size="30" autocomplete="off" autocapitalize="none" spellcheck="false" aria-describedby="key-help">
  <p id="key-help">Leave blank to use our proxy with some free tokens. Enter your own key to connect directly to AI Gateway using your balance. Your key is not saved. Changing it starts a new conversation.</p>
  <p><a href="https://vercel.com/docs/ai-gateway/authentication-and-byok/api-keys" target="_blank" rel="noreferrer">Get an AI Gateway API key</a></p>
  <form>
    <label for="prompt">Prompt</label><br>
    <textarea id="prompt" name="prompt" rows="3" cols="30" required maxlength="2000">Explain WebAssembly in two sentences.</textarea><br>
    <button id="send" disabled>Send</button> <button id="stop" type="button" disabled>Stop</button>
  </form>
  <p role="status" id="status"></p>
  <label for="reply">Reply</label><br>
  <textarea id="reply" rows="12" cols="30" readonly></textarea>
  <p><a href="https://github.com/vercel-labs/fx/blob/87eea42e5e9c52e2ee40abeb6656d9f346fbbfb4/examples/README.md#run-an-example">Code and setup</a></p>
</main>
<script type="module" src="/main.js"></script>
</html>
```

### examples/browser-agent/main.js

```js
import { createFxEngine, supportsJspi } from 'libfx/browser'
import { model } from '../shared/model.mjs'

const form = document.querySelector('form')
const send = document.querySelector('#send')
const stop = document.querySelector('#stop')
const reply = document.querySelector('#reply')
const status = document.querySelector('#status')
const keyInput = document.querySelector('#api-key')
let agent
let activeKey
let request

if (!supportsJspi()) {
  status.textContent = 'This browser does not support WebAssembly JSPI. Try desktop Chrome or Edge.'
  send.disabled = true
}

form.addEventListener('submit', async (event) => {
  event.preventDefault()
  const apiKey = keyInput.value.trim()
  const controller = new AbortController()
  request = controller
  send.disabled = true
  stop.disabled = false
  keyInput.disabled = true
  reply.value = ''
  status.textContent = 'Replying…'
  try {
    if (apiKey !== activeKey) {
      await agent?.close()
      agent = undefined
    }
    agent ??= await createFxEngine({
      apiKey: apiKey || 'demo', model,
      fetch(url, init) {
        if (apiKey) return fetch(url, init)
        const path = new URL(url).pathname
        return fetch(`/api/gateway?path=${encodeURIComponent(path)}`, init)
      },
    })
    activeKey = apiKey
    // Aborting the signal cancels the turn; the agent keeps the conversation.
    const turn = agent.prompt(new FormData(form).get('prompt'), { signal: controller.signal })
    for await (const event of turn) {
      if (event.type === 'text_delta') reply.value += event.delta
    }
    const { stopReason } = await turn.result
    status.textContent = stopReason === 'cancelled' ? 'Stopped.'
      : stopReason === 'refused' ? 'Request failed. See the reply for details.'
        : 'Reply complete.'
  } catch (error) {
    status.textContent = error.message === 'HostStreamFailed'
      ? 'Unable to connect to AI Gateway. Check your key and connection.'
      : error.message
  } finally {
    request = undefined
    send.disabled = false
    stop.disabled = true
    keyInput.disabled = false
  }
})

stop.addEventListener('click', () => request?.abort())
window.addEventListener('pagehide', () => { void agent?.close() })
send.disabled = !supportsJspi()
```

### examples/browser-agent/api/gateway.js

```js
import { errorResponse, gatewayFetch } from '../../shared/gateway.mjs'

export default {
  async fetch(request) {
    try {
      const path = new URL(request.url).searchParams.get('path')
      const paths = ['/coding-agent/v1/models', '/v4/ai/language-model']
      if (!paths.includes(path)) return new Response('Not found', { status: 404 })
      const upstream = await gatewayFetch(new Request(`https://ai-gateway.vercel.sh${path}`, request))
      return new Response(upstream.body, {
        status: upstream.status,
        headers: { 'content-type': upstream.headers.get('content-type') ?? 'text/plain', 'cache-control': 'no-store' },
      })
    } catch (error) {
      return errorResponse(error)
    }
  },
}
```

### examples/shared/model.mjs

```js
export const model = 'openai/gpt-4.1-nano'
```

### examples/shared/gateway.mjs

```js
import { model } from './model.mjs'

function fail(status, message) {
  throw Object.assign(new Error(message), { status })
}

export async function readJson(request) {
  const reader = request.body?.getReader()
  if (!reader) fail(400, 'Send a JSON request body.')
  const chunks = []
  let size = 0
  try {
    while (true) {
      const { value, done } = await reader.read()
      if (done) break
      size += value.byteLength
      if (size > 32768) {
        await reader.cancel()
        fail(413, 'This conversation is too long. Start a new one.')
      }
      chunks.push(value)
    }
  } finally {
    reader.releaseLock()
  }
  const bytes = new Uint8Array(size)
  let offset = 0
  for (const chunk of chunks) {
    bytes.set(chunk, offset)
    offset += chunk.byteLength
  }
  try { return JSON.parse(new TextDecoder().decode(bytes)) }
  catch { fail(400, 'Send valid JSON.') }
}

export async function readPrompt(request) {
  const body = await readJson(request)
  const prompt = typeof body?.prompt === 'string' ? body.prompt.trim() : ''
  if (!prompt || prompt.length > 2000) fail(400, 'Enter a prompt of 1–2,000 characters.')
  return prompt
}

// All public examples share this transport policy; the agent code stays in each example.
export async function gatewayFetch(input, init) {
  const request = new Request(input, init)
  const url = new URL(request.url)
  const catalog = url.pathname === '/coding-agent/v1/models' && request.method === 'GET'
  const generation = url.pathname === '/v4/ai/language-model' && request.method === 'POST'
  if (url.origin !== 'https://ai-gateway.vercel.sh' || url.search || (!catalog && !generation)) {
    fail(404, 'Unknown model endpoint.')
  }
  const key = process.env.AI_GATEWAY_API_KEY
  if (!key) fail(503, 'The demo is not configured yet.')
  let body
  if (generation) {
    const input = await readJson(request)
    const prompt = input?.prompt
    if (!Array.isArray(prompt) || !prompt.length || prompt.length > 40) fail(400, 'Invalid conversation.')
    for (const message of prompt) {
      if (!message || !['system', 'user', 'assistant'].includes(message.role)) fail(400, 'Only text messages are supported.')
      if (message.role === 'system' && typeof message.content === 'string') continue
      if (!Array.isArray(message.content) || !message.content.every(
        (part) => part?.type === 'text' && typeof part.text === 'string',
      )) fail(400, 'Only text messages are supported.')
    }
    body = JSON.stringify({ prompt, maxOutputTokens: 512 })
  }
  const headers = new Headers({ authorization: `Bearer ${key}`, 'content-type': 'application/json' })
  if (generation) {
    headers.set('ai-language-model-id', model)
    headers.set('ai-language-model-streaming', 'true')
  }
  for (const name of ['ai-gateway-protocol-version', 'ai-language-model-specification-version']) {
    const value = request.headers.get(name)
    if (value) headers.set(name, value)
  }
  return fetch(new Request(url, {
    method: request.method, headers, body, redirect: 'error',
    signal: AbortSignal.any([request.signal, AbortSignal.timeout(30000)]),
  }))
}

export function errorResponse(error) {
  const status = Number.isInteger(error?.status) ? error.status : 502
  return new Response(status < 500 ? error.message : 'The demo could not respond. Try again shortly.', {
    status, headers: { 'content-type': 'text/plain; charset=utf-8', 'cache-control': 'no-store' },
  })
}
```

For public deployment, keep the shared demo key on the server and configure an API key budget and per-IP request limits. The shared transport bounds model requests; it does not implement your application’s authentication.

## Next.js App Router

Stream replies from a server-side libfx agent inside a Next.js App Router app. Send a prompt through the React form and read the response.

> Build a Next.js App Router app with a plain prompt form and a libfx agent in a server route. Stream the reply to the form and close the agent after each request. Use the files below as a starting point.

# Next.js App Router

[Source](https://github.com/vercel-labs/fx/tree/1790ba8e60805e815050114481c3110f260ab7d0/examples/nextjs-agent) · [Live demo](https://fx-demo-nextjs-agent.vercel.app)

Use Node.js 24. Save the files at the paths shown below, including examples/shared.

Create examples/nextjs-agent/.env.local with your server-side AI_GATEWAY_API_KEY.

```sh
cd examples/nextjs-agent
npm install
npm run dev
```

### examples/nextjs-agent/package.json

```json
{
  "name": "fx-demo-nextjs-agent",
  "private": true,
  "type": "module",
  "scripts": {
    "dev": "next dev",
    "build": "next build",
    "start": "next start"
  },
  "dependencies": {
    "libfx": "0.0.18",
    "next": "16.4.6",
    "react": "19.2.4",
    "react-dom": "19.2.4"
  },
  "engines": {
    "node": "24.x"
  }
}
```

### examples/nextjs-agent/next.config.mjs

```js
import { fileURLToPath } from 'node:url'

const examplesRoot = fileURLToPath(new URL('..', import.meta.url))
export default {
  turbopack: { root: examplesRoot },
  outputFileTracingRoot: examplesRoot,
}
```

### examples/nextjs-agent/app/layout.js

```js
export const metadata = { title: 'Next.js agent · fx examples' }

export default function Layout({ children }) {
  return <html lang="en"><body>{children}</body></html>
}
```

### examples/nextjs-agent/app/page.js

```js
'use client'

import { useEffect, useRef, useState } from 'react'
import { readReply } from '../../shared/read-reply.mjs'

export default function Page() {
  const [reply, setReply] = useState('')
  const [status, setStatus] = useState('')
  const [busy, setBusy] = useState(false)
  const [ready, setReady] = useState(false)
  const request = useRef(null)
  useEffect(() => setReady(true), [])

  async function send(event) {
    event.preventDefault()
    const prompt = new FormData(event.currentTarget).get('prompt')
    // Aborting the fetch ends the route's request.signal, which cancels the agent's turn.
    const controller = new AbortController()
    request.current = controller
    setBusy(true)
    setReply('')
    setStatus('Replying…')
    try {
      const response = await fetch('/api/chat', {
        method: 'POST', headers: { 'content-type': 'application/json' },
        body: JSON.stringify({ prompt }),
        signal: controller.signal,
      })
      if (!response.ok) throw new Error(response.status === 429 ? 'Request limit reached. Try again later.' : await response.text())
      for await (const text of readReply(response)) setReply((previous) => previous + text)
      setStatus('Reply complete.')
    } catch (error) {
      setStatus(controller.signal.aborted ? 'Stopped.' : error.message)
    } finally {
      request.current = null
      setBusy(false)
    }
  }

  return <main>
    <h1>Next.js agent</h1>
    <p>A native libfx agent in an App Router route. Each request starts a new conversation.</p>
    <form onSubmit={send}>
      <label htmlFor="prompt">Prompt</label><br />
      <textarea id="prompt" name="prompt" rows={3} cols={30} required maxLength={2000} defaultValue="Explain server components in two sentences." /><br />
      <button disabled={!ready || busy}>Send</button>{' '}
      <button type="button" disabled={!busy} onClick={() => request.current?.abort()}>Stop</button>
    </form>
    <p role="status">{status}</p>
    <label htmlFor="reply">Reply</label><br />
    <textarea id="reply" rows={12} cols={30} readOnly value={reply} />
    <p><a href="https://github.com/vercel-labs/fx/blob/87eea42e5e9c52e2ee40abeb6656d9f346fbbfb4/examples/README.md#run-an-example">Code and setup</a></p>
  </main>
}
```

### examples/nextjs-agent/app/api/chat/route.js

```js
import { createFxEngine } from 'libfx'
import { model } from '../../../../shared/model.mjs'
import { errorResponse, gatewayFetch, readPrompt } from '../../../../shared/gateway.mjs'

export async function POST(request) {
  try {
    const prompt = await readPrompt(request)
    const agent = await createFxEngine({ apiKey: process.env.AI_GATEWAY_API_KEY, model, fetch: gatewayFetch })
    async function* reply() {
      try {
        const turn = agent.prompt(prompt, { signal: request.signal })
        for await (const event of turn) {
          if (event.type === 'text_delta') yield event.delta
        }
        await turn.result
      } finally {
        await agent.close()
      }
    }
    return new Response(ReadableStream.from(reply()).pipeThrough(new TextEncoderStream()), {
      headers: { 'content-type': 'text/plain; charset=utf-8', 'cache-control': 'no-store' },
    })
  } catch (error) {
    return errorResponse(error)
  }
}
```

### examples/shared/model.mjs

```js
export const model = 'openai/gpt-4.1-nano'
```

### examples/shared/gateway.mjs

```js
import { model } from './model.mjs'

function fail(status, message) {
  throw Object.assign(new Error(message), { status })
}

export async function readJson(request) {
  const reader = request.body?.getReader()
  if (!reader) fail(400, 'Send a JSON request body.')
  const chunks = []
  let size = 0
  try {
    while (true) {
      const { value, done } = await reader.read()
      if (done) break
      size += value.byteLength
      if (size > 32768) {
        await reader.cancel()
        fail(413, 'This conversation is too long. Start a new one.')
      }
      chunks.push(value)
    }
  } finally {
    reader.releaseLock()
  }
  const bytes = new Uint8Array(size)
  let offset = 0
  for (const chunk of chunks) {
    bytes.set(chunk, offset)
    offset += chunk.byteLength
  }
  try { return JSON.parse(new TextDecoder().decode(bytes)) }
  catch { fail(400, 'Send valid JSON.') }
}

export async function readPrompt(request) {
  const body = await readJson(request)
  const prompt = typeof body?.prompt === 'string' ? body.prompt.trim() : ''
  if (!prompt || prompt.length > 2000) fail(400, 'Enter a prompt of 1–2,000 characters.')
  return prompt
}

// All public examples share this transport policy; the agent code stays in each example.
export async function gatewayFetch(input, init) {
  const request = new Request(input, init)
  const url = new URL(request.url)
  const catalog = url.pathname === '/coding-agent/v1/models' && request.method === 'GET'
  const generation = url.pathname === '/v4/ai/language-model' && request.method === 'POST'
  if (url.origin !== 'https://ai-gateway.vercel.sh' || url.search || (!catalog && !generation)) {
    fail(404, 'Unknown model endpoint.')
  }
  const key = process.env.AI_GATEWAY_API_KEY
  if (!key) fail(503, 'The demo is not configured yet.')
  let body
  if (generation) {
    const input = await readJson(request)
    const prompt = input?.prompt
    if (!Array.isArray(prompt) || !prompt.length || prompt.length > 40) fail(400, 'Invalid conversation.')
    for (const message of prompt) {
      if (!message || !['system', 'user', 'assistant'].includes(message.role)) fail(400, 'Only text messages are supported.')
      if (message.role === 'system' && typeof message.content === 'string') continue
      if (!Array.isArray(message.content) || !message.content.every(
        (part) => part?.type === 'text' && typeof part.text === 'string',
      )) fail(400, 'Only text messages are supported.')
    }
    body = JSON.stringify({ prompt, maxOutputTokens: 512 })
  }
  const headers = new Headers({ authorization: `Bearer ${key}`, 'content-type': 'application/json' })
  if (generation) {
    headers.set('ai-language-model-id', model)
    headers.set('ai-language-model-streaming', 'true')
  }
  for (const name of ['ai-gateway-protocol-version', 'ai-language-model-specification-version']) {
    const value = request.headers.get(name)
    if (value) headers.set(name, value)
  }
  return fetch(new Request(url, {
    method: request.method, headers, body, redirect: 'error',
    signal: AbortSignal.any([request.signal, AbortSignal.timeout(30000)]),
  }))
}

export function errorResponse(error) {
  const status = Number.isInteger(error?.status) ? error.status : 502
  return new Response(status < 500 ? error.message : 'The demo could not respond. Try again shortly.', {
    status, headers: { 'content-type': 'text/plain; charset=utf-8', 'cache-control': 'no-store' },
  })
}
```

### examples/shared/read-reply.mjs

```js
export async function* readReply(response) {
  const reader = response.body.getReader()
  const decoder = new TextDecoder()
  let finished = false
  try {
    while (!finished) {
      const { value, done } = await reader.read()
      finished = done
      const text = decoder.decode(value, { stream: !done })
      if (text) yield text
    }
  } finally {
    if (!finished) await reader.cancel().catch(() => {})
    reader.releaseLock()
  }
}
```

For public deployment, keep the shared demo key on the server and configure an API key budget and per-IP request limits. The shared transport bounds model requests; it does not implement your application’s authentication.

## Nuxt

Pair a server-side libfx agent with a Nuxt app. Its Vue form sends prompts and shows replies as they stream in.

> Build a Nuxt app with a plain prompt form and a libfx agent in a Nitro server route. Stream the reply to the form and close the agent after each request. Use the files below as a starting point.

# Nuxt

[Source](https://github.com/vercel-labs/fx/tree/1790ba8e60805e815050114481c3110f260ab7d0/examples/nuxt-agent) · [Live demo](https://fx-demo-nuxt-agent.vercel.app)

Use Node.js 24. Save the files at the paths shown below, including examples/shared.

Create examples/nuxt-agent/.env.local with your server-side AI_GATEWAY_API_KEY.

```sh
cd examples/nuxt-agent
npm install
npm run dev
```

### examples/nuxt-agent/package.json

```json
{
  "name": "fx-demo-nuxt-agent",
  "private": true,
  "type": "module",
  "scripts": {
    "dev": "nuxt dev --dotenv .env.local",
    "build": "nuxt build",
    "start": "node .output/server/index.mjs"
  },
  "dependencies": {
    "libfx": "0.0.18",
    "nuxt": "4.6.4"
  },
  "engines": {
    "node": "24.x"
  }
}
```

### examples/nuxt-agent/nuxt.config.ts

```ts
import { fileURLToPath } from 'node:url'

export default defineNuxtConfig({
  compatibilityDate: '2026-09-07',
  devtools: { enabled: false },
  nitro: {
    externals: { inline: [fileURLToPath(new URL('../shared/', import.meta.url))] },
  },
})
```

### examples/nuxt-agent/app/app.vue

```vue
<script setup>
import { readReply } from '../../shared/read-reply.mjs'

const prompt = ref('Explain Vue reactivity in two sentences.')
const reply = ref('')
const status = ref('')
const busy = ref(false)
const ready = ref(false)
let request = null
onMounted(() => { ready.value = true })
useHead({ title: 'Nuxt agent · fx examples', htmlAttrs: { lang: 'en' } })

async function send() {
  // Aborting the fetch closes the connection, which cancels the agent's turn on the server.
  const controller = new AbortController()
  request = controller
  busy.value = true
  reply.value = ''
  status.value = 'Replying…'
  try {
    const response = await fetch('/api/chat', {
      method: 'POST', headers: { 'content-type': 'application/json' },
      body: JSON.stringify({ prompt: prompt.value }),
      signal: controller.signal,
    })
    if (!response.ok) throw new Error(response.status === 429 ? 'Request limit reached. Try again later.' : await response.text())
    for await (const text of readReply(response)) reply.value += text
    status.value = 'Reply complete.'
  } catch (error) {
    status.value = controller.signal.aborted ? 'Stopped.' : error.message
  } finally {
    request = null
    busy.value = false
  }
}
</script>

<template>
  <main>
    <h1>Nuxt agent</h1>
    <p>A native libfx agent in a Nitro route. Each request starts a new conversation.</p>
    <form @submit.prevent="send">
      <label for="prompt">Prompt</label><br>
      <textarea id="prompt" v-model="prompt" name="prompt" rows="3" cols="30" required maxlength="2000" /><br>
      <button :disabled="!ready || busy">Send</button> <button type="button" :disabled="!busy" @click="request?.abort()">Stop</button>
    </form>
    <p role="status">{{ status }}</p>
    <label for="reply">Reply</label><br>
    <textarea id="reply" :value="reply" rows="12" cols="30" readonly />
    <p><a href="https://github.com/vercel-labs/fx/blob/87eea42e5e9c52e2ee40abeb6656d9f346fbbfb4/examples/README.md#run-an-example">Code and setup</a></p>
  </main>
</template>
```

### examples/nuxt-agent/server/api/chat.post.js

```js
import { createFxEngine } from 'libfx'
import { toWebRequest } from 'h3'
import { model } from '../../../shared/model.mjs'
import { errorResponse, gatewayFetch, readPrompt } from '../../../shared/gateway.mjs'

export default defineEventHandler(async (event) => {
  try {
    const request = toWebRequest(event)
    // On Node, h3 never aborts request.signal, so a closed connection cancels the turn instead.
    const closed = new AbortController()
    event.node.res.once('close', () => closed.abort())
    const prompt = await readPrompt(request)
    const agent = await createFxEngine({ apiKey: process.env.AI_GATEWAY_API_KEY, model, fetch: gatewayFetch })
    async function* reply() {
      try {
        const turn = agent.prompt(prompt, { signal: closed.signal })
        for await (const event of turn) {
          if (event.type === 'text_delta') yield event.delta
        }
        await turn.result
      } finally {
        await agent.close()
      }
    }
    return new Response(ReadableStream.from(reply()).pipeThrough(new TextEncoderStream()), {
      headers: { 'content-type': 'text/plain; charset=utf-8', 'cache-control': 'no-store' },
    })
  } catch (error) {
    return errorResponse(error)
  }
})
```

### examples/shared/model.mjs

```js
export const model = 'openai/gpt-4.1-nano'
```

### examples/shared/gateway.mjs

```js
import { model } from './model.mjs'

function fail(status, message) {
  throw Object.assign(new Error(message), { status })
}

export async function readJson(request) {
  const reader = request.body?.getReader()
  if (!reader) fail(400, 'Send a JSON request body.')
  const chunks = []
  let size = 0
  try {
    while (true) {
      const { value, done } = await reader.read()
      if (done) break
      size += value.byteLength
      if (size > 32768) {
        await reader.cancel()
        fail(413, 'This conversation is too long. Start a new one.')
      }
      chunks.push(value)
    }
  } finally {
    reader.releaseLock()
  }
  const bytes = new Uint8Array(size)
  let offset = 0
  for (const chunk of chunks) {
    bytes.set(chunk, offset)
    offset += chunk.byteLength
  }
  try { return JSON.parse(new TextDecoder().decode(bytes)) }
  catch { fail(400, 'Send valid JSON.') }
}

export async function readPrompt(request) {
  const body = await readJson(request)
  const prompt = typeof body?.prompt === 'string' ? body.prompt.trim() : ''
  if (!prompt || prompt.length > 2000) fail(400, 'Enter a prompt of 1–2,000 characters.')
  return prompt
}

// All public examples share this transport policy; the agent code stays in each example.
export async function gatewayFetch(input, init) {
  const request = new Request(input, init)
  const url = new URL(request.url)
  const catalog = url.pathname === '/coding-agent/v1/models' && request.method === 'GET'
  const generation = url.pathname === '/v4/ai/language-model' && request.method === 'POST'
  if (url.origin !== 'https://ai-gateway.vercel.sh' || url.search || (!catalog && !generation)) {
    fail(404, 'Unknown model endpoint.')
  }
  const key = process.env.AI_GATEWAY_API_KEY
  if (!key) fail(503, 'The demo is not configured yet.')
  let body
  if (generation) {
    const input = await readJson(request)
    const prompt = input?.prompt
    if (!Array.isArray(prompt) || !prompt.length || prompt.length > 40) fail(400, 'Invalid conversation.')
    for (const message of prompt) {
      if (!message || !['system', 'user', 'assistant'].includes(message.role)) fail(400, 'Only text messages are supported.')
      if (message.role === 'system' && typeof message.content === 'string') continue
      if (!Array.isArray(message.content) || !message.content.every(
        (part) => part?.type === 'text' && typeof part.text === 'string',
      )) fail(400, 'Only text messages are supported.')
    }
    body = JSON.stringify({ prompt, maxOutputTokens: 512 })
  }
  const headers = new Headers({ authorization: `Bearer ${key}`, 'content-type': 'application/json' })
  if (generation) {
    headers.set('ai-language-model-id', model)
    headers.set('ai-language-model-streaming', 'true')
  }
  for (const name of ['ai-gateway-protocol-version', 'ai-language-model-specification-version']) {
    const value = request.headers.get(name)
    if (value) headers.set(name, value)
  }
  return fetch(new Request(url, {
    method: request.method, headers, body, redirect: 'error',
    signal: AbortSignal.any([request.signal, AbortSignal.timeout(30000)]),
  }))
}

export function errorResponse(error) {
  const status = Number.isInteger(error?.status) ? error.status : 502
  return new Response(status < 500 ? error.message : 'The demo could not respond. Try again shortly.', {
    status, headers: { 'content-type': 'text/plain; charset=utf-8', 'cache-control': 'no-store' },
  })
}
```

### examples/shared/read-reply.mjs

```js
export async function* readReply(response) {
  const reader = response.body.getReader()
  const decoder = new TextDecoder()
  let finished = false
  try {
    while (!finished) {
      const { value, done } = await reader.read()
      finished = done
      const text = decoder.decode(value, { stream: !done })
      if (text) yield text
    }
  } finally {
    if (!finished) await reader.cancel().catch(() => {})
    reader.releaseLock()
  }
}
```

For public deployment, keep the shared demo key on the server and configure an API key budget and per-IP request limits. The shared transport bounds model requests; it does not implement your application’s authentication.

## Public demo limits

The free proxy uses GPT-4.1 nano with a shared daily budget and per-visitor request limits. Replies through the proxy are limited to 512 output tokens. In the browser example, entering your own key bypasses the proxy and uses your AI Gateway balance.

---

[Browse all fx documentation](https://fx.sh/llms.txt)
