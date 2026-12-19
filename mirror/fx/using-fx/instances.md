---
title: "Instances"
description: "Run several fx conversations in one terminal and switch between them."
canonical_url: https://fx.sh/docs/using-fx/instances
markdown_url: https://fx.sh/docs/using-fx/instances.md
latest_stable: v0.0.21
---

# Instances

One fx process can run several instances side by side. Each instance is a complete fx conversation with its own session, and each keeps working while another one is on screen.

Start fx with three instances:

```bash
fx --instances 3
```

While more than one instance runs, the right side of the footer shows which one is on screen, such as `fx 2/3 ↓`. Press `down` with nothing typed to open the agent list and [switch](#switch-between-instances) to another instance. With a draft, the footer shows `fx 2/3 · ctrl+x`, and `ctrl+x` opens the same list.

## Start and close instances

| Command | What it does |
| --- | --- |
| `fx --instances <n>` | Start fx with `n` instances. |
| `/launch` | Start another instance with a fresh session and show it. |
| `/launch <profile>` | Start another instance in an [agent profile](https://fx.sh/docs/configure-fx/agent-profiles.md) and show it. |
| `/close` | Close the instance on screen and its subagents. |
| `/agents` | List the open agents and switch to one. |

A new instance starts from the settings fx started with, including launch options such as `--model`. An instance you start in a profile takes the profile's model and effort, unless you chose a model with `--model` or `FX_MODEL`, or an effort with `--effort`. fx doesn't reread your settings for it, so a setting you change after fx starts reaches new instances the next time you start fx.

When you close the instance on screen, fx shows the agent on the row just above it in the [agent list](#switch-between-instances). With three instances and no subagents, closing `fx 3/3` shows `fx 2/2`. When you close the first instance, the next one becomes `fx 1/n` with its conversation intact. Closing the only open instance exits fx and prints its resume command.

`/close` works on an instance's screen. On a [subagent's screen](https://fx.sh/docs/capabilities/subagents.md#switch-to-a-subagent), switch back to its instance first.

## Switch between instances

To switch, open the agent list in place of the footer:

- Press `down` with nothing typed.
- Press `ctrl+x` at any time, even with a draft. Each agent keeps its own draft, so yours stays on the agent you typed it on.
- Run `/agents`.

The list opens with the agent on screen highlighted. `up` and `down` move the highlight and show the highlighted agent's conversation at once, so you can look through your agents without switching. Press `enter` to close the list and stay on the agent shown, ready to type to it. `esc`, `ctrl+x`, and `ctrl+c` close the list and go back to the agent it opened on, or stay on the agent shown if that one has closed. `up` on the first row also closes the list and stays on the agent shown. A paste closes the list too, and the text goes to the composer of the agent shown. When the agent shown closes while the list is open, the agent on the row above it takes its place, on screen and in the highlight.

On a subagent's row, or on an instance's row while another instance is open, press `delete` (`backspace`) with no search typed to close it. The footer asks you to press `delete` again, and any other key keeps it. Closing an instance this way also closes its subagents, as [`/close`](#start-and-close-instances) does, and closing a subagent works as in [Close a subagent](https://fx.sh/docs/capabilities/subagents.md#close-a-subagent). When you close the agent shown, fx shows the agent on the row above it, so closing agents from the bottom of the list moves up one row at a time.

Type to search the list. The composer becomes the search box, with your draft set aside until the list closes, and the list shows only the agents whose name, title, or purpose has what you typed, ignoring case. A subagent's purpose is what it is for, as described below, so a word from it finds the subagent even when its row shows a title. When the highlighted row no longer matches, the highlight moves to the first match and fx shows that agent, as `up` and `down` do. `enter` stays on the agent shown. While the search has text, `delete` (`backspace`) edits it and `esc` clears it, so a second `esc` closes the list. Once `backspace` has taken text out of the search, further presses of it don't close an agent until you press another key, such as an arrow key (a key fx doesn't use, such as `f1`, doesn't count), so holding it down to clear the search never closes the highlighted agent. `forward delete` (`fn+delete` on a Mac), which also takes text out of the search, follows the same rule for its own presses, and pressing one of the two ends the other's run.

While the list is open, no key edits the draft of the agent on screen or answers its prompts. If the agent on screen is waiting for an approval or an answer, the list takes the prompt's place, and the prompt comes back when the list closes.

Switching clears the screen and prints the chosen conversation in place. An instance that is off screen keeps working, so switching to it shows its output so far.

While an instance that isn't on screen waits for an approval, an answer, or a request only you can continue, such as one out of credits, the footer names it before the instance on screen, such as `fx 3 needs approval · fx 1/3 ↓` or `fx 2 needs you · fx 1/2 ↓`. When several wait, the note counts them, as in `2 agents require attention · fx 2/3 ↓`. When one finishes a turn, the footer says so, such as `fx 2 finished · fx 1/2 ↓`, until you show it. Otherwise, while subagents that aren't on screen are working, the footer counts them, such as `2 subagents working · fx 1/3 ↓`.

`option+left`, `option+right`, and `option+up` only move the cursor, as they do with one instance.

## See every instance

The agent list counts the open agents, then shows one on each row, in columns. Each instance comes in the order it started, with its own subagents under it:

```text
  Agents 4

  fx 1        Fix the login bug        working         opus 4.7 high
  └ reviewer  Review the parser        idle            haiku 4.5      reviewer
  fx 2        Review the auth changes  needs approval  opus 4.7
  fx 3        new session              finished        opus 4.7
```

Each row shows the instance's number or the subagent's name, its session's title, what it is doing, its model, and its agent profile when that isn't `main`. While one instance is open, its row is named `main`. A subagent's row starts with `├`, or with `└` when it is the last one under its instance. Under each instance, the subagents waiting for you come first, then the ones working, then the rest with the newest reply first. A subagent whose own subagent waits for you moves up with it.

What an agent is doing is `working`, `needs approval`, `has a question`, `needs you` for a request only you can continue, `finished` for a turn that ended since you last looked at it, or `idle`. A subagent that isn't working says `failed` when its last turn failed, and `stopped` when its last turn was stopped or cancelled. It says `idle` again after a later turn completes. A failed or stopped row sits where an idle one does, and an instance keeps the states above. The model shows its reasoning effort when that isn't the default. A subagent's title comes from its first task, as an instance's comes from its first prompt. Until a subagent has a title, its row shows what it is for in the title's place: the first line of the instructions its parent gave it, or else of its first task. While a subagent is in a tool call, its state shows how long the call has run, such as `working 4m12s`. A title too long for its column ends in `…`, and a narrow terminal leaves out the profile, then the model.

## What each instance keeps

Each instance has its own:

- Session and conversation
- Draft and attached images
- Model, reasoning effort, and Fast mode
- Permission mode and "don't ask again" approvals

Changing the [permission mode](https://fx.sh/docs/configure-fx/permissions.md#change-the-mode) with `shift+tab` or `/permissions` changes it only for the instance on screen. Permission rules in your settings apply to every instance.

A subagent started in an instance, or by one of that instance's subagents, starts from that instance's tools and permissions, and its prompts show on that instance's screen. See [Subagents](https://fx.sh/docs/capabilities/subagents.md#access).

`/new` starts a fresh session in the instance on screen and leaves the others as they are.

## Quit and resume

`/exit` ends every instance, and each one that has taken a turn keeps its own saved session. fx then prints the resume command for the instance you quit from, or, if that one hasn't taken a turn, for one that has:

```text
Resume this session with:
fx --resume <session-id>
```

Resuming any session from a group of instances, with `fx --resume <session-id>`, `fx -c`, or `fx -r`, brings back the whole group. The session you resume becomes `fx 1/n` and is on screen, and the others follow in their saved order. An instance joins its group when its first turn is saved, so one you never used doesn't come back. A session you've deleted since stays out, and if another can't be loaded, fx says so and brings back the rest. An instance whose session stopped during a request sends that request again, as `fx -c` does for the session you resume. If fx stops before it delivers a prompt that instance accepted, it comes back in its composer when you resume. See [Recover interrupted work](https://fx.sh/docs/using-fx/sessions.md#recover-interrupted-work).

Each instance comes back in the [agent profile](https://fx.sh/docs/configure-fx/agent-profiles.md) it ran in. To resume the session in another profile, add `--profile`, as in `fx --profile main --resume <session-id>`. The other instances keep their own.

`/resume` inside fx replaces only the session on screen, and the instance keeps its profile.

---

[Browse all fx documentation](https://fx.sh/llms.txt)
