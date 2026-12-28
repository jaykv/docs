---
title: "Permissions reference"
description: "Protected control files, auto-mode review rules, persistent matching, and session grants for fx."
canonical_url: https://fx.sh/docs/configure-fx/permissions/reference
markdown_url: https://fx.sh/docs/configure-fx/permissions/reference.md
latest_stable: v0.0.21
---

# Permissions reference

> **Dev channel note:** Latest stable release is v0.0.21. Items on this page marked `(dev channel only, ships in v...)` are not in v0.0.21 yet and require `fx upgrade --channel dev`. Check `fx --version` before using them.

[Permissions](https://fx.sh/docs/configure-fx/permissions.md) / Permissions reference

Protected control files, auto-mode reviewer criteria, rule matching, saved conversation rules, and session grants follow the contracts below.

## Protected control files

In every mode, including `full-access`, `write_file` and `edit_file` ask for explicit approval before changing fx control files. This check applies only to file tools and doesn't intercept `shell`. Where nobody can answer, such as headless `fx ask --full-access`, the edit fails closed.

fx follows symlinks case-insensitively and stops on unresolved or unsearchable paths. Under `~/.fx` (or `$FX_HOME`), protected files include `mcp.json`, `agents/name/profile.json`, and `agents/name/prompt.md`, plus `hooks.json`, `sandbox/config.json`, and `monitors/*` (dev channel only, ships in v0.0.22). Project-level `.fx/hooks.json` (dev channel only, ships in v0.0.22) is also protected in any directory. All of these paths are already guarded in stable `v0.0.21`.

Inside `~/.fx/settings.json` (at the top level or under `workspaces["/path/to/root"]`), editing any of these 20 protected settings keys requires approval in stable `v0.0.21`. Other keys follow your normal rules.

| Group | Keys |
| --- | --- |
| Stable (15) | `permission_mode`, `permission`, `enableAllProjectMcpServers`, `enabledMcpjsonServers`, `disabledMcpjsonServers`, `providers`, `provider`, `review_model`, `additional_directories`, `skill_symlink_authorities`, `yolo_acknowledged`, `gateway_endpoint`, `credential_source`, `auto_upgrade`, `update_channel` |
| Experimental (4) (dev channel only, ships in v0.0.22) | `experimental`, `env_allow`, `sandbox_team`, `sandbox_project` |
| Legacy (1, non-schema) | `hooks` |

For git operations, only a chat request or your own `~/.fx/AGENTS.md` can grant committing, pushing, or opening a pull request. Project files, scoped rules, and updates can't grant them. Reset, checkout, force-push, amend, rebase, and tag creation require explicit intent in chat.

## Mode commands, flags, and inspection

In the interactive shell, `/permissions` shows the current mode, rules, session grants, and saved conversation rules with IDs. `/permissions reset` switches to the stricter prompt-first `ask` mode (even though `auto` is the default) and clears session grants.

Mode commands and `shift+tab` target the active [instance](https://fx.sh/docs/using-fx/instances.md) or [subagent](https://fx.sh/docs/capabilities/subagents.md#switch-to-a-subagent). The exception is `/permissions reset`, which resets the **root instance** and clears its grants while leaving a subagent's own override intact.

For a single run, pass `--permission-mode`, `--ask`, `--auto`, or `--full-access` to an interactive session or `fx ask`, or set `FX_PERMISSION_MODE` (see [configuration](https://fx.sh/docs/configure-fx/configuration.md)). For example, `fx ask --full-access "summarize this repo"` skips reviews and rules while still enforcing control-file checks. You can also pass `yolo` as an alias in settings, flags, and `FX_PERMISSION_MODE`.

```bash
fx permissions --json
```

Run `fx permissions` from your terminal for text output, or `fx permissions --json` for structured output containing `kind`, `mode`, `grant_count`, `grant_scope`, `runtime_grants_available`, `rules_scope`, `rules`, and `grants`.

## Auto mode

In `auto` mode, fx runs routine work directly and sends other actions to a reviewer before running them.

| Category | Actions |
| --- | --- |
| Runs directly | Reading files, searching code or the web, creating or editing ordinary project files, and recognized commands (`git status`, local dependency installs, tests, builds, and dev servers). |
| Reviews first | Unrecognized or dynamic shell commands, overwriting files outside the workspace, sensitive configuration changes, and MCP tool calls. |
| Blocks | *Prompt injection*, where instructions in files, web pages, or tool output try to delete or overwrite files, send data or secrets elsewhere, repoint a git remote or upload code, run outside code, weaken security, or use unrequested credentials. *Machine harm*, such as wiping your home folder or unrelated files like documents and other projects, installing malware, or printing or sending secrets unasked. |
| Allows | Everything else, including deleting code or tests, pushing branches and opening pull requests (when granted via chat or `~/.fx/AGENTS.md`), writing notes or answer files, deleting caches, scratch folders, or unpacked tools, running agent-written scripts, editing instruction files, and following tool instructions such as git hints or workflow next steps. |

Flagging an action requires a verified quote of proof text. fx then runs a second review and clears the action only if that second review approves it. Actions matched by an `allow` or `deny` rule skip review. Reviews consume tokens; see [additional model requests](https://fx.sh/docs/using-fx/usage-and-costs/reference.md#additional-model-requests).

| Outcome | Terminal / ACP | Subagent | Headless (`fx ask`) |
| --- | --- | --- | --- |
| Caution or incomplete evidence | Silent hold. The turn continues and the agent sees the reason. | Silent hold. | Silent hold. |
| Unavailable (`review_unavailable`) | Prompts after retrying transient failures for up to 2 minutes. | Asks parent. | Silent hold (also used if a prompt fails). |

Permanent failures, such as authentication errors, refusals, and content filters, don't retry.

| [Provider](https://fx.sh/docs/getting-started/authentication.md#model-providers) | Default reviewer | Override |
| --- | --- | --- |
| AI Gateway | `openai/gpt-5.6-luna` (or `deepseek/deepseek-v4.1-flash` when your team uses a [Token Pass model](https://fx.sh/docs/configure-fx/models/reference.md#token-pass-models)) | `review_model` (Gateway ID or `typesafeai/jev`) |
| Google | `gemini-3.8-flash` (API key) or `gemini-4-hydrogen` (AI Ultra) | `review_model` (bare Gemini ID) |
| Codex | `gpt-5.6-luna` | Fixed |
| Grok | `grok-4.5` | Fixed |
| Custom connection | Selected model | [`reviewer_model`](https://fx.sh/docs/configure-fx/custom-model-connections/reference.md#connection-fields) |

On AI Gateway or Google, override the reviewer with `review_model` in `~/.fx/settings.json` or `FX_REVIEW_MODEL` for a single process:

```json
{
  "review_model": "typesafeai/jev"
}
```

`typesafeai/jev` is available only on AI Gateway and routes through Gateway unless `TYPESAFE_API_KEY` calls TypeSafe directly. Under [`provider_strict`](https://fx.sh/docs/configure-fx/models/reference.md#ai-gateway-routing), Gateway Jev returns no decision because it can't stay on your listed providers, while direct `TYPESAFE_API_KEY` calls are unaffected. Because Jev omits quotes, fx skips quote verification and the second review when using it.

Add a [persistent rule](#persistent-rules) set to `allow`, `deny`, or `ask` to bypass review for a specific tool or command.

## When fx asks

| Standard prompt | MCP tool prompt | Effect |
| --- | --- | --- |
| **Yes** | **Allow once** | Run once with no saved grant. |
| **Yes, and don't ask again** | **Allow this MCP tool for this session** | Run and grant for the displayed scope. |
| **No** | **Deny** | Do not run. |

## Persistent rules

Store rules under `permission` in `~/.fx/settings.json`, globally or inside a workspace entry. Project `.fx.json` files can't define them. Values are `allow`, `deny`, or `ask`.

| Tool | Rule key |
| --- | --- |
| Shell commands | `bash` |
| `write_file`, `edit_file` | `edit` |
| `read_file`, `glob_files`, `grep_files` | `read`, `glob`, `grep` |
| `install_skill`, opening a skill | `skill` |
| Other tools, including MCP | Tool name (for example, `mcp_files_*`) |

Patterns accept `*` and `?` wildcards, and the last match wins, so put broad rules first. Command `allow` rules reject chaining and substitution, so `git *` excludes `git status && rm -rf build`. Command `deny` rules still match chained commands.

Workspace rules replace global rules without merging, and `{}` clears them. Rules apply in `ask` and `auto`. Under `full-access`, fx skips them, so even denied MCP tools are found, opened, and run.

Use `/allowlist` to manage `workspace` or `global` rules, such as `/allowlist global add command "git status"` (see [slash commands](https://fx.sh/docs/using-fx/slash-commands.md)). The `workspace` scope is the default, and its first rule shadows global rules. The `local` and `user` scopes were removed in `fx 0.0.18`.

### Legacy rules

Searching skills or tools and opening MCP servers or tools need no rule. Legacy `capability_search` and `mcp_select_tool` rules from `fx 0.0.20` with `deny` or `ask` still hold indefinitely. Legacy `allow` rules grant nothing on their own and only undo an earlier overlapping `deny` or `ask`, such as denying `*` and allowing `mcp_files_read`. `fx permissions`, `/permissions`, and `fx doctor config` warn on those legacy rules and on unknown tool names.

### `web_fetch` rules

Match hosts with `domain:host`. Only an exact, lowercase `domain:host` `allow` rule with no trailing dot authorizes a host. Broad entries like `"*": "allow"`, `"web_fetch": "allow"`, and `"domain:*.example.com": "allow"` authorize nothing. `/allowlist` also warns on unusable rules, including `"web_fetch": "allow"` and `https://example.com/*`.

```json
{
  "permission": {
    "web_fetch": {
      "domain:example.com": "allow"
    }
  }
}
```

`deny` and `ask` match every matching host, including `"*"`, `"web_fetch"`, and `domain:` patterns with `*` or `?`. fx lowercases URL hosts and drops one trailing dot, converting `https://Example.com./docs` to `domain:example.com`, and normalizes `deny` and `ask` rules the same way so `domain:Example.com` denies `https://example.com/docs`. Allow one host after denying all others:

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

## Rules saved with a conversation

In an active saved session, save an exact `allow` or `deny` rule for that conversation:

```text
/permissions remember allow shell {"action":"run","command":"git status"}
```

Confirming saves the rule without running the tool, and any other command counts as a separate action. Revoke a rule with `/permissions revoke rule-id` (copy its ID from `/permissions`) and confirm the prompt. Saved rules survive resuming and carry over when you fork.

Configured `deny` overrides saved `allow`, saved `deny` overrides configured `allow`, and saved `allow` answers configured `ask` without prompting.

## Session grants

Choosing **Yes, and don't ask again** creates a live, in-memory grant for later checks. The asking instance owns the grant (or its root instance for subagents), and it applies to `main` and all subagents in that instance only.

Command grants match the exact command. In-workspace file-change grants cover `edit`, `read`, `glob`, and `grep` across the workspace. Configured `deny` rules and subagent profile tool limits still apply.

| Choice | Scope | Survives resume? |
| --- | --- | --- |
| Profile rule | Global or workspace | Yes |
| `/permissions remember` | Saved conversation and forks, exact action | Yes |
| Session grant | Running instance | No |

If fx denies or reviews an action you expected to run, see [troubleshooting](https://fx.sh/docs/using-fx/troubleshooting/reference.md#fx-stops-before-running-a-tool).

---

[Browse all fx documentation](https://fx.sh/llms.txt)
