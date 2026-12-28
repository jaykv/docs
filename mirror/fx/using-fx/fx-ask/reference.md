---
title: "fx ask reference"
description: "Flags, terminal output, JSON and streaming schemas, retries, permissions, and exit codes for fx ask."
canonical_url: https://fx.sh/docs/using-fx/fx-ask/reference
markdown_url: https://fx.sh/docs/using-fx/fx-ask/reference.md
latest_stable: v0.0.21
---

# fx ask reference

[fx ask](https://fx.sh/docs/using-fx/fx-ask.md) / fx ask reference

`fx ask` runs one noninteractive request and exits. Pass a prompt as arguments or on `stdin`; `-p` is not an fx flag and exits `2`.

## Flags

| Flag | Type | Default | Behavior |
| --- | --- | --- | --- |
| `--permission-mode` | string | saved mode | `ask`, `auto`, or `full-access` for this request. Aliases: `--ask`, `--auto`, `--full-access`, `--yolo`. |
| `--provider` | string | saved provider | `gateway`, `google`, `codex`, `grok`, or a custom connection. Persists on the session. |
| `--model` | string | saved model | Model ID. Persists on the session. |
| `--effort` | string | saved effort | Reasoning effort when supported. Persists on the session. |
| `--fast`, `--no-fast` | bool | saved setting | Toggle Fast mode; cancels `--ultrafast`. Persists on the session. |
| `--ultrafast`, `--no-ultrafast` | bool | saved setting | Toggle the Ultrafast tier; cancels `--fast`. Persists on the session. |
| `--provider-order` | string | unset | Comma-separated AI Gateway routing preference for this request. |
| `--provider-strict`, `--no-provider-strict` | bool | saved setting | Restrict AI Gateway requests to `--provider-order`, or clear it. |
| `--image image-path` | path | none | Attach an image. Repeat to attach multiple images. |
| `--system prompt-text` | string | built-in | Replace the built-in base prompt for this request. |
| `--json` | bool | `false` | Print one JSON object on `stdout`. |
| `--stream-events` | bool | `false` | Print JSON Lines events on `stdout`. |
| `--quiet` | bool | `false` | Suppress assistant text (`--json` and `--stream-events` override it). |
| `--prompt-permissions` | bool | `false` | Allow `stderr` Y/N prompts when `stdin` is a TTY. |
| `--timeout seconds` | int | none (`null`) | Per-shell-command timeout in seconds. |
| `--config key=value` | string | none | Override a setting for this request. Repeat for multiple keys. |
| `--no-save` | bool | `false` | Skip saving the session. Incompatible with `--resume`. |
| `--no-color` | bool | `false` | Disable TTY color and hyperlinks. |
| `--resume target` | string | none | Continue `last`, a session ID, or a session folder path in its last folder. |
| `--` | separator | none | Treat all remaining arguments as prompt text. |

## Prompts, models, and config

Omit prompt arguments to read from `stdin`, and place `--` before any prompt that starts with `-`:

```sh
printf "summarize src/core\n" | fx ask
```

Passing `--system` replaces the built-in base prompt while keeping tool, skill, runtime, and [project instructions](https://fx.sh/docs/configure-fx/project-instructions.md) (`AGENTS.md`). Repeat `--image` to attach [images](https://fx.sh/docs/capabilities/vision.md):

```sh
fx ask --image ./ui.png "describe this interface"
```

Model and speed flags marked as persisting leave your `~/.fx/settings.json` defaults unchanged, and save on the session for later `--resume` runs unless you pass `--no-save`. Set `FX_PROVIDER` to pick a provider across every run. See [custom model connections](https://fx.sh/docs/configure-fx/custom-model-connections.md) and [AI Gateway routing](https://fx.sh/docs/configure-fx/models/reference.md#ai-gateway-routing).

`--ultrafast` selects OpenAI's higher-priced tier on supported [AI Gateway models](https://fx.sh/docs/configure-fx/models/reference.md#ultrafast-mode). It overrides `FX_ULTRAFAST`, the last speed flag wins, and `--no-ultrafast` disables a saved profile or resumed-session setting. If AI Gateway doesn't confirm Ultrafast, fx warns on `stderr`. Neither exit `0` nor `ultrafast_requested` in `fx status --json` proves it was served.

```sh
FX_PROVIDER=gateway fx ask --model openai/gpt-6-astra --ultrafast "Review this change"
```

### Override a setting for one request

```sh
fx ask --config max_agent_steps=20 --config fast_mode=on "fix the failing test"
```

`--config` accepts any [`fx config set`](https://fx.sh/docs/configure-fx/configuration.md) key without saving it; when a key is repeated, the last value wins. It overrides settings files and `.fx.json`, and yields to dedicated flags such as `--no-fast` and environment variables such as `FX_MAX_AGENT_STEPS`. Keys that `fx config set` refuses, such as `permission_mode` or model choices, exit `2`. Use `/settings` in interactive sessions instead.

## Terminal output

On a TTY, `fx ask` prints a single header line with the fx version, active model (including effort and speed), and `fx ask --help`. It doesn't echo your prompt. While running, it shows a temporary `• Working` line (switching to `• Thinking` during reasoning) and clears it before output, tool progress, errors, or exit. Output appends to scrollback without repainting on resize.

`fx ask` never plays notification sounds or rings the terminal bell, even when `sound` is enabled. Passing `--no-color`, setting `NO_COLOR`, or running with `TERM=dumb` strips color and hyperlinks. When `stdout` is redirected, fx writes raw Markdown and keeps diagnostics on `stderr`. `--json` and `--stream-events` override `--quiet`; if you pass both, the last one wins.

## Use `fx ask` in scripts

```sh
fx ask --json "summarize the current changes"
```

```json
{
  "output": "Assistant Markdown",
  "final_output": "Final assistant response",
  "exit_code": 0,
  "model": "provider/model-id",
  "resolved_provider": "bedrock",
  "session_id": "session-id",
  "steps": 1,
  "tool_calls": [
    {
      "name": "read_file",
      "status": "success",
      "call_id": "call_1",
      "arguments": { "path": "README.md" },
      "started_at": "2026-12-28T07:00:00Z",
      "ended_at": "2026-12-28T07:00:00Z",
      "duration_ms": 2,
      "result": { "text": "# Example\n", "bytes": 10, "truncated": false }
    }
  ],
  "usage": {
    "input_tokens": 1200,
    "output_tokens": 450
  },
  "notices": []
}
```

### Top-level JSON fields

Fields marked with `?` are omitted when absent.

| Field | Type | Description |
| --- | --- | --- |
| `output` | `string` | Accumulated assistant Markdown. |
| `final_output` | `string` | Completed final reply, or `""`. |
| `partial`? | `true` | Present when a failed run wrote non-empty text with no final reply. |
| `exit_code` | `number` | `0`, `1`, or `2`. |
| `model` | `string` | Requested model, or `""` before resolution. |
| `served_model`? | `string` | Answering model of the last call when it differs from `model`. |
| `resolved_provider` | `string\|null` | Last AI Gateway provider, or `null`. |
| `session_id` | `string` | Session ID, or `""` with `--no-save`. |
| `steps` | `number` | Completed agent steps. |
| `tool_calls` | `array` | Tool call entries. See [`tool_calls[]`](#tool_calls). |
| `usage` | `object` | Main-agent `input_tokens` and `output_tokens` (`number\|null`; `0` stays `0`), plus optional `cache_read_tokens` and `cache_write_tokens`. |
| `subagents`? | `array` | Present only when a subagent ran during this command. |
| `error`? | `string` | Error name, such as `MissingCredentials` or `InvalidAskArgs`. |
| `auth_failure`? | `object` | `{source, reason, http_status?}`, where `source` identifies the credential (such as `fx login` or `AI_GATEWAY_API_KEY`) and `reason` is `http_unauthorized` or `credential_refresh_failed`. |
| `recovery`? | `object` | Present when the last request retried or stopped. |
| `notices` | `array` | `[{topic, tone, text}]`, capped at `100` entries with `text` `<= 2,000` bytes. |
| `notices_dropped`? | `number` | Present when `> 0`. |

`usage` sums main-agent completions, including tokens spent before an error, and excludes helper-model, provider-tool, and subagent usage. Check [`fx usage`](https://fx.sh/docs/using-fx/usage-and-costs.md) for total spend.

### `tool_calls[]`

Every entry includes `name`, `status` (`"success"` or `"error"`), `call_id`, and `arguments` (an object, or `null` if non-object, malformed, or too deeply nested). Optional fields include:

| Field | Type | Description |
| --- | --- | --- |
| `started_at`, `ended_at` | `string\|null` | ISO 8601 UTC timestamps. |
| `duration_ms` | `number` | Elapsed milliseconds (`>= 0`). |
| `result` | `object` | `{text, bytes, truncated}`, where `bytes` is the full size. |
| `action` | `string` | For `shell`: `"run"`, `"interact"`, or `"stop"`. |
| `error` | `object` | `{category, code}`, with category `rejected`, `command_failed`, `tool_failed`, or `runtime_failed` (default `code` is `"tool_failed"`). |
| `command_result` | `object` | Structured result for a shell command. |
| `question` | `string` | Prompt text when the call asked a question. |
| `web_search` | `object` | `{searches, duration_ms}`. |
| `web_fetch` | `object` | `{url, bytes, status, duration_ms, cache_hit, artifact}`, where `artifact` is `none`, `stored`, or `unavailable`. |

Masking and truncation apply to both `--json` and `--stream-events`. Secret-named JSON keys are replaced with `[REDACTED]` or `[redacted]`. String values in `arguments` and `result.text` cap at `4,096` bytes, and `result.truncated` is `true` if output was cut for length or a secret. Free text in `result.text`, string arguments, `command_result.command`, `tool_start.target`, and `tool_end.error` stops before the first line naming a secret (such as `api_key` or `token`) with `…[cut before a secret-named field; <N> more bytes]`.

### `subagents` and `recovery`

`subagents` lists each [subagent](https://fx.sh/docs/capabilities/subagents.md) that worked during this command, in first-run order, as `{name: string|null, id, usage}`. Even after `--resume`, it covers only this command; stopped subagents count finished replies. `id` matches `fx session session-id/name` and `fx sessions --live --json`, and reusing a closed name produces a new `id`. `fx ask` waits for all subagents (each report runs a turn). Runs with `--no-save` can't start subagents.

`recovery` holds `state` (`recovered`, `failed`, or `need_user`), `attempt`, and optional `cause`, `need`, and `message`. Possible `cause` values are `offline`, `dropped`, `server`, `rate_limited`, `too_long`, `rejected`, `sign_in`, `quota`, `daily_limit`, `content_filter`, `unreadable`, `refused`, and `not_sent`. Possible `need` values are `sign_in`, `quota`, `content_filter`, `rejected`, `too_long`, and `daily_limit`.

```sh
#!/bin/sh
result=$(mktemp)
trap 'rm -f "$result"' EXIT

if fx ask --json --no-save "Summarize this repository without editing files" > "$result"; then
  jq -r '.final_output' "$result"
else
  status=$?
  cat "$result" >&2
  exit "$status"
fi
```

### Exit codes

| Code | Meaning |
| --- | --- |
| `0` | Success. |
| `1` | Request failed, missing credentials, retry budget exhausted, or `need_user`. |
| `2` | Usage error: unknown flag, `--no-save` with `--resume`, refused `--config`, removed `--resume-id` or `-p`, or a non-session `--resume` folder. |
| `130` | `SIGINT` (`ctrl+c`). No `--json` object or `result` line is written. |
| `143` | `SIGTERM`. Earlier JSON Lines entries stay; no `--json` object or `result` line is written. |

When `fx ask` receives `SIGTERM` or `SIGHUP`, it saves the active turn cleanly and leaves it open so `fx --resume your-session-id` continues where it stopped (`fx ask --resume` doesn't resend it automatically). `SIGINT` (`ctrl+c`) cancels the turn unless `fx ask` already received a close signal.

### Stream events as they happen

`--stream-events` writes JSON Lines on `stdout` so scripts can track progress and capture `session_id` on an early stop. Assistant text appears only in the final `result` event.

| `type` | Fields | When |
| --- | --- | --- |
| `turn_start` | `session_id`, `model`, `provider` | Before the first turn. |
| `tool_start` | `call_id`, `name`, `target`, `arguments`, `started_at` | When a tool starts. |
| `tool_end` | `call_id`, `name`, `status`, `ended_at`, `duration_ms`, `error`? | When a tool ends. |
| `result` | Same schema as `--json` | Last event, including on errors. |

In `tool_start`, `target` is safe, workspace-abbreviated, and `<= 120` bytes; `arguments` is masked or `null`; `started_at` is ISO 8601 UTC or `null`. In `tool_end`, `status` is `completed`, `denied`, `cancelled`, `failed`, or `deferred` (which differs from `tool_calls[].status`), `ended_at` is UTC or `null`, and `error` is masked when present.

This example shows a single-tool run in JSON Lines format:

```text
{"type":"turn_start","session_id":"abc123","model":"provider/model-id","provider":"gateway"}
{"type":"tool_start","call_id":"call_1","name":"shell","target":"make test","arguments":{"action":"run","command":"make test"},"started_at":"2026-12-28T07:00:00Z"}
{"type":"tool_end","call_id":"call_1","name":"shell","status":"completed","ended_at":"2026-12-28T07:00:01Z","duration_ms":1000}
{"type":"result","output":"All tests passed.","final_output":"All tests passed.","exit_code":0,"model":"provider/model-id","resolved_provider":"bedrock","session_id":"abc123","steps":1,"tool_calls":[],"usage":{"input_tokens":100,"output_tokens":20},"notices":[]}
```

The sample `result` line abbreviates `tool_calls` as `[]`. Real runs populate `tool_calls` with the run's calls, matching `--json`.

## Retries and requests that need you

| Condition | Behavior |
| --- | --- |
| Transient failure | Retries like the interactive shell and logs waits to `stderr` (such as `[notice] Gateway error · retrying in 8s (try 5)`) for up to `5` minutes from the first failure, then exits `1` with `recovery.state` set to `"failed"`. Cancel with `ctrl+c` ([exit codes](#exit-codes)). |
| Output-token cutoff | Prompts the model to continue and fails after 3 consecutive cut replies. Read [output-token recovery](https://fx.sh/docs/using-fx/troubleshooting/reference.md#a-reply-runs-out-of-output-tokens). |
| Content filter | Resends immediately up to `3` times (such as `[notice] Blocked by the content filter · retrying (1/3)`) and fails on the 4th block. |
| Action required | Out of credits, usage limit, 4th content-filter block, rejected request, over-length conversation, or refused credential exits `1` immediately with the reason on `stderr`. |

## Continue a session

```sh
fx ask --resume last "now add tests"
```

Pass `last`, a session ID, or an absolute profile session folder path. `fx ask` runs in that session's last folder. When resuming by ID or folder path from another directory, `fx ask` loads that folder's settings, instructions, and tools, and prints `fx ask: working in <folder>, this session's folder` to `stderr`. Any relative `--add-dir` path still resolves from the launch folder.

If the saved folder is gone, `fx ask` runs in your current folder, moves the session there, and prints `fx ask: <folder> no longer exists · this session now works in <here>` to `stderr`. `--resume-id` was removed and exits `2` with `use --resume <id>`. Saved runs write recovery checkpoints so you can resume them in `fx ask` or interactive [sessions](https://fx.sh/docs/using-fx/sessions.md).

## Permissions

Your saved [permission rules](https://fx.sh/docs/configure-fx/permissions.md) apply, and per-request mode flags leave your saved mode unchanged. Plain TTY runs can prompt on `stderr`. `--json`, `--stream-events`, and `--quiet` suppress prompts unless you pass `--prompt-permissions` with TTY `stdin`; piped or redirected input can't approve actions. Non-terminal modes disable MCP elicitation.

`auto` mode holds flagged actions and returns guidance, while `--full-access` disables fx permission checks. See [permission troubleshooting](https://fx.sh/docs/using-fx/troubleshooting/reference.md#fx-stops-before-running-a-tool), or run `fx ask --help`.

---

[Browse all fx documentation](https://fx.sh/llms.txt)
