---
title: "Context limits"
description: "Adjust how much text fx loads from instructions, skills, MCP tools, and image analysis."
canonical_url: https://fx.sh/docs/configure-fx/context-limits
markdown_url: https://fx.sh/docs/configure-fx/context-limits.md
latest_stable: v0.0.21
---

# Context limits

Context limits control how much text fx loads from instructions, skills, MCP tools, and image analysis. When content is shortened or omitted, press `ctrl+o` to inspect the limit notice in [Full detail](https://fx.sh/docs/using-fx/working-with-fx.md#review-the-result).

## Available limits

| Field | Description | Default |
| --- | --- | --- |
| `skill_description_bytes` | Each skill's description in the menu of skills and tools and in search results | One sentence up to 100 bytes in the menu; 1 KiB in search results |
| `skill_catalog_bytes` | The [menu of skills and tools](https://fx.sh/docs/capabilities/tools/reference.md#how-the-agent-finds-skills-and-mcp-tools): skills, MCP servers, and built-in tools offered on demand | Based on the model's context window |
| `skill_chunk_bytes` | Skill content returned by one chunked read (switches `toolbox` to chunk mode when set explicitly) | Whole file when unset; 20 KiB in chunk mode |
| `skill_file_bytes` | Each skill file or reference file | 1 MiB |
| `mcp_description_bytes` | Each MCP tool description in search results | 1 KiB |
| `mcp_search_result_bytes` | Combined MCP tool search results | 16 KiB |
| `mcp_server_instructions_bytes` | Instructions from each MCP server | 2 KiB |
| `mcp_selected_schema_bytes` | One tool's schema when opened, or the combined schemas of always-loaded ACP client servers | 64 KiB |
| `project_instruction_file_bytes` | Each instruction file | 64 KiB |
| `project_instructions_total_bytes` | Combined project instructions | 128 KiB |
| `image_adapter_output_bytes` | Text returned by the vision tool | 20 KiB |

The menu's budget starts at 2% of the model's context window (at four bytes per token), up to 32 KiB and 60 entries per kind. When the context size is unknown, the menu defaults to 8,000 bytes. Setting `skill_catalog_bytes` replaces that estimate with a fixed byte limit, still capped at 32 KiB. If the menu doesn't fit, fx shortens descriptions and then lists fewer entries; searching still finds the rest.

In the menu, each skill shows the first sentence of its description, pre-cut to 200 characters when unconfigured and trimmed to 100 bytes. Longer sentences stop at the last whole word (or at the byte limit with no space near the end), followed by `…`.

Search results show up to 1 KiB of each description. Setting `skill_description_bytes` replaces the 1 KiB limit (counting encoded bytes after escaping), and values under 100 bytes also shorten menu entries. Skills installed in multiple roots with the same name and description appear once in both the menu and search results.

By default, skills load as complete files. Whole-file loads fail if the file exceeds `skill_file_bytes` (1 MiB) or if the wrapped output exceeds `max_tool_result_bytes` (64 KiB by default).

Setting `skill_chunk_bytes` explicitly switches `toolbox` to chunk mode, returning line-safe chunks with `next_offset` instead of rejecting oversized loads. Chunk mode also runs when reading with `offset`, or by an ambiguous or newly installed skill name, defaulting to 20 KiB when `skill_chunk_bytes` is unset. In chunk mode, reads fail if a single line exceeds `skill_chunk_bytes` or the file exceeds `skill_file_bytes`. Direct whole-file reads by `location` also fail above an explicit `skill_chunk_bytes`.

Instruction files work differently: fx trims files longer than `project_instruction_file_bytes` at the last complete line within the limit, and omits whole files once combined instructions pass `project_instructions_total_bytes`. See [missing instructions](https://fx.sh/docs/configure-fx/project-instructions.md#missing-instructions) for which files fx keeps.

## Settings

Add `context_limits` to `~/.fx/settings.json`. This example doubles the per-file and combined instruction limits:

```json
{
  "context_limits": {
    "project_instruction_file_bytes": 131072,
    "project_instructions_total_bytes": 262144
  }
}
```

Use a non-negative integer in bytes, or `"off"` to disable a limit. At the settings layer, every value (including `"off"`) is capped at 64 MiB; the `toolbox` menu still caps `skill_catalog_bytes` at 32 KiB as described above. An unknown limit name or invalid value causes fx to skip the rest of that settings file or workspace entry, keeping only its provider and model choices, and report the error at startup.

You can also set limits in a [workspace entry](https://fx.sh/docs/configure-fx/configuration/reference.md#workspace-entries). Restart fx after editing the file. Project `.fx.json` files don't accept `context_limits`.

## Command-line overrides

Place `--context-limit` before the command to override a limit for one run:

```bash
fx --context-limit project_instruction_file_bytes=131072
```

Repeat the flag to change more than one limit:

```bash
fx --context-limit project_instruction_file_bytes=off --context-limit project_instructions_total_bytes=off
```

Command-line values override workspace and global settings.

---

[Browse all fx documentation](https://fx.sh/llms.txt)
