---
title: "Quick start"
description: "Install fx and send your first prompt."
canonical_url: https://fx.sh/docs
markdown_url: https://fx.sh/docs.md
latest_stable: v0.0.21
---

# Quick start

fx is an open-source coding agent built as a small native binary. It reads your code, edits files, and runs commands from an interactive shell or a single `fx ask` request.

## Install

```bash
curl -fsSL https://fx.sh/setup.sh | bash
```

For other versions or help with `PATH`, read [Installation](https://fx.sh/docs/getting-started/installation.md).

## Start fx

Open a project and start an interactive session:

```sh
cd path/to/project
fx
```

If fx has no credential yet, it opens **Welcome to fx**. Pick an option, then finish sign-in or paste your key when prompted:

- **Sign in with Vercel**
- **Sign in with Google (AI Ultra)**
- **Gemini API key**
- **Sign in with Codex** (ChatGPT subscription)
- **Sign in with Grok** (Grok subscription)
- **Add an API key** (AI Gateway)

To change how fx connects later, open the provider picker:

```text
/provider
```

Check [Authentication](https://fx.sh/docs/getting-started/authentication.md) for other sign-in methods.

Send a prompt:

```text
Run the tests and fix any failures.
```

## Things to know

| Action | How |
| --- | --- |
| [Steer fx while it works](https://fx.sh/docs/using-fx/working-with-fx.md#steering) | Send a follow-up prompt. |
| [Mention a file](https://fx.sh/docs/using-fx/working-with-fx.md#send-a-prompt) | Type `@` and choose it. |
| [Browse commands](https://fx.sh/docs/using-fx/slash-commands.md) | Type `/`. |
| [Update fx](https://fx.sh/docs/getting-started/installation.md#upgrade) | Run `fx upgrade`, or press `ctrl+g` when an update is ready. fx also restarts on its own once idle after an update. |
| [Open Full detail](https://fx.sh/docs/using-fx/working-with-fx.md#review-the-result) | Press `ctrl+o`. |
| [Interrupt fx](https://fx.sh/docs/using-fx/working-with-fx.md#steering) | Press `escape` twice. |
| [Change sounds](https://fx.sh/docs/using-fx/slash-commands.md#inspection-and-settings) | Run `/sound on`, `/sound off`, or `/sound max`. On macOS, sounds are on by default. |
| Change permissions | Run [`/permissions`](https://fx.sh/docs/configure-fx/permissions.md). The default is `auto`. |

For the full list, see [Keyboard shortcuts](https://fx.sh/docs/using-fx/keyboard-shortcuts.md).

## Run one request

Use `fx ask` when you don't need an interactive session:

```bash
fx ask "explain what this repository does"
```

Read [`fx ask`](https://fx.sh/docs/using-fx/fx-ask.md) for scripting and structured output.

## Resume

fx saves your conversations. From the same project, resume with:

```bash
fx -c
```

Use `fx -r` to choose another [session](https://fx.sh/docs/using-fx/sessions.md).

Next: [Working with fx](https://fx.sh/docs/using-fx/working-with-fx.md).

---

[Browse all fx documentation](https://fx.sh/llms.txt)
