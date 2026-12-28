---
title: "Sessions reference"
description: "Picker shortcuts, live session inspection, durability, crash recovery, drafts, and session conversion for fx."
canonical_url: https://fx.sh/docs/using-fx/sessions/reference
markdown_url: https://fx.sh/docs/using-fx/sessions/reference.md
latest_stable: v0.0.21
---

# Sessions reference

[Sessions](https://fx.sh/docs/using-fx/sessions.md) / Sessions reference

## Storage and commands

fx saves conversations in `~/.fx/sessions/`, and v2 session logs live at `~/.fx/sessions/v2/session-id/log.jsonl`.

| Goal | Command |
| --- | --- |
| Start a new session | `fx` |
| Continue remembered session | `fx -c` or `fx --continue` |
| Open picker | `fx -r` or `fx --resume` |
| Resume latest, ID, or folder | `fx -r` or `fx session resume` with `last`, `session-id`, or `/folder-name` (optional for `fx session resume`) |
| Resume with first prompt | `fx -c "your-prompt"` or `fx -r session-id "your-prompt"` |
| List saved or live sessions | `fx sessions` or `fx sessions --live` |
| Inspect session or subagent | `fx session last`, `fx session session-id`, or `fx session session-id/agent-name` |
| Fork saved or live session | `fx session fork last` or `fx session fork session-id` |
| Convert older sessions | `fx sessions convert` |

Bare `fx resume` was removed and exits with code 2. Use `fx --resume` or `fx session resume`.

## Resume behavior and limits

`fx -r`, `/resume`, and `fx sessions` sort sessions by last message or turn, newest first, with live turn counts. Opening or closing a session without sending leaves its order unchanged.

Type to search every saved session, and press `tab` to switch between this workspace and all workspaces. Pressing `enter` shows a blinking `•` and `Opening…` while keeping keys active, and pressing `esc` cancels without leaving your current session. When many sessions are saved, older-format ones can appear after newer ones.

Passing a folder target starting with `/` (such as `fx --resume /folder-name`) selects a session folder inside your profile, not an arbitrary workspace. `fx -c` reopens the workspace session with the newest interactive-shell message or turn activity, so it can differ from `fx -r last` when another host such as `fx ask --resume` updates a different session.

Resuming displays turns since the latest [context compaction](https://fx.sh/docs/using-fx/context-compaction.md), or turns before it if none ran since. Earlier turns remain available in [Full detail](https://fx.sh/docs/using-fx/keyboard-shortcuts.md#full-detail) (`ctrl+o`).

If compaction failed and the open cycle exceeds 20 MiB (`20 * 1024 * 1024` bytes), fx loads only the newest 20 MiB, prints `This session is too large to load whole: fx shows the newest 20 MB of turns. Older turns stay saved.`, and keeps older turns on disk.

Resuming any session in a group of [instances](https://fx.sh/docs/using-fx/instances/reference.md#quit-and-resume) restores the whole group.

### Cross-workspace and busy sessions

Resuming a non-busy session whose saved folder exists elsewhere prompts `This session works in <folder>. Restart fx there?` before moving it. Running `fx -r your-session-id` from another existing folder opens the picker on that session with the same prompt, or shows the busy row when the session is already open elsewhere. If its folder is gone, fx opens it here right away, associates it with this workspace, and prints `<folder> no longer exists · this session now works in <here>`.

When a session is open in another fx, the picker shows `This session is open in another fx. Fork it, or close it there and retry.` (or `busy, f fork` in compact view, without a PID).

| State | Keys | Action |
| --- | --- | --- |
| Other folder | `enter`, `y` | Restart fx in the saved folder (`enter restart there`). |
| Other folder | `n` | Open and move to this workspace (`n open here`). |
| Other folder | `esc` | Return to the list (`esc back`). Arrow keys, `tab`, and `shift+tab` also return to the list. |
| Busy | `f`, `F` | Fork through the last finished turn (empty if none), leaving the original untouched. |
| Busy | `enter` | Retry opening without forking. |
| Busy | `esc` | Go back. Arrow keys, `tab`, `ctrl+j`, and `ctrl+k` also go back; `1`, `y`, `2`, and `n` are ignored. |

Choosing `n` prints `this session worked in <folder> · it now works in <here>`. Restarting into the saved folder keeps your launch flags except `--instances`, plus any mode chosen via `/permissions` or `shift+tab`. While another instance is open or a turn runs, fx refuses to restart and shows `A restart would stop the other agents. Close them, or run fx --resume <session-id> in <folder>.`.

When you pass an initial prompt with `fx -r your-session-id "your-prompt"` from another existing folder, fx holds it until you answer and sends it only to that session. Pressing `n` sends it there, and restarting forwards it after `--`. Opening a different session leaves the prompt unsent in an empty composer (without overwriting existing draft text), and restarting into a different session prints the unsent prompt to `stderr` before restarting.

## Find a session

`/status` opens a panel below the prompt showing the session ID and saved state (`none` if unsavable). New sessions save when the first prompt starts, and forks save right away. Press `esc` to close without adding to history. Quitting prints `Resume this session with:` followed by `fx --resume your-session-id`.

```bash
fx sessions
```

`ls` is the default subcommand. Pass `--all` to include all workspaces, `--limit` (1 to 100), `--cursor`, or `--json` (`{"kind":"sessions","count":...,"sessions":[...]}`).

```bash
fx session your-session-id --json
```

`fx session` accepts `last`, a session ID, `session-id/agent-name`, or `--id`, plus `--tail` (1 to 1000). Without `--json`, control characters such as terminal escapes appear as `\x1b`-style escapes; with `--json`, fx returns raw saved text. You can also continue noninteractively with [`fx ask --resume`](https://fx.sh/docs/using-fx/fx-ask.md).

## See what's running

```bash
fx sessions --live
```

Each row shows the title, state (`working`, `idle`, or `unknown` if unreadable), age since the last change, and session ID, sorted with `working` sessions first. Subagents appear as a nested tree below their parent (and nested subagents below those) with per-agent state, leaving out permanently closed subagents.

fx displays the shared model once at the top and adds a model column when a session saved a different model. One-off overrides such as `FX_MODEL` are excluded.

`fx sessions --live` supports `--all` and `--json` (`{"kind":"live_sessions","count":...,"sessions":[...]}`). Because it returns every live session, `--limit` and `--cursor` exit with code 2. Multiple [instances](https://fx.sh/docs/using-fx/instances.md) appear separately, and rows disappear when their process exits, including after crashes.

Read the last finished turns of any session (even one open elsewhere) without locking:

```bash
fx session your-session-id --tail 3
```

For subagents, use `your-session-id/reviewer` (or `your-session-id/lead/helper` for nested subagents). `--tail` excludes in-progress turns.

## Forking details

Run `/fork` in a saved session after the current response finishes. The original stays unchanged.

By default, **Fork at this exact point** branches below the newest prompt, keeping the latest completed turn, reply, and tool results while leaving the composer unchanged. Picking an earlier prompt copies history before that prompt, switches to the fork, and places that prompt in the composer to edit.

If subagents were active at that point, press `enter` or `y` to copy all of them, or `n` or `esc` to skip. Copies keep history up to that point, with in-flight work marked cancelled. Later, closed, and nested subagents are skipped; the originals stay behind and stop running when you switch (see [subagents](https://fx.sh/docs/capabilities/subagents/reference.md#start-another-conversation)).

Fork a saved or live root session without locking:

```bash
fx session fork last
```

`fx session fork` accepts `last`, a session ID, or `--id`. It copies through the last finished turn (empty if none), marks the title as a fork, copies eligible subagents and unmoved side files, and leaves the source untouched. Passing `--json` returns `kind` (`"session_fork"`), `source_id`, `fork_id`, `workspace_root`, `history_turns`, `copied_agents`, and `files_complete`.

Both `/fork` and `fx session fork` copy the source's latest saved permission rules, and each session writes its own afterward.

## Session title limits and settings

fx generates a title automatically from the first usable prompt, including after resume if the session is untitled, and never replaces a manual or `/rename` title. Disable automatic titles by setting `session_titles: false` in profile settings or via `/settings`.

Run `/rename` with a title (up to 240 bytes) to set one manually. Run bare `/rename` to regenerate a title from the last 12 messages (within a 4 KiB excerpt) using the same title model, even when `session_titles` is `false`. If no title comes back because no title model is available or the request is refused, the current title stays and fx says why.

Automatic and regenerated titles each make a separate model request (see [usage and costs](https://fx.sh/docs/using-fx/usage-and-costs/reference.md#additional-model-requests)).

## Recover interrupted work

fx saves each finished step and flushes the session log to disk (`fsync`) before sending a request (across all providers) or running tools, in the interactive shell, `fx ask`, and ACP. It also flushes turn commits, interrupts, cancellations, child spawns and finishes, permissions, usage, and moved files. On power loss, only unsent steering or input records (before the next send) and unsynced metadata can be lost.

Provider and network failures retry automatically, showing the failure, attempt count, and countdown (such as `Connection lost · retrying (try 2)`). Press `esc` twice to stop. Cut replies restart, replacing partial text or printing after `↻ Restarted the answer` when you have scrolled away. fx detects dead connections about 5 seconds after the network returns, network or address switches in about 1 second, and outages at 45 seconds (`Connection lost`). Long-thinking models stay connected, and sleep does not abort replies.

Requests that need your attention, such as running out of credits, wait in the shell (see [troubleshooting](https://fx.sh/docs/using-fx/troubleshooting/reference.md#fx-asks-you-to-act-during-a-response)). If fx cannot send a prompt, or nothing answered it on failure, cancellation, or provider switch, it returns to the composer to edit or retry. When a non-retryable error follows partial text or completed tool calls, fx keeps the prompt, partial reply, and finished calls so follow-ups can continue, including after resume.

After a mid-response exit, plain `fx` shows `Interrupted turn · /resume to continue`. Running `fx -c` or `/resume` resends automatically (`Resuming the interrupted request`) and tells the model to check tools that may have partly run and rerun only safe ones. Unanswered questions restore their choices, and selecting another `/model` when the current one is unavailable resumes the turn.

With 1 or 2 abrupt crashes, or when an earlier stop is more than 24 hours old, fx resends automatically without asking for confirmation. After 3 abrupt crashes, fx stops the turn automatically and prints `This turn crashed fx three times, so fx stopped it. Send a message to go on.` Clean closes (`SIGHUP`, `SIGTERM`, and closing the terminal) do not count.

Unsent text saves to `draft.json` after 300 ms idle and on exit, using atomic writes with owner-only permissions, and stays for 30 days so it restores after a quit, crash, or restart. Token usage saves per reply and continues after resume; subagent usage stays in its own session.

| Event | Notice (`N` is the count; singular or plural) |
| --- | --- |
| Undelivered prompts on `fx -c` or `fx -r` (never auto-sent) | `N prompt(s) you sent before fx stopped was/were not delivered. It is/They are back in the composer.` |
| Missing image snapshot (restored if present) | Appends `N image(s) could not be restored.` |
| Leaving via `/new` or switching with queued prompts | `N queued prompt(s) was/were not sent. It comes/They come back when you reopen the session you left.` |

Saved `fx ask` runs write the same recovery checkpoints as the shell, so opening one in `fx` resumes it. `fx ask --resume` never auto-resends, so pass `"continue"` explicitly:

```bash
fx ask --resume last "continue"
```

For unreadable sessions, run `fx doctor sessions` to list them and their recovery command, then run `fx session recover your-session-id` to copy readable history into a new session without altering the original.

## Sessions from earlier versions

fx converts an earlier-format session and its subagents the first time you open it (`fx -c`, `fx -r`, `fx session resume`, `/resume`, `fx ask --resume`, or ACP `session/load`). Convert all saved sessions at once:

```bash
fx sessions convert
```

Conversion carries over saved permission rules, ACP prompt and tool identities, terminal state, and side files up to 512 MiB each. Earlier files are removed only after its converted copy is saved. Older fx versions read the old format by default, so back up `~/.fx/sessions/` before converting if you might downgrade.

Files over 512 MiB or unsupported terminal state are named and kept in the earlier folder, where `fx doctor sessions` counts them. Any session that fails to convert keeps its original files with the file and reason named; recover it with `fx doctor sessions` and `fx session recover your-session-id`.

Subagents that current fx does not open, such as nested subagents from before `0.0.8`, stay untouched and appear under `kept` with the reason while the parent converts without them.

`fx sessions convert --json` emits `kind`, `converted`, `busy`, `unreadable`, `skipped`, `left_out`, and `kept` with causes, and exits with code 1 if any session is skipped.

## Compact long sessions

fx compacts automatically at the context threshold, or when you run `/compact` between prompts. See [context compaction](https://fx.sh/docs/using-fx/context-compaction.md) for thresholds, retained history, and model requests.

---

[Browse all fx documentation](https://fx.sh/llms.txt)
