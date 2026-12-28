---
title: "Configuration reference"
description: "Complete reference for fx configuration keys, defaults, precedence, workspace scoping, environment variables, proxies, and compatibility."
canonical_url: https://fx.sh/docs/configure-fx/configuration/reference
markdown_url: https://fx.sh/docs/configure-fx/configuration/reference.md
latest_stable: v0.0.21
---

# Configuration reference

> **Dev channel note:** Latest stable release is v0.0.21. Items on this page marked `(dev channel only, ships in v...)` are not in v0.0.21 yet and require `fx upgrade --channel dev`. Check `fx --version` before using them.

[Configuration](https://fx.sh/docs/configure-fx/configuration.md) / Configuration reference

fx loads settings from `~/.fx/settings.json`, `.fx.json`, agent profiles, environment variables, and CLI flags. For scope summaries and starter examples, see [configuration](https://fx.sh/docs/configure-fx/configuration.md).

## Files and precedence

Boolean switches accept `true`, `false`, `on`, or `off`. Permission, model, provider, and account settings use dedicated commands (`/permissions`, `/model`, `fx provider`, and `fx login`). Edit `~/.fx/settings.json` directly for `review_model`, `first_call_tool_choice`, `provider_order`, `context_limits`, and `gateway_endpoint`. When `fx config` refuses a key, it prints the command to use instead. Running `fx config set` or `fx config unset` edits personal keys and also removes copies in [workspace entries](#workspace-entries).

[MCP servers](https://fx.sh/docs/capabilities/mcp.md) use separate files: `~/.fx/mcp.json` and `.mcp.json` in your workspace root.

Set `FX_HOME` to an absolute directory path to replace `~/.fx` for settings, sessions, and state. Messages display `$FX_HOME`, and `fx status` prints the resolved path. fx creates missing parent directories on first use and works without `HOME`, rejecting regular files, `/`, and your home directory itself so state stays private. Profiles still share the OS keychain.

When multiple sources define a setting, the highest source wins:

1. Command-line flag, where supported.
2. Environment variable (except `FX_PERMISSION_MODE` when a personal profile sets it).
3. [`fx ask --config key=value`](https://fx.sh/docs/using-fx/fx-ask/reference.md#override-a-setting-for-one-request), for one request.
4. [Agent profile](https://fx.sh/docs/configure-fx/agent-profiles.md) selected with `fx --profile` (interactive only). Personal profiles override `FX_PERMISSION_MODE` with their `permission_mode`, though CLI flags still win; `FX_MODEL`, `--model`, `--effort`, and `--provider` override the profile's `model`. Repository profiles ignore `permission_mode`.
5. Matching workspace entry in `~/.fx/settings.json`.
6. Global entry in `~/.fx/settings.json`.
7. `.fx.json` in your workspace root.
8. Built-in default.

Settings files have a 64 KiB limit, and fx ignores unknown keys. An invalid value can skip the rest of that file or workspace entry (keeping only provider and model choices) and report a warning at startup. Run `fx doctor config` for closest-match suggestions and legacy key names.

If other users can write to `~/.fx` or `~/.fx/settings.json`, fx removes their write access at startup, loads the file, and warns you to check it (`fx ask` writes the warning to `stderr`). If fx can't tighten permissions, it skips those settings.

### Check settings in your editor

Run `fx config schema` to print the authoritative JSON Schema for `~/.fx/settings.json` for your installed version, or add `--project` for `.fx.json`. The hosted schemas at `https://fx.sh/schemas/settings.json` and `https://fx.sh/schemas/fx.json` track the latest stable release (`v0.0.21`). Redirect `fx config schema` to a local file when validating against a different build. fx ignores `$schema` at runtime.

```json
{
  "$schema": "https://fx.sh/schemas/settings.json"
}
```

## Project configuration

Add shared defaults to `.fx.json` in your working directory:

```json
{
  "max_agent_steps": 40,
  "max_tool_result_bytes": 131072
}
```

| Field | Type | Default | Description |
| --- | --- | --- | --- |
| `max_agent_steps` | int | `0` | Maximum agent steps per turn (`>= 0`; `0` means unlimited). |
| `max_tool_result_bytes` | int | `65536` | Tool output budget in model context, in bytes (`>= 1024`). Saved results may exceed it. |
| `context` | bool | `true` | Load [project instructions](https://fx.sh/docs/configure-fx/project-instructions.md). |
| `provider_order` | string[] | unset | Up to 8 preferred AI Gateway provider slugs, in order. |
| `provider_strict` | bool | `false` | Restrict AI Gateway model requests to `provider_order`. Web search backends aren't restricted. |

Only these five fields apply in `.fx.json`; fx ignores any others and warns. Keep personal settings, models, and permissions in `~/.fx/settings.json`. Read [AI Gateway routing](https://fx.sh/docs/configure-fx/models/reference.md#ai-gateway-routing) for provider examples.

## User profile

Restart fx after editing `~/.fx/settings.json` by hand. It also accepts the five [project settings](#project-configuration).

```json
{
  "collapse_tool_calls": true,
  "session_titles": false
}
```

### Agent and model settings

| Field | Type | Default | Description |
| --- | --- | --- | --- |
| `provider` | string | `"gateway"` | `"gateway"`, `"google"`, `"codex"`, `"grok"`, or a custom connection name. |
| `providers` | object | `{}` | Top-level-only [custom model connections](https://fx.sh/docs/configure-fx/custom-model-connections.md). |
| `gateway_endpoint` | object | unset | Top-level-only custom AI Gateway endpoint and key file. See note below. |
| `models` | object | provider default | Saved model ID per provider, such as `{"gateway":"google/gemini-4-neon"}`. |
| `permission_mode` | string | `"auto"` | `"ask"`, `"auto"`, or `"full-access"`. Legacy `"yolo"` is still accepted. |
| `experimental.respond_style_short` (dev channel only, ships in v0.0.22) | bool | `false` | Dev channel only (compiled out of stable `v0.0.21`). Prepends `simple` to your messages on root agent turns, including earlier and follow-up messages; saved messages stay unchanged. |
| `first_call_tool_choice` | string | `"auto"` | `"auto"` or `"none"` for a turn's first request. Required vision fallback overrides it. |
| `review_model` | string | per provider | Auto-mode reviewer ID for AI Gateway (or `typesafeai/jev`) and Google. Codex and Grok stay fixed. See defaults below. |
| `fast_mode` | bool | `false` | Faster inference when supported. |
| `ultrafast_mode` | bool | `false` | Higher-priced [OpenAI Ultrafast tier](https://fx.sh/docs/configure-fx/models/reference.md#ultrafast-mode) for eligible AI Gateway models. |
| `effort` | string or null | `"auto"` | `"auto"` (shown as `default` in `/model`, `/effort`, and `ctrl+t`) or a model-supported level. `"default"`, `"adaptive"`, and `null` normalize to `"auto"`. |
| `auto_compact_percent` | int | `80` | [Auto-compaction](https://fx.sh/docs/using-fx/context-compaction.md) threshold (`10` to `80`) as a percentage of usable input left after instructions and tools. |
| `tool_placement` | object | see note | Maps a built-in tool to `"always"` or `"on_demand"`. See [on-demand tools](https://fx.sh/docs/capabilities/tools/reference.md#choose-which-tools-are-offered-on-demand). |
| `cache_warming` | bool | `true` | Keep a waiting Claude [prompt cache](https://fx.sh/docs/using-fx/usage-and-costs/reference.md#cache-warming) alive through AI Gateway for up to 30 minutes. |

`gateway_endpoint` accepts a `base_url` (`https://ai-gateway.vercel.sh` or loopback `http://127.0.0.1:port` or `http://[::1]:port`) paired with `auth` (`{"type":"bearer","file":"name.key"}`) or loopback-only `key_file` (`"name.key"`) inside `~/.fx/`.

`review_model` defaults to `openai/gpt-5.6-luna` on AI Gateway, `gemini-3.8-flash` with a Gemini API key, and `gemini-4-hydrogen` on a Google plan. Read [auto mode](https://fx.sh/docs/configure-fx/permissions/reference.md#auto-mode) for how reviews work.

For `tool_placement`, `install_skill` defaults to `"on_demand"` and all other built-in tools default to `"always"`. Legacy `"direct"` and `"toolbox"` values still work; the CLI warns before their removal in `0.0.24`. In non-WASM dev builds, `monitor` (dev channel only, ships in v0.0.22) also defaults to `"on_demand"` (compiled out of stable `v0.0.21`).

For related fields, see `context_limits` in [context limits](https://fx.sh/docs/configure-fx/context-limits.md), `permission` in [permissions](https://fx.sh/docs/configure-fx/permissions.md), and `skill_symlink_authorities` in [skill discovery roots](https://fx.sh/docs/capabilities/skills.md#discovery-roots).

### Interface and update settings

| Field | Type | Default | Description |
| --- | --- | --- | --- |
| `slash_menu_categories` | bool | `true` | Show command categories and skill sources in search results. |
| `auto_upgrade` | bool | `true` | Download and install updates in the background; restarts when idle (`ctrl+g` reloads). |
| `update_channel` | string | `"stable"` | `"stable"` or `"dev"`. |
| `collapse_tool_calls` | bool | `false` | Summarize tool-call groups (`ctrl+o` opens **Full detail**). |
| `message_background` | bool | `false` | Fill the background behind your sent messages. |
| `session_titles` | bool | `true` | Generate an [automatic title](https://fx.sh/docs/using-fx/sessions.md#session-titles) from the first prompt (uses an extra model request). |
| `theme` | string | unset (`"fx"`) | `"fx"` (follows terminal), `"light"`, `"dark"`, `"off"` (terminal colors), a shipped theme such as `"geist"`, or a `~/.fx/themes/` name without `.json`. |
| `shortcuts` | object | `{}` | Top-level-only key chords mapping to a `/` command string or preset. See note below. |
| `rex_resume_rule` | bool | `true` | Add fx's resume command to Rex's config so Rex reopens sessions after a restart. See [Rex resume rule](#rex-resume-rule). |
| `rex_session_rename` | bool | `true` | Inside a Rex tab, name the Rex session after the chat title when Rex permits agent renames. See [Rex session renaming](#rex-session-renaming). |
| `prompt_history.enabled` | bool | `true` | Save prompts and slash commands for input history. |
| `status_line.context` | bool | `false` | Show context usage in the footer. |
| `status_line.session` | bool | `false` | Show the session title in the footer. |
| `status_line.workspace` | bool | `false` | Show the workspace path and Git branch in the footer. |
| `sound.turn_end` | bool | `true` on macOS, `false` elsewhere | Play a sound when a turn finishes. |
| `sound.attention_required` | bool | `true` on macOS, `false` elsewhere | Play a sound when fx needs attention. |
| `sound.max` | bool | `false` | Play extra interaction sounds when sound is on. |

When `theme` is unset, `fx config get theme` exits `1`. Use `/theme` to pick a theme, `fx theme show` to inspect it, and `fx theme check theme-name` to validate it. See [themes](https://fx.sh/docs/configure-fx/themes.md) for custom theme options.

`shortcuts` accepts up to 32 key chords (`<= 64` bytes each, such as `ctrl+1` or `alt+m`), mapped to a `/` command string or a preset `{provider, model, effort, fast_mode}`. Edit entries with `fx config set shortcuts.chord`.

Sound settings apply to interactive sessions only; `fx ask` never plays sounds or rings the terminal bell.

## Workspace entries

Override settings for a single project under `workspaces` using its absolute path:

```json
{
  "max_agent_steps": 40,
  "workspaces": {
    "/path/to/project": {
      "max_agent_steps": 80
    }
  }
}
```

| Rule | Keys | Notes |
| --- | --- | --- |
| Top-level only | `$schema`, `providers`, `gateway_endpoint`, `shortcuts`, `workspaces` | Ignored inside workspace entries. |
| Workspace only | Local `permission` rules, `additional_directories`, `enabledMcpjsonServers`, `disabledMcpjsonServers`, `enableAllProjectMcpServers` | Manage with `fx workspace` ([additional directories](https://fx.sh/docs/configure-fx/additional-workspaces.md)), `fx mcp approve` or `reject`, and [`/trust`](https://fx.sh/docs/capabilities/mcp.md#project-configuration-and-trust). |
| Dropped on merge | `update_channel`, `status_line.workspace` | Confirm the active value with `fx config get`. |
| Legacy preferences | `model`, `effort`, `fast_mode`, `ultrafast_mode`, `fast_mode_model_bound`, `slash_menu_categories`, `collapse_tool_calls`, `prompt_history.enabled`, `status_line.context`, `status_line.session` | Still load in `v0.0.21`, but `fx doctor config` warns to move them out. Menu changes save globally. |

## Environment variables

fx trims ASCII whitespace from setting-override `FX_*` values and treats blank values as unset unless noted otherwise. Strict booleans accept `1`, `true`, `on`, `yes`, `0`, `false`, `off`, or `no` (case-insensitive); invalid typed values fail startup.

```bash
FX_MAX_AGENT_STEPS=20 fx
```

| Variable | Type | Default | Description |
| --- | --- | --- | --- |
| `AI_GATEWAY_API_KEY` | string | unset | Vercel AI Gateway API key. |
| `GEMINI_API_KEY` | string | unset | Google Gemini API key. |
| `VERCEL_OIDC_TOKEN` | string | unset | Authentication token in Vercel-managed environments. |
| `FX_PROVIDER` | string | unset | Built-in provider or custom connection. |
| `FX_MODEL` | string | unset | Active provider's model ID. |
| `FX_ULTRAFAST` | strict bool | unset | Enable or disable [Ultrafast](https://fx.sh/docs/configure-fx/models/reference.md#ultrafast-mode). |
| `FX_REVIEW_MODEL` | string | unset | Override `review_model` for AI Gateway or Google. Non-model IDs fail startup. |
| `TYPESAFE_API_KEY` | string | unset | Call TypeSafe directly when using `typesafeai/jev`. |
| `FX_PROVIDER_ORDER` | string | unset | Comma-separated AI Gateway slugs (alphanumeric and `-`, up to 8, unique, non-empty). |
| `FX_PROVIDER_STRICT` | strict bool | unset | Enable or disable strict AI Gateway model routing. |
| `FX_PERMISSION_MODE` | string | unset | `ask`, `auto`, `full-access`, or legacy `yolo` (case-insensitive). Invalid values fail startup. |
| `FX_MAX_AGENT_STEPS` | int | unset | Override `max_agent_steps` (`>= 0`; `0` means unlimited). |
| `FX_AUTO_COMPACT_PERCENT` | int | unset | Override `auto_compact_percent` (`10` to `80`). |
| `FX_THEME` | string | unset | Theme name, using the same values as `theme` (including `off`). |
| `FX_SOUND` | string | unset | Interactive only: `off`, `0`, or `false` disables all; `max` enables all; any other non-blank value enables `turn_end` and `attention_required`. |
| `FX_AUTO_UPGRADE` | string | unset | `0` or `false` (case-insensitive) disables upgrades. No value enables them when `auto_upgrade` is `false`. |
| `FX_NO_OPEN_BROWSER` | presence | unset | Checked for presence, even `0` or `""`. Prints authentication URLs and does not open a browser. |
| `FX_HOME` | path | `~/.fx` | Absolute folder replacing `~/.fx`. |
| `NO_COLOR` | presence | unset | Non-empty disables color in help (no styling), `fx ask`, and the TUI (keeps bold, dim, and reverse). |
| `TERM` | string | unset | `dumb` disables color in help and `fx ask`; interactive `fx` exits and suggests `fx ask`. |

Other variables live on their feature pages: proxy variables and `SSL_CERT_FILE` are [below](#proxies-and-trusted-certificates); `FX_INSTALL_DIR`, `ZDOTDIR`, and `XDG_CONFIG_HOME` are in [installation](https://fx.sh/docs/getting-started/installation.md) (`XDG_CONFIG_HOME` also affects Git and Rex paths); `FX_SESSIONS_DIR` is in [libfx durability](https://fx.sh/docs/lib/durability.md); and `COLORFGBG` is in [terminal mode detection](https://fx.sh/docs/configure-fx/themes/reference.md#how-fx-knows-the-terminals-mode).

### Diagnostics

| Variable | Type | Default | Description |
| --- | --- | --- | --- |
| `FX_DEBUG_RECORD` | bool | unset | Accepts `1`, `true`, `yes`, or `on`. Writes a private terminal recording under `~/.fx/recordings/`. |
| `FX_DEBUG_RECORD_SILENT_BANNER` | bool | unset | Accepts `1`, `true`, `yes`, or `on`. Hides the inline recording notice while keeping it in `ctrl+o`. |
| `FX_DEBUG_REVIEW_RECORD` | string | unset | Requires exact `1`. Saves auto-mode review requests and answers in user-readable files under `~/.fx/review-records/` (never uploaded; may contain reviewed actions and tool output). |
| `FX_RECORD` | path | unset | Writes a terminal recording to an explicit path. |
| `FX_RECORD_INPUT` | bool | unset | Accepts `1`, `true`, or `on`. Includes raw terminal input events in a recording. |
| `FX_TRACE` | bool | unset | Accepts `1`, `true`, `yes`, or `on`. Writes a trace to `~/.fx/logs/trace.log`. |
| `FX_TRACE_LOG` | path | unset | Writes a trace to an explicit path (relative paths resolve from the primary workspace). |
| `FX_TRACE_SCOPES` | string | unset (all) | Comma-separated exact scope names, such as `config,compaction,acp`. |
| `FX_TRACE_STDERR` | bool | unset | Accepts `1`, `true`, `yes`, or `on`. Writes trace lines to `stderr`, alone or alongside a file. |
| `FX_SYNC_UPDATES` | bool | `on` (`off` if `TERM=dumb`) | Accepts `1`, `true`, `on`, `0`, `false`, or `off`. Overrides terminal synchronized updates. |
| `FX_DISABLE_KEYCHAIN` | bool | unset | macOS only; accepts `1` or `true` (case-insensitive) and is a no-op elsewhere. Uses `0600` files in `~/.fx/` instead of Keychain. |
| `FX_HERDR` | bool | unset | Accepts `0` or `false` (case-insensitive). Disables Herdr lifecycle reporting. |

When `FX_DISABLE_KEYCHAIN` is enabled on macOS, fx reads and saves AI Gateway keys in `0600` `~/.fx/api-key` (including `fx login vercel --api-key`), Vercel and Google credentials in `0600` `~/.fx/` files, and MCP OAuth tokens in `~/.fx/mcp-credentials/credentials-v3.json`.

Environment and CLI overrides never write back to `settings.json`, but `--provider`, `--model`, `--effort`, `--fast`, `--no-fast`, `--ultrafast`, and `--no-ultrafast` persist on the saved session for later runs.

## Proxies and trusted certificates

Model requests, HTTP MCP servers, and updates honor these variables. Lowercase names override uppercase names, and empty values count as unset.

| Variable | Type | Default | Description |
| --- | --- | --- | --- |
| `HTTPS_PROXY` | URL | unset | HTTP proxy for `https://` (`http://` required; schemeless URLs assume `http://`). |
| `ALL_PROXY` | URL | unset | Fallback proxy for `https://` when `HTTPS_PROXY` is unset. |
| `HTTP_PROXY` | URL | unset | Unused today. Plain `http://` targets only `localhost`, `127.0.0.1`, and `[::1]`, always direct. |
| `NO_PROXY` | string | unset | Comma-separated hosts that bypass the proxy. |
| `SSL_CERT_FILE` | path | unset | PEM file of extra trusted CAs added to system roots, or used alone if system roots fail. `SSL_CERT_DIR` is ignored. |

```bash
HTTPS_PROXY=http://proxy.example.com:8080 fx
```

HTTPS uses a `CONNECT` tunnel with end-to-end TLS, so proxies can't read payloads. `web_fetch` bypasses the proxy and connects directly.

### Proxy with a password

Include credentials in the URL and percent-encode `@`, `:`, `/`, and `%`. fx sends them only in `Proxy-Authorization` and never prints or traces them. For example, with user `dev@corp` and password `p:ss`:

```bash
HTTPS_PROXY=http://dev%40corp:p%3Ass@proxy.example.com:8080 fx
```

On `407`, fx fails immediately without retrying (`fx ask --json` reports `"error":"ProxyAuthenticationRequired"`):

```text
the proxy rejected its credentials (407); check the user and password in HTTPS_PROXY
```

The message names `HTTPS_PROXY` even when `https_proxy` or `ALL_PROXY` was used. Other tunnel errors print `the proxy refused the connection` and retry.

### Hosts that skip the proxy

`NO_PROXY` matches exact hosts or domain suffixes with or without a leading dot, so `example.com` and `.example.com` both match `example.com` and `api.example.com`. `*` bypasses all hosts. Entries with ports or CIDRs match nothing. `localhost`, `127.0.0.0/8`, and `[::1]` always connect directly.

### Unsupported proxies

`https://`, `socks5://`, and invalid proxy URLs connect directly and warn once with the variable name and scheme (never the URL). That warning also appears in `fx status` and as an `env` warning in `fx doctor config`.

### Private certificate authorities

```bash
SSL_CERT_FILE=/etc/ssl/corp-ca.pem fx
```

An unreadable or empty `SSL_CERT_FILE` fails immediately with no retry: `SSL_CERT_FILE is set but could not be read or has no certificate`. HTTP MCP servers report the same message.

## Herdr integration

Inside Herdr (`HERDR_SOCKET_PATH`, `HERDR_PANE_ID`), fx names its pane `fx` and reports `idle`, `working`, or waiting for input (for a permission request, question, or prompt only you can continue, such as depleted credits).

Across multiple [instances](https://fx.sh/docs/using-fx/instances.md), fx reports the busiest state (waiting over working over idle). Reports send only session state and ID, never prompts or tool output. Unanswered Herdr calls are ignored. Disable reporting with `FX_HERDR=0` or `false`.

## Rex and terminal resume

When a terminal provides `OSC7577_TOKEN`, the interactive shell sends OSC 7577 Program Resume Protocol reports once the main session is saved and whenever you switch sessions in that workspace folder, then clears the report on quit. fx signs each report with SHA-256 using `OSC7577_TOKEN`. At startup, fx strips `OSC7577_TOKEN` from the process environment so child commands and MCP servers never see it, never writes it to disk, and restores it only on an in-place restart. Reports record `fx --resume <session-folder>`, falling back to the session ID when the encoded sequence exceeds `2,048` bytes.

| Integration | Setting | Default | Scope and trigger |
| --- | --- | --- | --- |
| OSC 7577 resume | None (`OSC7577_TOKEN`) | On with a valid token | Interactive main session on save, session switch, and quit. |
| Rex resume rule | `rex_resume_rule` | `true` | Once per process in Rex on macOS and Linux (non-root) after a folder-based resume report. |
| Rex session rename | `rex_session_rename` | `true` | Rex tab on macOS and Linux when `rex skill status --json` reports `session_naming: true`. |

### Rex resume rule

With `rex_resume_rule` enabled inside Rex on macOS or Linux (outside the `root` user, when `OSC7577_TOKEN`, `REX_BLOCK`, `REX_SERVER`, and a valid `REX_BIN_DIR` outside the workspace are present), fx writes `fx.lua` under `~/.config/rex/` (or `$XDG_CONFIG_HOME/rex/`), adds `require("fx")` to `init.lua` (creating it if absent), and saves any existing `init.lua` backup as `init.lua.backup-<ms>` in `~/.fx/rex/`. fx then runs `rex config check` and `rex config reload`, and shows `fx added its Rex resume rule` once Rex trusts the rule.

fx skips the update when the rule is already trusted, when `rex config check` fails beforehand, when `init.lua` isn't a writable plain-text file under `1 MiB` (or already contains a `resume.trust.fx` rule or another `require("fx")` line), when an existing `fx.lua` isn't a plain file owned by fx, or when you previously removed fx's line. If `rex config check`, `rex config reload`, or post-reload trust verification fails, fx rolls back by removing only its own line and files, deleting that attempt's backup only when all file steps succeed. fx stops retrying that config folder after a failed check or rejected trust record, and retries on a later run when the lock is busy, a file changed during the edit, reload failed, or Rex returned no answer after reload.

Setting `rex_resume_rule` to `false` removes fx's `require("fx")` line and fx-owned `fx.lua` on the next run inside Rex, keeps the backup of `init.lua` in `~/.fx/rex/`, and deletes `init.lua` if fx created it and removing the line leaves it empty.

### Rex session renaming

With `rex_session_rename` enabled inside a Rex tab on macOS or Linux, fx renames the pane's Rex session to the main chat's title when `rex skill status --json` reports `session_naming: true` for any agent (subagents and secondary instances stay excluded). Renaming triggers on the first title, after `/rename`, or after resuming a titled session, and runs only while the pane keeps Rex's default two-lowercase-word hyphenated name (such as `quiet-meadow`) or the name fx last applied.

fx strips control characters and truncates the title to `128` characters. Missing or older `rex` binaries and calls that hit the 5-second timeout are ignored. Configure Rex session naming with `rex skill setup`, and toggle renaming in fx with `rex_session_rename` or **Rex session names** in `/settings`.

## Check which settings fx is using

```bash
fx status
```

```bash
fx status --json
```

Run `fx permissions --json` for resolved permission rules and `fx workspace --json` for additional directories. List configured values from lowest to highest precedence:

```bash
fx config list --show-origin
```

Output lines use the form `origin key=value` in dotted notation, such as `status_line.context`. File and workspace entries appear first, followed by active environment overrides such as `env:FX_MAX_AGENT_STEPS`; ignored environment values are omitted. The last repeated line wins, except for keys dropped from workspace entries on merge.

Run `fx config get key-name` to print the effective value or default (`--show-origin` labels built-in values as `default`). Unset keys without a concrete default exit `1` (`ConfigKeyNotSet` in JSON). Unset `theme` also exits `1`, so run `fx theme show` to see the active theme. For rejected file values, `get` prints the fallback along with the `fx status` warning.

`fx config get auto_upgrade` ignores `FX_AUTO_UPGRADE=0` or `false` when `auto_upgrade` is unset or saved as `true`. Run `fx config list --show-origin` to confirm the effective value.

Add `--global` or `--workspace` to `list` or `get` to restrict scope. `set` and `unset` don't accept `--workspace`.

## Compatibility

Legacy `model`, `codex_model`, and `grok_model` keys still load; saving moves them under `models`.

fx saves full access as `"permission_mode": "full-access"` and still reads the older `"yolo"`. fx also manages `yolo_acknowledged`, `credential_source`, and `fast_mode_model_bound`.

Renamed sections `statusLine` and `notifications` map to `status_line` and `sound` with no end date, rewrite on the next save, and yield to the current name if both exist. `fx doctor config` notes them, and `fx config` accepts either name.

Removed `skill_match_fuzzy` causes fx to ignore `~/.fx/settings.json` while present and print `it sets skill_match_fuzzy, which fx no longer reads; remove it, since fx now loads a skill only when it is asked for by name`. Delete the key to restore loading.

Retired keys (`input_appearance`, `maxxing_mode`, `sandbox`, `startup_scrollback`, `trusted`, and `web_fetch_worker_model`) are ignored silently and deprecated in the schema. You can delete them safely.

## Local state

Read [data and privacy](https://fx.sh/docs/using-fx/data-and-privacy.md) for saved conversations, credentials, and other local state.

---

[Browse all fx documentation](https://fx.sh/llms.txt)
