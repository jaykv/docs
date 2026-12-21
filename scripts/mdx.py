"""Convert the Markdown dialects used by harness doc sites into Zensical
(Material for MkDocs) Markdown, for rendering only.

Handles:
  * MDX: import/export lines, {/* comments */}
  * Mintlify: <Note> <Tip> <Warning> <Info> <Check> <Callout>, <Steps>/<Step>,
    <Tabs>/<Tab>, <CodeGroup>, Codex <ContentModeSwitch> (one tab per surface), <Accordion>, <Card>/<CardGroup>/<Columns>,
    <Frame>, <ResponseField>/<ParamField>, fence `theme={null}` and titles,
    Codex <VideoPlayer> and lines that are only a link to a video file (a
    plain <video>, the link kept under it)
  * Starlight / Docusaurus: :::note[Title] ... :::, <Aside>, <TabItem>,
    <Admonition>
  * GitHub alerts: > [!NOTE]
  * Jekyll: lone {% liquid %} lines
Unknown capitalised components are unwrapped (tags dropped, content kept).
Code fences are never touched except for indentation.
"""
from __future__ import annotations

import re

ADMON = {
    "note": "note", "info": "info", "tip": "tip", "warning": "warning",
    "caution": "warning", "danger": "danger", "check": "success",
    "success": "success", "important": "info", "callout": "note",
    "error": "failure", "hint": "tip",
}
ADMON_TAGS = {"Note", "Info", "Tip", "Warning", "Caution", "Danger", "Check",
              "Callout", "Aside", "Admonition", "Important", "Error"}
TAB_TAGS = {"Tab", "TabItem"}
# Codex: <ContentModeSwitch group="codex-surface" ids="app,cli"> shows its
# content only for those surfaces; we show each as a tab named after them
SURFACE_TAGS = {"ContentModeSwitch"}
SURFACE_NAMES = {"app": "App", "web": "Web", "cli": "CLI", "ide": "IDE extension",
                 "mobile": "Mobile", "cloud": "Cloud"}
WRAPPERS = {"Tabs", "Steps", "CardGroup", "Columns", "AccordionGroup", "Frame",
            "Expandable", "Fragment", "Panel", "LinkCard", "CardGrid",
            "ResponseExample", "RequestExample", "Update", "Tooltip", "Badge",
            "Icon", "Snippet", "Steps"}

ATTR_RE = re.compile(r"""([\w-]+)(?:=(?:"([^"]*)"|'([^']*)'|\{([^}]*)\}))?""")
OPEN_RE = re.compile(r"^<([A-Z][\w.]*)((?:\s[^>]*?)?)\s*(/?)>(.*)$", re.S)
CLOSE_RE = re.compile(r"^</([A-Z][\w.]*)>\s*(.*)$")
INLINE_FULL_RE = re.compile(r"^<([A-Z][\w.]*)((?:\s[^>]*?)?)>(.*)</\1>\s*$", re.S)
FENCE_RE = re.compile(r"^(\s*)(`{3,}|~{3,})(.*)$")
DIRECTIVE_OPEN_RE = re.compile(r"^:::\s*(\w+)(?:\[(.*?)\])?\s*(.*?)\s*$")
GH_ALERT_RE = re.compile(r"^>\s*\[!(\w+)\]\s*(.*)$")
IMPORT_RE = re.compile(r"^(import\s.+\sfrom\s.+|import\s+['\"].+['\"];?|export\s+(const|default|function|let)\b.*)$")
MDX_COMMENT_RE = re.compile(r"\{/\*.*?\*/\}", re.S)
LIQUID_LINE_RE = re.compile(r"^\s*\{%-?.*-?%\}\s*$")
VERSION_LINE_RE = re.compile(r"^\*\*(v?\d+\.\d+(?:\.\d+)?(?:[-+][\w.]+)?)\*\*$")
VIDEO_LINK_LINE_RE = re.compile(r"^\[([^\]]*)\]\(\s*<?((?:https?://|/)[^)\s>]+\.(?:mp4|webm|mov|m4v|ogv))>?\s*\)$", re.I)
# Astro pages write `src={`${import.meta.env.BASE_URL}assets/x.png`}`: the docs
# site's base path, which only the caller knows (see astro_base)
ASTRO_BASE_RE = re.compile(r"""=\{\s*`\$\{import\.meta\.env\.BASE_URL\}([^`$]*)`\s*\}""")


