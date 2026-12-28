---
title: "Custom model connections reference"
description: "Fields, authentication modes, headers, timeouts, protocol details, and limits for custom model connections."
canonical_url: https://fx.sh/docs/configure-fx/custom-model-connections/reference
markdown_url: https://fx.sh/docs/configure-fx/custom-model-connections/reference.md
latest_stable: v0.0.21
---

# Custom model connections reference

[Custom model connections](https://fx.sh/docs/configure-fx/custom-model-connections.md) / Custom model connections reference

Each named connection lives at the top level of `~/.fx/settings.json` and defines the endpoint, authentication, timeouts, headers, and model metadata. For Ollama and OpenRouter setup examples, see [custom model connections](https://fx.sh/docs/configure-fx/custom-model-connections.md).

## Connection fields

| Field | Required | Description |
| --- | --- | --- |
| `protocol` | Yes | `openai-chat-completions`, `openai-responses`, or `anthropic-messages`. |
| `base_url` | Yes | API prefix. fx appends `/chat/completions`, `/responses`, or `/messages`. |
| `auth` | Yes | Authentication variant: `none`, `bearer` (`env` or `file`), or `command`. See [authentication](#authentication). |
| `tool_choice_mode` | No | `omit` by default. Set to `send` when the server supports tool-choice controls. |
| `reviewer_model` | No | Model used for automatic permission reviews. Defaults to the selected model. |
| `title_model` | No | Model that names a new session from its first prompt. Without it, fx derives the title from the prompt. |
| `vision_model` | No | Model that reads images when the selected model cannot. Enables image fallback for the connection across all three protocols. |
| `headers` | No | Extra request headers, each read from an environment variable when sending a request. |
| `timeouts` | No | Request wait limits in milliseconds. See [timeouts](#timeouts). |
| `fetch_models` | No | Set to `true` to query the server's model list. Off by default. See [model list](#model-list). |
| `model_defaults` | No | Default metadata applied to any model on the connection that doesn't set a field itself. |
| `model_metadata` | No | Limits, capabilities, effort levels, and request fields keyed by model ID. |

Connection names start with a letter, use letters, digits, underscores, or hyphens, and can be up to 64 bytes. The built-in names `gateway`, `codex`, and `grok` are reserved and fail to load; `google` is skipped with a warning (shown in `fx doctor config`), so rename any connection called `google`.

`base_url` requires HTTPS except for loopback addresses (`localhost`, `127.0.0.1`, and `[::1]`), and rejects user names, passwords, queries, and fragments. Unknown fields anywhere inside a connection fail to load so typos are caught early.

### Authentication

`auth` accepts four variants:

- **None:** `{ "type": "none" }` sends no `Authorization` header.
- **Bearer (environment variable):** `{ "type": "bearer", "env": "VAR_NAME" }` reads the bearer token from `VAR_NAME` when sending a request.
- **Bearer (key file):** `{ "type": "bearer", "file": "name.key" }` reads the token from a private, owner-only regular `.key` file directly inside `~/.fx/` (no paths, symlinks, hard links, or ACLs; up to 8 KiB). Native macOS and Linux only; unsupported in `libfx`.
- **Command helper:** `{ "type": "command", "command": ["program", "..."] }` runs a helper on each request with an `argv` array of 1 to 16 non-empty strings (up to 1,024 bytes each) and no shell. In `~/.fx/settings.json`, the program must be a bare name or an absolute path.

### Model metadata

| Field | Description |
| --- | --- |
| `context_window` | Context limit used for automatic compaction. |
| `max_output_tokens` | Maximum response length in tokens. Must be smaller than `context_window` when both are set. |
| `supports_tool_use` | Whether the model supports function tools. |
| `supports_vision` | Set to `true` for a model that accepts images. When `false`, fx routes images through `vision_model` if configured. |
| `reasoning_efforts` | Ordered map of effort levels and the request fields each level adds. See [effort levels](#effort-levels). |
| `request` | Extra fields fx adds to every request for this model, such as `temperature` or server-specific options. |
| `output_limit_field` | `max_tokens` (default) or `max_completion_tokens`. Applies to `openai-chat-completions` only. |

`model_defaults` accepts the same fields. Each model's own entry overrides the default for that field.

`fx models` lists declared IDs, plus server-returned IDs when `fetch_models` is `true`. You can select an unlisted ID as long as the endpoint recognizes it. Without `context_window`, fx cannot calculate its automatic compaction threshold.

### Effort levels

Each key under `reasoning_efforts` is the name passed to `/effort`, `--effort`, and the `effort` setting. Its value is the JSON object fx merges into the request:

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

Match the shape your server expects. For example, use `{ "reasoning": { "effort": "high" } }` for OpenAI Responses, or `{ "thinking": { "type": "enabled", "budget_tokens": 8192 } }` for Anthropic Messages.

fx sends an effort level only when the model declares it. If the active effort isn't declared, fx omits it and warns once per session.

### Request fields

fx merges `request` fields first, then the selected effort level's fields; when both set the same key, the effort level wins. Each JSON fragment holds at most 32 fields and 16 KiB, and each model can declare at most 16 effort levels.

Fragments cannot set fields fx writes itself. Settings that do fail to load with the offending path, such as `providers.local.model_metadata.m.request.messages: fx writes this field itself; remove it`:

| Protocol | Fields fx writes |
| --- | --- |
| `openai-chat-completions` | `model`, `messages`, `stream`, `stream_options`, `tools`, `tool_choice`, `parallel_tool_calls`, `max_tokens`, `max_completion_tokens`, `response_format` |
| `openai-responses` | `model`, `input`, `instructions`, `stream`, `store`, `tools`, `tool_choice`, `parallel_tool_calls`, `max_output_tokens`, `include`, `text` |
| `anthropic-messages` | `model`, `messages`, `system`, `stream`, `tools`, `tool_choice`, `max_tokens` |

### Router example

This `~/.fx/settings.json` example configures a router with an organization header, custom timeouts, model discovery, and a dedicated title model:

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

fx reads each header value from its environment variable at request time, never writes it to disk, and masks it in error output like an API key. If a variable is unset or empty, the request fails before sending and names the header, connection, and variable.

Each connection allows at most 16 headers (up to 64 bytes per name). Nine transport headers are reserved (case-insensitive) and cannot be set: `Authorization`, `Content-Type`, `Content-Length`, `Host`, `Accept`, `Accept-Encoding`, `User-Agent`, `Connection`, and `Transfer-Encoding`.

### Timeouts

Each timeout is a whole number of milliseconds from `1` to `86400000` (24 hours):

| Field | Default | What it bounds |
| --- | --- | --- |
| `connect_ms` | 30 seconds | Opening the connection. |
| `first_response_ms` | 120 seconds | Waiting for the response to start. Raise this for local models that load on first use. |
| `stall_ms` | 600 seconds | Silence after the response starts. |

When a timeout expires, that attempt ends and fx retries it using the standard retry policy. When `first_response_ms` expires, the error names the connection, elapsed wait time, and setting so you know which value to raise.

Press `escape` twice to interrupt an active turn at any time, including during a timed retry wait. Pressing `escape` once cancels only while waiting on a user recovery prompt.

### Model list

`fx models` (and `fx models ls`) lists the active provider's models first, followed by each inactive custom connection's declared models (such as `[models] local (settings): 1 declared` or `no models declared`) without sending a network request for inactive connections. When at least one inactive custom connection exists, `--json` adds a `connections` array.

With `fetch_models: true`, `fx models` and the model picker send `GET {base_url}/models` using the connection's auth and headers, then list returned models alongside declared ones. Models returned only by the server inherit `model_defaults`. If the request fails, fx still shows declared models and `fx models` prints a one-line reason.

The `GET {base_url}/models` request waits up to `first_response_ms` when set, or 30 seconds when `first_response_ms` is omitted (separate from the 120-second default for model requests).

Settings files can be up to 64 KiB, with at most 32 connections and 256 declared models per connection. For servers with large catalogs, declare only the models you use and place shared fields in `model_defaults`.

## Select a connection

Run `fx provider name` to save the connection as active. When `models.name` is omitted, fx selects the first model declared in `model_metadata` and saves it under `models.name`. If neither exists, fx reports that no model is selected for that connection.

In interactive sessions, `/provider` lists custom connections from `~/.fx/settings.json` after built-in providers. Selecting one switches and saves immediately, picking the first declared model if none is saved. If no model is declared or saved, or if credentials are unavailable (such as an unset `auth.env` variable), fx keeps your current provider and shows a warning or error.

Use environment variables to override the connection for one process:

```bash
FX_PROVIDER=local FX_MODEL=qwen2.5:1.5b fx ask "Read README.md"
```

Project `.fx.json` files cannot define or select custom connections. Private workspace entries in `~/.fx/settings.json` can select a connection defined at the top level.

## Other protocols

For an OpenAI Responses server, set `protocol` to `openai-responses`. fx sends requests to `{base_url}/responses` with `store: false` so no state stays on the server. When a model declares effort levels, fx also requests encrypted reasoning so later turns can pass it back. Models without declared effort levels omit that request because OpenAI rejects it on non-reasoning models.

For an Anthropic Messages server, set `protocol` to `anthropic-messages`. fx sends requests to `{base_url}/messages` with `anthropic-version: 2023-06-01` unless `headers` sets a different version. When `max_output_tokens` is omitted, fx sends `max_tokens: 16384` by default (up from `4096` in `v0.0.21`). For Anthropic's API, pass the key in `headers`:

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

Custom connections support streaming text, reasoning, and function tools on all three protocols. The server must supply the chat template and any tool or reasoning parser the model needs.

Custom connections have no default vision helper model. Image input requires `supports_vision: true` on the model, or `vision_model` set on the connection to handle images for models that cannot read them. Usage counts cached prompt tokens and reasoning tokens when reported; when a server reports thinking tokens only in its total (such as Gemini on Google's OpenAI-compatible endpoint), fx counts them as output and reasoning.

Gateway search, credit checks, `/usage` reports, Fast mode, Ultrafast mode, and provider order are unavailable on custom connections. On `anthropic-messages`, `prompt_caching` requests are rejected.

When a reply runs out of output tokens, fx asks the model to continue. It sends a token limit for the rest of the turn when the model omits `max_output_tokens`, and steps down to `low` effort for one step when the model declares `low` below the active level. See [a reply runs out of output tokens](https://fx.sh/docs/using-fx/troubleshooting/reference.md#a-reply-runs-out-of-output-tokens).

Standard [permission rules](https://fx.sh/docs/configure-fx/permissions.md) apply. In `auto` mode, reviews run on `reviewer_model`, or on the selected model when `reviewer_model` is omitted.

Run `fx status --json` to inspect the active endpoint in `provider_endpoint` and model in `model`. If fx reports a missing credential, verify your configured `auth` source: set the variable named by `auth.env`, check that `~/.fx/name.key` exists and is readable only by you (such as `chmod 600` with no links or ACLs) for `auth.file`, or confirm your `auth.command` helper runs and prints a token.

Saved sessions stay bound to the connection they started on. If you remove that connection or change its `protocol`, `base_url`, or `auth`, resuming the session or sending the next turn fails without sending a request. Restore the connection or start a new session. Changes to timeouts, headers, and effort levels apply to resumed sessions.

---

[Browse all fx documentation](https://fx.sh/llms.txt)
