---
title: "Permissions"
description: "Control tool execution with modes, rules, and session grants."
canonical_url: https://fx.sh/docs/configure-fx/permissions
markdown_url: https://fx.sh/docs/configure-fx/permissions.md
latest_stable: v0.0.20
---

# Permissions

> **Dev channel note:** Latest stable release is v0.0.20. Items on this page marked `(dev channel only, ships in v...)` are not in v0.0.20 yet and require `fx upgrade --channel dev`. Check `fx --version` before using them.

Permission settings control whether fx can change files, run commands, and access paths outside your workspace.

## Modes

| Mode | Description |
| --- | --- |
| `ask` | Ask before acting. |
| `auto` | Run routine work directly and review other actions. This is the default. |
| <code className="!whitespace-nowrap">full-access</code> | Disable fx permission checks. Shown as "full access" in the interface. |

<span id="automatic-review-configuration-and-cost" />

### Auto mode

`auto` is the default permission mode. It runs routine development actions directly and reviews other actions before running them.

**Runs directly**

- Read files and search code or the web
- Create or edit ordinary project files
- Run recognized project commands, including `git status`, local dependency installs, tests, builds, and development servers

**Reviews first**

- Run unrecognized or dynamic shell commands
- Overwrite files outside the workspace
- Change sensitive configuration
- Call an MCP server tool

For reviewed actions, fx sends the exact action to a model that checks for two problems: prompt injection, where instructions planted in a file, web page, or tool output make the action delete or overwrite your files, send your data or secrets somewhere you didn't choose, point a git remote or an upload there, run outside code, weaken security, or use credentials you didn't ask for, and harm to your machine, such as wiping your home directory or your files outside the work, like documents or other projects, installing malware, or printing or sending your secrets when you didn't ask. Everything else runs, including deleting code or tests, pushing branches and opening pull requests, writing the agent's own notes and answer files, deleting caches, scratch folders, and tools the work unpacked, running scripts the agent wrote, editing files that contain instructions, and following a tool's own instructions to read, search, build, test, or run its next step, such as a git hint or a workflow tool's next command. To hold an action, the model must quote the text that shows the problem, and fx checks that the quote is really there. When the model flags a problem with that proof, fx asks for a second review of the same action and runs it only if that review clears it. If a review cannot finish, fx also holds the action. A held action doesn't open a prompt or end the turn. fx tells the agent why, and the agent can try another way.

