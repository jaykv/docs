---
title: "Authentication"
description: "Connect an account or API key for model requests."
canonical_url: https://fx.sh/docs/getting-started/authentication
markdown_url: https://fx.sh/docs/getting-started/authentication.md
latest_stable: v0.0.21
---

# Authentication

Connect an account, subscription, or API key so fx can send model requests. Run `/login` or `/provider` inside fx to pick a provider, or run `fx login` from your terminal.

```bash
fx login
```

## Model providers

fx works with four built-in providers and custom model endpoints. Your active provider sets which models appear in `/model` and where usage is billed, and fx remembers the model you choose for each provider.

| Provider | Connect with | Terminal command |
| --- | --- | --- |
| [AI Gateway](https://vercel.com/ai-gateway) | Vercel account or API key | `fx login vercel` or `fx login vercel --api-key` |
| Google | [Google AI Ultra plan](https://fx.sh/docs/getting-started/authentication/reference.md#use-your-google-ai-ultra-plan) or Gemini API key | `fx login google` or `fx login google --api-key` |
| Codex | [ChatGPT Plus, Pro, Business, Enterprise, or Edu subscription](https://fx.sh/docs/getting-started/authentication/reference.md#use-your-chatgpt-subscription) | `fx login codex` |
| Grok | [SuperGrok or X Premium subscription](https://fx.sh/docs/getting-started/authentication/reference.md#use-your-grok-subscription) | `fx login grok` |
| Custom connections | OpenAI- or Anthropic-compatible server in `~/.fx/settings.json` | `fx provider connection-name` |

See [custom model connections](https://fx.sh/docs/configure-fx/custom-model-connections.md) to set up Ollama, vLLM, OpenRouter, or another endpoint. To browse models after signing in, open [Models](https://fx.sh/docs/configure-fx/models.md).

Switch providers from your terminal with `fx provider gateway`, `fx provider google`, `fx provider codex`, or `fx provider grok`, and run `fx status` to check your active model and credential source.

## Use an AI Gateway API key

Save an AI Gateway API key with `fx login vercel --api-key`, or open `/provider` inside fx and pick `vercel`, then `api-key`. Saving a key from the terminal stores it without activating the provider; select it in `/provider` or run `fx provider gateway`.

For a script or CI job, export `AI_GATEWAY_API_KEY` before running fx:

```sh
export AI_GATEWAY_API_KEY="your-api-key"
fx provider gateway
fx ask "Summarize this repository"
```

## Change Vercel team

Run `fx teams` to pick the AI Gateway team for your saved Vercel login. Inside fx, open `/provider` and choose `vercel`, then `oauth` to see the same team list.

## Sign out

Run `fx logout` to sign out of Vercel, or pass a provider name such as `fx logout google`, `fx logout codex`, or `fx logout grok`. Inside fx, `/logout` signs out of the active provider.

For credential precedence, Keychain storage, `FX_DISABLE_KEYCHAIN`, `FX_NO_OPEN_BROWSER`, `GEMINI_API_KEY`, Token Pass, and per-terminal team isolation, read the [authentication reference](https://fx.sh/docs/getting-started/authentication/reference.md).

---

[Browse all fx documentation](https://fx.sh/llms.txt)
