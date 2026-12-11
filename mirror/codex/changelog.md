<!-- converted from HTML: https://learn.chatgpt.com/docs/changelog -->

```
$ npm install -g @openai/codex@0.177.0
```

  View details 

## New Features

- Search installed ChatGPT plugins with `/plugins` in Cloud and mention them using autocomplete. ([#66558](https://github.com/openai/codex/pull/66558), [#66567](https://github.com/openai/codex/pull/66567), [#66589](https://github.com/openai/codex/pull/66589))
- Switch between conversations, side chats, and Command Center tasks while preserving live output and editor state. ([#66555](https://github.com/openai/codex/pull/66555), [#66565](https://github.com/openai/codex/pull/66565), [#66586](https://github.com/openai/codex/pull/66586), [#66599](https://github.com/openai/codex/pull/66599))
- Use numeric counts such as `3w` and `2dd` in Vim mode, alongside new `P`, `X`, and `S` bindings. ([#66562](https://github.com/openai/codex/pull/66562), [#66588](https://github.com/openai/codex/pull/66588))
- View automation review cards and task statuses in Dot conversations. ([#66536](https://github.com/openai/codex/pull/66536))
- Export OpenTelemetry signals through your managed gateway using existing credentials. ([#66513](https://github.com/openai/codex/pull/66513))

## Bug Fixes

- Ensure steering messages sent during automatic compaction reach the next model request. ([#66531](https://github.com/openai/codex/pull/66531))
- Preserve plugin mentions when recalling, editing, and resubmitting prompts. ([#66559](https://github.com/openai/codex/pull/66559))
- Allow five minutes for loading project instructions, preventing premature timeouts on slow environments. ([#66604](https://github.com/openai/codex/pull/66604))
- Prevent hook-controlled shell and patch arguments from leaking into model metadata. ([#66517](https://github.com/openai/codex/pull/66517))
- Preserve sandbox protections for workspace metadata when resuming workers. ([#66576](https://github.com/openai/codex/pull/66576))
- Fix copied clipboard contents disappearing on OpenBSD. ([#66545](https://github.com/openai/codex/pull/66545))

## Changelog

Full Changelog: [rust-v0.176.0...rust-v0.177.0](https://github.com/openai/codex/compare/rust-v0.176.0...rust-v0.177.0)

- [#66513](https://github.com/openai/codex/pull/66513) Export OpenTelemetry signals through the managed gateway [@abhinav-oai](https://github.com/abhinav-oai)
- [#66514](https://github.com/openai/codex/pull/66514) Keep the `never` approval warning when network access is restricted [@goodman-oai](https://github.com/goodman-oai)
- [#66517](https://github.com/openai/codex/pull/66517) Omit hook-controlled shell and patch arguments from model metadata [@Aismit](https://github.com/Aismit)
- [#66519](https://github.com/openai/codex/pull/66519) Bound MCP tool call arguments and errors in paginated history [@owenlin0](https://github.com/owenlin0)
- [#66521](https://github.com/openai/codex/pull/66521) Test TUI status line reflow and rendering across resizes [@joesavona](https://github.com/joesavona)
- [#66522](https://github.com/openai/codex/pull/66522) Add visual fixtures for the TUI's UI Tree renderer [@joesavona](https://github.com/joesavona)
- [#66523](https://github.com/openai/codex/pull/66523) Add visual reviews and regeneration for UI Tree fixtures [@joesavona](https://github.com/joesavona)
- [#66524](https://github.com/openai/codex/pull/66524) Compare UI Tree fixture captures against verified baselines [@joesavona](https://github.com/joesavona)
- [#66527](https://github.com/openai/codex/pull/66527) Expand UI tree renderer test coverage [@joesavona](https://github.com/joesavona)
- [#66528](https://github.com/openai/codex/pull/66528) Expand UI Tree visual regression coverage [@joesavona](https://github.com/joesavona)
- [#66529](https://github.com/openai/codex/pull/66529) Check UI Tree fixtures against pinned React layouts [@joesavona](https://github.com/joesavona)
- [#66530](https://github.com/openai/codex/pull/66530) Allow hosts to restrict tools per model step [@cazhang-oai](https://github.com/cazhang-oai)
- [#66531](https://github.com/openai/codex/pull/66531) Send queued steers in the first request after auto-compaction [@dkovalenko-oai](https://github.com/dkovalenko-oai)
- [#66532](https://github.com/openai/codex/pull/66532) Carry the source turn's cyber access program into composer predictions [@jamy-OAI](https://github.com/jamy-OAI)
- [#66536](https://github.com/openai/codex/pull/66536) Show automation review cards in Dot conversations [@fcoury-oai](https://github.com/fcoury-oai)
- [#66540](https://github.com/openai/codex/pull/66540) Verify the file path in the Kitty pet rendering test [@dylan-hurd-oai](https://github.com/dylan-hurd-oai)
- [#66541](https://github.com/openai/codex/pull/66541) Wait for model startup in TUI session and steer tests [@dylan-hurd-oai](https://github.com/dylan-hurd-oai)
- [#66542](https://github.com/openai/codex/pull/66542) Disable system proxy fallback in TUI analytics tests [@dylan-hurd-oai](https://github.com/dylan-hurd-oai)
- [#66545](https://github.com/openai/codex/pull/66545) Keep native clipboard contents available on OpenBSD [@fcoury-oai](https://github.com/fcoury-oai)
- [#66547](https://github.com/openai/codex/pull/66547) Include a local environment in MCP interaction tests [@dylan-hurd-oai](https://github.com/dylan-hurd-oai)
- [#66548](https://github.com/openai/codex/pull/66548) Set the MCP server working directory in tool scenario tests [@dylan-hurd-oai](https://github.com/dylan-hurd-oai)
- [#66550](https://github.com/openai/codex/pull/66550) Skip MCP server lookup for skills without MCP dependencies [@won-openai](https://github.com/won-openai)
- [#66553](https://github.com/openai/codex/pull/66553) Stabilize CLI and TUI startup tests [@dylan-hurd-oai](https://github.com/dylan-hurd-oai)
- [#66555](https://github.com/openai/codex/pull/66555) Keep live TUI thread views when switching conversations [@bc-openai](https://github.com/bc-openai)
- [#66558](https://github.com/openai/codex/pull/66558) Add an account plugin catalog for the Cloud picker [@bc-openai](https://github.com/bc-openai)
- [#66559](https://github.com/openai/codex/pull/66559) Preserve plugin mentions across Codex TUI submission and recall [@bc-openai](https://github.com/bc-openai)
- [#66562](https://github.com/openai/codex/pull/66562) Support numeric counts in TUI Vim mode [@bc-openai](https://github.com/bc-openai)
- [#66565](https://github.com/openai/codex/pull/66565) Keep live TUI thread views for side chats [@bc-openai](https://github.com/bc-openai)
- [#66567](https://github.com/openai/codex/pull/66567) Enable mentions for installed plugins in Codex Cloud [@bc-openai](https://github.com/bc-openai)
- [#66576](https://github.com/openai/codex/pull/66576) Preserve sandbox metadata protections when resuming workers [@viyatb-oai](https://github.com/viyatb-oai)
- [#66580](https://github.com/openai/codex/pull/66580) Defer current-time tool discovery in Code Mode [@dylan-hurd-oai](https://github.com/dylan-hurd-oai)
- [#66586](https://github.com/openai/codex/pull/66586) Keep live TUI task views across Command Center switches [@bc-openai](https://github.com/bc-openai)
- [#66588](https://github.com/openai/codex/pull/66588) Add Vim normal-mode bindings for `P`, `X`, and `S` [@bc-openai](https://github.com/bc-openai)
- [#66589](https://github.com/openai/codex/pull/66589) Show installed ChatGPT plugins in Cloud `/plugins` [@bc-openai](https://github.com/bc-openai)
- [#66597](https://github.com/openai/codex/pull/66597) Include steering inputs and attachments in turn metadata [@btraut-openai](https://github.com/btraut-openai)
- [#66599](https://github.com/openai/codex/pull/66599) Reuse live Cloud threads when switching views in the TUI [@bc-openai](https://github.com/bc-openai)
- [#66604](https://github.com/openai/codex/pull/66604) Give project instruction loading five minutes before timing out [@jif-oai](https://github.com/jif-oai)

[Full release on Github](https://github.com/openai/codex/releases/tag/rust-v0.177.0)
