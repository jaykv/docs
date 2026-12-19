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

The installer puts `fx` in `~/.local/bin`. If that directory isn't on your `PATH`, the installer adds it to your shell's startup file, so new terminals find `fx`, and says which file it changed:

| Shell | Startup file |
| --- | --- |
| zsh | `~/.zshrc`, or `$ZDOTDIR/.zshrc` when `ZDOTDIR` is set |
| bash on Linux | `~/.bashrc` |
| bash on macOS | The first of `~/.bash_profile`, `~/.bash_login`, and `~/.profile` that exists, or a new `~/.bash_profile` |
| fish | `~/.config/fish/config.fish`, or `$XDG_CONFIG_HOME/fish/config.fish` when `XDG_CONFIG_HOME` is set |

The installer can't change the `PATH` of the terminal you ran it in, so it also prints the command to run there. For zsh, the output looks like this:

```text
installed fx 0.0.19
added ~/.local/bin to PATH in ~/.zshrc; new terminals will find fx
to use fx in this terminal, run:
  export PATH="$HOME/.local/bin:$PATH"
```

For fish, the command is `set -gx PATH "$HOME/.local/bin" $PATH`. For any other shell, the installer changes no file: it prints the command, and you add the same line to that shell's startup file to keep `fx` on your `PATH`. Then continue with [Quick start](https://fx.sh/docs.md).

<span id="review-the-installer-before-running-it" />

## Upgrade

While fx is open, it checks for updates in the background and installs them. When an update is installed, the footer in the lower-right shows `update ready: ctrl+g to reload`. When fx is idle, it restarts on the new version by itself and continues the current conversation. fx is idle when no turn or subagent is working, the composer and any draft kept aside are empty, no prompt is queued, no question, approval, menu, picker, subagent view, or Full detail is open, no background shell is running, and at least 2 seconds have passed since both your last key press and the update became ready. Press `ctrl+g` while fx is idle and the composer is empty to restart at once. If you quit before fx is idle, the new version runs the next time you start it.

A restart ends background shell sessions and MCP servers, the same as `ctrl+g` does.

To install an update now:

```bash
fx upgrade
```

`fx update` is an alias. In a terminal, `fx upgrade` prints a `𝒇x v<version>` header line above its status output; redirected output and `--json` omit it. After an update, fx shows a `notes` link to the release's entry in the [changelog](https://fx.sh/changelog).

To turn off automatic updates, run `fx config set auto_upgrade false`, or set `FX_AUTO_UPGRADE=0` in the environment. Either one turns off the automatic download and the automatic restart. See [Interface and update settings](https://fx.sh/docs/configure-fx/configuration.md#interface-and-update-settings).

## Use development releases

The `dev` channel gets a new build about every 30 minutes while changes merge into `main`. Each build is the newest commit on `main` that passes the build, unit, and end-to-end tests. Switch to it with:

```bash
fx upgrade --channel dev
```

fx remembers the channel for later updates. Its startup header shows the release version, short commit SHA, and `[dev]`, such as `v0.0.16-57eadd6 [dev]`.

After an update, fx links `changes` to the commits since your previous dev release. Return to stable with:

```bash
fx upgrade --channel stable
```

## Other install options

Install a specific release:

```bash
curl -fsSL https://fx.sh/setup.sh | bash -s -- <version>
```

Use the release tag with its leading `v`, such as `v0.0.15`. Unless you turn off automatic updates, fx updates itself to the latest release the next time it checks.

To install somewhere else, pass `FX_INSTALL_DIR` to the installer. For example, to use `~/bin`:

```bash
curl -fsSL https://fx.sh/setup.sh | FX_INSTALL_DIR="$HOME/bin" bash
```

<span id="verify-the-install" />

If your terminal cannot find `fx`, open a new terminal or run the command the installer printed. For bash and zsh, it is:

```bash
export PATH="$HOME/.local/bin:$PATH"
```

For fish:

```bash
set -gx PATH "$HOME/.local/bin" $PATH
```

With `FX_INSTALL_DIR`, the installer prints the command for that directory.

Run `fx --version` to check the installed version. For installation problems, see [Troubleshooting](https://fx.sh/docs/using-fx/troubleshooting.md).

<span id="optional-tools" />

---

[Browse all fx documentation](https://fx.sh/llms.txt)
