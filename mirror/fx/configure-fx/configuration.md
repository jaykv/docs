---
title: "Configuration"
description: "Reference for fx settings, scopes, defaults, and environment variables."
canonical_url: https://fx.sh/docs/configure-fx/configuration
markdown_url: https://fx.sh/docs/configure-fx/configuration.md
latest_stable: v0.0.20
---

# Configuration

> **Dev channel note:** Latest stable release is v0.0.20. Items on this page marked `(dev channel only, ships in v...)` are not in v0.0.20 yet and require `fx upgrade --channel dev`. Check `fx --version` before using them.

Use [`/settings`](https://fx.sh/docs/using-fx/slash-commands.md#inspection-and-settings) to change your preferences in fx, or `fx config set` from a terminal or script:

```bash
fx config set fast_mode on
```

`fx config set` saves a preference in `~/.fx/settings.json` for every workspace and prints where it went; `fx config unset` removes it. Both also remove an older copy of the key from [workspace entries](#workspace-entries), so the change takes effect everywhere. Switches take `true` or `false` (`on` and `off` work too). Permission, model, provider, and account settings keep their own commands, such as `/permissions`, `/model`, `fx provider`, and `fx login`. Edit `~/.fx/settings.json` for the rest, such as `review_model`, `first_call_tool_choice`, `provider_order`, and `context_limits`, and `.fx.json` for shared project defaults. When `fx config` refuses a key, it says what to use instead.

## Files and precedence

| File | Purpose |
| --- | --- |
| `~/.fx/settings.json` | Personal settings and workspace overrides. |
| `<workspace>/.fx.json` | Shared project defaults. |

[MCP servers](https://fx.sh/docs/capabilities/mcp.md) use separate files: `~/.fx/mcp.json` and `<workspace>/.mcp.json`.

To keep a separate profile, set `FX_HOME` to an absolute path. fx then uses that folder in place of `~/.fx` for settings, sessions, and everything else it stores there, and messages name it `$FX_HOME`. For example, `FX_HOME=/tmp/fx-test fx` reads `/tmp/fx-test/settings.json`. `fx status` shows the folder in use. fx creates the folder, and any missing folders above it, on first use, and `FX_HOME` works even when `HOME` isn't set. It must be a folder, not a file. It can't be `/` or your home folder itself, because fx keeps its folder private to your user. The OS keychain is shared between profiles.

For each setting, the highest available source wins:

1. command-line flag, where supported
2. environment variable
3. [`fx ask --config key=value`](https://fx.sh/docs/using-fx/fx-ask.md#override-a-setting-for-one-request), for one request
4. matching workspace entry in `~/.fx/settings.json`
5. global entry in `~/.fx/settings.json`
6. `<workspace>/.fx.json`
7. built-in default

Settings files have a 64 KiB limit. fx ignores unknown keys. A value fx can't use, such as text where a setting takes a number, can make fx skip the rest of that file or workspace entry, keeping only its provider and model choices. fx reports the problem at startup. Run `fx doctor config` to list unknown keys, such as a misspelled setting, with the closest known key. It also lists older names that fx still reads, such as `statusLine` and a saved `permission_mode` of `yolo`; see [Compatibility](#compatibility).

If other users can write to `~/.fx` or `~/.fx/settings.json`, fx removes their write access at startup and loads the settings, with a note asking you to check `settings.json` if you didn't write it yourself. `fx ask` and other commands print the same note on stderr. If fx can't change the permissions, such as on a folder you don't own, it skips those settings.

### Check settings in your editor

Editors that read JSON Schema, such as VS Code, can complete and check settings files. Add a `$schema` key to the top of the file:

```json
{
  "$schema": "https://fx.sh/schemas/settings.json"
}
```

Use `https://fx.sh/schemas/fx.json` in a project `.fx.json`. The editor then flags unknown keys, wrong types, and values fx doesn't accept, and marks older names as deprecated. fx ignores `$schema` when it reads the file. `fx config schema` prints the schema for the installed version, and `fx config schema --project` prints the one for `.fx.json`.

## Project configuration

Create `.fx.json` in the directory where you run fx, or add these fields to the existing file:

```json
{
  "max_agent_steps": 40,
  "max_tool_result_bytes": 131072
}
```

| Field | Description | Type and values | Default |
| --- | --- | --- | --- |
| `max_agent_steps` | Maximum agent steps per turn; `0` means unlimited. | Non-negative integer | `0` |
| `max_tool_result_bytes` | Tool output budget in model context; saved results can be larger. | Integer of at least `1024` | `65536` |
| `context` | Load [project instructions](https://fx.sh/docs/configure-fx/project-instructions.md). | Boolean | `true` |
| `provider_order` | Preferred AI Gateway providers, in order. | Array of up to 8 provider slugs | No preference |
| `provider_strict` | Restrict Gateway requests to `provider_order`. | Boolean | `false` |

Only the fields above apply in `.fx.json`; fx ignores any other setting there and warns about it. Keep personal settings, including models and permissions, in `~/.fx/settings.json`. See [Model routing](https://fx.sh/docs/configure-fx/models.md#ai-gateway-routing) for `provider_order` and `provider_strict`.

## User profile

Add these fields to `~/.fx/settings.json` to collapse tool output and turn off generated conversation titles:

```json
{
  "collapse_tool_calls": true,
  "session_titles": false
}
```

Restart fx after editing a settings file by hand. The profile also accepts the [project settings](#project-configuration) listed above.

### Agent and model settings

| Field | Description | Values and default |
| --- | --- | --- |
| `provider` | Service used for model requests. | `"gateway"`, `"google"`, `"codex"`, `"grok"`, or a configured connection name. Default: `"gateway"`. |
| `providers` | Named [custom model connections](https://fx.sh/docs/configure-fx/custom-model-connections.md). | Object stored only at the top level of the private profile. |
| `models` | Saved model ID for each provider or connection. | Object keyed by provider, such as `{"gateway": "moonshotai/kimi-k3"}`. |
| `permission_mode` | How fx handles tool calls that need permission. | `"ask"`, `"auto"`, or `"full-access"`; legacy `"yolo"` is also accepted. Default: `"auto"`. |
| `experimental.respond_style_short` (dev channel only, ships in v0.0.21) | Ask for shorter replies. fx adds `respond simply` to each of your messages in the model request, including earlier messages and follow-ups you send while fx works. Your saved messages stay unchanged. | Boolean. Default: `false`. |
| `first_call_tool_choice` | Tool choice for the first model request of each turn; required vision fallback takes precedence. | `"auto"` or `"none"`. Default: `"auto"`. |
| `review_model` | AI Gateway reviewer used by Auto mode. | An AI Gateway model ID or `"typesafeai/jev"`. See [review models](https://fx.sh/docs/configure-fx/permissions.md#auto-mode). |
| `fast_mode` | Use faster inference when supported. | Boolean. Default: `false`. |
| `ultrafast_mode` | Request the higher-priced [OpenAI Ultrafast tier](https://fx.sh/docs/configure-fx/models.md#ultrafast-mode) for an eligible AI Gateway model. Cannot be set by project `.fx.json`. | Boolean. Default: `false`. |
| `effort` | Reasoning effort for the selected model. | `"auto"` or an effort name supported by the model; `null` resets to auto. Default: `"auto"`. |
| `auto_compact_percent` | Start automatic compaction at this percentage of usable input capacity. | Integer from `10` to `80`. Default: `80`. |
| `tool_placement` | When the agent gets each built-in tool: `always` sends it with every request, and `on_demand` lets the agent [find it when it needs it](https://fx.sh/docs/capabilities/tools.md#choose-which-tools-are-offered-on-demand). Cannot be set by project `.fx.json`. | Object mapping a tool name to `"always"` or `"on_demand"` (dev channel only, ships in v0.0.21); the older `"direct"` and `"toolbox"` still work. Default: `install_skill` on demand, and `monitor` on demand too (dev channel only, ships in v0.0.21); the rest always. |
| `cache_warming` | Keep a waiting Claude conversation's [prompt cache](https://fx.sh/docs/using-fx/usage-and-costs.md#cache-warming) alive through AI Gateway for up to 30 minutes after its last request. | Boolean. Default: `true`. |

For `context_limits`, see [Context limits](https://fx.sh/docs/configure-fx/context-limits.md). For `permission` rules, see [Permissions](https://fx.sh/docs/configure-fx/permissions.md). For `skill_symlink_authorities`, see [Skills](https://fx.sh/docs/capabilities/skills.md#discovery-roots).

### Interface and update settings

| Field | Description | Values and default |
| --- | --- | --- |
| `slash_menu_categories` | Show command categories and skill sources in search results. | Boolean. Default: `true`. |
| `auto_upgrade` | Download and install updates in the background. When fx is idle, it restarts on a ready update by itself; press ctrl+g to reload. `false` turns off the download and the automatic restart. | Boolean. Default: `true`. |
| `update_channel` | Release channel used for updates. | `"stable"` or `"dev"`. Default: `"stable"`. |
| `startup_scrollback` | Restore terminal output at startup. | Boolean. Default: `true`. |
| `collapse_tool_calls` | Show a summary for each tool-call group. | Boolean. Default: `false`. |
| `session_titles` | Generate a title from the first prompt. | Boolean. Default: `true`. |
| `theme` | The [terminal theme](https://fx.sh/docs/configure-fx/themes.md). | `"fx"`, `"light"`, `"dark"`, `"off"` for the terminal's own colors, a theme fx ships such as `"geist"`, or the name of a file in `~/.fx/themes/`, without `.json`. Default: `"fx"`, which follows the terminal. |
| `prompt_history.enabled` | Save prompts and slash commands for input history. | Boolean. Default: `true`. |
| `status_line.context` | Show context usage in the footer. | Boolean. Default: `false`. |
| `status_line.session` | Show the session title in the footer. | Boolean. Default: `false`. |
| `status_line.workspace` | Show the workspace path and Git branch. | Boolean. Default: `false`. |
| `sound.turn_end` | Play a sound when a turn finishes. | Boolean. Default: `true` on macOS, `false` elsewhere. |
| `sound.attention_required` | Play a sound when fx needs your attention. | Boolean. Default: `true` on macOS, `false` elsewhere. |
| `sound.max` | Enable extra interaction sounds when sound is on. | Boolean. Default: `false`. |

Press ctrl+o to see collapsed tool output in Full detail. [Automatic titles](https://fx.sh/docs/using-fx/sessions.md#session-titles) make a separate model request. Sound settings apply to interactive sessions only; `fx ask` never plays sounds or rings the terminal bell.

### Terminal themes

fx follows the terminal's light or dark mode by default. Pick a theme with `/theme`, or set `theme` to `"light"`, `"dark"`, `"off"`, a theme fx ships, or the name of a JSON file in `~/.fx/themes/`. Run `fx theme show` to see the theme in use and `fx theme check <name>` to find what is wrong with a theme file. See [Themes](https://fx.sh/docs/configure-fx/themes.md) for the file format, a theme's background, VS Code themes, and troubleshooting.

## Workspace entries

To override a setting for one project, add its absolute path under `workspaces` in `~/.fx/settings.json`:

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

This allows 80 agent steps per turn in that project and 40 elsewhere. Workspace settings override global and project settings.

fx also stores local permission rules here, along with keys it reads only inside a workspace entry: `additional_directories`, which `fx workspace` manages for [additional directories](https://fx.sh/docs/configure-fx/additional-workspaces.md), the project MCP server approvals `enabledMcpjsonServers` and `disabledMcpjsonServers`, which `fx mcp approve` and `fx mcp reject` manage, and `enableAllProjectMcpServers`, which [`/trust`](https://fx.sh/docs/capabilities/mcp.md#project-configuration-and-trust) sets. Custom connection definitions (`providers`) and `$schema` belong at the top level. Model and interface changes made through fx's menus are saved globally.

## Environment variables

Environment variables override saved settings for the current process. For example:

```bash
FX_MAX_AGENT_STEPS=20 fx
```

| Variable | Description |
| --- | --- |
| `AI_GATEWAY_API_KEY` | Authenticate with a Vercel AI Gateway API key. |
| `GEMINI_API_KEY` | Authenticate with a Google Gemini API key. |
| `VERCEL_OIDC_TOKEN` | Authenticate in a Vercel-managed environment. |
| `FX_PROVIDER` | Select a built-in provider or custom connection for this process. Values are trimmed; a blank value is unset. |
| `FX_MODEL` | Override the model for this process. Values are trimmed; a blank value is unset. |
| `FX_ULTRAFAST` | Request [Ultrafast](https://fx.sh/docs/configure-fx/models.md#ultrafast-mode) with `1`, `true`, `on`, or `yes`; disable with `0`, `false`, `off`, or `no`. Values are trimmed and case-insensitive; a blank value is unset, and any other value fails startup. CLI flags take precedence. |
| `FX_REVIEW_MODEL` | Override the AI Gateway permission reviewer for this process. Values are trimmed; a value that is not a model id fails startup. |
| `TYPESAFE_API_KEY` | Call TypeSafe directly when the review model is `typesafeai/jev`. |
| `FX_PROVIDER_ORDER` | Set comma-separated AI Gateway provider slugs in preference order: letters, digits, and `-`, at most 8, with no repeats. Any other value, including commas with no slug, fails startup. |
| `FX_PROVIDER_STRICT` | Restrict Gateway routing to the configured provider order with `1`, `true`, `on`, or `yes`; lift the restriction with `0`, `false`, `off`, or `no`. Values are trimmed and case-insensitive; invalid values fail startup. |
| `FX_PERMISSION_MODE` | Override with `ask`, `auto`, or `full-access`; legacy `yolo` is also accepted. Values are trimmed and case-insensitive; invalid values fail startup, so a typo never falls back to the saved mode. |
| `FX_MAX_AGENT_STEPS` | Override the agent step limit with a whole number, or `0` for no limit. Values are trimmed; a blank value is unset, and any other value fails startup. |
| `FX_AUTO_COMPACT_PERCENT` | Override `auto_compact_percent` with a whole number from 10 to 80. Values are trimmed; a blank value is unset, and any other value fails startup. |
| `FX_THEME` | Select a theme for this process. Takes the same values as `theme`, including `off`. Values are trimmed; a blank value is unset. |
| `FX_SOUND` | Override all three `sound` settings in interactive sessions: `off`, `0`, or `false` turns every sound off, `max` turns every sound on, and another value, such as `on`, turns on the turn-end and attention sounds. |
| `FX_AUTO_UPGRADE=0` | Disable automatic upgrades for the process; `false` works too. |
| `FX_NO_OPEN_BROWSER=1` | Print authentication URLs instead of opening a browser. |
| `FX_HOME` | Use this absolute folder in place of `~/.fx` for settings, sessions, and other state. |
| `HTTPS_PROXY`, `ALL_PROXY` | Send `https://` requests through an HTTP proxy. See [Proxies and trusted certificates](#proxies-and-trusted-certificates). |
| `NO_PROXY` | Comma-separated hosts that connect directly instead of through the proxy. |
| `SSL_CERT_FILE` | Trust the CA certificates in this PEM file in addition to the system roots. |
| `NO_COLOR` | Set to any non-empty value to turn color off in help, `fx ask`, and the interactive session. The interactive session keeps bold, dim, and reverse text; help prints no styling at all. |
| `TERM=dumb` | Turn color off in help and `fx ask`. The interactive session needs cursor movement, so `fx` exits and suggests `fx ask` instead. |

### Diagnostics

Use these controls when investigating a problem:

| Variable | Description |
| --- | --- |
| `FX_DEBUG_RECORD=1` | Write an automatic private terminal recording under `~/.fx/recordings/`. |
| `FX_DEBUG_RECORD_SILENT_BANNER=1` | Hide the recording notice from the inline transcript while keeping it in Ctrl-O. |
| `FX_DEBUG_REVIEW_RECORD=1` | Save each auto-mode safety review request and the reviewer's answer under `~/.fx/review-records/`, readable only by you. fx never reads or uploads these files, but they can contain the reviewed action and the tool output the reviewer saw. |
| `FX_RECORD` | Write a terminal recording to an explicit path. |
| `FX_RECORD_INPUT=1` | Include raw terminal input events in a recording. |
| `FX_TRACE=1` | Write a trace to the default private trace path. |
| `FX_TRACE_LOG` | Write a trace to an explicit path; relative paths resolve from the primary workspace. |
| `FX_TRACE_SCOPES` | Limit traces to an exact comma-separated list of scopes. |
| `FX_TRACE_STDERR=1` | Write trace lines to stderr, alone or alongside a trace file. |
| `FX_SYNC_UPDATES` | Set `on` or `off` to troubleshoot terminal synchronized updates. |
| `FX_DISABLE_KEYCHAIN=1` | Disable the native macOS Keychain store; `fx login vercel --api-key` cannot save an AI Gateway key while set, and Vercel and Google credentials fall back to `0600` files in `~/.fx/`. |
| `FX_HERDR=0` | Disable automatic Herdr lifecycle reporting. |

Environment and command-line overrides affect only the current process and are not written back to settings.

## Proxies and trusted certificates

fx sends model requests, HTTP MCP servers, and upgrade downloads through a proxy when a proxy variable is set:

| Variable | Description |
| --- | --- |
| `HTTPS_PROXY` | The proxy for `https://` requests. |
| `ALL_PROXY` | The proxy for `https://` requests when `HTTPS_PROXY` is not set. |
| `HTTP_PROXY` | Has no effect today. fx sends plain `http://` requests only to `localhost`, `127.0.0.1`, and `[::1]`, which always connect directly. |
| `NO_PROXY` | Comma-separated hosts that connect directly. |

fx reads the lowercase name of each variable first, then the uppercase name. An empty value counts as unset.

```bash
HTTPS_PROXY=http://proxy.example.com:8080 fx
```

The proxy URL must start with `http://`; a value with no scheme is read as `http://`. fx sends an HTTPS request through the proxy as a `CONNECT` tunnel, and TLS runs from fx to the server inside it, so the proxy never sees the request or the reply. `web_fetch` does not use the proxy yet and connects directly.

### Proxy with a password

Put the user and password in the proxy URL. fx sends them only to the proxy, in a `Proxy-Authorization` header, and never prints them or writes them to a trace. Percent-encode `@`, `:`, `/`, and `%` in either one. For the user `dev@corp` and the password `p:ss`:

```bash
HTTPS_PROXY=http://dev%40corp:p%3Ass@proxy.example.com:8080 fx
```

When the proxy rejects the credentials with `407`, the request fails at once, with no retry, and fx says:

```text
the proxy rejected its credentials (407); check the user and password in HTTPS_PROXY
```

The message names `HTTPS_PROXY` even when the proxy comes from `https_proxy` or `ALL_PROXY`. `fx ask --json` reports `"error":"ProxyAuthenticationRequired"`. When the proxy refuses the tunnel for another reason, fx says `the proxy refused the connection` and retries the request as it does for other network errors.

### Hosts that skip the proxy

A `NO_PROXY` entry matches a host exactly or as a domain suffix, with or without a leading dot, so `example.com` and `.example.com` both match `api.example.com`. Either form also matches `example.com` itself. `*` makes every host connect directly. Entries with a port or a CIDR range match nothing. `localhost`, `127.0.0.0/8` addresses, and `[::1]` always connect directly, with or without `NO_PROXY`.

### Unsupported proxies

`https://` and `socks5://` proxy URLs are not supported. fx does not use them: it connects directly and shows a warning once that names the variable and the scheme, never the URL. An invalid proxy URL gets the same treatment. `fx status` shows the warning, and `fx doctor config` lists it as an `env` warning.

### Private certificate authorities

`SSL_CERT_FILE` names a PEM file of extra trusted CA certificates, such as the CA of a proxy that inspects TLS. fx adds them to the system roots for every TLS connection it makes, and uses them alone when the system roots cannot load, such as in a sandbox that blocks the macOS keychain.

```bash
SSL_CERT_FILE=/etc/ssl/corp-ca.pem fx
```

A file fx cannot read, or one with no certificate, fails the request before anything is sent, with `SSL_CERT_FILE is set but could not be read or has no certificate`. fx does not retry a model request that fails this way, and an HTTP MCP server shows the same words as its error. fx does not read `SSL_CERT_DIR`.

## Herdr integration

When launched inside Herdr, fx names its pane `fx` and reports whether it is idle, working, or waiting for input. A waiting report says why: a permission request, a question, or a request only you can continue, such as one that ran out of credits. With several [instances](https://fx.sh/docs/using-fx/instances.md) open, it reports the busiest one: waiting for input over working, and working over idle. Herdr supplies the local socket and pane ID through `HERDR_SOCKET_PATH` and `HERDR_PANE_ID`. Reports include the session state and session ID, but no prompts or tool output. If Herdr doesn't answer, fx keeps running without the reports. Set `FX_HERDR=0` or `FX_HERDR=false` to disable reporting.

<span id="inspect-effective-configuration" />

## Check which settings fx is using

Show the settings in effect for this run:

```bash
fx status
```

```bash
fx status --json
```

Use `fx permissions --json` for the resolved permission rules and `fx workspace --json` for active additional directories.

To see what each settings file sets, list the values in order from lowest to highest precedence:

```bash
fx config list --show-origin
```

Each line starts with where the value comes from, then `key=value`, with nested keys in dotted form such as `status_line.context`. Values from a settings file or workspace entry come first. A set environment variable that overrides a setting comes last, as `env:FX_MAX_AGENT_STEPS`, because it overrides the files; a value fx ignores isn't listed. When a key appears more than once, the last line is the one fx uses. `fx config get <key>` prints the value a run uses, including the default when nothing sets it; with `--show-origin`, it names where that value comes from, or `default`. If fx rejects or ignores what a file sets, `get` shows the value fx uses instead and prints the same warning `fx status` does. Command-line flags can still override it for one run.

Add `--global` to `list` or `get` to read only the global settings in `~/.fx/settings.json`, or `--workspace` to read only this workspace's entry. `set` and `unset` don't take `--workspace`, because they change a preference for every workspace.

<span id="fx-managed-fields" />

## Compatibility

fx still reads the older `model`, `codex_model`, and `grok_model` keys. Saving a model moves it under `models`.

fx saves full access as `"permission_mode": "full-access"` and still reads the older `"yolo"`. fx manages `yolo_acknowledged`, `credential_source`, and `fast_mode_model_bound` when you change permissions, sign in, or turn Fast mode on or off.

fx reads the older `statusLine` and `notifications` keys as `status_line` and `sound`, with no end date. The next time fx saves the settings file, for any setting, it writes them under their current names. If a file sets a value under both spellings, the current name wins. `fx doctor config` notes each older key it reads, and `fx config` accepts either spelling.

fx no longer supports `skill_match_fuzzy`. A `~/.fx/settings.json` that still sets it is ignored, and fx prints `remove skill_match_fuzzy` until you delete the key. Skills load only when you invoke them or the agent opens one.

fx ignores the retired `input_appearance`, `maxxing_mode`, `sandbox`, and `web_fetch_worker_model` keys without a warning, and editors mark them as deprecated. You can delete them.

## Local state

See [Data and privacy](https://fx.sh/docs/using-fx/data-and-privacy.md) for saved conversations, credentials, and other local state.

---

[Browse all fx documentation](https://fx.sh/llms.txt)
