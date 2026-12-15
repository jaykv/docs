---
title: "Sessions"
description: "Return to a conversation, recover interrupted work, and manage context."
canonical_url: https://fx.sh/docs/using-fx/sessions
markdown_url: https://fx.sh/docs/using-fx/sessions.md
latest_stable: v0.0.20
---

# Sessions

> **Dev channel note:** Latest stable release is v0.0.20. Items on this page marked `(dev channel only, ships in v...)` are not in v0.0.20 yet and require `fx upgrade --channel dev`. Check `fx --version` before using them.

fx saves conversations in `~/.fx/sessions/`. Start `fx` for a new conversation, or use `fx -c` to reopen the one remembered for the current workspace.

<span id="resume" />

## Resume a conversation

| What you want to do | Command |
| --- | --- |
| Continue the remembered conversation | `fx -c` |
| Choose a saved conversation | `fx -r` or `fx --resume` |
| Resume the latest conversation in this workspace | `fx -r last` |
| Resume a conversation by ID | `fx -r <session-id>` |
| Resume and send a first prompt | `fx -c "<prompt>"` or `fx -r <session-id> "<prompt>"` |

`fx session resume last` and `fx session resume <session-id>` work the same way as `fx -r last` and `fx -r <session-id>`.

`fx -r`, `/resume`, and `fx sessions` order conversations by their last message or turn, newest first, with live turn counts. Opening or closing an older conversation without sending a message doesn't move it ahead of more recent work. Type in the picker to search every saved conversation, not only the ones shown, and press `tab` to switch between this workspace and all workspaces.

When you press `enter` on a conversation, its row shows a blinking `•` and `Opening…` while fx loads it, and the picker keeps taking keys. Press `esc` to stop opening it and stay in the picker; the conversation you had open stays as it was. With many saved conversations, the ones an older fx saved can join the list a moment after the rest.

If you pick a conversation that another fx process currently has open, the picker shows its PID (`This session is running in pid <pid>`) and asks whether to fork it. Press `1`, `y`, or `enter` to choose `Fork and continue here` and start a new conversation through the last finished turn while the running fx stays untouched, or press `2`, `n`, or `esc` to go back to the list. A conversation whose first turn hasn't finished yet can't be forked until that turn completes.

`fx -c` reopens the workspace conversation with the newest message or turn activity in the interactive shell. It usually matches `fx -r last`, and differs when another conversation receives activity from another host, such as `fx ask --resume`.

You can resume a session from another workspace with its ID. fx then associates it with the workspace where you opened it.

