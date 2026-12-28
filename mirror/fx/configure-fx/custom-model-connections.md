---
title: "Custom model connections"
description: "Connect fx to Ollama, vLLM, OpenRouter, and compatible endpoints."
canonical_url: https://fx.sh/docs/configure-fx/custom-model-connections
markdown_url: https://fx.sh/docs/configure-fx/custom-model-connections.md
latest_stable: v0.0.21
---

# Custom model connections

Add any server that speaks `openai-chat-completions`, `openai-responses`, or `anthropic-messages` under `providers` in `~/.fx/settings.json`. This works for local runners such as Ollama and vLLM, and hosted gateways such as OpenRouter.

## Connect Ollama

Start Ollama with a 32K context window, then pull a model in another terminal:

```bash
OLLAMA_CONTEXT_LENGTH=32768 ollama serve
```

```bash
ollama pull qwen2.5:1.5b
```

Add the connection to `~/.fx/settings.json`, keeping `context_window` aligned with [Ollama's context setting](https://docs.ollama.com/context-length):

```json
{
  "provider": "local",
  "providers": {
    "local": {
      "protocol": "openai-chat-completions",
      "base_url": "http://localhost:11434/v1",
      "auth": { "type": "none" },
      "model_metadata": {
        "qwen2.5:1.5b": {
          "context_window": 32768,
          "max_output_tokens": 2048,
          "supports_tool_use": true
        }
      }
    }
  },
  "models": {
    "local": "qwen2.5:1.5b"
  }
}
```

## Connect a hosted endpoint

For OpenRouter, vLLM, or another server that accepts bearer tokens, point `auth` at an environment variable in `~/.fx/settings.json`:

```json
{
  "provider": "openrouter",
  "providers": {
    "openrouter": {
      "protocol": "openai-chat-completions",
      "base_url": "https://openrouter.ai/api/v1",
      "auth": {
        "type": "bearer",
        "env": "OPENROUTER_API_KEY"
      }
    }
  },
  "models": {
    "openrouter": "openai/gpt-4.1-mini"
  }
}
```

Export your API key in the shell before running fx:

```sh
export OPENROUTER_API_KEY="your-api-key"
fx
```

## Select a connection

Run `fx provider name` to save a connection as active, then start fx:

```bash
fx provider local
```

```bash
fx
```

Project `.fx.json` files cannot define or select custom connections. Press `Esc` twice at any time to stop an active turn.

For all connection fields, authentication modes, headers, timeouts, protocol details, and limits, read the [custom model connections reference](https://fx.sh/docs/configure-fx/custom-model-connections/reference.md).

---

[Browse all fx documentation](https://fx.sh/llms.txt)
