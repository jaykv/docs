---
title: "fx ask"
description: "Run noninteractive requests, return JSON, and continue saved sessions."
canonical_url: https://fx.sh/docs/using-fx/fx-ask
markdown_url: https://fx.sh/docs/using-fx/fx-ask.md
latest_stable: v0.0.20
---

# fx ask

> **Dev channel note:** Latest stable release is v0.0.20. Items on this page marked `(dev channel only, ships in v...)` are not in v0.0.20 yet and require `fx upgrade --channel dev`. Check `fx --version` before using them.

`fx ask` runs one noninteractive request and exits. [Connect an account](https://fx.sh/docs/getting-started/authentication.md), then run it from your project directory:

```bash
fx ask "explain what this repository does"
```

## Pass a prompt to `fx ask`

Pass the prompt as command arguments. In a shell script, `printf` can send generated prompt text to `fx ask` through standard input (`stdin`):

```bash
printf "summarize src/core\n" | fx ask
```

Put `--` before a prompt that starts with a dash; every argument after it is prompt text.

Use `--image <path>` to attach an image. Repeat the flag to attach multiple images.

Use `--system <text>` to replace fx's built-in system prompt for one request. [Project instructions](https://fx.sh/docs/configure-fx/project-instructions.md), such as `AGENTS.md`, still apply.

```bash
fx ask --image ./ui.png "describe this interface"
```

See [Vision](https://fx.sh/docs/capabilities/vision.md) for supported formats and image routing.

## Choose the model

Use `--model` for one request:

```bash
fx ask --model <model-id> "Review this change"
```

Add `--effort high` or `--fast` if the model supports them. For a supported OpenAI model through AI Gateway, `--ultrafast` requests the higher-priced Ultrafast tier instead.

The flags do not change your saved defaults. Use `--provider <name>` when the request should use another provider: `gateway`, `google`, `codex`, `grok`, or the name of a [custom connection](https://fx.sh/docs/configure-fx/custom-model-connections.md). Setting `FX_PROVIDER` does the same for every run.

For AI Gateway, `--provider-order` sets a routing preference and `--provider-strict` prevents fallback outside it. See [AI Gateway routing](https://fx.sh/docs/configure-fx/models.md#ai-gateway-routing).

### Request Ultrafast

[Ultrafast](https://fx.sh/docs/configure-fx/models.md#ultrafast-mode) uses a higher-priced OpenAI service tier. Select a model whose AI Gateway catalog advertises Ultrafast pricing, then opt in for one run:

```sh
FX_PROVIDER=gateway fx ask --model openai/gpt-6-astra --ultrafast "Review this change"
```

Use `--no-ultrafast` to disable a profile or resumed-session request. These flags override `FX_ULTRAFAST` and leave saved defaults unchanged. `--fast` and `--ultrafast` turn each other off, so when you pass more than one speed flag, the last one wins.

If Gateway does not confirm the requested tier, fx writes a warning to stderr. Neither a successful run nor `ultrafast_requested` in `fx status --json` proves that the provider served Ultrafast.

## Override a setting for one request

Use `--config key=value` to change a setting for one request without saving it. It takes the same keys and values as [`fx config set`](https://fx.sh/docs/configure-fx/configuration.md):

```bash
fx ask --config max_agent_steps=20 --config fast_mode=on "fix the failing test"
```

Repeat `--config` for each setting. If a key appears twice, the last value wins. A `--config` value replaces the one in your settings files and `.fx.json`, but a dedicated flag such as `--no-fast` and an environment variable such as `FX_MAX_AGENT_STEPS` still take precedence.

`--config` refuses the keys that `fx config set` refuses, such as `permission_mode` and model choices. Use `--permission-mode` or `--model` for those. Interactive sessions don't take `--config`; change their settings with `/settings`.

## Terminal output

In a terminal, `fx ask` starts with a single header line showing the fx version, active model (plus effort and speed mode when set), and `fx ask --help`. It does not repeat your prompt back.

While waiting for the model to reply or run tools, `fx ask` shows a temporary `• Working` (dev channel only, ships in v0.0.21) line. When the provider signals that the model is reasoning, the line changes to `• Thinking`. `fx ask` clears the line before printing output, tool progress, an error, or exit status. Output appends directly to scrollback without clearing or repainting earlier lines when the terminal resizes.

`fx ask` never plays notification sounds or rings the terminal bell, even when `sound` settings are enabled for interactive sessions.

Use `--no-color`, `NO_COLOR`, or `TERM=dumb` to keep the layout without colors or hyperlinks.

## Use `fx ask` in scripts

For shell scripts and CI, redirect standard output (`stdout`) to receive raw assistant Markdown without the terminal header or styling. Progress and diagnostics remain on standard error (`stderr`). Add `--quiet` to print no assistant text when only the exit status matters; `--json` takes precedence over it.

Use `--json` when a program needs structured fields instead of Markdown:

```bash
fx ask --json "summarize the current changes"
```

The command returns one JSON object:

```json
{
  "output": "Assistant Markdown",
  "final_output": "Final assistant response",
  "exit_code": 0,
  "model": "provider/model-id",
  "resolved_provider": "bedrock",
  "session_id": "session-id",
  "steps": 1,
  "usage": {
    "input_tokens": 1200,
    "output_tokens": 450
  },
  "tool_calls": [
    {
      "name": "read_file",
      "status": "success"
    }
  ]
}
```

`exit_code` matches the command's exit status: `0` on success, `1` when the request fails, and `2` for a usage mistake, such as an unknown flag or `--no-save` with `--resume`. A failure can include an `error` field with the error's name. Tool calls always include `name` and `status`; some tools include additional result fields.

`output` includes the assistant text produced during the request. `final_output` contains the completed final response, or an empty string when no final response completed. When a run fails after the model wrote some text and no final answer, the result has `"partial": true`; otherwise the field is left out.

`resolved_provider` identifies the AI Gateway provider that served the last model request. It is `null` when the provider does not report routing.

`usage.input_tokens` and `usage.output_tokens` sum the counts reported by main-agent completions, including usage recorded before an error. A count is `null` when no completion reported it; reported zero remains `0`.

When the provider reports caching, `usage.cache_read_tokens` and `usage.cache_write_tokens` include its cached-read and cache-write counts. These fields are omitted when the provider does not report them. These totals exclude helper-model and provider-tool usage. They also exclude subagent usage, which `subagents` lists apart. Use [`fx usage`](https://fx.sh/docs/using-fx/usage-and-costs.md) for the usage and spend your provider reports.

When a [subagent](https://fx.sh/docs/capabilities/subagents.md) did work in the request, the result also has a `subagents` array. It has one entry for each subagent that worked, in the order each first ran, with its `name`, its session `id`, and its `usage`. `name` is `null` for a subagent saved with no name. `fx session <session-id>/<name>` shows the same `id`, as `fx sessions --live --json` does for a running subagent. Each subagent gets a new `id` when it starts, so a subagent that reuses a closed one's name has a different `id`. An entry's `usage` has the same fields as the result's. An input or output count is `null` when none of that subagent's completions reported it, and a cache count is left out.

```json
{
  "subagents": [
    {
      "name": "reviewer",
      "id": "kDPnDOOoZFZX",
      "usage": {
        "input_tokens": 7000,
        "output_tokens": 70,
        "cache_read_tokens": 700
      }
    }
  ]
}
```

The counts cover this command only. A subagent that worked in an earlier run and works again after `--resume` shows only its usage since the command started, and a subagent that was stopped shows the usage of the replies it finished. When no subagent did work, `subagents` is absent.

When fx had to retry or stop the last model request, `recovery` reports how it ended. Its `state` is `recovered` after a retry succeeded, `failed` when the request ended on an error, or `need_user` when it [needs you](#retries-and-requests-that-need-you). `attempt` counts the sends, `cause` names the last failure fx retried or waited on, such as `dropped`, `server`, or `rate_limited`, `message` carries fx's status text when there is one, and a `need_user` result names what it needs in `need`, such as `quota`, `daily_limit`, `content_filter`, `rejected`, or `too_long`. When the provider refuses your credential, `auth_failure` names the credential's `source`, such as `fx login` or `AI_GATEWAY_API_KEY`, the `reason`, and the `http_status` when there is one.

In a script, check the command's exit status before using the reply. This example needs `jq`:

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

Add `--no-save` for a run that should not create a session. In JSON output, `session_id` is an empty string. `--no-save` cannot be combined with `--resume`.

Use `--timeout <seconds>` to cap how long each shell command the agent runs can take.

When the agent starts [subagents](https://fx.sh/docs/capabilities/subagents.md), `fx ask` waits until every one of them has finished. Each subagent's report runs as another turn before the command exits. Subagents need a saved session, so a `--no-save` run can't start them.

### Stream events as they happen

Add `--stream-events` to get JSON Lines while the request runs. fx writes one JSON object per line to standard output (`stdout`) as each event happens, so a script can follow progress and keep the `session_id` even when the run is stopped early. `--stream-events` does not conflict with `--json` or `--quiet`. When `--json` and `--stream-events` are both given, the last one wins. `--quiet` does not change either mode: progress and diagnostics stay on standard error (`stderr`).

| Type | Fields | When |
| --- | --- | --- |
| `turn_start` | `session_id`, `model`, `provider` | Before the first model turn starts. |
| `tool_start` | `call_id`, `name`, `target` | When a tool call starts. `target` is a short, terminal-safe description of the call, abbreviated for the workspace and at most 120 bytes. |
| `tool_end` | `call_id`, `name`, `status`, and `error` when the call did not complete and fx has a message for it | When a tool call ends. `status` is a final status such as `completed` or `failed`. |
| `result` | The same fields as the `--json` output | Last, when the run finishes, including a run that ends in an error. |

Assistant text does not stream as separate lines. It appears in the `result` line.

```jsonl
{"type":"turn_start","session_id":"<session id>","model":"<model>","provider":"<provider>"}
{"type":"tool_start","call_id":"<call id>","name":"shell","target":"<target>"}
{"type":"tool_end","call_id":"<call id>","name":"shell","status":"completed"}
{"type":"result","output":"...","final_output":"...","exit_code":0}
```

The `result` line also has the other `--json` fields, which the example leaves out.

If a run is stopped with `SIGTERM`, fx keeps the `turn_start` and `tool_start` lines it already printed, writes no `result` line, and exits with `143`. After `SIGINT`, it exits with `130`.

## Retries and requests that need you

`fx ask` retries network and provider failures like the interactive shell, and prints each wait to stderr, such as `[notice] Gateway error · retrying in 8s (try 5)`. It keeps retrying for up to 5 minutes after a request first fails. Then the run ends with exit status `1` and the reason on stderr, and with `--json`, `recovery` has `state` `failed` and a `cause` such as `server`. Press `ctrl+c` to stop it, and the shell reports exit status `130`, or `143` after `SIGTERM`. With `--json`, an interrupted run writes no result.

A reply that runs out of output tokens doesn't end the run: fx asks the model to go on, as in the interactive shell, and exits with an error only after the third cut reply in a row. See [A reply runs out of output tokens](https://fx.sh/docs/using-fx/troubleshooting.md#a-reply-runs-out-of-output-tokens).

A reply that the content filter blocks is sent again at once, up to three times in a row, and stderr shows a notice for each resend, such as `[notice] Blocked by the content filter · retrying (1/3)`.

`fx ask` can't wait for you. When a request needs you, such as when you're out of credits or reach a usage limit, the content filter blocks the reply a fourth time in a row, the provider rejects it, the conversation is too long for the model, or the provider refuses your credential, the run ends at once with exit status `1` and the reason on stderr. With `--json`, the result has `"exit_code": 1`.

## Continue a session with `fx ask`

Use `--resume last` to continue the latest session for the current workspace:

```bash
fx ask --resume last "now add tests"
```

You can pass a session ID instead of `last`. Saved `fx ask` runs write recovery checkpoints as they progress, so you can reopen an interrupted run in `fx` or continue it with `fx ask --resume`. See [Sessions](https://fx.sh/docs/using-fx/sessions.md) to inspect sessions or recover an interrupted response.

## Handle permissions in noninteractive runs

Set the [permission mode](https://fx.sh/docs/configure-fx/permissions.md) for one request with `--permission-mode ask`, `auto`, or `full-access`, or the shorter `--ask`, `--auto`, and `--full-access`. Your saved mode stays the same.

Saved [permission rules](https://fx.sh/docs/configure-fx/permissions.md) apply to `fx ask`. In a terminal, actions that require approval can prompt on stderr.

With `--json` or `--quiet`, add `--prompt-permissions` to allow those prompts. This requires terminal input; piped or redirected input cannot receive approval prompts.

In `auto` mode, a security concern holds the action and returns guidance to the agent without asking you for approval. `--full-access` disables fx permission checks for the run.

An interrupted run exits with code `130`. See [Troubleshooting](https://fx.sh/docs/using-fx/troubleshooting.md#fx-stops-before-running-a-tool) when a run ends before the tool executes.

Run `fx ask --help` for the complete flag reference.

---

[Browse all fx documentation](https://fx.sh/llms.txt)
