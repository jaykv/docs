---
title: "Custom model connections"
description: "Connect fx to Ollama, vLLM, OpenRouter, and compatible endpoints."
canonical_url: https://fx.sh/docs/configure-fx/custom-model-connections
markdown_url: https://fx.sh/docs/configure-fx/custom-model-connections.md
latest_stable: v0.0.21
---

# Custom model connections

Connect fx to a server that speaks OpenAI Chat Completions, OpenAI Responses, or Anthropic Messages. A named connection defines the endpoint, authentication, and what fx knows about each model: its limits, the effort levels it offers, and any fields its requests need.

Connections belong in the top level of `~/.fx/settings.json`.

## Connect Ollama

Start Ollama with a 32K context window:

```bash
OLLAMA_CONTEXT_LENGTH=32768 ollama serve
```

In another terminal, pull the model:

```bash
ollama pull qwen2.5:1.5b
```

Add the connection:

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

The `context_window` must match [Ollama's context setting](https://docs.ollama.com/context-length). Select the connection, then start fx:

```bash
fx provider local
```

```bash
fx
```

## Connect a hosted endpoint

For OpenRouter, vLLM, or another endpoint that accepts bearer authentication:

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

Set your key and start fx:

```sh
export OPENROUTER_API_KEY="your-api-key"
fx
```

## Connection fields

| Field | Description | Required |
| --- | --- | --- |
| `protocol` | `openai-chat-completions`, `openai-responses`, or `anthropic-messages`. | Yes |
| `base_url` | API prefix. fx appends `/chat/completions`, `/responses`, or `/messages`. | Yes |
| `auth` | `{ "type": "none" }` or bearer authentication from an environment variable. | Yes |
| `tool_choice_mode` | `omit` by default; use `send` when the server supports tool-choice controls. | No |
| `reviewer_model` | Model used for automatic permission reviews. Defaults to the selected model. | No |
| `title_model` | Model that names a new session from its first prompt. Without it, sessions keep the title fx derives from the prompt. | No |
| `vision_model` | Model that reads images for a selected model that can't. Turns on the image fallback for the connection. | No |
| `headers` | Extra request headers, each read from an environment variable when a request is sent. | No |
| `timeouts` | How long one request may wait. See [Timeouts](#timeouts). | No |
| `fetch_models` | `true` to list the server's models. See [Model list](#model-list). Off by default. | No |
| `model_defaults` | Model metadata for every model on the connection that doesn't set a field itself. | No |
| `model_metadata` | Limits, capabilities, effort levels, and request fields for known model IDs. | No |

Connection names begin with a letter and can contain letters, digits, underscores, or hyphens. `gateway`, `google`, `codex`, and `grok` are reserved. Base URLs require HTTPS except for loopback addresses (`localhost`, `127.0.0.1`, and `[::1]`), and can't include a user name, password, query, or fragment. An unknown field anywhere in a connection is an error, so a typo doesn't go unnoticed.

### Model metadata

| Field | Description |
| --- | --- |
| `context_window` | Context limit used for automatic compaction. |
| `max_output_tokens` | Maximum response length in tokens. Must be smaller than `context_window` when both are set. |
| `supports_tool_use` | Records whether the model supports function tools. |
| `supports_vision` | Enable image input for a model that supports it. `false` routes images through `vision_model` when the connection has one. |
| `reasoning_efforts` | The effort levels the model offers, in order, each with the request fields that choose it. See [Effort levels](#effort-levels). |
| `request` | Fields fx adds to every request for the model, such as `temperature` or server-specific options. |
| `output_limit_field` | `max_tokens` (default) or `max_completion_tokens`. Chat Completions only; some servers read only one of the two. |

`model_defaults` takes the same fields. A model's own value wins over the default for that field.

`fx models` lists the declared IDs, and the server's when `fetch_models` is on. You can still select another ID, but the endpoint must recognize it. Without a known context window, fx cannot calculate its automatic compaction threshold.

### Effort levels

A level's name is what `/effort`, `--effort`, and the `effort` setting use; its value is the JSON fx adds to the request when that level is chosen:

```json
{
  "provider": "vllm",
  "providers": {
    "vllm": {
      "protocol": "openai-chat-completions",
      "base_url": "http://localhost:8000/v1",
      "auth": { "type": "none" },
      "model_metadata": {
        "qwen3-coder": {
          "context_window": 131072,
          "max_output_tokens": 8192,
          "supports_tool_use": true,
          "request": { "temperature": 0.2 },
          "reasoning_efforts": {
            "low": { "reasoning_effort": "low" },
            "high": { "reasoning_effort": "high" }
          }
        }
      }
    }
  },
  "models": { "vllm": "qwen3-coder" }
}
```

Write each level the way the server expects it. For a Responses server, `{ "reasoning": { "effort": "high" } }`. For an Anthropic Messages server, `{ "thinking": { "type": "enabled", "budget_tokens": 8192 } }`. fx sends a level only when the model declares it. If the effort in use is a level the model doesn't declare, fx leaves it out and says so once per session.

### Request fields

fx adds `request` fields first, then the chosen level's fields. A field both set is sent once, with the level's value. A fragment can't name a field fx writes itself. Settings that try fail to load, and the error names the field's path and what to do, such as `providers.local.model_metadata.m.request.messages: fx writes this field itself; remove it`:

| Protocol | Fields fx writes |
| --- | --- |
| `openai-chat-completions` | `model`, `messages`, `stream`, `stream_options`, `tools`, `tool_choice`, `parallel_tool_calls`, `max_tokens`, `max_completion_tokens`, `response_format` |
| `openai-responses` | `model`, `input`, `instructions`, `stream`, `store`, `tools`, `tool_choice`, `parallel_tool_calls`, `max_output_tokens`, `include`, `text` |
| `anthropic-messages` | `model`, `messages`, `system`, `stream`, `tools`, `tool_choice`, `max_tokens` |

A fragment holds at most 32 fields and 16 KiB; a model offers at most 16 levels.

### A router with headers, timeouts, and a model list

A router that needs an organization header, lists its models, and serves a slow model:

```json
{
  "provider": "router",
  "providers": {
    "router": {
      "protocol": "openai-chat-completions",
      "base_url": "https://models.example.com/v1",
      "auth": { "type": "bearer", "env": "ROUTER_API_KEY" },
      "headers": { "X-Org-Id": { "env": "ROUTER_ORG_ID" } },
      "timeouts": { "connect_ms": 10000, "first_response_ms": 300000, "stall_ms": 120000 },
      "fetch_models": true,
      "title_model": "small-fast-model",
      "model_defaults": { "context_window": 65536, "max_output_tokens": 4096, "supports_tool_use": true },
      "model_metadata": {
        "big-model": { "context_window": 200000, "max_output_tokens": 16000 }
      }
    }
  },
  "models": { "router": "big-model" }
}
```

### Headers

fx reads each value from its environment variable when it sends a request, never stores it, and masks it in error messages as it masks the key. A request whose variable is unset or empty fails before anything is sent, and the error names the header, its connection, and the variable. `Authorization`, `Content-Type`, `Host`, and the other headers fx sets can't be replaced. At most 16 headers.

### Timeouts

| Field | Default | What it bounds |
| --- | --- | --- |
| `connect_ms` | 30 seconds | Opening the connection. |
| `first_response_ms` | 120 seconds | Waiting for the response to start. Raise it for a local model that loads on first use. |
| `stall_ms` | 600 seconds | Silence once the response has started. |

A wait that runs out ends that attempt, and fx sends again as it does for any provider. Esc stops a turn at any time. When `first_response_ms` runs out, the error names the connection, the time it waited, and this setting, so you know which value to raise.

### Model list

With `fetch_models: true`, `fx models` and the model picker ask the server for `GET {base_url}/models`, with the connection's key and headers, and list its models beside the declared ones. Models only the server lists take `model_defaults`. If the request fails, fx shows the declared models; `fx models` also prints one line that says why. The request waits at most `first_response_ms`, or 30 seconds.

Settings files are limited to 64 KiB and a connection to 256 declared models. For a server with many models, declare only the ones you use and put their shared fields in `model_defaults`.

## Select a connection

`fx provider <name>` saves the selection. The connection needs a model under `models`; without one, fx reports that no model is selected for this connection. Use environment variables for one process:

```bash
FX_PROVIDER=local FX_MODEL=qwen2.5:1.5b fx ask "Read README.md"
```

Project `.fx.json` files cannot define or select custom connections. A private workspace entry in `~/.fx/settings.json` can select one, while its definition remains at the top level.

## Other protocols

For an OpenAI Responses server, set `protocol` to `openai-responses`; fx sends requests to `{base_url}/responses` and keeps no state on the server (`store: false`). For a model whose settings declare effort levels, fx also asks for its reasoning back encrypted, so a later turn can send it again. A model without levels gets no such request, because OpenAI refuses it for models that do not reason; declare a reasoning model's levels to keep its reasoning across turns.

For an Anthropic Messages server, set `protocol` to `anthropic-messages`; fx sends requests to `{base_url}/messages` with `anthropic-version: 2023-06-01` unless `headers` sets that header. For Anthropic's own API, give the key as a header:

```json
{
  "provider": "anthropic",
  "providers": {
    "anthropic": {
      "protocol": "anthropic-messages",
      "base_url": "https://api.anthropic.com/v1",
      "auth": { "type": "none" },
      "headers": { "x-api-key": { "env": "ANTHROPIC_API_KEY" } },
      "model_metadata": {
        "claude-sonnet-4-5": {
          "context_window": 200000,
          "max_output_tokens": 16000,
          "supports_tool_use": true,
          "reasoning_efforts": { "high": { "thinking": { "type": "enabled", "budget_tokens": 8192 } } }
        }
      }
    }
  },
  "models": { "anthropic": "claude-sonnet-4-5" }
}
```

## Compatibility

Custom connections support streaming text, reasoning, and function tools on all three protocols. The server must provide the chat template and tool or reasoning parser required by its model.

Image input requires `supports_vision: true` in the model's metadata. With `vision_model` set, a model that can't read images asks that model instead, through the connection. Usage includes cached prompt tokens and reasoning tokens when the server reports them. When a server counts tokens only in its total, such as Gemini's thinking on Google's OpenAI-compatible endpoint, fx counts them as output and reasoning. Gateway search, credit checks, `/usage` reports, Fast mode, and provider order are unavailable.

When a reply runs out of output tokens, fx asks the model to go on, as with any model. It sends a limit for the rest of the turn when the model's metadata has no `max_output_tokens`, and asks for `low` effort for one step when the model declares `low` below the level in use. See [A reply runs out of output tokens](https://fx.sh/docs/using-fx/troubleshooting.md#a-reply-runs-out-of-output-tokens).

Normal [permission rules](https://fx.sh/docs/configure-fx/permissions.md) still apply. In `auto` mode, reviews use the connection's `reviewer_model`, or its selected model when none is set.

Use `fx status --json` to check the selected endpoint in `provider_endpoint` and the model in `model`. If fx reports a missing credential, set the variable named by `auth.env`. For an HTTP error, check the endpoint's response.

A saved session stays on the connection it started on. If you change that connection's `protocol`, `base_url`, or `auth` afterwards, or remove it, resuming the session sends nothing and says so, and so does the next turn of a session that is open. Change the connection back, or start a new session. Other changes, such as timeouts, headers, or effort levels, apply to the resumed session.

---

[Browse all fx documentation](https://fx.sh/llms.txt)
