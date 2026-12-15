---
title: "Providers"
description: "Run on AI Gateway, Google Gemini, a ChatGPT or Grok plan, or an OpenAI-compatible server."
canonical_url: https://fx.sh/docs/lib/providers
markdown_url: https://fx.sh/docs/lib/providers.md
latest_stable: v0.0.20
---

# Providers

> **Dev channel note:** Latest stable release is v0.0.20. Items on this page marked `(dev channel only, ships in v...)` are not in v0.0.20 yet and require `fx upgrade --channel dev`. Check `fx --version` before using them.

An agent runs on AI Gateway unless you choose another provider:

| Provider | `provider` | Credentials |
| --- | --- | --- |
| [AI Gateway](#ai-gateway) | omitted, or `'gateway'` | An API key, or the deployment's OIDC token on Vercel |
| [Google Gemini](#google-gemini) | `'google'` | A Gemini API key or, with `googlePlan: true` (dev channel only, ships in v0.0.21), a plan access token from `credentials()` |
| [ChatGPT plan](#chatgpt-plans) | `'codex'` | The user's ChatGPT credentials, from `libfx/chatgpt` |
| [Grok plan](#grok-plans) | `'grok'` | The user's Grok credentials, from `libfx/grok` |
| [Custom provider](#custom-providers) | `{ name, baseUrl, models }` | An API key, or none |

The provider applies to the whole agent and every session it runs.

With `provider: 'google'`, `'codex'`, `'grok'`, or a custom provider, choose a model from that provider, since fx's default model is an AI Gateway id. A durable agent can set it on the agent or on each session; a session without one ends with an error before sending a provider request. `createFxEngine()` requires the model when you create the engine.

## AI Gateway

libfx uses the first Gateway credential it finds: the `apiKey` option, then the `AI_GATEWAY_API_KEY` environment variable, then on Vercel the deployment's OIDC token. A browser has no environment, so pass `apiKey` there, and use a short-lived key.

```js
createFxAgent({ apiKey: process.env.AI_GATEWAY_API_KEY })
```

libfx asks AI Gateway to cache the start of each request, as the fx CLI does. Later requests in a session start with the same instructions, tools, and earlier messages, so models that support prompt caching read that part from the cache instead of processing it again.

## Google Gemini

`provider: 'google'` runs on Google's Gemini API with a Gemini API key:

```js
const agent = createFxAgent({
  provider: 'google',
  model: 'gemini-4-hydrogen',
  credentials: async ({ provider, sessionId }) => ({
    apiKey: await keys.load(provider, sessionId),
  }),
})
```

Name a Gemini model such as `gemini-4-hydrogen`, `gemini-4-neon`, `gemini-4-carbon`, or `gemini-3.5-flash-lite`, here or in `agent.session(id, { model })`. Requests go to `/v1beta/interactions` with `x-goog-api-key`. Keys aren't refreshed, so `onCredentials` and `refreshLock` don't apply.

For a local app with its own approved Google desktop client, set `googlePlan: true` (dev channel only, ships in v0.0.21) to use the user's Google AI Ultra allowance instead. The app signs the user in and supplies a current access token for each request. In this example, `tokens.load` reads the token for the session's user from your app's own store.

```js
const agent = createFxAgent({
  provider: 'google',
  googlePlan: true,
  model: 'gemini-4-hydrogen',
  credentials: async ({ provider, sessionId }) => ({
    accessToken: await tokens.load(provider, sessionId),
  }),
})
```

Return only `accessToken`. Your app handles consent, account selection, renewal, and sign-out. libfx doesn't read the CLI's saved login or fall back to API key billing. Keep your desktop client secret out of browser code.

## ChatGPT plans

An agent can run on a user's ChatGPT plan through Codex. Set `provider: 'codex'` and give libfx the user's credentials:

```js
const agent = createFxAgent({
  provider: 'codex',
  model: 'gpt-6.1-sol',
  credentials: ({ provider, sessionId }) => tokens.load(provider, sessionId),
  onCredentials: (credentials, { provider, sessionId }) =>
    tokens.save(provider, sessionId, credentials),
})
```

libfx calls `credentials()` in whichever process runs the turn, with the session's id. It refreshes the credentials shortly before they expire and once after a rejected request, then passes the new ones to `onCredentials` for you to save. Codex doesn't accept requests from web pages, so these turns run on your server.

### Sign a user in

With `libfx/chatgpt`, the user signs in on OpenAI's site and pastes back the address it opens:

```js
import { startSignIn, finishSignIn } from 'libfx/chatgpt'

// One request: send the user to signIn.url and keep signIn on the server.
const signIn = await startSignIn()

// A later request: the user pastes back the address OpenAI opened.
const credentials = await finishSignIn(signIn, pastedAddress)
```

After the user signs in, OpenAI opens a page at `localhost:1455` that doesn't load. That's expected: ask the user to copy the page's whole address and paste it back. `signIn` holds a secret, so keep it on the server.

If the user's account or ChatGPT workspace allows device code sign-in, show a short code instead:

```js
import { startDeviceSignIn, completeDeviceSignIn } from 'libfx/chatgpt'

// Show device.userCode and a link to device.verificationUrl.
const device = await startDeviceSignIn()
const credentials = await completeDeviceSignIn(device)
```

Each step returns plain data, so a later request or function can finish it. `pollDeviceSignIn(device)` checks once and returns `null` until the user enters the code. The sign-in uses the same OpenAI client as the Codex CLI, and the user's ChatGPT plan and OpenAI's terms apply to the turns.

## Grok plans

`provider: 'grok'` runs on a user's Grok plan, with the same `credentials` and `onCredentials` callbacks, called with `provider: 'grok'`:

```js
const agent = createFxAgent({
  provider: 'grok',
  model: 'grok-4.5',
  credentials: ({ provider, sessionId }) => tokens.load(provider, sessionId),
  onCredentials: (credentials, { provider, sessionId }) =>
    tokens.save(provider, sessionId, credentials),
})
```

libfx refreshes Grok credentials the same way, and checks that refreshed credentials still belong to the same xAI account. These turns run on your server too.

`libfx/grok` signs a user in. Device code is the simplest:

```js
import { startDeviceSignIn, completeDeviceSignIn } from 'libfx/grok'

// Show device.userCode and a link to device.verificationUrl.
const device = await startDeviceSignIn()
const credentials = await completeDeviceSignIn(device)
```

`startSignIn()` and `finishSignIn()` work as for ChatGPT, except that xAI opens a page at `127.0.0.1`. The sign-in uses the same xAI client as the fx CLI, and the user's Grok plan and xAI's terms apply to the turns.

## Refresh across servers

The sessions in one process share each refresh. Across servers, two can notice the same expiring credentials at once, and the provider accepts only the first refresh. Pass `refreshLock` so they take turns:

```js
createFxAgent({
  provider: 'codex',
  credentials, // the callbacks from above
  onCredentials,
  refreshLock: ({ provider, sessionId }, refresh) =>
    locks.withLock(`${provider}:${accountOf(sessionId)}`, refresh),
})
```

libfx calls it with a function to run while you hold a lock on that user's account, for example in Redis. Inside it, libfx calls `credentials()` again and uses what another server already saved. It works for ChatGPT and Grok plans.

## Custom providers

An agent can run on a server that speaks the OpenAI Chat Completions API, such as a local model server or a router:

```js
const agent = createFxAgent({
  provider: { name: 'local', baseUrl: 'http://localhost:11434/v1' },
  model: 'qwen3:8b',
})
```

Requests go to `{baseUrl}/chat/completions`, which must use HTTPS, or HTTP on `localhost`. A server that needs a key gets it from `credentials`, which libfx calls with the provider's `name`:

```js
const router = {
  name: 'router',
  baseUrl: 'https://openrouter.ai/api/v1',
  models: { 'qwen/qwen3-coder': { contextWindow: 128000, supportsToolUse: true } },
}

const agent = createFxAgent({
  provider: router,
  model: 'qwen/qwen3-coder',
  credentials: async ({ provider, sessionId }) => ({ apiKey: await keys.load(provider, sessionId) }),
})
```

`models` tells libfx what it can't ask the server: each model's `contextWindow` and `maxOutputTokens`, and whether it `supportsToolUse` and `supportsVision`. A model can also name its output limit field, extra request fields, and effort levels, and `modelDefaults` applies fields to every model. `titleModel` names sessions, and `visionModel` reads images for a model that can't. See [CustomProvider](https://fx.sh/docs/lib/api.md#customprovider). Tool calls work when the model and server support them. A key isn't refreshed, so a rejected one ends the turn with the server's error. In a browser, the server must accept cross-origin requests, and the page can read the key.

Saved sessions follow the agent's provider: point an agent at another base URL, and its sessions continue there, history included.

## Where credentials go

libfx adds Google, ChatGPT, Grok, and custom-provider credentials to each request in JavaScript, just before it's sent, and sends them only to that provider. They never reach the engine. No credential is written to a saved session or passed to `onEvent`, and if a server quotes a key or token back in an error, libfx masks it before the error reaches the turn.

---

[Browse all fx documentation](https://fx.sh/llms.txt)