def astro_base(text: str, base_path: str) -> str:
    """`src={`${import.meta.env.BASE_URL}a.png`}` -> `src="/docs/a.png"`, given the
    site's base path ("/docs/"). Both the site build and media.py call it."""
    base = "/" + base_path.strip("/") + "/" if base_path.strip("/") else "/"
    return ASTRO_BASE_RE.sub(lambda m: '="' + base + m.group(1).lstrip("/") + '"', text)
AGENT_INDEX_RE = re.compile(r"\A(?:>.*\n)*?>\s*#*\s*Documentation Index.*\n(?:>.*\n)*\s*", re.M)


CODETAB_ITEM_RE = re.compile(
    r'\{\s*label:\s*"((?:[^"\\]|\\.)*)"\s*,\s*code:\s*"((?:[^"\\]|\\.)*)"'
    r'(?:\s*,\s*lang(?:uage)?:\s*"([^"]*)")?[^}]*\}')


def js_unescape(t: str) -> str:
    return re.sub(r'\\(["\\nt])', lambda m: {"n": "\n", "t": "\t"}.get(m.group(1), m.group(1)), t)


def guess_lang(code: str) -> str:
    return "powershell" if re.match(r"^(irm|iwr|winget|scoop|choco)\b", code) else "bash"


def tag_closed(text: str) -> bool:
    """A JSX opening tag is complete when its {} and [] balance and it ends in >"""
    depth, quote = 0, ""
    for ch in text:
        if quote:
            if ch == quote:
                quote = ""
            continue
        if ch in "\"'`":
            quote = ch
        elif ch in "{[":
            depth += 1
        elif ch in "}]":
            depth -= 1
    return depth <= 0 and text.rstrip().endswith(">")


def html_escape(t: str) -> str:
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def attrs(s: str) -> dict[str, str]:
    out = {}
    for m in ATTR_RE.finditer(s or ""):
        key = m.group(1)
        val = next((g for g in m.group(2, 3, 4) if g is not None), "true")
        out[key] = val.strip().strip("'\"`")
    return out


def q(s: str) -> str:
    return '"' + s.replace('"', "'") + '"'


HTML_COMMENT_RE = re.compile(r"<!--.*?-->", re.S)
KRAMDOWN_IAL_RE = re.compile(r"^\s*\{:[^}]*\}\s*$", re.M)
TOC_LIST_RE = re.compile(r"^[*-] TOC\s*\n\{:toc\}\s*$", re.M)
HEADING_LINK_RE = re.compile(r"^(#{1,6})\s+\[(.+?)\]\(#[^)]*\)\s*$", re.M)


HANGING_CALLOUT_RE = re.compile(
    r"(?:\A|(?<=\n\n))([A-Za-z\"'*_\[`(][^\n]*\n(?:  \S[^\n]*\n)+)(?=\n|\Z)")


def hanging_callout(m: re.Match) -> str:
    lines = [ln.strip() for ln in m.group(1).rstrip("\n").split("\n")]
    return "!!! info\n\n" + "\n".join("    " + ln for ln in lines) + "\n"


TAB_QUOTE_RE = re.compile(r"^>\s?\[tab\]\s+(.+?)\s*$")


def tab_quotes(text: str) -> str:
    """Mintlify's Markdown export writes <Tabs> as quote blocks that start with
    "> [tab] Label" (nested tabs as "> > [tab]"). Turn each run back into tabs."""
    lines = text.split("\n")
    out, i, n = [], 0, len(lines)
    while i < n:
        m = TAB_QUOTE_RE.match(lines[i])
        if not m:
            out.append(lines[i])
            i += 1
            continue
        while m:
            label = m.group(1)
            i += 1
            body = []
            while i < n and lines[i].startswith(">"):
                body.append(re.sub(r"^> ?", "", lines[i]))
                i += 1
            inner = tab_quotes("\n".join(body)).strip("\n")
            out.append(f"=== {q(label)}")
            out.append("")
            out.extend(("    " + ln) if ln.strip() else "" for ln in inner.split("\n"))
            out.append("")
            # the next tab of the same set follows after blank lines
            j = i
            while j < n and not lines[j].strip():
                j += 1
            m = TAB_QUOTE_RE.match(lines[j]) if j < n else None
            if m:
                i = j
    return "\n".join(out)


TABLE_THEN_HEADING_RE = re.compile(r"^([ \t]*\|[^\n]*\|[ \t]*\n)(?=[ \t]{0,3}#{1,6}[ \t])", re.M)


