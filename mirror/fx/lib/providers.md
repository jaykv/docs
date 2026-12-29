---
title: "Providers"
description: "Run on AI Gateway, Google Gemini, a ChatGPT or Grok plan, or an OpenAI-compatible server."
canonical_url: https://fx.sh/docs/lib/providers
markdown_url: https://fx.sh/docs/lib/providers.md
latest_stable: v0.0.21
---

# Providers

> **Dev channel note:** Latest stable release is v0.0.21. Items on this page marked `(dev channel only)` or `(dev channel only, ships in v...)` are not in v0.0.21 yet and require `fx upgrade --channel dev`. Check `fx --version` before using them.

Agents run on AI Gateway unless you choose another provider:

| Provider | Option | Credentials |
| --- | --- | --- |
| [AI Gateway](#ai-gateway) | omitted, or `'gateway'` | API key, or the deployment's OIDC token on Vercel |
| [Google Gemini](#google-gemini) | `'google'` | Gemini API key from `credentials()` |
| [Google AI Ultra plan](https://fx.sh/docs/lib/providers/reference.md#google-ai-ultra-plan) | `'google'` with `googlePlan: true` | Plan access token from `credentials()` |
| [ChatGPT plan](https://fx.sh/docs/lib/providers/reference.md#chatgpt-plans) | `'codex'` | User's ChatGPT credentials from `libfx/chatgpt` |
| [Grok plan](https://fx.sh/docs/lib/providers/reference.md#grok-plans) | `'grok'` | User's Grok credentials from `libfx/grok` |
| [Custom provider](#custom-providers) | `{ name, baseUrl, models? }` | API key, or none |

The provider applies to the whole agent and every session it runs. With `provider: 'google'`, `'codex'`, `'grok'`, or a custom provider, choose a model from that provider because fx's default model is an AI Gateway ID.

Durable agents can set `model` on the agent or on each session, and any session without one fails before sending a provider request. `createFxEngine()` requires `model` when you create the engine.

## AI Gateway

In Node.js, pass `apiKey` or set `AI_GATEWAY_API_KEY`. Browsers have no environment variables, so pass a short-lived `apiKey` there:

```js
createFxAgent({ apiKey: process.env.AI_GATEWAY_API_KEY })
```

See [AI Gateway](https://fx.sh/docs/lib/providers/reference.md#ai-gateway) in the providers reference for the full credential precedence, CLI ordering difference, and prompt caching behavior.

## Google Gemini

`provider: 'google'` calls Google's Gemini API with a Gemini API key. In libfx 0.0.21, replace `gemini-helium` (dev channel only, ships in v0.0.22) with `gemini-4-hydrogen` in this example:

```js
const agent = createFxAgent({
  provider: 'google',
  model: 'gemini-helium',
  credentials: async ({ provider, sessionId }) => ({
    apiKey: await keys.load(provider, sessionId),
  }),
})
```

API keys aren't refreshed, so `onCredentials` and `refreshLock` don't apply. For the request endpoint, sample model IDs, and `googlePlan: true` setup for Google AI Ultra plans, see [Google Gemini](https://fx.sh/docs/lib/providers/reference.md#google-gemini) in the providers reference.

## Custom providers

Agents can call any server that speaks the OpenAI Chat Completions API, such as a local model server or router:

```js
const agent = createFxAgent({
  provider: { name: 'local', baseUrl: 'http://localhost:11434/v1' },
  model: 'qwen3:8b',
})
```

See the [providers reference](https://fx.sh/docs/lib/providers/reference.md) for [custom provider options](https://fx.sh/docs/lib/providers/reference.md#custom-providers), [ChatGPT plans](https://fx.sh/docs/lib/providers/reference.md#chatgpt-plans), [Grok plans](https://fx.sh/docs/lib/providers/reference.md#grok-plans), multi-server refresh locks, and credential handling.

---

[Browse all fx documentation](https://fx.sh/llms.txt)
