"""HTML -> Markdown conversion cases (scripts/sync.py). Run: python tests/test_convert.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
from sync import html_to_markdown  # noqa: E402


def fumadocs_callout(title: str, body: str, kind: str, icon: str) -> str:
    # fumadocs-ui 16 <Callout>: no role or callout class on the box, only a
    # --callout-color style; the bar and the icon use that variable in classes
    head = f'<p class="font-medium my-0!">{title}</p>' if title else ""
    return (f'<div class="flex gap-2 my-4 rounded-xl border bg-fd-card p-3 ps-1 text-sm" '
            f'style="--callout-color:var(--color-fd-{kind}, var(--color-fd-muted))">'
            f'<div role="none" class="w-0.5 bg-(--callout-color)/50 rounded-sm"></div>'
            f'<svg class="lucide lucide-{icon} size-5 -me-0.5 fill-(--callout-color) text-fd-card"><circle r="10"></circle></svg>'
            f'<div class="flex flex-col gap-2 min-w-0 flex-1">{head}'
            f'<div class="text-fd-muted-foreground prose-no-margin empty:hidden">{body}</div></div></div>')


def test_fumadocs_callouts():
    html = ("<html><body><article><h1>Install</h1>"
            + fumadocs_callout("Platform Support", '<p>See <a href="/x">the matrix</a>.</p>', "success", "circle-check")
            + "<h2>Quick Install</h2><p>text</p>"
            + fumadocs_callout("", "<p>Careful.</p>", "warning", "triangle-alert")
            + "<p>after</p></article></body></html>")
    md = html_to_markdown(html, "https://example.com/docs/install")
    assert "HDCALLOUT" not in md, md
    assert "> [!TIP]\n>\n> **Platform Support**\n>\n> See [the matrix](/x)." in md, md
    assert "\n## Quick Install" in md, md          # not swallowed into the callout
    assert "> [!WARNING]\n>\n> Careful." in md, md
    assert "\nafter" in md, md


if __name__ == "__main__":
    test_fumadocs_callouts()
    print("convert: 1 passed")
