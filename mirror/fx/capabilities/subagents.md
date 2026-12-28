---
title: "Subagents"
description: "Delegate work to named agents that run alongside the main agent and report back."
canonical_url: https://fx.sh/docs/capabilities/subagents
markdown_url: https://fx.sh/docs/capabilities/subagents.md
latest_stable: v0.0.21
---

# Subagents

Subagents are named agents working alongside the main agent in the same workspace. Each keeps its own conversation inside the session until closed and reports back when its work ends.

Ask the main agent to start one in plain English:

```text
Have a subagent review the parser tests and report missing cases.
It should not edit files. Meanwhile, investigate the parse error.
```

## Messaging and reports

Message a new name to start a subagent, or an open name to continue it, while the parent keeps working or waits. When work finishes, the report joins a working parent's next step or starts an idle parent's next turn; press `ctrl+o` on a report row to expand the full text.

## Switch to a subagent

Open the [agent list](https://fx.sh/docs/using-fx/instances.md#switch-between-instances) with `/agents`, `ctrl+x`, or `down` on an empty composer to preview conversations with `up` and `down`. Press `enter` to stay and type locally, `esc` to return, or `esc` twice to stop an active turn.

## Questions and approvals

Subagents never ask you questions directly; they message `"parent"`, which answers or opens its own question box. For tool approvals, fx notifies the parent to call `approve` or `deny`, and in the terminal prompts also appear on the subagent's screen or its instance's screen while off screen.

## Profiles and models

Assign an [agent profile](https://fx.sh/docs/configure-fx/agent-profiles.md) to set a subagent's tools, MCP servers, permission mode, model, effort, and instructions. You can also set `model` and `effort` per subagent (for example, `Have a subagent use Kimi K3 to implement this plan.`), and run `fx models ls --json` for exact catalog IDs.

## Close a subagent

Closing stops the turn, drops queued messages, and deletes the subagent and its children permanently so they stay absent on resume. Highlight it in the agent list and press `delete` (`backspace`) twice, or ask the parent to close it; messaging a closed name starts fresh.

Read the [Subagents reference](https://fx.sh/docs/capabilities/subagents/reference.md) for the `subagent` tool schema, limits, status states, per-subagent screen settings, exit and resume rules, Ultrafast inheritance, and access rules.

---

[Browse all fx documentation](https://fx.sh/llms.txt)
