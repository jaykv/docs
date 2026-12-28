---
title: "Instances reference"
description: "Agent-list shortcuts, instance states, nesting, per-instance state, profile overrides, and group resume rules for fx."
canonical_url: https://fx.sh/docs/using-fx/instances/reference
markdown_url: https://fx.sh/docs/using-fx/instances/reference.md
latest_stable: v0.0.21
---

# Instances reference

[Instances](https://fx.sh/docs/using-fx/instances.md) / Instances reference

## Start and close instances

When more than one instance is open, the right side of the footer shows the active one, such as `fx 2/3 ↓`. While your composer is empty, press `down` to open the agent list. While typing a draft, the footer shows `fx 2/3 · ctrl+x`, and `ctrl+x` opens the same list.

| Command | Action |
| --- | --- |
| `fx --instances count` | Start fx with `n` instances (`n` must be a whole number with `n >= 1`; `0` exits `2`). |
| `/launch` | Start another instance with a fresh session and switch to it. |
| `/launch profile-name` | Start another instance in an [agent profile](https://fx.sh/docs/configure-fx/agent-profiles.md) and switch to it. |
| `/close` | Close the active instance and its subagents. |
| `/agents` | Open the agent list to switch to another agent. |

New instances inherit the settings and launch flags fx started with, such as `--model`. fx does not reload settings files for a newly launched instance, so edits made after startup take effect on the next fx launch.

When you launch an instance in a profile, it uses the profile's model and effort unless overridden at startup with `--model`, `FX_MODEL`, `--provider`, `FX_PROVIDER`, or `--effort`.

Closing the active instance switches to the row above it in the agent list. With three instances and no subagents, closing `fx 3/3` shows `fx 2/2`; closing the first instance promotes the next one to `fx 1/n` with its conversation intact. Closing the last remaining instance exits fx and prints its resume command.

Run `/close` from an instance's screen. If you are viewing a [subagent's screen](https://fx.sh/docs/capabilities/subagents.md#switch-to-a-subagent), switch back to its parent instance first.

## Agent-list shortcuts and search

Open the agent list in place of the footer using `ctrl+x` (works even with a draft), `/agents`, or `down` on an empty prompt. The list opens with the active agent highlighted, and each agent keeps its own draft.

| Key | Action |
| --- | --- |
| `up` or `down` | Move the highlight and preview that agent's conversation immediately. `up` on the first row closes the list and stays on the previewed agent. |
| `enter` | Close the list and stay on the previewed agent. |
| `esc`, `ctrl+x`, or `ctrl+c` | Close the list and return to the agent it opened on (or stay on the previewed agent if the original closed). |
| `delete` (`backspace`) | With no search typed, start closing a highlighted subagent or an instance (when another instance is open). Press `delete` again to confirm, or any other key to cancel. |
| typing | Filter the list in place using the composer as a search box. |
| paste | Close the list and paste into the previewed agent's composer. |

Closing an instance from the list also closes its subagents, matching `/close`. Closing a subagent follows [close a subagent](https://fx.sh/docs/capabilities/subagents.md#close-a-subagent). When the previewed agent closes while the list is open, the row above it takes focus.

Search matches agent names, titles, and subagent purposes (case-insensitive), even when a subagent row shows a title. If the highlighted row no longer matches, fx jumps to and previews the first match.

While the search has text, `delete` (`backspace`) edits it and `esc` clears it; a second `esc` closes the list.

Once `backspace` deletes text from the search box, continued presses will not close an agent until you press another recognized key such as an arrow key (unrecognized keys like `f1` do not count), so holding it to clear search never closes an agent. `forward delete` (`fn+delete` on Mac) follows the same rule for consecutive presses, and switching between the two keys resets the other's guard.

While the agent list is open, keystrokes do not edit the active draft or answer prompts. If the active agent is waiting on an approval or question, the list temporarily hides that prompt and restores it when closed.

Switching clears the screen and renders the chosen conversation's output so far. `option+left`, `option+right`, and `option+up` continue to move the cursor as they do with one instance.

When an off-screen instance needs attention, the footer shows it before the active counter, such as `fx 3 needs approval · fx 1/3 ↓` or `fx 2 needs you · fx 1/2 ↓`. Multiple waiting agents collapse into a count (`2 agents require attention · fx 2/3 ↓`).

When an off-screen instance finishes a turn, the footer shows `fx 2 finished · fx 1/2 ↓` until you view it. Otherwise, while off-screen subagents run, the footer counts them (`2 subagents working · fx 1/3 ↓`).

## See every instance

The agent list displays the total count of open agents followed by one row per agent, with instances in start order and their subagents nested beneath them:

```text
  Agents 4

  fx 1        Fix the login bug        working         opus 4.7 high
  └ reviewer  Review the parser        idle            haiku 4.5      reviewer
  fx 2        Review the auth changes  needs approval  opus 4.7
  fx 3        new session              finished        opus 4.7
```

Each row shows the instance number or subagent name, title, state, model (including non-default reasoning effort), and profile name when it is not `main`. When only one instance is open, its row is labeled `main`. Long titles end with `…`, and narrow terminals drop the profile column, then the model column.

Subagent rows start with `├`, or `└` for the last child; second-level subagents indent one level further under their parent (such as `│ └ checker`). Under each instance, subagents waiting on you appear first (pulling up their parent subagent when nested), followed by working subagents, then the rest with the newest reply first.

Instance titles come from the first prompt, and subagent titles come from the first task. Until a subagent has a title, its row shows its purpose: the first line of its parent's instructions, or else its first task.

| State | Applies to | Meaning |
| --- | --- | --- |
| `working` | Instances and subagents | Actively running a turn. For a timed subagent, shows turn elapsed time such as `working 4m12s` (paused while waiting on you). |
| `needs approval` | Instances and subagents | Waiting for tool approval. |
| `has a question` | Instances and subagents | Waiting for an answer to a question. |
| `needs you` | Instances and subagents | Waiting on a request only you can continue, such as out of credits. |
| `finished` | Instances and subagents | Turn ended since you last viewed this agent. |
| `idle` | Instances and subagents | Ready for input. |
| `failed` | Subagents | Last turn failed; sorted with idle rows and returns to `idle` after a later turn completes. |
| `stopped` | Subagents | Last turn was stopped or cancelled; sorted with idle rows and returns to `idle` after a later turn completes. |

## What each instance keeps

Each instance keeps its own session and conversation, draft and attached images, provider, model, reasoning effort, Fast mode, Ultrafast mode, permission mode, and "don't ask again" approvals.

Changing the [permission mode](https://fx.sh/docs/configure-fx/permissions.md#change-the-mode) with `shift+tab` or `/permissions` updates only the active instance. Permission rules in settings apply to every instance.

Subagents started by an instance (or by one of its subagents) inherit that instance's tools and permissions, and their prompts appear on that instance's screen. See [subagent access](https://fx.sh/docs/capabilities/subagents/reference.md#access).

Running `/new` starts a fresh session in the active instance and leaves the others unchanged.

## Quit and resume

Running `/exit` ends every instance. Each instance that has taken at least one turn keeps its own saved session, and fx prints the resume command for the instance you quit from (or another instance with a saved turn if the active one had none):

```text
Resume this session with:
fx --resume your-session-id
```

Resuming any session from a group with `fx --resume your-session-id`, `fx -c`, or `fx -r` restores the whole group. The resumed session opens on screen as `fx 1/n`, with the rest following in saved order. Instances join a group once their first turn is saved, so unused instances do not return. Deleted sessions stay out; if another session fails to load, fx reports it and restores the rest.

Instances that stopped mid-request resend that request on resume. If fx stopped before delivering an accepted prompt, it returns to that instance's composer. fx also saves unsent composer drafts durably and restores them after a restart or crash. See [recover interrupted work](https://fx.sh/docs/using-fx/sessions/reference.md#recover-interrupted-work).

Each restored instance keeps the [agent profile](https://fx.sh/docs/configure-fx/agent-profiles.md) it ran in. Pass `--profile` (such as `fx --profile main --resume your-session-id`) to change only the resumed session's profile while the others keep theirs.

Running `/resume` inside fx replaces only the session on screen, and that instance keeps its profile.

---

[Browse all fx documentation](https://fx.sh/llms.txt)
