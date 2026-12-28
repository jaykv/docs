---
title: "Instances"
description: "Run several fx conversations in one terminal and switch between them."
canonical_url: https://fx.sh/docs/using-fx/instances
markdown_url: https://fx.sh/docs/using-fx/instances.md
latest_stable: v0.0.21
---

# Instances

One fx process can run several independent instances in a single terminal. Each instance holds its own conversation and keeps working in the background while another is on screen.

Start fx with three instances, or add and inspect them inside a session with `/launch` and `/agents`:

```bash
fx --instances 3
```

## Switch between instances

When more than one instance is open, the right side of the footer shows the active counter, such as `fx 2/3 ↓`. Open the agent list to preview another instance and jump to it.

| Action | How |
| --- | --- |
| Open the agent list | Press `down` on an empty composer, press `ctrl+x`, or run `/agents` |
| Start a new instance | Run `/launch`, or `/launch profile-name` to use an [agent profile](https://fx.sh/docs/configure-fx/agent-profiles.md) |
| Close the active instance | Run `/close` (also closes its subagents) |
| Exit every instance | Run `/exit` |

With the list open, use `up` or `down` to preview another agent and press `enter` to stay on it. Closing the last remaining instance exits fx and prints its resume command.

When an off-screen instance needs approval or finishes a turn, the footer prints a notice beside the counter. While you are typing a draft, the footer shows `fx 2/3 · ctrl+x` so `ctrl+x` opens the list without clearing your text.

## Isolated instance state

Each instance keeps its own session, unsent draft, attached images, provider, model, reasoning effort, and permission mode. Changes in one instance leave the others untouched, while permission rules from settings apply to every instance.

Resuming any saved session from an instance group restores the entire group. For all agent-list states, search and delete shortcuts, subagent nesting, profile overrides, and quit-and-resume rules, read the [instances reference](https://fx.sh/docs/using-fx/instances/reference.md).

---

[Browse all fx documentation](https://fx.sh/llms.txt)
