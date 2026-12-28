---
title: "Share feedback reference"
description: "Trace file format, crash report rules, sharing limits, recording flags, and debug logs for fx."
canonical_url: https://fx.sh/docs/using-fx/share-feedback/reference
markdown_url: https://fx.sh/docs/using-fx/share-feedback/reference.md
latest_stable: v0.0.21
---

# Share feedback reference

[Share feedback](https://fx.sh/docs/using-fx/share-feedback.md) / Share feedback reference

Trace file paths, crash report rules, encrypted sharing limits, JSON Lines record types, recording options, and debug log flags for fx. If `/feedback` can't launch a browser, open [fx.sh/feedback](https://fx.sh/feedback) directly.

## Trace files and crash reports

Running `/trace` inside fx writes a [JSON Lines](#read-a-trace-with-a-program) file named `fx-trace-*.jsonl` that only your user can read. fx saves the file in `TMPDIR`, or `/tmp` when `TMPDIR` is unset, empty, or relative. If that folder isn't writable, fx falls back to `~/.fx/traces/` (or `$FX_HOME/traces/`).

On macOS, `/trace` copies the file itself to the clipboard; other platforms print its path. [Share it as a link](#share-a-trace-as-a-link) in the issue form's **Trace** field using [fx.sh/share](https://fx.sh/share), or attach a `.zip` archive because GitHub rejects `.jsonl` uploads.

fx replaces recognized secrets, including truncated ones, with `[redacted]` in masked fields. Inspect files before sharing them because they can still contain prompts, code, paths, file names, commit messages, setting values, and other secrets.

Interactive sessions save crash reports automatically:

- **Save:** On an unexpected error, fx writes a private `~/.fx/diagnostics/last-crash.jsonl` file before restoring the terminal, then prints its path or why saving failed. Each crash overwrites the previous file. `fx ask` and editor sessions never write one.
- **Contents:** Full trace diagnostics, trimmed if larger than `16 MiB`. Panics write only the panic message, and crash signals such as a segmentation fault write only the signal, its address, and the program counter.
- **In `/trace`:** Within 24 hours of a crash, `/trace` embeds the report, masks secrets in panic messages, and notes that it was included. Older crashes record only when they happened.

## Share a trace as a link

[fx.sh/share](https://fx.sh/share) renders a trace the way fx displays it:

1. Open [fx.sh/share](https://fx.sh/share) and paste `/trace` output or drop the `.jsonl` file (on macOS, drop the file or copy its text). The page accepts up to `1.4 MB` (`1,400×1,024` characters) for JSONL and `1 MB` (`1,024×1,024`) for legacy `.md` files. Re-run `/trace` if the file looks incomplete.
2. Review highlighted redactions: home directory names, known credentials, passwords (in command flags, `.netrc`, and `password` fields), cookie headers, sensitive URL parameters, long random tokens, emails, IP addresses, phone numbers, and card or social security numbers. Keep any value you want to show.
3. Choose **create secret link** and paste the URL into your report.

Your browser encrypts the redacted text with AES-128-GCM before uploading. The decryption key stays after `#` in the URL and never reaches `fx.sh`, so lost links can't be recovered. Anyone with the link can read it until it expires after 48 hours.

Choose **delete link** right after creating it, or reopen the link in the same browser to remove it later. Choose **Report abuse** on a trace to flag rule violations.

## Read a trace with a program

Each line in a trace is a JSON object with a `type` field. Line 1 is `fx_trace` (`format_version` `1`, `fx_version`, `git_commit`, `update_channel`, `written_at`, and `notice`). The final line is `end`, where `records` counts prior lines; a missing `end` line means the file was cut off. This example shows two lines in JSON Lines format:

```text
{"type":"fx_trace","format_version":1,"fx_version":"0.0.21","git_commit":"1790ba8e60","update_channel":"stable","written_at":"2026-12-28T12:00:00.000Z","written_at_ms":1798459200000,"notice":"Private diagnostic report. It may include prompts, file paths, command output, and file snippets."}
{"type":"tool_call","at":"2026-12-28T11:59:58.250Z","at_ms":1798459198250,"name":"shell","outcome":"command_failed","duration_ms":42,"source":"parent","turn_id":1,"step_id":2,"call_id":"call_1","failure_kept":true,"args":"{\"command\":\"npm test\"}","args_bytes":22,"result":"exit code 1","result_bytes":11}
```

List sections emit one summary record followed by one record per item. Kept-failure rings aren't evicted by later successes.

| Type | Purpose |
| --- | --- |
| `fatal_error`, `crash_report_truncated` | Crash reports only: error, message, and time after the header, plus dropped-record counts before `end` if trimmed to `16 MiB` |
| `summary`, `current_state` | OS, architecture, build, model, permission mode, and workspace; session ID, token totals, process, worker, stream, and terminal state |
| `problems`, `problem` | Current issues (`active_turn`, `worker_unavailable`, `interrupted_turn`, `session_title`, `mcp_server`), newest 3 each of `network_call`, `os_error`, `compaction`, `model_catalog`, and `sign_in`, and newest 5 each of `tool_call` and `output_limit` |
| `in_flight_calls`, `in_flight` | Up to 32 active requests or tool calls (`phase`, `age_ms`, `call_id`, timestamps), plus an `untracked` count |
| `last_shutdown`, `interrupted_turn`, `session_title` | Last shutdown timing, user-interrupted turn, and session title generation |
| `last_crash`, `last_crash_record` | Crash metadata (`status`, time, error or panic message) and embedded lines if the crash happened within 24 hours |
| `coverage` | Process scope (`covers`, `turn_ids`: `this_process`); resumed sessions add `restored_turns` and `restored_saved_at` |
| `compaction`, `compaction_event`, `failed_compaction_event` | Compaction decisions and failures; keeps up to 32 failures |
| `key_stops`, `key_stop` | Bounded ring of up to 16 composer `ctrl+c` or `esc` stops (`retained`, `capacity`, `overwritten_before`) recording `key`, `esc_gap_ms` for double `esc`, stopped work, subagent screen, and `turn_id` |
| `subagents`, `subagent`, `subagent_turn` | Started subagents (name, `session_id`, state, task) and recent turns |
| `network`, `network_turn`, `network_call`, `failed_network_call`, `os_error` | Up to 32 recent requests (status, duration, tokens, stop reasons, gateway diagnostics), session totals, up to 32 kept failures, and up to 16 `os_error` entries for `Unexpected` errors (step and OS `errno`; DNS `lookup` leaves none) |
| `model_catalog`, `model_catalog_event`, `failed_model_catalog_event` | Cache state, selected model capabilities, up to 32 recent events, and up to 32 kept failures |
| `sign_in`, `sign_in_event`, `failed_sign_in_event` | Up to 32 recent sign-in events and up to 32 kept failures, with no tokens or account names |
| `tool_calls`, `tool_call`, `web_search_call`, `failed_tool_call` | Up to 64 recent calls (`outcome`: `succeeded`, `rejected`, `command_failed`, `tool_failed`, or `runtime_failed`; duration, `source`, `call_id` matching the session log, masked args and results), plus up to 32 kept failures (with `8 KiB` head and tail for args and result, and default working folder `dir`) |
| `permissions`, `permission_grant` | Permissions granted in this session |
| `auto_reviews`, `held_auto_review`, `auto_review` | [Auto-mode](https://fx.sh/docs/configure-fx/permissions/reference.md#auto-mode) counts, up to 32 kept non-clear reviews, and up to 64 recent reviews (action, risk or reason, rationale, `call_id`, and reviewer requests showing retries) |
| `git` | Branch, changed files, last 5 commits, and diff stats |
| `settings`, `setting`, `unknown_setting` | Settings files and `FX_*` values matching [`fx config list --show-origin`](https://fx.sh/docs/configure-fx/configuration/reference.md#check-which-settings-fx-is-using) (masked), plus unknown keys |
| `skills`, `skill`, `skill_problem` | Found skills with source, and unloadable skills with cause |
| `runtime_context`, `mcp_server` | Terminal settings and each MCP server's state |
| `mcp_sign_ins`, `mcp_sign_in_event` | Bounded ring of MCP sign-in outcomes and reasons (`retained`, `dropped`, `capacity`), with no server text |
| `shell` | How fx starts shell commands, plus common commands such as `ls` redefined by startup files |
| `renderer_state`, `renderer_events`, `renderer_event` | Renderer diagnostics, including failed frames and rejected transcript transitions |
| `transcript`, `transcript_entry` | Transcript entries (`kind` and masked `text`) |
| `trace_log`, `trace_log_line` | Tail of the active [debug log](#debug-log-options) (up to `6 KiB` or 80 lines) |

The `key_stops` ring excludes non-composer stops such as pressing `esc` or `ctrl+c` on an approval prompt.

For [subagents](https://fx.sh/docs/capabilities/subagents.md), each subagent tool or network call sets `source` to `subagent` with `subagent_id`. Each `subagent` emits up to 8 newest `subagent_turn` records in newest-first order (counting any remainder in `turns_omitted`), sharing `session_id` and `subagent_id`. `subagents.unmatched_subagent_ids` lists `subagent_id` values whose turn was evicted.

Every timestamp pairs an ISO 8601 UTC string with a `_ms` Unix-millisecond sibling. Empty fields are omitted and never written as `null`. Ignore unknown record types and fields when parsing, because fx can add them without bumping `format_version`.

Filter non-succeeded tool calls with [jq](https://jqlang.org):

```bash
jq -c 'select(.type == "tool_call" and .outcome != "succeeded") | {name, outcome, duration_ms}' fx-trace-*.jsonl
```

## Terminal recordings and replay

Start fx with an automatically chosen recording path under `~/.fx/recordings/`:

```bash
FX_DEBUG_RECORD=1 fx
```

fx writes a private `.fxtape` file under `~/.fx/recordings/` and prints its path in the transcript. To pick a path instead (overwriting any existing file), set `FX_RECORD=./repro.fxtape fx`.

Recordings capture everything drawn on screen, including typed prompts, along with resizes, interrupts, and markers.

Set `FX_DEBUG_RECORD_SILENT_BANNER=1` to hide the inline recording notice during screen shares; recording stays active and the notice remains visible in [Full detail](https://fx.sh/docs/using-fx/keyboard-shortcuts.md#full-detail) (`ctrl+o`). Set `FX_RECORD_INPUT=1` to record raw terminal input only when the fx team asks for it.

### Replay a recording

Exit fx and replay the file to confirm it captured the issue:

```bash
fx replay ./repro.fxtape
```

Run `fx replay --help` for options, including `--frames`, `--frames-dir`, `--cells`, `--golden`, and `--json`.

## Debug log options

`FX_TRACE=1 fx` writes a debug log to `~/.fx/logs/trace.log`. Configure logging further with these environment variables:

| Variable | Behavior |
| --- | --- |
| `FX_TRACE_LOG` | Write to an explicit path (relative paths resolve from the workspace). |
| `FX_TRACE_SCOPES` | Comma-separated list of exact scope names. |
| `FX_TRACE_STDERR=1` | Write trace lines to `stderr`, alone or alongside a log file. |
| `FX_DEBUG_REVIEW_RECORD=1` | Requires the exact value `1`; saves auto-mode review requests and answers (including full action text and tool output) in private files under `~/.fx/review-records/` that fx never reads or uploads. |

## Check your setup first

Check every diagnostic area before filing startup or session issues:

```bash
fx doctor --all
```

Check a single area by name, such as `fx doctor sessions`, to print recovery commands when available. Check the [troubleshooting guide](https://fx.sh/docs/using-fx/troubleshooting.md) for common findings.

---

[Browse all fx documentation](https://fx.sh/llms.txt)
