---
title: "Quick start"
description: "Install libfx and stream your first reply."
canonical_url: https://fx.sh/docs/lib/quick-start
markdown_url: https://fx.sh/docs/lib/quick-start.md
latest_stable: v0.0.21
---

# Quick start

Run an agent from Node.js with an AI Gateway key. For browser setup, see [WebAssembly](https://fx.sh/docs/lib/webassembly.md).

## Install

Use Node.js 20.19 or later in the 20.x line, or Node.js 22.12 or later (`^20.19.0 || >=22.12.0`):

```sh
npm install libfx@0.0.21
```

## Connect a model

libfx sends model requests through AI Gateway by default. Open the [API Keys page](https://vercel.com/d?title=AI+Gateway+API+Keys&to=%2F%5Bteam%5D%2F~%2Fai-gateway%2Fapi-keys), click **Create key**, name the key, and copy its value.

In your terminal, replace `your-api-key` with the copied value:

```sh
export AI_GATEWAY_API_KEY="your-api-key"
```

libfx reads this variable, so you don't pass the key in code. On Vercel, it uses the deployment's OIDC token when `apiKey` and `AI_GATEWAY_API_KEY` aren't set. To run on Google's Gemini API, a user's Google AI Ultra plan (`googlePlan: true`), a ChatGPT or Grok plan, or another server, see [providers](https://fx.sh/docs/lib/providers.md).

## Run an agent

Save this as `agent.mjs`:

```js
import { createFxAgent } from 'libfx'

const agent = createFxAgent()

const turn = agent.session().prompt('Explain closures in two sentences.')
for await (const event of turn) {
  if (event.type === 'text_delta') process.stdout.write(event.delta)
}
const { sessionId } = await turn.accepted
process.stdout.write(`\n\nsession ${sessionId}\n`)

await agent.close()
```

Run it in the same terminal where you set the key:

```sh
node agent.mjs
```

The reply streams to your terminal, followed by the session's ID. By default, libfx stores the session in your system's temporary directory, or in `FX_SESSIONS_DIR` when set, so another process can continue it with `agent.session(sessionId).prompt(...)`.

## Next steps

- [Prompts and streaming](https://fx.sh/docs/lib/prompts.md): continue a conversation and stream it to a browser.
- [Tools](https://fx.sh/docs/lib/tools.md): give the agent JavaScript functions to call.
- [Durability](https://fx.sh/docs/lib/durability.md): run sessions on Vercel and survive crashes.
- [Examples](https://fx.sh/docs/lib/examples.md): run a complete project.

---

[Browse all fx documentation](https://fx.sh/llms.txt)