def strip_outside_fences(text: str) -> str:
    """Drop HTML comments, kramdown attribute lines, `{:toc}` lists and
    HTML-converted heading anchors, leaving code fences untouched."""
    parts = re.split(r"(^(?:```|~~~)[^\n]*\n.*?^(?:```|~~~)\s*$)", text, flags=re.M | re.S)
    out = []
    for i, part in enumerate(parts):
        if i % 2:
            out.append(part)
            continue
        part = HTML_COMMENT_RE.sub("", part)
        part = TOC_LIST_RE.sub('<div class="hd-inline-toc"></div>', part)
        part = KRAMDOWN_IAL_RE.sub("", part)
        part = HEADING_LINK_RE.sub(r"\1 \2", part)
        part = HANGING_CALLOUT_RE.sub(hanging_callout, part)
        # a heading straight under a table ends it (CommonMark), where
        # Python-Markdown would read the heading as one more row
        part = TABLE_THEN_HEADING_RE.sub(r"\1\n", part)
        if "[tab]" in part:
            part = tab_quotes(part)
        out.append(part)
    return "".join(out)


class Frame:
    __slots__ = ("tag", "indents", "strip", "counter", "codegroup")

    def __init__(self, tag: str, indents: bool, codegroup: bool = False):
        self.tag, self.indents, self.codegroup = tag, indents, codegroup
        self.strip: int | None = None
        self.counter = 0


