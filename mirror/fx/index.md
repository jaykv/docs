---
title: "Quick start"
description: "Install fx and send your first prompt."
canonical_url: https://fx.sh/docs
markdown_url: https://fx.sh/docs.md
latest_stable: v0.0.21
---

# Quick start

fx is an open-source coding agent built as a small native binary. It reads your code, edits files, and runs commands from an interactive shell or a single `fx ask` request.

<span id="install-and-sign-in" />

## Install

```bash
curl -fsSL https://fx.sh/setup.sh | bash
```

See [Installation](https://fx.sh/docs/getting-started/installation.md) for other versions or help with `PATH`.

<span id="run-your-first-request" />

## Start fx

Open a project and start an interactive session:

```sh
cd path/to/project
fx
```

If fx has no credential yet, it opens **Welcome to fx**. Choose **Sign in with Vercel**, **Sign in with Google (AI Ultra)** for a Google AI Ultra plan, **Gemini API key** for a Gemini API key, **Sign in with Codex** for a ChatGPT subscription, **Sign in with Grok** for a Grok subscription, or **Add an API key** for an AI Gateway key. Complete sign-in or paste the key when prompted.

To change how fx connects later, open the provider picker:

```text
/provider
```

See [Authentication](https://fx.sh/docs/getting-started/authentication.md) for other login methods.

Send a prompt:

```text
Run the tests and fix any failures.
```

<span id="things-to-know" />
<span id="useful-commands" />
<span id="shortcuts" />
<span id="what-fx-checks-before-it-acts" />
<span id="permissions" />

## Things to know

| Action | How |
| --- | --- |
| [Steer fx while it works](https://fx.sh/docs/using-fx/working-with-fx.md#steering) | Send a follow-up prompt. |
| [Mention a file](https://fx.sh/docs/using-fx/working-with-fx.md#send-a-prompt) | Type `@` and choose it. |
| [Browse commands](https://fx.sh/docs/using-fx/slash-commands.md) | Type `/`. |
| [Update fx](https://fx.sh/docs/getting-started/installation.md#upgrade) | Run `fx upgrade`, or press `ctrl+g` when an update is ready. fx also restarts by itself once it is idle after an update. |
| [Open Full detail](https://fx.sh/docs/using-fx/working-with-fx.md#review-the-result) | Press `ctrl+o`. |
| [Interrupt fx](https://fx.sh/docs/using-fx/working-with-fx.md#steering) | Press `escape` twice. |
| [Turn on sounds](https://fx.sh/docs/using-fx/slash-commands.md#inspection-and-settings) | Run `/sound on`. |
| Change permissions | Run [`/permissions`](https://fx.sh/docs/configure-fx/permissions.md). The default is `auto`. |

See [Keyboard shortcuts](https://fx.sh/docs/using-fx/keyboard-shortcuts.md) for every shortcut.

## Run one request

Use `fx ask` when you do not need an interactive session:

```bash
fx ask "explain what this repository does"
```

See [`fx ask`](https://fx.sh/docs/using-fx/fx-ask.md) for scripting and structured output.

<span id="continue-your-work" />

## Resume

fx saves your conversations. From the same project, resume with:

```bash
fx -c
```

Use `fx -r` to choose another [session](https://fx.sh/docs/using-fx/sessions.md).

Next: [Working with fx](https://fx.sh/docs/using-fx/working-with-fx.md).

---

[Browse all fx documentation](https://fx.sh/llms.txt)
