---
title: "Skills"
description: "Discover, load, install, and create reusable agent instructions."
canonical_url: https://fx.sh/docs/capabilities/skills
markdown_url: https://fx.sh/docs/capabilities/skills.md
latest_stable: v0.0.21
---

# Skills

Skills extend fx with reusable instructions for tasks and workflows. fx can pick a relevant skill for your prompt, or you can choose one yourself.

## Browse and invoke

Browse available skills:

```bash
/skills
```

Search by name, description, source, or path, or filter by source (`All`, `fx`, or `Agents`). Press `enter` to add a skill to your prompt, then describe what you need. You can also type `$` to open the skill picker. Both match skill names by word and by ordered letters (so `fxcommit` finds `fx-commit`), and match individual words in descriptions, sources, and paths.

Invoke a skill named `review-tests`:

```text
$review-tests Review the tests changed in this branch.
```

fx loads the skill's full instructions when you send the prompt and includes them in that turn. Later turns replay that turn with the instructions intact.

You can also name a skill at the start of a prompt, such as `Use the review-tests skill to check this branch.` fx ignores skills named inside quotes or code, or ones you tell it not to use, such as `don't use $review-tests`.

Inspect a specific skill:

```bash
/skills show skill-name
```

If multiple skills share a name, typing `$name` loads none of them. Pick the one you want in `/skills` or the `$` picker, which display each skill's source.

## Install

Install one skill from a repository:

```bash
/skills install vercel-labs/skills --skill find-skills
```

Install from a local directory:

```bash
/skills install ./review-tests
```

Sources can also be a Git URL, a `skills.sh` page, `owner/repo@skill`, or an `npx skills add` or `bunx skills add` command. `/skills add` is an alias for `/skills install`. Installs run in the background without blocking the prompt, with a 120-second clone timeout; press `escape` twice or `ctrl+c` to cancel.

Installed skills go to `~/.fx/skills/`. Pass `--skill` to install a single skill from a repository, or omit it to install all skills from the source. Installing a skill that already exists replaces it.

You can also ask fx to install a skill. fx uses the `install_skill` tool for that request and for `npx skills add` commands the model runs, which require approval under your [permission rules](https://fx.sh/docs/configure-fx/permissions.md). Run `/skills path` to print where fx stores installed skills.

## Create a skill

Generate a template:

```bash
/skills create review-tests
```

Open `~/.fx/skills/review-tests/SKILL.md` in your editor and replace the template with your task instructions. Running `/skills create` again for the same name overwrites that file with a new template. To share a skill with your project, create `.fx/skills/review-tests/SKILL.md` in the repository instead.

For example:

```md
---
name: review-tests
description: Review tests for missing cases and brittle assertions.
---

# Review tests

- Read the changed code and its tests.
- Find missing cases and assertions tied to incidental output.
- Report findings with file paths. Edit files only when asked.
```

fx checks for new and changed skills whenever you send a prompt or run `/skills`, so edits take effect on your next prompt.

### File format

Include a `name` in the YAML header, use `description` to state when fx should choose the skill, and write instructions below the header. Without a header, fx uses the directory name. Headers missing `name` trigger a discovery issue, and fx skips loading the skill.

## Remove an installed skill

```bash
/skills remove review-tests
```

This removes the skill from `~/.fx/skills/`. Remove workspace skills (`.fx/skills/` or `.agents/skills/`) and skills in `~/.agents/skills/` at their source. The `/skills` catalog shows each skill's source.

## Discovery roots

fx checks `.fx/skills/` and `.agents/skills/` from the workspace upward, stopping before your home directory (or, for workspaces outside your home directory, at the nearest repository root, or the workspace itself outside a repository):

```text
.fx/skills/
.agents/skills/
```

It then checks the user roots:

```text
~/.fx/skills/
~/.agents/skills/
```

As of fx 0.0.21, the 9 legacy roots are no longer loaded: `skills/`, `.opencode/skills/`, `.codex/skills/`, `.claude/skills/`, `.claw/skills/`, `~/.config/opencode/skills/`, `~/.codex/skills/`, `~/.claude/skills/`, and `~/.claw/skills/`.

Additional workspace directories don't contribute skills.

fx doesn't follow symbolic links in `~/.fx/skills/`. In the other roots, a skill folder may be a symbolic link when it resolves inside the directory holding that root, such as the workspace or your home folder. To permit links elsewhere, list up to 32 absolute paths (without `..`) under `skill_symlink_authorities` in `~/.fx/settings.json`:

```json
{
  "skill_symlink_authorities": ["/Users/example/shared-skills"]
}
```

Skills that fx can't load (such as links pointing outside allowed roots or unreadable `SKILL.md` files) appear as discovery issues in [Full detail](https://fx.sh/docs/using-fx/keyboard-shortcuts.md#full-detail) via `ctrl+o`, and in `fx doctor skills`. The agent's menu of skills and tools is bounded by [`skill_catalog_bytes`](https://fx.sh/docs/configure-fx/context-limits.md).

---

[Browse all fx documentation](https://fx.sh/llms.txt)
