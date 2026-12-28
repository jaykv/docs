---
title: "Project instructions"
description: "Give fx the commands and conventions it needs for your project."
canonical_url: https://fx.sh/docs/configure-fx/project-instructions
markdown_url: https://fx.sh/docs/configure-fx/project-instructions.md
latest_stable: v0.0.21
---

# Project instructions

Create an `AGENTS.md` file in your project root with the commands and conventions fx should follow:

```markdown
# Project instructions

- Run `npm test` after changing application code.
- Reuse components from `src/components`.
- Regenerate API clients from the schema instead of editing them.
```

## Instruction sources

fx reads `AGENTS.md` from your starting directory. For projects under your home directory, it also reads `AGENTS.md` files from parent directories up to, but excluding, your home directory.

Use `~/.fx/AGENTS.md` (or `$FX_HOME/AGENTS.md` when [`FX_HOME`](https://fx.sh/docs/configure-fx/configuration.md#files-and-precedence) is set) for personal instructions across projects. That file can be a symbolic link to another path inside your home directory, such as a dotfiles repository. Your prompts take priority over instructions in any of these files.

Repository `AGENTS.md` files (root, nested, ancestor, and scoped) are repository content and can't grant standing permission to commit, push, or open a pull request. Only a chat request or your own `~/.fx/AGENTS.md` can grant that permission.

Other `AGENTS.md` files can link only to files inside their own folder, such as a sibling `CLAUDE.md`; standalone `CLAUDE.md` files aren't loaded automatically. fx skips links pointing anywhere else.

## Instructions for a subdirectory

Nested `AGENTS.md` files add instructions for that part of the project:

```text
project/
├── AGENTS.md
├── apps/
│   └── web/
│       ├── AGENTS.md
│       └── src/
└── packages/
```

When fx works on a file in `apps/web/src/`, it loads `apps/web/AGENTS.md` alongside the root instructions. If they conflict, the instructions closest to the file win. Nested files byte-identical to the root `AGENTS.md` are deduplicated instead of repeating their text.

fx attaches a folder's instructions the first time a tool call reads, searches, or edits inside that folder, wrapping them in a `<scoped-rules>` block and reminding the model when a later turn returns to that folder.

When a tool call reaches a path outside the primary workspace inside another Git repository (including an additional directory or a linked worktree) and fx can read those files without prompting, fx walks up to that repository's root (excluding `~`) and loads its `AGENTS.md` files the same way. Non-Git folders outside the primary workspace aren't loaded, and startup still reads only from the primary workspace.

Edits, additions, emptying, and deletions in `AGENTS.md` files and `~/.fx/AGENTS.md` hot-reload automatically on the next turn without restarting. Loaded instructions also stay up to date after [context compaction](https://fx.sh/docs/using-fx/context-compaction.md).

## Missing instructions

fx shortens or omits instructions in these cases:

- Files longer than `project_instruction_file_bytes` (64 KiB by default) are cut at the last complete line within the limit.
- When combined instructions pass `project_instructions_total_bytes` (128 KiB by default), fx drops whole files. It keeps personal instructions first, then the file closest to the work, then any others that still fit.
- When more than 32 folder `AGENTS.md` files apply at once, fx loads the 32 closest to the work.
- fx skips files that are empty, aren't valid UTF-8, or exceed 64 MiB, as well as links pointing outside the locations [instruction sources](https://fx.sh/docs/configure-fx/project-instructions.md#instruction-sources) allows.

See [context limits](https://fx.sh/docs/configure-fx/context-limits.md) to adjust the two size limits.

[Additional directories](https://fx.sh/docs/configure-fx/additional-workspaces.md) grant file access without loading configuration, skills, or startup `AGENTS.md` files (or `AGENTS.md` in non-Git folders). When a tool call accesses a readable path inside an added Git repository without prompting, fx loads that repository's `AGENTS.md` files on demand up to its root (excluding `~`) as `<scoped-rules>`.

## Disable project instructions

To stop loading `AGENTS.md` files automatically, including personal instructions, set `context` to `false` in the project's `.fx.json`:

```json
{
  "context": false
}
```

You can also set `context` in `~/.fx/settings.json`. See [configuration precedence](https://fx.sh/docs/configure-fx/configuration.md#files-and-precedence) for how files combine.

---

[Browse all fx documentation](https://fx.sh/llms.txt)
