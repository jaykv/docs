---
title: "Providers reference"
description: "Credential order, Google AI Ultra, ChatGPT and Grok sign-in, token refresh locks, and custom provider details for libfx."
canonical_url: https://fx.sh/docs/lib/providers/reference
markdown_url: https://fx.sh/docs/lib/providers/reference.md
latest_stable: v0.0.21
---

# Providers reference

> **Dev channel note:** Latest stable release is v0.0.21. Items on this page marked `(dev channel only)` or `(dev channel only, ships in v...)` are not in v0.0.21 yet and require `fx upgrade --channel dev`. Check `fx --version` before using them.

[Providers](https://fx.sh/docs/lib/providers.md) / Providers reference

Credential precedence, Google AI Ultra configuration, ChatGPT and Grok sign-in flows, multi-server token refresh locks, and custom provider details for libfx.

## AI Gateway

libfx uses the first AI Gateway credential it finds in this order: the `apiKey` option, the `AI_GATEWAY_API_KEY` environment variable, `durability.gatewayKey()` (the deployment's OIDC token on `vercel()`), and finally `VERCEL_OIDC_TOKEN`. In contrast, when no credential source is saved, the [fx CLI](https://fx.sh/docs/getting-started/authentication/reference.md#credential-selection) checks `VERCEL_OIDC_TOKEN` before `AI_GATEWAY_API_KEY`. Browsers have no environment variables, so pass a short-lived `apiKey` there.

libfx asks AI Gateway to cache the start of each request, matching the fx CLI. Later requests in a session share the same instructions, tools, and earlier messages, so models with prompt caching read that prefix from cache instead of processing it again.

## Google Gemini

With `provider: 'google'` and a Gemini API key, pass a Gemini model such as `gemini-helium` (dev channel only, ships in v0.0.22), `gemini-4-neon`, `gemini-4-carbon`, `gemini-4-hydrogen`, or `gemini-3.5-flash-lite` on the agent or in `agent.session(id, { model })`. Requests go to `/v1beta/interactions` with the `x-goog-api-key` header. Gemini API keys aren't refreshed automatically, so `onCredentials` and `refreshLock` don't apply.

### Google AI Ultra plan

For a local app with its own approved Google desktop OAuth client, set `googlePlan: true` to use the user's Google AI Ultra allowance instead. Your app signs the user in and supplies a current access token for each request. In this example, `tokens.load` reads the token for the session's user from your own store. In libfx 0.0.21, replace `gemini-helium` (dev channel only, ships in v0.0.22) with `gemini-4-hydrogen` here too:

```js
const agent = createFxAgent({
  provider: 'google',
  googlePlan: true,
  model: 'gemini-helium',
  credentials: async ({ provider, sessionId }) => ({
    accessToken: await tokens.load(provider, sessionId),
  }),
})
```

With `googlePlan: true`, requests go to `/v1beta/interactions:createPerUserQuota` with an `Authorization: Bearer` header (libfx strips `x-goog-api-key` and `dpop`). Return only `{ accessToken }` from `credentials()`, because extra keys throw a `TypeError`. Your app handles consent, account selection, renewal, and sign-out; libfx doesn't read the CLI's saved login or fall back to API key billing. Keep your desktop client secret out of browser code. Older native addons that lack `supportsGooglePlan` fail with `LIBFX_NATIVE_CAPABILITY_UNAVAILABLE`.

## ChatGPT plans

Agents can run on a user's ChatGPT plan through Codex. Set `provider: 'codex'` and supply the user's credentials:

```js
const agent = createFxAgent({
  provider: 'codex',
  model: 'gpt-6.1-sol',
  credentials: ({ provider, sessionId }) => tokens.load(provider, sessionId),
  onCredentials: (credentials, { provider, sessionId }) =>
    tokens.save(provider, sessionId, credentials),
})
```

libfx calls `credentials()` in whichever process runs the turn, passing the session ID. It refreshes credentials shortly before they expire and once after a rejected request, then passes the updated credentials to `onCredentials` to save. Codex rejects requests from web pages, so these turns must run on your server.

### Sign a user in

With `libfx/chatgpt`, users sign in on OpenAI's site and paste back the redirect address:

```js
import { startSignIn, finishSignIn } from 'libfx/chatgpt'

// One request: send the user to signIn.url and keep signIn on the server.
const signIn = await startSignIn()

// Later request: the user pastes back the address OpenAI opened.
const credentials = await finishSignIn(signIn, pastedAddress)
```

After sign-in, OpenAI redirects to `localhost:1455`, which doesn't load in the browser. Ask the user to copy the full URL and paste it back. Keep `signIn` on the server because it holds a secret.

If the user's account or ChatGPT workspace allows device code sign-in, show a short code instead:

```js
import { startDeviceSignIn, completeDeviceSignIn } from 'libfx/chatgpt'

// Show device.userCode and a link to device.verificationUrl.
const device = await startDeviceSignIn()
const credentials = await completeDeviceSignIn(device)
```

Each step returns plain data, so a later request or function can finish it. `pollDeviceSignIn(device)` checks once and returns `null` until the user enters the code. Sign-in uses the same OpenAI client as the Codex CLI, and the user's ChatGPT plan and OpenAI's terms govern the turns.

## Grok plans

`provider: 'grok'` runs on a user's Grok plan using the same `credentials` and `onCredentials` callbacks, called with `provider: 'grok'`:

```js
const agent = createFxAgent({
  provider: 'grok',
  model: 'grok-4.5',
  credentials: ({ provider, sessionId }) => tokens.load(provider, sessionId),
  onCredentials: (credentials, { provider, sessionId }) =>
    tokens.save(provider, sessionId, credentials),
})
```

libfx refreshes Grok credentials the same way and checks that refreshed credentials still belong to the same xAI account. These turns must run on your server as well.

Use `libfx/grok` with device code sign-in to authorize a user:

```js
import { startDeviceSignIn, completeDeviceSignIn } from 'libfx/grok'

// Show device.userCode and a link to device.verificationUrl.
const device = await startDeviceSignIn()
const credentials = await completeDeviceSignIn(device)
```

`startSignIn()` and `finishSignIn()` work the same way as ChatGPT, except xAI redirects to `127.0.0.1`. Sign-in uses the same xAI client as the fx CLI, and the user's Grok plan and xAI's terms govern the turns.

## Refresh across servers

Sessions in one process share each token refresh. Across multiple servers, two workers can spot expiring credentials at the same time, and the provider accepts only the first refresh. Pass `refreshLock` so workers take turns:

```js
createFxAgent({
  provider: 'codex',
  credentials, // the callbacks from above
  onCredentials,
  refreshLock: ({ provider, sessionId }, refresh) =>
    locks.withLock(`${provider}:${accountOf(sessionId)}`, refresh),
})
```

libfx passes `refreshLock` a callback to run while you hold a lock on that user's account, such as in Redis. Inside the lock, libfx calls `credentials()` again and reuses tokens another server already saved. `refreshLock` applies to ChatGPT and Grok plans.

## Custom providers

Pass `{ name, baseUrl, models? }` as `provider` to target an OpenAI Chat Completions server. Requests go to `{baseUrl}/chat/completions` over HTTPS, or over HTTP to loopback addresses (`localhost`, `127.0.0.1`, or `[::1]`). Custom providers speak the OpenAI Chat Completions API only.

If the server needs an API key, return it from `credentials()`, which libfx calls with the provider's `name`:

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

`models` declares metadata libfx can't fetch from the server: each model's `contextWindow`, `maxOutputTokens`, `supportsToolUse`, and `supportsVision`. Individual entries can also set `outputLimitField`, extra request fields, and `reasoningEfforts`, while `modelDefaults` applies defaults to every model. See [`CustomProvider`](https://fx.sh/docs/lib/api.md#customprovider) for the full shape.

`titleModel` and `visionModel` are accepted and forwarded by the JavaScript SDK, but neither runs in headless libfx. Headless sessions use `.none` or `.journal` sinks that skip auto-titling, and the libfx core builds with `builtin_tools = false`, so no built-in `vision` tool exists (see [Images](https://fx.sh/docs/lib/images.md)).

Tool calls work when the model and server support them. Custom provider keys aren't refreshed, so a rejected key ends the turn with the server's error. In a browser, the server must allow cross-origin requests, and the page can read the key. Saved sessions follow the agent's provider, so pointing an agent at a new `baseUrl` continues its sessions there with history intact.

## Where credentials go

libfx adds Google, ChatGPT, Grok, and custom-provider credentials to each request in JavaScript right before sending it, and sends them only to that provider. Credentials never reach the engine, aren't written to saved sessions, and aren't passed to `onEvent`. If a server echoes a key or token back in an error, libfx masks it before the error reaches the turn.

---

[Browse all fx documentation](https://fx.sh/llms.txt)
