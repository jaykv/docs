"""Offline checks for the Markdown converter.  Run: python tests/test_mdx.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from mdx import astro_base, convert  # noqa: E402

CASES = [
    ("<Note>\n  Hi\n</Note>\n", "!!! note\n\n    Hi"),
    ("<Warning>Careful</Warning>\n", "!!! warning\n\n    Careful"),
    (":::tip[Pro]\nUse it\n:::\n", '!!! tip "Pro"\n\n    Use it'),
    ("> [!NOTE]\n> Minimal.\n", "!!! note\n\n    Minimal."),
    ("<Tabs>\n<Tab title=\"A\">\nx\n</Tab>\n</Tabs>\n", '=== "A"\n\n    x'),
    ("<CodeGroup>\n```bash npm\nnpm i\n```\n</CodeGroup>\n", '=== "npm"\n\n    ```bash\n    npm i\n    ```'),
    ("<Steps>\n<Step title=\"Go\">\nRun\n</Step>\n</Steps>\n", '<span class="step-num">1</span>Go</div>\n\nRun\n\n</div>'),
    ("```json {3}\nx\n```\n", '```json hl_lines="3"'),
    ("```python theme={null}\nx\n```\n", "```python\nx\n```"),
    ('```html snippet=setup reason="Load it."\n<script src="./a.js"></script>\n```\n', '```html\n<script src="./a.js"></script>\n```'),
    ("```text wrap theme={null}\nx\n```\n", "```text\nx\n```"),
    ("```json settings.json theme={null}\nx\n```\n", '```json title="settings.json"\nx'),
    ("```typescript TypeScript hidelines={1,-1} theme={null}\nx\n```\n", '```typescript title="TypeScript"\nx'),
    ('```jsonc title="opencode.jsonc"\n{}\n```\n', '```jsonc title="opencode.jsonc"'),
    ("import X from './x';\n\n# T\n", "# T"),
    ("```md\n<Note>\nkeep\n</Note>\n```\n", "```md\n<Note>\nkeep\n</Note>\n```"),
    ('<CodeTabs\n  id="i"\n  tabs={[\n    { label: "curl", code: "curl -fsSL x | bash > /tmp/y" },\n    { label: "npm", code: "npm i -g a" },\n  ]}\n/>\n\nAfter.\n',
     '=== "curl"\n\n    ```bash\n    curl -fsSL x | bash > /tmp/y\n    ```'),
    ("> [tab] A\n>\n> one\n>\n> > [tab] X\n> >\n> > deep\n\n> [tab] B\n>\n> two\n\nAfter.\n", '=== "A"\n\n    one\n\n    === "X"\n\n        deep\n\n=== "B"\n\n    two'),
    ("Intro.\n\nThis page covers safety,\n  approvals and\n  network access.\n\nNext.\n", "!!! info\n\n    This page covers safety,\n    approvals and\n    network access."),
    ('<ContentModeSwitch group="codex-surface" ids="app,cli">\n\nHi\n\n</ContentModeSwitch>\n',
     '=== "App / CLI"\n\n    Hi'),
    ('Before.\n\n[Watch it](https://cdn.example.com/v.mp4)\n\nAfter.\n',
     '<video class="hd-video" controls preload="metadata" playsinline src="https://cdn.example.com/v.mp4"></video>\n<p class="hd-video-link"><a href="https://cdn.example.com/v.mp4">Watch it</a></p>'),
    ('<VideoPlayer\n  src="https://cdn.example.com/a.webm"\n  description="Meet it"\n  poster="/images/a.webp"\n  captionsSrc={caps}\n  autoplay={false}\n/>\n',
     '<video class="hd-video" controls preload="metadata" playsinline src="https://cdn.example.com/a.webm" poster="/images/a.webp" title="Meet it"></video>'),
    ('Before.\n\n[](/docs/img/demo.mp4)\n\nAfter.\n',
     '<video class="hd-video" controls preload="metadata" playsinline src="/docs/img/demo.mp4"></video>'),
]


def main() -> int:
    bad = 0
    got = astro_base('<img src={`${import.meta.env.BASE_URL}assets/a.png`} alt="A" />', "/docs")
    if got != '<img src="/docs/assets/a.png" alt="A" />':
        bad += 1
        print(f"FAIL astro_base: {got}")
    for src, want in CASES:
        got = convert(src)
        if want not in got:
            bad += 1
            print(f"FAIL\n--- input\n{src}--- want\n{want}\n--- got\n{got}")
    print(f"{len(CASES) - bad}/{len(CASES)} passed")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
