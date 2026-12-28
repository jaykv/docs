---
title: "fx ask"
description: "Run noninteractive requests, return JSON, and continue saved sessions."
canonical_url: https://fx.sh/docs/using-fx/fx-ask
markdown_url: https://fx.sh/docs/using-fx/fx-ask.md
latest_stable: v0.0.21
---

# fx ask

`fx ask` runs one noninteractive request and exits. [Connect an account](https://fx.sh/docs/getting-started/authentication.md), then pass a prompt as arguments or pipe it on `stdin`. `-p` is not an fx flag and exits `2`.

```bash
fx ask "explain what this repository does"
```

## Pipe input

Omit prompt arguments to read from `stdin`. Place `--` before a prompt that starts with `-`.

```sh
printf "summarize src/core\n" | fx ask
```

## Return JSON

Pass `--json` to print one JSON object on `stdout`, or `--stream-events` for JSON Lines progress as tools run. Token counts in `usage` are `null` when omitted, and `0` stays `0`.

```bash
fx ask --json "summarize the current changes"
```

```json
{
  "output": "Summary of changes",
  "final_output": "Summary of changes",
  "exit_code": 0,
  "model": "provider/model-id",
  "resolved_provider": "bedrock",
  "session_id": "session-id",
  "steps": 1,
  "tool_calls": [],
  "usage": {
    "input_tokens": 1200,
    "output_tokens": 450
  },
  "notices": []
}
```

## Continue a session

Pass `last`, a session ID, or an absolute profile session folder path to resume in that session's last folder. Saved runs write recovery checkpoints so you can reopen them in `fx ask` or interactive [sessions](https://fx.sh/docs/using-fx/sessions.md).

```bash
fx ask --resume last "now add tests"
```

## Common flags

Model and speed flags persist on the saved session unless you pass `--no-save`, leaving `~/.fx/settings.json` unchanged. Your saved [permission rules](https://fx.sh/docs/configure-fx/permissions.md) apply, and per-request mode flags leave your saved mode unchanged.

| Flag | Behavior |
| --- | --- |
| `--model` | Model ID. Persists on the session. |
| `--provider` | `gateway`, `google`, `codex`, `grok`, or a custom connection. Persists on the session. |
| `--effort` | Reasoning effort when supported. Persists on the session. |
| `--fast` | Enable Fast mode; cancels `--ultrafast`. Persists on the session. |
| `--ultrafast` | Enable the Ultrafast tier on supported AI Gateway models; cancels `--fast`. Persists on the session. |
| `--permission-mode` | `ask`, `auto`, or `full-access` for this request (aliases include `--full-access`). |
| `--json` | Print one JSON object on `stdout`. |
| `--stream-events` | Print JSON Lines events on `stdout`. |
| `--resume target` | Continue `last`, a session ID, or a session folder path. |
| `--image image-path` | Attach an image. Repeat to attach multiple images. |

Read the [fx ask reference](https://fx.sh/docs/using-fx/fx-ask/reference.md) for the full flag list, terminal output, complete `--json` and `--stream-events` schemas, retries, permissions, and exit codes.

---

[Browse all fx documentation](https://fx.sh/llms.txt)
