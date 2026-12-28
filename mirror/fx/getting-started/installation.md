---
title: "Installation"
description: "Install and update fx on macOS or Linux."
canonical_url: https://fx.sh/docs/getting-started/installation
markdown_url: https://fx.sh/docs/getting-started/installation.md
latest_stable: v0.0.21
---

# Installation

fx runs on macOS and Linux, on 64-bit Intel and ARM machines.

## Install

```bash
curl -fsSL https://fx.sh/setup.sh | bash
```

The installer downloads `fx` with `curl` or `wget` to `~/.local/bin` without verifying `.sha256` checksums. Set `FX_INSTALL_DIR` if `HOME` is unset.

If another `fx` comes earlier on `PATH`, the installer skips editing startup files and prints a `PATH` command for the new copy. Otherwise, when `~/.local/bin` isn't on `PATH` or in your startup file, it adds it and names the file:

| Shell | Startup file |
| --- | --- |
| zsh | `~/.zshrc`, or `$ZDOTDIR/.zshrc` when `ZDOTDIR` is set |
| bash on Linux | `~/.bashrc` |
| bash on macOS | The first of `~/.bash_profile`, `~/.bash_login`, and `~/.profile` that exists, or a new `~/.bash_profile` |
| fish | `~/.config/fish/config.fish`, or `$XDG_CONFIG_HOME/fish/config.fish` when `XDG_CONFIG_HOME` is set |

When piped to `bash`, the installer writes status lines to `stderr` and prints the installed binary path to `stdout`. For zsh, the status output looks like this:

```text
installed fx 0.0.21
added ~/.local/bin to PATH in ~/.zshrc; new terminals will find fx
to use fx in this terminal, run:
  export PATH="$HOME/.local/bin:$PATH"
```

Because the installer can't change the `PATH` of the terminal you ran it in, open a new terminal or run the printed line. For bash and zsh:

```bash
export PATH="$HOME/.local/bin:$PATH"
```

For fish, run `set -gx PATH "$HOME/.local/bin" $PATH`. For other shells, or if editing fails, add the printed line to your startup file. Next, sign in and send your first prompt in the [getting-started guide](https://fx.sh/docs.md).

## Upgrade

While fx is open, it checks for updates in the background and installs them. Once an update is ready, the footer in the lower-right shows `update ready: ctrl+g to reload`. When fx goes idle, it restarts on the new version and resumes the current conversation. If you quit before then, the new version runs the next time you start fx.

fx counts as idle when all of these hold:

- No turn, subagent, or background shell is running.
- The composer and any draft kept aside are empty, and no prompt is queued.
- No question, approval, menu, picker, subagent view, or Full detail is open.
- At least 2 seconds have passed since both your last key press and the update became ready.

Press `ctrl+g` to restart at once when idle with an empty composer. If a draft, queued prompt, menu, approval, or view is open, `ctrl+g` waits until fx is idle. Otherwise, during a running turn, it queues a restart for the next pause, or when the turn ends if it can't pause. Press `ctrl+g` again to cancel.

Restarting ends background shell sessions. Shared MCP servers stay running while another fx process on the old version remains open, and stop once the last one disconnects.

To install an update now:

```bash
fx upgrade
```

`fx update` is an alias. In a terminal, `fx upgrade` prints a `𝒇x v<version>` header line above its status output; redirected output and `--json` omit it. After an update, fx shows a `notes` link to the release's entry in the [changelog](https://fx.sh/changelog).

To turn off automatic updates, run `fx config set auto_upgrade false`, or set `FX_AUTO_UPGRADE` to `0` or `false`. Either turns off both the background download and the automatic restart. See [interface and update settings](https://fx.sh/docs/configure-fx/configuration/reference.md#interface-and-update-settings).

## Use development releases

The `dev` channel gets a new build about every 30 minutes while changes merge into `main`. Each build is the newest commit on `main` that passes the build, unit, and end-to-end tests. Switch to it with:

```bash
fx upgrade --channel dev
```

fx remembers the channel for later updates, or you can set it with `fx config set update_channel dev`. Its startup header shows the release version, short commit SHA, and `[dev]`, such as `v0.0.16-57eadd6 [dev]`.

After an update, fx links `changes` to the commits since your previous dev release. Return to stable with:

```bash
fx upgrade --channel stable
```

## Other install options

Install a specific release by passing its tag with a leading `v`:

```bash
curl -fsSL https://fx.sh/setup.sh | bash -s -- v0.0.20
```

Unless you turn off automatic updates, fx updates itself to the latest release the next time it checks.

To install to another directory, pass `FX_INSTALL_DIR`. For example, to use `~/bin`:

```bash
curl -fsSL https://fx.sh/setup.sh | FX_INSTALL_DIR="$HOME/bin" bash
```

With `FX_INSTALL_DIR`, open a new terminal or run the `PATH` line the installer prints for that directory.

Run `fx --version` to check the installed version. For installation problems, see [Troubleshooting](https://fx.sh/docs/using-fx/troubleshooting.md).

---

[Browse all fx documentation](https://fx.sh/llms.txt)