A resumed conversation shows the turns since its latest [context compaction](https://fx.sh/docs/using-fx/context-compaction.md). If no turn has run since that compaction, it shows the turns before it. Earlier turns are in [Full detail](https://fx.sh/docs/using-fx/keyboard-shortcuts.md#full-detail).

If the session was one of several [instances](https://fx.sh/docs/using-fx/instances.md#quit-and-resume), resuming it brings back the whole group.

## Find a session

In the shell, `/status` opens a panel below the prompt. Its first line shows the open conversation's ID and whether it's saved yet. A new conversation is saved when its first prompt starts, and `fx --resume <session-id>` opens it from then on. A fork is saved as soon as you make it. Press Esc to close the panel; it leaves nothing in the conversation. When you quit a saved conversation, fx prints `Resume this session with:` and, on the line below it, `fx --resume <session-id>`. If fx can't save sessions, the panel's session line shows `none`.

List conversations in the current workspace:

```bash
fx sessions
```

Use `fx sessions --all` to include other workspaces. To inspect a saved conversation and its history, run:

```bash
fx session <session-id> --json
```

Without `--json`, `fx session` shows control characters in saved text, such as a terminal escape sequence, as visible escapes like `\x1b`, so saved text can't change your terminal. `--json` returns the text as it was saved.

`fx ask` can continue a saved conversation without opening the shell:

```bash
fx ask --resume last "continue with the tests"
```

## See what's running

List the conversations an fx process has open right now, in this workspace:

```bash
fx sessions --live
```

Each conversation is a row with its title, whether a turn is running (`working`) or not (`idle`), how long ago it changed, and its session id, with working conversations first. A conversation whose log fx can't read shows `unknown`. Its subagents are listed by name in a tree below it, each with its own state, and a subagent's own subagents below that. The model shows once at the top, and a model column appears when a conversation saved a different one. Add `--all` to include other workspaces, and `--json` for output a script or another agent can read. The list holds every live conversation at once, so `--live` doesn't take `--limit` or `--cursor`. Several [instances](https://fx.sh/docs/using-fx/instances.md) in one fx each appear as their own conversation. A conversation leaves the list as soon as its process ends, even when the process crashes, and a subagent closed for good isn't listed. The model shown is the one saved with the conversation, so a model chosen for a single run, such as through `FX_MODEL`, doesn't appear there.

To read the last turns of a conversation, even one another fx has open, run:

```bash
fx session <session-id> --tail 3
```

To read a subagent, add its name to the session id, such as `<session-id>/reviewer`; a subagent's own subagent is `<session-id>/lead/helper`. `--tail` shows finished turns, so a turn still running isn't included yet.

## Fork a conversation

Run `/fork` to start a new conversation from an earlier point in the current one. Choose a prompt from the list, and fx creates a conversation with the history before that prompt, switches to it, and puts the prompt in the composer so you can edit it before sending. The original conversation stays as it was. `/fork` works in a saved conversation once the current response finishes.

If the conversation had subagents at the chosen prompt, fx asks whether to bring them into the fork. Press `enter` or `y` to copy them all, or `n` or `esc` to fork without them. Each copy keeps its subagent's history up to that prompt, and work it was doing there ends in the copy as cancelled. fx doesn't offer subagents started after that prompt or closed for good, and it doesn't copy a subagent's own subagents. The originals stay in the original conversation, and forking stops the work they're running, as any [switch to another conversation](https://fx.sh/docs/capabilities/subagents.md#start-another-conversation) does.

## Session titles

fx creates a short title from the first usable prompt so conversations are easier to find. An untitled conversation can still receive a title after you resume it. Run `/rename <title>` to set a title yourself. Run `/rename` alone to have fx name the conversation again from its newest messages, such as when the first prompt was only a link or the conversation moved on to something else (dev channel only, ships in v0.0.21). fx sends at most the last 12 messages, cut to 4 KiB, to the same model that writes automatic titles. If no title comes back, such as when the provider has no title model or refuses the request, the conversation keeps its title and fx says why. An automatic title never replaces one you set or one `/rename` made. Turn automatic titles off with `session_titles: false` in your profile settings or through `/settings`; `/rename` alone still asks for a title. See [Usage and costs](https://fx.sh/docs/using-fx/usage-and-costs.md#additional-model-requests) for the separate model request it uses.

## Recover interrupted work

fx saves each step of a response as it finishes. When a provider or the network fails, fx keeps retrying until the request goes through, and the status line shows what failed, the attempt, and a countdown to the next try. Once fx sends the request again, the status line names the failure and the try, such as `Connection lost · retrying (try 2)`, until the answer starts to arrive. Press `escape` twice to stop it. If a response breaks off partway, fx starts it over. The new answer replaces the partial one, or appears after `↻ Restarted the answer` when the partial one can't be replaced, such as after it scrolls out of view.

In the shell, a request that only you can continue, such as one out of credits, waits for you instead of retrying. See [fx asks you to act during a response](https://fx.sh/docs/using-fx/troubleshooting.md#fx-asks-you-to-act-during-a-response). When a turn ends on an error that fx can't retry, it keeps the prompt, any partial reply, and the tool calls that finished, so a follow-up prompt continues from that work, including after you resume the session.

When the network drops during a response, fx notices that the connection is dead within about 5 seconds of the network returning and retries the request. If your computer joins another network or gets a new address, fx notices within about a second. During a longer outage, the status line shows `Connection lost` 45 seconds after the last data arrived, and fx keeps retrying. A model that thinks for minutes without sending text keeps its connection, and an answer isn't cut short when your computer sleeps.

If fx or its terminal closes during a response, run `fx -c`. fx sends the interrupted request again on its own and shows `Resuming the interrupted request`. A tool that was running when fx stopped may have partly run, so fx tells the model to check what finished and rerun only what is safe. Plain `fx` shows `Interrupted turn · /resume to continue` when the conversation `fx -c` opens has an unfinished turn. Pick that conversation in `/resume`, and fx sends the interrupted request again, as `fx -c` would.

Prompts you sent while the turn ran, and that fx had not delivered when it stopped, come back in the composer when you run `fx -c` or `fx -r`. fx shows one notice: `1 prompt you sent before fx stopped was not delivered. It is back in the composer.` With several prompts it reads `N prompts you sent before fx stopped were not delivered. They are back in the composer.` fx never sends those prompts by itself. An image in such a prompt comes back when its snapshot file still exists. Otherwise the notice adds `1 image could not be restored.`, or `N images could not be restored.` for several images.

Starting a new conversation with `/new`, or switching to another session, with queued prompts shows `1 queued prompt was not sent. It comes back when you reopen this session.` With several, it reads `N queued prompts were not sent. They come back when you reopen this session.`

fx asks before sending the request again in two cases. Press `enter` to send it, or `escape` to end it:

| Status line | When |
| --- | --- |
| `This request crashed fx twice` | fx stopped unexpectedly twice while the request was in flight. |
| `Interrupted more than a day ago` | The request was interrupted more than 24 hours ago. |

Closing the terminal window counts as a clean close, not a crash.

This covers fx and its terminal stopping, not the computer. A power cut or a crash of the whole computer can lose the turn in progress and any prompt you sent during it, because fx doesn't wait for the disk to confirm each save before it sends a request.

Token usage is saved with each model reply and continues counting after resume; subagent usage stays in each subagent's own session.

Saved `fx ask` runs write the same recovery checkpoints as the interactive shell, so reopening an interrupted `fx ask` session in `fx` can resume the unfinished request. `fx ask --resume` doesn't resend an interrupted request on its own; send `continue` to pick up from the steps that finished:

```bash
fx ask --resume last "continue"
```

If a saved conversation cannot open, `fx doctor sessions` names it and the command that recovers it. `fx session recover <session-id>` copies the conversation up to the damage into a new session and leaves the original unchanged.

## Sessions from earlier versions

fx converts a conversation saved by an earlier version the first time you open it, together with its subagent sessions. `fx -c`, `fx -r`, `fx session resume`, `/resume`, `fx ask --resume`, and ACP `session/load` all convert it. To convert every saved conversation at once:

```bash
fx sessions convert
```

Conversion carries saved permission rules, ACP prompts and tool identities, terminal state, and side files. fx removes a conversation's earlier files only after its converted copy is saved. When a file can't be carried across, such as a side file over the per-file limit or terminal state the new format can't hold, fx names it and keeps the conversation's earlier folder, so the file stays where it was, and `fx doctor sessions` counts these folders. Earlier versions of fx read only the earlier format by default, so they don't show converted conversations. Back up `~/.fx/sessions/` before converting if you might go back to one.

A session that can't be converted keeps its original files, and fx names the file and the reason. `fx doctor sessions` lists these sessions with the command for each one, and `fx session recover <session-id>` copies what can be read into a new session. `fx sessions convert --json` reports skipped sessions and each file that couldn't be carried across, with its cause. The command exits with status 1 when it skips a session.

A subagent session that no version of fx opens also stays as it is, such as a subagent's own subagent from a version before 0.0.8. `fx sessions convert` lists each one under `kept` with the reason, `fx doctor sessions` names it too, and the conversation it belongs to converts without it.

## Compact long sessions

fx compacts older conversation history automatically when a model request reaches its context threshold. Run `/compact` to do it between prompts:

```bash
/compact
```

See [Context compaction](https://fx.sh/docs/using-fx/context-compaction.md) for the exact threshold, retained history, and model requests.

---

[Browse all fx documentation](https://fx.sh/llms.txt)