def convert(text: str, title: str | None = None) -> str:
    text = text.replace("\r\n", "\n")
    text = MDX_COMMENT_RE.sub("", text)

    # keep front matter aside
    fm = ""
    m = re.match(r"\A---\s*\n.*?\n---\s*\n", text, re.S)
    if m:
        fm, text = m.group(0), text[m.end():]

    # Mintlify prepends an "Documentation Index" note meant for AI agents
    text = AGENT_INDEX_RE.sub("", text, count=1)
    text = strip_outside_fences(text)

    lines = text.split("\n")
    out: list[str] = []
    stack: list[Frame] = []
    fence: str | None = None          # active fence marker
    fence_tab = False                 # fence opened as a CodeGroup tab
    pending_tag = ""                  # multi-line opening tag being collected
    alert_depth = False               # inside a converted GitHub alert
    alert_head = None                 # out index of the alert's !!! line, while a title may follow

    def depth() -> int:
        return sum(1 for f in stack if f.indents)

    def emit(line: str, extra: int = 0) -> None:
        if line.strip() == "":
            out.append("")
        else:
            out.append("    " * (depth() + extra) + line)

    def dedent(line: str) -> str:
        if not stack:
            return line
        f = stack[-1]
        lead = len(line) - len(line.lstrip(" \t"))
        if f.strip is None and line.strip():
            f.strip = lead
        n = min(lead, f.strip or 0)
        return line[n:]

    def push(tag: str, indents: bool, codegroup: bool = False) -> None:
        stack.append(Frame(tag, indents, codegroup))

    def pop(tag: str) -> bool:
        for i in range(len(stack) - 1, -1, -1):
            if stack[i].tag == tag:
                del stack[i:]
                return True
        return False

    def open_component(tag: str, a: dict, rest: str, selfclose: bool) -> None:
        base = tag.split(".")[-1]
        if base in ADMON_TAGS:
            kind = ADMON.get((a.get("type") or base).lower(), "note")
            t = a.get("title", "")
            out.append("")
            emit(f"!!! {kind}" + (f" {q(t)}" if t else ""))
            out.append("")
            if selfclose:
                return
            push(tag, True)
        elif base == "Accordion" or base == "Details":
            out.append("")
            emit(f"??? note {q(a.get('title', 'Details'))}")
            out.append("")
            if selfclose:
                return
            push(tag, True)
        elif base in TAB_TAGS or base in SURFACE_TAGS:
            if base in SURFACE_TAGS:
                ids = [x.strip() for x in (a.get("ids") or a.get("id") or "").split(",") if x.strip()]
                label = " / ".join(SURFACE_NAMES.get(x, x.title()) for x in ids) or "All"
            else:
                label = a.get("title") or a.get("label") or a.get("value") or "Tab"
            out.append("")
            emit(f"=== {q(label)}")
            out.append("")
            if selfclose:
                return
            push(tag, True)
        elif base == "CodeGroup":
            if not selfclose:
                push(tag, False, codegroup=True)
        elif base == "Step":
            parent = next((f for f in reversed(stack) if f.tag.endswith("Steps")), None)
            n = 1
            if parent:
                parent.counter += 1
                n = parent.counter
            t = a.get("title", "")
            out.append("")
            emit(f'<div class="step" markdown="1"><div class="step-title"><span class="step-num">{n}</span>{html_escape(t)}</div>')
            out.append("")
            if selfclose:
                emit("</div>")
            else:
                push(tag, False)
        elif base == "VideoPlayer" and re.search(r"[/.]", a.get("src", "")):
            # Codex: <VideoPlayer src="...mp4" poster="..." description="..." />
            extra = ""
            if re.search(r"[/.]", a.get("poster", "")):
                extra += f' poster="{html_escape(a["poster"])}"'
            if a.get("description"):
                extra += f' title="{html_escape(a["description"]).replace(chr(34), "&quot;")}"'
            out.append("")
            emit(f'<video class="hd-video" controls preload="metadata" playsinline src="{html_escape(a["src"])}"{extra}></video>')
            out.append("")
            if not selfclose:
                push(tag, False)
        elif base in ("Card", "LinkCard"):
            t = a.get("title", "")
            href = a.get("href", "")
            line = f"[**{t}**]({href})" if href else (f"**{t}**" if t else "")
            if a.get("description"):
                line += f" — {a['description']}"
            if line:
                out.append("")
                emit(line)
                out.append("")
            if not selfclose:
                push(tag, False)
        elif base in ("ResponseField", "ParamField", "Field"):
            name = a.get("name") or a.get("path") or a.get("query") or a.get("body") or a.get("header") or ""
            typ = a.get("type", "")
            req = " · required" if a.get("required") == "true" else ""
            out.append("")
            emit(f"**`{name}`**" + (f" ({typ}{req})" if typ or req else ""))
            out.append("")
            if not selfclose:
                push(tag, False)
        else:
            if not selfclose:
                push(tag, False)   # unwrap unknown / wrapper components
        if rest.strip() and not selfclose:
            handle(rest)

    def handle(raw: str) -> None:
        nonlocal fence, fence_tab, pending_tag, alert_depth, alert_head

        # ---- inside a code fence: copy verbatim (re-indented) ----
        if fence is not None:
            line = dedent(raw)
            emit(line, 1 if fence_tab else 0)
            fm_ = FENCE_RE.match(line)
            if fm_ and fm_.group(2)[0] == fence[0] and len(fm_.group(2)) >= len(fence) \
                    and not fm_.group(3).strip():
                fence, fence_tab = None, False
            return

        # ---- collecting a multi-line opening tag ----
        if pending_tag:
            pending_tag += "\n" + raw
            if not tag_closed(pending_tag):
                return
            raw, pending_tag = pending_tag, ""

        line = dedent(raw)
        s = line.strip()

        if s.startswith("<") and re.match(r"^<[A-Z]", s) and not tag_closed(s):
            pending_tag = s
            return

        # <CodeTabs tabs={[{ label: "curl", code: "..." }, ...]} /> (OpenCode)
        if re.match(r"^<CodeTabs\b", s):
            items = CODETAB_ITEM_RE.findall(s)
            for label, code, lang in items:
                out.append("")
                emit(f"=== {q(js_unescape(label))}")
                out.append("")
                emit(f"```{lang or guess_lang(js_unescape(code))}", 1)
                for cl in js_unescape(code).split("\n"):
                    emit(cl, 1)
                emit("```", 1)
            out.append("")
            return

        # ---- code fence opens ----
        fm_ = FENCE_RE.match(line)
        if fm_:
            marker, info = fm_.group(2), fm_.group(3)
            info = re.sub(r"\s*theme=\{null\}", "", info)
            info = re.sub(
                r"(?<!=)\{([\d,\s-]+)\}",
                lambda m_: 'hl_lines="' + " ".join(x.strip() for x in m_.group(1).split(",") if x.strip()) + '"',
                info)
            parts = info.strip().split(None, 1)
            lang = parts[0] if parts else ""
            rest = parts[1] if len(parts) > 1 else ""
            # options our fence renderer knows stay; the rest (Mintlify's `wrap`,
            # `lines`, `expandable`, `icon="..."`, Codex's `snippet=setup reason="..."`)
            # would show up as a file name, or stop the fence being seen at all
            keep = re.findall(r'\b(?:title|hl_lines|linenums)=(?:"[^"]*"|\S+)', rest)
            rest = re.sub(r'\b[\w-]+=(?:"[^"]*"|\{[^}]*\}|\S+)', " ", rest)
            rest = re.sub(r"(?<!\S)(?:wrap|lines|expandable|focus)(?!\S)", " ", rest)
            label = " ".join(rest.split())
            if label and not label.startswith("{") and not any(k.startswith("title=") for k in keep):
                lbl = label.strip()
                cg = stack and stack[-1].codegroup
                if cg:
                    out.append("")
                    emit(f"=== {q(lbl)}")
                    out.append("")
                    fence_tab = True
                    info = " ".join([lang, *keep])
                else:
                    info = " ".join([lang, f'title="{lbl}"', *keep])
            else:
                info = " ".join([lang, *keep])
            fence = marker
            emit(f"{fm_.group(1)}{marker}{info}", 1 if fence_tab else 0)
            return

        # ---- MDX import/export & liquid ----
        if not stack and IMPORT_RE.match(s):
            return
        if LIQUID_LINE_RE.match(s):
            return

        # ---- GitHub alerts (keep their indentation: they may sit inside a tab) ----
        ind = " " * (len(line) - len(line.lstrip(" ")))
        if alert_depth is not False:
            if s.startswith(">") and line.startswith(alert_depth):
                inner = re.sub(r"^>\s?", "", s)
                if alert_head is not None:
                    tm = re.fullmatch(r"\*\*([^*]{1,80})\*\*", inner.strip())
                    if tm:
                        out[alert_head] = out[alert_head] + ' "' + tm.group(1).replace('"', "'") + '"'
                        alert_head = None
                        return
                    if inner.strip():
                        alert_head = None
                emit(alert_depth + "    " + inner)
                return
            alert_depth = False
        ga = GH_ALERT_RE.match(s)
        if ga:
            kind = ADMON.get(ga.group(1).lower(), "note")
            out.append("")
            emit(f"{ind}!!! {kind}")
            alert_head = None if ga.group(2) else len(out) - 1
            out.append("")
            if ga.group(2):
                emit(ind + "    " + ga.group(2))
            alert_depth = ind
            return

        # ---- ::: directives (Starlight / Docusaurus) ----
        if s == ":::" or s == "::::":
            pop(":::")
            out.append("")
            return
        dm = DIRECTIVE_OPEN_RE.match(s)
        if dm and dm.group(1).lower() in ADMON:
            kind = ADMON[dm.group(1).lower()]
            t = dm.group(2) or dm.group(3) or ""
            out.append("")
            emit(f"!!! {kind}" + (f" {q(t)}" if t else ""))
            out.append("")
            push(":::", True)
            return

        # ---- JSX components ----
        if s.startswith("<"):
            full = INLINE_FULL_RE.match(s)
            if full and full.group(1).split(".")[-1] in (ADMON_TAGS | TAB_TAGS | {"Accordion", "Step", "Card"}):
                open_component(full.group(1), attrs(full.group(2)), "", False)
                handle(full.group(3))
                pop(full.group(1))
                return
            cm = CLOSE_RE.match(s)
            if cm:
                was_step = any(f.tag == cm.group(1) for f in stack) and cm.group(1).split(".")[-1] == "Step"
                pop(cm.group(1))
                out.append("")
                if was_step:
                    emit("</div>")
                    out.append("")
                if cm.group(2):
                    handle(cm.group(2))
                return
            om = OPEN_RE.match(s)
            if om:
                tag, a, selfclose, rest = om.group(1), om.group(2), om.group(3) == "/", om.group(4)
                # an opening tag whose closing tag sits at the end of the line
                if rest.rstrip().endswith(f"</{tag}>"):
                    inner = rest.rstrip()[: -len(f"</{tag}>")]
                    open_component(tag, attrs(a), "", False)
                    if inner.strip():
                        handle(inner)
                    pop(tag)
                    return
                open_component(tag, attrs(a), rest, selfclose)
                return

        # a line that is only a link to a video file: the original page plays
        # the video there (the Markdown twin keeps just the link), so we play
        # it too and keep the link under it
        vm_ = VIDEO_LINK_LINE_RE.match(s)
        if vm_:
            url = html_escape(vm_.group(2)).replace('"', "&quot;")
            out.append("")
            emit(f'<video class="hd-video" controls preload="metadata" playsinline src="{url}"></video>')
            emit(f'<p class="hd-video-link"><a href="{url}">{html_escape(vm_.group(1))}</a></p>')
            out.append("")
            return

        # release notes that mark versions with a bold line ("**2.1.3**")
        # get real headings, so the TOC and search index stay per-version
        vm = VERSION_LINE_RE.match(s)
        if vm and not stack:
            emit(f"## {vm.group(1)}")
            return

        emit(line)

    for raw in lines:
        handle(raw)

    body = "\n".join(out)
    body = re.sub(r"\n{3,}", "\n\n", body).strip("\n") + "\n"

    # make sure the page has an H1
    if title and not re.search(r"^# \S", body, re.M):
        body = f"# {title}\n\n" + body
    return fm + body
