---
title: "Share feedback"
description: "Report an fx problem and collect private diagnostics for terminal issues."
canonical_url: https://fx.sh/docs/using-fx/share-feedback
markdown_url: https://fx.sh/docs/using-fx/share-feedback.md
latest_stable: v0.0.21
---

# Share feedback

Run `/feedback` to report a problem, and attach a `/trace` snapshot or `.fxtape` recording for rendering or interaction bugs. Diagnostics stay local until you share them.

| Tool | Purpose | Output |
| --- | --- | --- |
| `/feedback` | Open the GitHub issue form without uploading anything | Browser |
| `/trace` | Snapshot the current session as JSON Lines | `fx-trace-*.jsonl` |
| `FX_RECORD` | Record the terminal (`FX_DEBUG_RECORD=1` chooses a name) | `.fxtape` file |
| `FX_TRACE` | Write a debug log (`FX_TRACE=1`) | `~/.fx/logs/trace.log` |
| `fx replay` | Replay a saved terminal recording | Terminal or JSON |

## Report a problem

```bash
/feedback
```

Run `/feedback` inside fx to open [fx.sh/feedback](https://fx.sh/feedback), which redirects to the GitHub issue form. Include what happened, what you expected, and steps to reproduce the issue.

## Create a private diagnostic trace

```bash
/trace
```

Run `/trace` to save a private `fx-trace-*.jsonl` snapshot of the current session, including any crash report from the past 24 hours. On macOS, fx copies the file to your clipboard; other platforms print its path.

Upload the trace at [fx.sh/share](https://fx.sh/share) to review redactions and create a private link. Your browser encrypts the trace before upload with the decryption key kept in the URL fragment, and the link expires after 48 hours.

## Record a terminal issue

```bash
FX_RECORD=./repro.fxtape fx
```

Start fx with `FX_RECORD` to capture screen output, resizes, and interrupts, then replay the file with `fx replay ./repro.fxtape`. Recordings capture everything drawn on screen, so inspect them before sharing.

## Turn on a debug log

```bash
FX_TRACE=1 fx
```

Set `FX_TRACE=1` to write a debug log to `~/.fx/logs/trace.log`. See [debug log options](https://fx.sh/docs/using-fx/share-feedback/reference.md#debug-log-options) to set a custom path with `FX_TRACE_LOG` or filter scopes.

For the full trace JSON Lines schema, `jq` filters, crash report rules, redaction and size limits, `fx replay` flags, and `fx doctor --all`, read the [share feedback reference](https://fx.sh/docs/using-fx/share-feedback/reference.md).

---

[Browse all fx documentation](https://fx.sh/llms.txt)