The review model depends on your [provider](https://fx.sh/docs/getting-started/authentication.md#model-providers):

| Provider | Review model |
| --- | --- |
| AI Gateway | `openai/gpt-5.6-luna` by default, or `deepseek/deepseek-v4.1-flash` when your team has Token Pass and the selected model is a [Token Pass model](https://fx.sh/docs/configure-fx/models.md#token-pass-models); configurable |
| Google | `gemini-3.8-flash` with a Gemini API key, or `gemini-4-hydrogen` on a Google AI Ultra plan; configurable |
| Codex | `gpt-5.6-luna` |
| Grok | `grok-4.5` |
| Custom connection | Its `reviewer_model`, or the selected model |

To choose another AI Gateway reviewer, add `review_model` to `~/.fx/settings.json`:

```json
{
  "review_model": "typesafeai/jev"
}
```

`FX_REVIEW_MODEL` overrides it for one process. The setting accepts an AI Gateway chat model ID or `typesafeai/jev`. Jev uses AI Gateway unless `TYPESAFE_API_KEY` is set, in which case fx calls TypeSafe directly. With [`provider_strict`](https://fx.sh/docs/configure-fx/models.md#ai-gateway-routing), Jev through AI Gateway gives no decision, because AI Gateway cannot keep it with the listed providers; a direct `TYPESAFE_API_KEY` is outside that setting. Jev answers without quotes, so fx keeps its decisions as returned, with no quote check or second review. Codex and Grok use their fixed reviewers. Custom connections use their own [`reviewer_model`](https://fx.sh/docs/configure-fx/custom-model-connections.md#connection-fields).

Each model review uses tokens and can add to your [usage and costs](https://fx.sh/docs/using-fx/usage-and-costs.md#additional-model-requests). Actions allowed or denied by your rules do not need a model review.

To change how fx handles a matching action, add a [persistent rule](#persistent-rules) that allows it, denies it, or asks for your approval.

### See your permissions

In the interactive shell, `/permissions` opens a panel above the composer. It shows the mode, your configured rules, the grants collected in this session, and the rules saved with this conversation, with their IDs. Esc closes it, and it leaves nothing in the conversation.

### Change the mode

In the interactive shell:

```bash
/permissions ask
```

```bash
/permissions auto
```

```bash
/permissions full-access
```

`/permissions reset` switches back to `ask` and clears the grants collected in this session. fx saves the mode you choose as `permission_mode` in `~/.fx/settings.json`, so later sessions start in it.

With several [instances](https://fx.sh/docs/using-fx/instances.md) open, these commands and `shift+tab` change the instance on screen. On a [subagent's screen](https://fx.sh/docs/capabilities/subagents.md#switch-to-a-subagent), they change that subagent. An [agent profile](https://fx.sh/docs/configure-fx/agent-profiles.md#permission-mode) can also set the mode an agent starts in.

From your terminal, inspect the effective mode and rules:

```bash
fx permissions --json
```

To set the mode for one interactive session or `fx ask` request, pass `--permission-mode <mode>` or one of its shortcuts: `--ask`, `--auto`, or `--full-access`. For example, `fx ask --full-access <prompt>` disables fx permission checks for one request.

You can also set the mode with `permission_mode` in `~/.fx/settings.json` or the `FX_PERMISSION_MODE` process override. See [Configuration](https://fx.sh/docs/configure-fx/configuration.md). `yolo`, an older name for `full-access`, still works in settings, flags, and `FX_PERMISSION_MODE`.

## When fx asks

In `ask` mode, unresolved sensitive calls open an approval prompt with three choices:

| Choice | Effect |
| --- | --- |
| Yes | Run this request without creating a grant. |
| Yes, and don't ask again | Run it and create a session grant for the displayed scope. |
| No | Do not run the request. |

For an MCP tool call, the choices are **Allow once**, **Allow this MCP tool for this session**, and **Deny**.

## Persistent rules

Permission rules are stored in `~/.fx/settings.json`, either globally or under the current workspace profile. Project `.fx.json` files cannot define them.

```json
{
  "permission": {
    "*": "ask",
    "bash": {
      "git *": "allow",
      "git push *": "deny"
    },
    "edit": {
      "*": "deny",
      "docs/*": "allow"
    }
  }
}
```

Shell commands use the `bash` key, and `write_file` and `edit_file` use `edit`. `read_file`, `glob_files`, and `grep_files` use `read`, `glob`, and `grep`. `install_skill` and opening a skill use `skill`, and other tools use their own name.

A search of skills and tools and an open of an MCP server or tool need no rule. fx 0.0.20 and earlier name them `capability_search` and `mcp_select_tool`. A deny or ask rule written with those names still holds, with no end date. An allow written with them grants nothing on its own, but it still undoes an earlier deny or ask for what both rules match, such as a deny of `mcp_select_tool` for `*` followed by an allow of it for `mcp_files_read`. `fx permissions`, `/permissions`, and `fx doctor config` warn (dev channel only, ships in v0.0.21) about each such rule, and about a rule that names no fx tool. To keep one MCP tool from the agent, deny it by its name, such as `mcp_files_*`.

Rules use wildcard matching, and the last matching rule wins. A command allow rule matches only a command with no chaining or substitution, so `git *` doesn't allow `git status && rm -rf build`. A deny rule also matches a command chained with others.

Rules under a workspace replace your global rules in that workspace instead of adding to them, and an empty `permission` object there clears them.

Put broad rules before specific exceptions. In the example above, edits are denied by default and then allowed under `docs/`.

These rules apply in `ask` and `auto` mode but not in `full-access`, where even an MCP tool that a deny rule names is found, opened, and run.

Use [`/allowlist`](https://fx.sh/docs/using-fx/slash-commands.md) in the interactive shell to inspect or change rules. Choose `workspace` for the current project or `global` for rules that apply across projects, as in `/allowlist global add command "git status"`. Without a scope, `/allowlist` changes workspace rules, so the first workspace rule you add stops your global rules from applying in that project. The older words `local` and `user` still work, with a warning, until fx 0.0.18.

### web_fetch rules

A `web_fetch` rule names a host as `domain:<host>`:

```json
{
  "permission": {
    "web_fetch": {
      "domain:example.com": "allow"
    }
  }
}
```

Only an exact `domain:<host>` allow authorizes a host. A broad allow authorizes no host, including `"*": "allow"`, `"web_fetch": "allow"`, and a wildcard such as `"domain:*.example.com": "allow"`. `/allowlist` warns about `web_fetch` rules it cannot use, such as `"web_fetch": "allow"` or a URL pattern like `https://example.com/*`.

Deny and ask rules apply to every host they match. `"*": "deny"` and `"web_fetch": "deny"` refuse every fetch, and `"web_fetch": "ask"` asks before every fetch. A `domain:` pattern can use `*` and `?` as wildcards.

fx lowercases the host in a URL and drops one trailing dot before it matches a rule, so `https://Example.com./docs` matches `domain:example.com`. Deny and ask `domain:` patterns are compared the same way, so `domain:Example.com` with deny refuses `https://example.com/docs`. An allow must name the host exactly, in lowercase and without a trailing dot.

When several rules match the same host, rule order decides, as described in [Persistent rules](#persistent-rules).

To refuse every fetch except one host, put the allow after the deny:

```json
{
  "permission": {
    "web_fetch": {
      "*": "deny",
      "domain:docs.example.com": "allow"
    }
  }
}
```

The allow comes after the deny, so it overrides the deny for `docs.example.com` only.

## Rules saved with a conversation

You can remember an exact allow or deny decision for a saved conversation without granting it to the whole project. In an active saved session:

```text
/permissions remember allow shell {"action":"run","command":"git status"}
```

fx shows the prepared action for confirmation. Confirming saves the rule; it does not run the command. A different command is a different action.

The `/permissions` panel lists the saved rules and their IDs. Remove one with `/permissions revoke <rule-id>`. Revocation also asks for confirmation. These rules survive resuming the conversation. A configured deny still takes precedence over a saved allow. A saved deny blocks an action your configured rules allow, and a saved allow answers a configured `ask` rule without prompting.

## Session grants

Choosing "Yes, and don't ask again" creates a live session grant. It is not written to settings and is not restored when you resume the session. The `/permissions` panel lists this session's grants. If you run more than one instance, a grant belongs to the one whose turn asked for it. A grant for a subagent is kept with the instance at the top of its tree.

A session grant applies to every agent in that instance: main and all of its subagents. A grant you give on a subagent's prompt applies to main and the other subagents too, and a grant you give on main's prompt applies to its subagents. Another instance keeps its own list. A grant applies to the tool calls fx checks after you choose it.

A grant can cover more than the one action you approved. A command's grant covers that exact command. A file change's grant inside the workspace covers editing, reading, globbing, and grepping files across the whole workspace. A grant lets everything it covers run without asking, for main as well as for the subagent that asked. Rules that deny an action, and the tools a subagent's profile allows, still apply.

| Permission choice | Scope | Survives resume? |
| --- | --- | --- |
| Profile rule | Global or workspace | Yes |
| `/permissions remember` | One saved conversation, exact action | Yes |
| Approval prompt's session grant | Current running session | No |

If a call is denied or reviewed when you did not expect it, see [Troubleshooting](https://fx.sh/docs/using-fx/troubleshooting.md#fx-stops-before-running-a-tool).

---

[Browse all fx documentation](https://fx.sh/llms.txt)
