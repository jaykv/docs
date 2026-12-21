#!/usr/bin/env python3
"""Fetch every harness listed in sources.yaml into mirror/<slug>/.

The mirror is byte-for-byte what upstream serves: Markdown files from the
upstream repo (type: git) or the Markdown twins listed in an llms.txt
(type: llms). Nothing in mirror/ is edited; scripts/build.py makes the
render-ready copy.

A source that fails (network, upstream moved, 0 pages) keeps its previous
mirror, so one broken upstream never empties the site.

Caching: the previous run's _manifest.json (committed) says where each page
was found and its sha256; .sync-cache/validators.json (kept between runs by
actions/cache, never committed, so it can't cause commits) holds the ETag /
Last-Modified each server last sent.
  * llms pages: each page is asked for at the URL that worked last time, with
    If-None-Match / If-Modified-Since when we have them; a 304 reuses the bytes
    already in mirror/. A page is never probed again for its Markdown twin
    once one is known.
  * git sources: `git ls-remote` first; an unchanged commit keeps the mirror
    as it is, with no clone.
  * html_fill / html_images pages (see below) are the exception: their data
    is not in the Markdown, so their rendered HTML is read every time.
SYNC_NO_CACHE=1 ignores all of this and fetches everything.

Usage:
    python scripts/sync.py              # all enabled sources
    python scripts/sync.py pi codex     # only these slugs
"""
from __future__ import annotations

import concurrent.futures as cf
import datetime as dt
import hashlib
import json
import os
import posixpath
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from urllib.parse import urldefrag, urljoin, urlparse

import requests
import yaml

ROOT = Path(__file__).resolve().parent.parent
MIRROR = ROOT / "mirror"
SOURCES = ROOT / "sources.yaml"

DOC_EXT = {".md", ".mdx", ".markdown"}
ASSET_EXT = {".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp", ".avif"}
UA = "agent-docs-mirror/1.0 (+https://github.com/)"
WORKERS = int(os.environ.get("SYNC_WORKERS", "8"))
MAX_PAGES = int(os.environ.get("SYNC_MAX_PAGES", "2000"))
NO_CACHE = os.environ.get("SYNC_NO_CACHE", "") not in ("", "0", "false")
CACHE_DIR = Path(os.environ.get("SYNC_CACHE_DIR", ROOT / ".sync-cache"))
VALIDATORS_FILE = CACHE_DIR / "validators.json"


def load_validators() -> dict:
    if NO_CACHE or not VALIDATORS_FILE.exists():
        return {}
    try:
        return json.loads(VALIDATORS_FILE.read_text())
    except ValueError:
        return {}


VALIDATORS: dict[str, dict] = load_validators()   # source URL -> etag / last_modified / sha256
NEW_VALIDATORS: dict[str, dict] = {}

session = requests.Session()
session.headers["User-Agent"] = UA


def log(msg: str) -> None:
    print(msg, flush=True)


def now_iso() -> str:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


# --------------------------------------------------------------------------
# llms.txt sources
# --------------------------------------------------------------------------

LINK_RE = re.compile(r"\[([^\]]+)\]\((https?://[^)\s]+)\)")
HEAD_RE = re.compile(r"^(#{2,6})\s+(.*\S)\s*$")


def parse_llms(text: str, base: str) -> list[dict]:
    """Return links from an llms.txt in order, with the section they sit under."""
    pages, seen = [], set()
    stack: list[tuple[int, str]] = []
    for line in text.splitlines():
        h = HEAD_RE.match(line)
        if h:
            level = len(h.group(1))
            while stack and stack[-1][0] >= level:
                stack.pop()
            stack.append((level, h.group(2)))
            continue
        for title, url in LINK_RE.findall(line):
            url = urldefrag(urljoin(base, url))[0]
            if url in seen:
                continue
            seen.add(url)
            pages.append({
                "title": title.strip(),
                "url": url,
                "section": [s for _, s in stack],
            })
    return pages


def listing_to_llms(page: str, base: str) -> str:
    """An HTML index page as llms.txt text: its headings and links, in order."""
    from bs4 import BeautifulSoup
    soup = BeautifulSoup(page, "html.parser")
    root = soup.select_one("main") or soup.body or soup
    lines = []
    for el in root.find_all(["h1", "h2", "h3", "a"]):
        if el.name == "a":
            href = el.get("href")
            head = el.find(["h2", "h3", "h4", "strong"])
            # a card's heading, else its first line (not the blurb under it)
            title = head.get_text(" ", strip=True) if head else next(el.stripped_strings, "")
            if href and title and not href.startswith("#"):
                lines.append(f"- [{title[:120]}]({urljoin(base, href)})")
        elif not el.find_parent("a"):
            lines.append("#" * int(el.name[1]) + " " + el.get_text(" ", strip=True))
    return "\n".join(lines)


def url_to_path(url: str, strip: str) -> str:
    u = url.split("?", 1)[0]
    if strip and u.startswith(strip):
        u = u[len(strip):]
    else:
        u = urlparse(u).path.lstrip("/")
    u = u.strip("/")
    for ext in (".md", ".mdx", ".html"):
        if u.endswith(ext):
            u = u[: -len(ext)]
            break
    if not u:
        u = "index"
    u = re.sub(r"[^A-Za-z0-9._/\-]", "-", u)
    return u + ".md"


def is_root(url: str, prefix: str) -> bool:
    """`url` is the page at `prefix` itself: https://fx.sh/docs or its
    Markdown twin https://fx.sh/docs.md, for the prefix https://fx.sh/docs/."""
    u = re.sub(r"\.(md|mdx)$", "", url.split("?", 1)[0])
    return u + "/" == prefix


def md_candidates(url: str) -> list[str]:
    base = url.split("?", 1)[0]
    if base.endswith((".md", ".mdx", ".txt")):
        return [url]
    b = base.rstrip("/")
    cands = [b + ".md", b + "/index.md", b + ".mdx"]
    return list(dict.fromkeys(cands))


def looks_like_markdown(resp: requests.Response) -> bool:
    if resp.status_code != 200 or not resp.content:
        return False
    ctype = resp.headers.get("content-type", "")
    head = resp.content[:300].lstrip().lower()
    if head.startswith((b"<!doctype", b"<html")):
        return False
    return any(t in ctype for t in ("markdown", "text/plain", "octet-stream")) or not ctype


def get(url: str, tries: int = 3, headers: dict | None = None) -> requests.Response | None:
    for i in range(tries):
        try:
            r = session.get(url, timeout=30, headers=headers)
            if r.status_code in (429, 502, 503, 504):
                time.sleep(2 * (i + 1))
                continue
            return r
        except requests.RequestException:
            time.sleep(2 * (i + 1))
    return None


# bump when html_to_markdown changes: pages converted by an older version are
# fetched again in full (no 304 shortcut) so they pick up the new conversion
CONVERTER = 7


def html_to_markdown(html: str, url: str) -> str:
    from bs4 import BeautifulSoup
    from markdownify import markdownify

    soup = BeautifulSoup(html, "lxml")
    node = (
        soup.select_one("article")
        or soup.select_one("main")
        or soup.select_one("[role=main]")
        or soup.body
        or soup
    )
    for bad in node.select(
        "script, style, nav, footer, header, aside, button, svg, "
        ".theme-doc-toc-mobile, .pagination-nav, .theme-doc-footer, .hash-link, "
        "[aria-label*=readcrumb], .breadcrumbs, [class*=breadcrumb], "
        # decorative: mock UIs, icons, hidden duplicates
        "[aria-hidden=true], [role=presentation], [hidden], img[src*='/icons/'], img[src*='/icon/']"
    ):
        bad.decompose()
    for h in node.select("h1 a[href^='#'], h2 a[href^='#'], h3 a[href^='#'], h4 a[href^='#']"):
        h.unwrap()
    # card links that wrap a heading and text ("[### GPT-6.2 ...](url)" in
    # Markdown): link the heading, keep the rest as plain text after it
    for a in node.select("a[href]"):
        if not a.find(["h1", "h2", "h3", "h4", "h5", "h6", "p", "div", "ul"]):
            continue
        href = a["href"]
        target = a.find(["h1", "h2", "h3", "h4", "h5", "h6"]) or a.find(["p", "div"])
        inner = soup.new_tag("a", href=href)
        for child in list(target.children):
            inner.append(child.extract())
        target.append(inner)
        a.unwrap()
    # callouts -> GitHub alerts ("> [!NOTE]"): mark start and end, quote every
    # line of what markdownify makes of the content afterwards
    # Fumadocs' box carries no role or callout class, only a style that sets
    # --callout-color; its colour bar and icon do carry that variable in their
    # classes ("bg-(--callout-color)/50"), so those never count as the box
    def own_callout_class(el):
        return any(("callout" in k or "admonition" in k) and "--callout" not in k
                   for k in (x.lower() for x in el.get("class") or []))
    boxes = node.select("[role=note], [style*='--callout-color'], [class*=callout], "
                        "[class*=admonition], [class*=Callout]")
    for c in boxes:
        if c.find_parent(attrs={"data-hd-callout": True}):
            continue
        if c.get("role") != "note" and "--callout-color" not in (c.get("style") or "") \
                and not own_callout_class(c):
            continue
        cls = " ".join(c.get("class") or []).lower() + " " + (c.get("data-type") or "").lower() \
            + " " + re.sub(r"--callout-color", "", (c.get("style") or "").lower())
        kind = next((k for k in ("warning", "danger", "error", "tip", "success", "info", "note")
                     if k in cls), "note")
        if kind == "note" and c.select_one("svg.lucide-circle-check, svg.lucide-check, [class*=success]"):
            kind = "tip"
        kind = {"danger": "caution", "error": "caution", "success": "tip", "info": "note"}.get(kind, kind)
        c["data-hd-callout"] = "1"
        start = soup.new_tag("p")
        start.string = f"HDCALLOUTSTART{kind.upper()}"
        end = soup.new_tag("p")
        end.string = "HDCALLOUTEND"
        c.insert(0, start)
        c.append(end)
    # "Previous Page / Next Page" cards at the end of the article
    for a in node.select("a[href]"):
        t = a.get_text(" ", strip=True)
        if re.match(r"^(Previous|Next)( Page)?\b", t) and len(t) < 120:
            a.decompose()
    for pre in node.select("pre"):
        code = pre.find("code")
        lang = ""
        for cls in (code.get("class", []) if code else []) + pre.get("class", []):
            if cls.startswith("language-"):
                lang = cls[len("language-"):]
        pre["data-lang"] = lang
    md = markdownify(
        str(node),
        heading_style="ATX",
        bullets="-",
        code_language_callback=lambda el: el.get("data-lang") or None,
    )
    def quote(m):
        body = re.sub(r"^[ \t]*(\*\*|__)\s*(\*\*|__)[ \t]*$", "", m.group(2), flags=re.M)   # empty <strong>
        body = re.sub(r"\n\s*\n(\s*\n)+", "\n\n", body).strip()
        # a short first line on its own is the callout's title (Fumadocs, Mintlify)
        first, sep, rest = body.partition("\n\n")
        if sep and rest.strip() and len(first) <= 60 and "\n" not in first \
                and not first.startswith(("**", "#", "-", "*", "`", ">", "[", "!")) \
                and not first.rstrip().endswith((".", ":", "!", "?")):
            body = f"**{first.strip()}**\n\n{rest}"
        return f"> [!{m.group(1)}]\n>\n" + "\n".join(("> " + ln) if ln.strip() else ">" for ln in body.split("\n")) + "\n"
    md = re.sub(r"HDCALLOUTSTART([A-Z]+)\s*\n(.*?)\n\s*HDCALLOUTEND", quote, md, flags=re.S)
    md = md.replace("HDCALLOUTEND", "")
    # the footer pager ("Previous Page / [Title](url) / Next Page / [Title](url)")
    tail = re.search(r"(?:\n[ \t]*(?:(?:Previous|Next)(?: Page)?|\[[^\]\n]+\]\([^)\n]+\))[ \t]*\n?)+\s*\Z", md)
    if tail and re.search(r"^[ \t]*(Previous|Next)( Page)?[ \t]*$", tail.group(0), re.M):
        md = md[:tail.start()] + "\n"
    md = re.sub(r"\n{3,}", "\n\n", md).strip() + "\n"
    return f"<!-- converted from HTML: {url} -->\n\n{md}"


def validators(r: requests.Response) -> dict:
    out = {}
    if r.headers.get("etag"):
        out["etag"] = r.headers["etag"]
    if r.headers.get("last-modified"):
        out["last_modified"] = r.headers["last-modified"]
    return out


def fetch_page(page: dict) -> dict:
    url = page["url"]
    prev = page.get("prev")   # this page's entry in the last manifest, if any
    old = page.get("old_file")
    if prev and prev.get("source") and not NO_CACHE:
        # ask where it worked last time, conditionally when we can
        hdrs = {}
        known = VALIDATORS.get(prev["source"], {})
        stale_conversion = prev.get("converted_from_html") and prev.get("converter") != CONVERTER
        if old is not None and old.exists() and known.get("sha256") == prev.get("sha256") \
                and not stale_conversion:
            if known.get("etag"):
                hdrs["If-None-Match"] = known["etag"]
            if known.get("last_modified"):
                hdrs["If-Modified-Since"] = known["last_modified"]
        r = get(prev["source"], headers=hdrs or None)
        if r is not None and r.status_code == 304 and hdrs:
            return {**page, "data": old.read_bytes(), "fetched": prev["source"],
                    "html": prev.get("converted_from_html", False), "cache": "hit",
                    "validators": {k: known[k] for k in ("etag", "last_modified") if known.get(k)}}
        if r is not None and r.status_code == 200 and r.content:
            if not prev.get("converted_from_html") and looks_like_markdown(r):
                return {**page, "data": r.content, "fetched": prev["source"], "html": False,
                        "cache": "miss", "validators": validators(r)}
            if prev.get("converted_from_html") and not looks_like_markdown(r):
                md = html_to_markdown(r.text, prev["source"])
                return {**page, "data": md.encode(), "fetched": prev["source"], "html": True,
                        "cache": "miss", "validators": validators(r)}
        # moved or changed kind: look for it from scratch below
    for cand in md_candidates(url):
        r = get(cand)
        if r is not None and looks_like_markdown(r):
            return {**page, "data": r.content, "fetched": cand, "html": False,
                    "cache": "new", "validators": validators(r)}
    r = get(url)
    if r is not None and r.status_code == 200 and r.text.strip():
        if looks_like_markdown(r):
            return {**page, "data": r.content, "fetched": url, "html": False,
                    "cache": "new", "validators": validators(r)}
        md = html_to_markdown(r.text, url)
        return {**page, "data": md.encode(), "fetched": url, "html": True,
                "cache": "new", "validators": validators(r)}
    return {**page, "data": None, "fetched": None, "html": False}


# --------------------------------------------------------------------------
# html_fill: some sites' Markdown twins leave a component's data out, e.g.
# Codex's `<ConfigTable options={globalFlagOptions} />` (the CLI flag tables).
# For pages that use one of the listed components we read the rendered page,
# take the tables matching `html_fill_selector` in order, and store them as
# Markdown in mirror/<slug>/_fills.json; the site build puts table i in place
# of the i-th component. The Markdown file itself stays byte-for-byte.
# --------------------------------------------------------------------------

def component_re(names: list[str]) -> re.Pattern:
    alt = "|".join(re.escape(n) for n in names)
    return re.compile(rf"<(?:{alt})\b[^<]*?/>", re.S)


def cell_md(cell) -> str:
    from markdownify import markdownify

    for br in cell.select("br"):
        br.replace_with(" ")
    md = markdownify(str(cell), heading_style="ATX", bullets="-", strip=["th", "td"])
    md = re.sub(r"\s+", " ", md).strip()
    # pipes split cells, except inside `code` (the tables extension skips those)
    parts = re.split(r"(`+[^`]*`+)", md)
    return "".join(x if i % 2 else x.replace("|", "\\|") for i, x in enumerate(parts))


def html_tables(url: str, selector: str) -> list[str] | None:
    """Tables matching `selector` on the rendered page, as pipe tables.
    None when the page can't be read."""
    r = get(url)
    if r is None or r.status_code != 200:
        return None
    return tables_from_html(r.text, selector, url)


def tables_from_html(text: str, selector: str, base: str = "") -> list[str]:
    from bs4 import BeautifulSoup

    soup = BeautifulSoup(text, "lxml")
    out = []
    for t in soup.select(selector):
        for a in t.select("a[href]"):   # absolute, so the site build can map them
            a["href"] = urljoin(base, a["href"]) if base else a["href"]
        rows = []
        for tr in t.select("tr"):
            cells = [cell_md(c) for c in tr.find_all(["th", "td"], recursive=False)]
            if cells:
                rows.append(cells)
        if not rows:
            continue
        width = max(len(r_) for r_ in rows)
        rows = [r_ + [""] * (width - len(r_)) for r_ in rows]
        lines = ["| " + " | ".join(rows[0]) + " |", "|" + "---|" * width]
        lines += ["| " + " | ".join(r_) + " |" for r_ in rows[1:]]
        out.append("\n".join(lines))
    return out


# html_images: components whose picture is a build-time import, e.g. Codex's
# `<CodexScreenshot alt="..." lightSrc={shot.src} darkSrc={shotDark.src} />`.
# The Markdown twin has no address for the picture, so we find the <img> with
# the same alt text on the rendered page and keep its address (one for the
# light theme, one for dark when the page has both) in _fills.json. media.py
# saves the pictures and the site build puts them in place of the component.
ALT_RE = re.compile(r"""\balt=(?:"([^"]*)"|'([^']*)'|\{\s*["']([^"']*)["']\s*\})""")


def norm_alt(t: str) -> str:
    return re.sub(r"\s+", " ", t or "").strip()


def image_alts(text: str, names: list[str]) -> list[str]:
    """alt text of each listed component on a page, in order ("" when it has none)."""
    out = []
    for m in component_re(names).finditer(text):
        a = ALT_RE.search(m.group(0))
        out.append(norm_alt(next((g for g in a.groups() if g is not None), "")) if a else "")
    return out


def dark_only(tag) -> bool | None:
    """True for a picture shown only in dark mode, False for light only, None
    when its classes (or those of two parents) don't say."""
    for el in [tag, tag.parent, getattr(tag.parent, "parent", None)]:
        cls = " ".join(el.get("class") or []) if el is not None and hasattr(el, "get") else ""
        if re.search(r"(^|\s)dark:hidden(\s|$)", cls):
            return False
        if re.search(r"(^|\s)hidden(\s|$)", cls) and re.search(r"(^|\s)dark:(block|inline|flex|inline-block|grid)(\s|$)", cls):
            return True
    return None


def images_from_html(text: str, alts: list[str], base: str = "") -> list[dict | None]:
    """For each alt text, the light (and dark) picture with that alt on the page."""
    from bs4 import BeautifulSoup

    soup = BeautifulSoup(text, "lxml")
    by_alt: dict[str, list] = {}
    for img in soup.find_all("img"):
        src = img.get("src") or ""
        if not src and img.get("srcset"):
            src = img["srcset"].split(",")[0].strip().split(" ")[0]
        if not src or src.startswith("data:"):
            continue
        by_alt.setdefault(norm_alt(img.get("alt")), []).append((urljoin(base, src) if base else src, dark_only(img)))
    out: list[dict | None] = []
    used: dict[str, int] = {}
    for alt in alts:
        cands = by_alt.get(alt) if alt else None
        if not cands:
            out.append(None)
            continue
        # the same alt can appear more than once on a page: take the pictures in turn
        seen = []
        for u, d in cands:
            if u not in [x for x, _ in seen]:
                seen.append((u, d))
        light = [u for u, d in seen if d is False] or [u for u, d in seen if d is None]
        dark = [u for u, d in seen if d is True] or [u for u, d in seen if d is None][1:]
        k = used.get(alt, 0)
        used[alt] = k + 1
        pair = {"alt": alt, "light": light[min(k, len(light) - 1)] if light else seen[0][0]}
        if dark:
            pair["dark"] = dark[min(k, len(dark) - 1)]
        out.append(pair)
    return out


def html_fills(src: dict, files: list[dict], out: Path, old_fills: dict) -> dict:
    """The component's data lives in the page's scripts or build, not in its
    Markdown, so it can change while the Markdown doesn't: these pages' HTML is
    read on every sync. Only pages that use a listed component are fetched."""
    names = src.get("html_fill") or []
    img_names = src.get("html_images") or []
    if not names and not img_names:
        return {}
    pat = component_re(names) if names else None
    sel = src.get("html_fill_selector", "table")
    todo = []
    for f in files:
        text = (out / f["path"]).read_text(encoding="utf-8", errors="replace")
        n = len(pat.findall(text)) if pat else 0
        alts = image_alts(text, img_names) if img_names else []
        if n or alts:
            todo.append((f, n, alts))

    def page_url(f: dict) -> str:
        return re.sub(r"\.md(?=$|\?)", "", f["url"])

    def work(item):
        f, n, alts = item
        r = get(page_url(f))
        if r is None or r.status_code != 200:
            return f, n, alts, None, None
        tables = tables_from_html(r.text, sel, page_url(f)) if n else []
        images = images_from_html(r.text, alts, page_url(f)) if alts else []
        return f, n, alts, tables, images

    fills = {}
    with cf.ThreadPoolExecutor(WORKERS) as pool:
        for f, n, alts, tables, images in pool.map(work, todo):
            old = old_fills.get(f["path"], {})
            entry = {}
            if n:
                if tables is not None and len(tables) == n:
                    entry["tables"] = tables
                else:
                    got = "unreadable" if tables is None else f"{len(tables)} rendered table(s)"
                    if len(old.get("tables", [])) == n:
                        entry["tables"] = old["tables"]
                        log(f"   ! {f['path']}: {n} component(s), {got}; keeping the previous tables")
                    else:
                        log(f"   ! {f['path']}: {n} component(s), {got}; not filled")
            if alts:
                prev = {(x or {}).get("alt"): x for x in old.get("images", []) if x}
                pics = []
                for alt, pic in zip(alts, images if images is not None else [None] * len(alts)):
                    if pic is None and prev.get(alt):
                        pic = prev[alt]   # page unreadable now: keep what we found before
                    pics.append(pic)
                missing = sum(1 for x in pics if x is None)
                if missing:
                    log(f"   ! {f['path']}: {missing} of {len(alts)} picture(s) not found on the rendered page")
                if any(pics):
                    entry["images"] = pics
            if entry:
                fills[f["path"]] = entry
    if todo:
        log(f"   html_fill: {len(fills)}/{len(todo)} page(s) filled")
    return fills


# --------------------------------------------------------------------------
# html_anchors: Markdown twins keep a heading's text but not the id the site
# gives it (Mintlify's custom heading ids and the `<span id>` aliases it puts
# before a heading), so links like `permission-modes#eliminate-prompts-with-auto-mode`
# would land at the top of the page. For each page we read the rendered HTML
# once per change of its Markdown and store, per heading, the ids that point
# at it in mirror/<slug>/_anchors.json; the site build adds them to our headings.
# --------------------------------------------------------------------------

def heading_anchors(text: str) -> list[list]:
    from bs4 import BeautifulSoup

    soup = BeautifulSoup(text, "lxml")
    root = soup.find("main") or soup.find("article") or soup
    out = []
    for h in root.find_all(re.compile(r"^h[1-6]$")):
        ids = [h["id"]] if h.get("id") else []
        sib = h.previous_sibling
        while sib is not None and (getattr(sib, "name", None) in ("span", "a", "div") or not str(sib).strip()):
            if getattr(sib, "name", None):
                if sib.get_text(strip=True) or not sib.get("id"):
                    break
                ids.append(sib["id"])
            sib = sib.previous_sibling
        for a in h.find_all(id=True):          # an anchor inside the heading
            ids.append(a["id"])
        title = h.get_text(" ", strip=True)
        ids = [i for i in ids if not re.match(r"^(_?R_|:r|page-title$)", i)]   # React/layout ids
        if ids and title:
            out.append([title, sorted(set(ids))])
    return out


def html_anchors(src: dict, files: list[dict], old: dict) -> dict:
    if not src.get("html_anchors"):
        return {}
    todo, result = [], {}
    for f in files:
        prev = old.get(f["path"])
        if prev and prev.get("sha256") == f["sha256"]:
            result[f["path"]] = prev
        else:
            todo.append(f)

    def work(f):
        r = get(re.sub(r"\.md(?=$|\?)", "", f.get("source") or f["url"]))
        return f, (heading_anchors(r.text) if r is not None and r.status_code == 200 else None)

    with cf.ThreadPoolExecutor(WORKERS) as pool:
        for f, anchors in pool.map(work, todo):
            if anchors is not None:
                result[f["path"]] = {"sha256": f["sha256"], "anchors": anchors}
            elif f["path"] in old:
                result[f["path"]] = old[f["path"]]
    if todo:
        log(f"   html_anchors: {len(todo)} page(s) read, {len(result)} known")
    return result


def nav_extras(dest: Path, listed: set[str]) -> list[dict]:
    """Pages the official sidebar links to that llms.txt leaves out."""
    navp = dest / "_nav.json"
    if not navp.exists():
        return []
    try:
        nav = json.loads(navp.read_text())
    except ValueError:
        return []
    out, seen = [], set(listed)

    def walk(items, trail):
        for it in items:
            href = it.get("href")
            if href:
                key = norm(href)
                if key not in seen:
                    seen.add(key)
                    out.append({"title": it.get("title") or "", "url": href.split("#", 1)[0],
                                "section": trail})
            if it.get("children"):
                walk(it["children"], trail + [it.get("title") or ""])

    for tab in nav.get("tabs", []):
        walk(tab.get("items", []), [tab.get("title") or ""])
    return out


def norm(u: str) -> str:
    u = u.split("#", 1)[0].split("?", 1)[0]
    u = re.sub(r"\.(md|mdx|html?)$", "", u)
    return u.rstrip("/")


def sync_llms(slug: str, src: dict, out: Path, dest: Path, prev: dict) -> dict:
    r = get(src["index"])
    if r is None or r.status_code != 200:
        raise RuntimeError(f"cannot read {src['index']}")
    (out / "_llms.txt").write_bytes(r.content)
    pages = parse_llms(r.text, src["index"])
    inc = src.get("include") or []
    exc = [re.compile(p) for p in src.get("exclude") or []]

    def wanted(url: str) -> bool:
        return ((not inc or any(url.startswith(i) or is_root(url, i) for i in inc))
                and not any(e.search(url) for e in exc))

    pages = [p for p in pages if wanted(p["url"])]
    if not pages:
        raise RuntimeError("llms.txt listed no matching pages")
    # pages in the official sidebar that llms.txt doesn't list
    extras = [p for p in nav_extras(dest, {norm(p["url"]) for p in pages}) if wanted(p["url"])]
    if extras:
        log(f"   + {len(extras)} page(s) from the official sidebar not in llms.txt")
    pages = (pages + extras)[:MAX_PAGES]
    # extra collections next to the docs (courses, use cases, guides): each
    # becomes a tab of its own, its pages under `prefix/`
    have = {norm(p["url"]) for p in pages}
    for ex in src.get("extra_indexes") or []:
        er = get(ex["index"])
        text = er.text if er is not None and er.status_code == 200 else None
        if text is None and ex.get("listing"):
            # no llms.txt for the collection: read the links off its HTML listing page
            lr = get(ex["listing"])
            if lr is not None and lr.status_code == 200:
                text = listing_to_llms(lr.text, ex["listing"])
                log(f"   ~ extra index {ex['index']} unreadable; using the links on {ex['listing']}")
        if text is None:
            log(f"   ! extra index {ex['index']} unreadable; skipped")
            continue
        ex_inc = ex.get("include") or []
        ex_exc = [re.compile(x) for x in ex.get("exclude") or []]
        n = 0
        for ep in parse_llms(text, ex["index"]):
            u = ep["url"]
            if (ex_inc and not any(u.startswith(i) for i in ex_inc)) or any(e.search(u) for e in ex_exc) \
                    or norm(u) in have:
                continue
            have.add(norm(u))
            ep["extra"] = {"tab": ex["tab"], "prefix": ex["prefix"].strip("/"), "strip": ex.get("strip", "")}
            pages.append(ep)
            n += 1
        log(f"   + {n} page(s) for the {ex['tab']!r} tab from {ex['index']}")
    prev_by_url = {f["url"]: f for f in prev.get("files", [])} if prev.get("type") == "llms" else {}

    strip = src.get("strip", "")
    used: dict[str, str] = {}
    for p in pages:
        if p.get("extra"):
            x = p["extra"]
            path = x["prefix"] + "/" + url_to_path(p["url"], x["strip"])
        elif strip and is_root(p["url"], strip):
            path = "index.md"
        else:
            path = url_to_path(p["url"], strip)
        if path in used and used[path] != p["url"]:
            stem = path[:-3]
            path = f"{stem}--{hashlib.md5(p['url'].encode()).hexdigest()[:6]}.md"
        used[path] = p["url"]
        p["path"] = path
        old = prev_by_url.get(p["url"])
        if old:
            p["prev"] = old
            p["old_file"] = dest / old["path"]

    files, failed = [], []
    counts = {"hit": 0, "miss": 0, "new": 0}
    with cf.ThreadPoolExecutor(WORKERS) as pool:
        for res in pool.map(fetch_page, pages):
            if res["data"] is None:
                failed.append(res["url"])
                continue
            counts[res["cache"]] += 1
            target = out / res["path"]
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(res["data"])
            files.append({
                "path": res["path"],
                "title": res["title"],
                "url": res["url"],
                "section": res["section"],
                "source": res["fetched"],
                "converted_from_html": res["html"],
                **({"converter": CONVERTER} if res["html"] else {}),
                **({"tab": res["extra"]["tab"]} if res.get("extra") else {}),
                "sha256": sha256(res["data"]),
            })
            if res["validators"]:
                NEW_VALIDATORS[res["fetched"]] = {**res["validators"], "sha256": sha256(res["data"])}
    if not files:
        raise RuntimeError("no page could be downloaded")
    for u in failed:
        log(f"   ! could not fetch {u}")
    log(f"   cache: {counts['hit']} unchanged (304), {counts['miss']} re-read, {counts['new']} looked up")
    result = {"files": files, "failed": failed}
    old_fills = {}
    if (dest / "_fills.json").exists():
        try:
            old_fills = json.loads((dest / "_fills.json").read_text())
        except ValueError:
            pass
    fills = html_fills(src, files, out, old_fills)
    if fills:
        (out / "_fills.json").write_text(json.dumps(fills, indent=1, sort_keys=True) + "\n")
    old_anchors = {}
    if (dest / "_anchors.json").exists():
        try:
            old_anchors = json.loads((dest / "_anchors.json").read_text())
        except ValueError:
            pass
    anchors = html_anchors(src, files, old_anchors)
    if anchors:
        (out / "_anchors.json").write_text(json.dumps(anchors, indent=0, sort_keys=True) + "\n")
    return result


# --------------------------------------------------------------------------
# git sources
# --------------------------------------------------------------------------

def run(cmd: list[str], cwd: Path | None = None) -> str:
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if p.returncode != 0:
        raise RuntimeError(f"{' '.join(cmd[:3])}: {p.stderr.strip()[-300:]}")
    return p.stdout.strip()


def remote_commit(url: str, ref: str) -> str | None:
    try:
        out = run(["git", "ls-remote", url, f"refs/heads/{ref}", f"refs/tags/{ref}", ref])
    except RuntimeError:
        return None
    line = out.splitlines()[0] if out else ""
    return line.split()[0] if line else None


def git_url(src: dict) -> str:
    return f"{os.environ.get('SYNC_GIT_BASE', 'https://github.com')}/{src['repo']}.git"


def sync_git(slug: str, src: dict, out: Path, dest: Path, prev: dict) -> dict:
    repo, ref, path = src["repo"], src.get("ref", "main"), src["path"].strip("/")
    url = git_url(src)
    mirror_dest = dest
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp) / "repo"
        run(["git", "clone", "--quiet", "--depth", "1", "--filter=blob:none",
             "--sparse", "--branch", ref, url, str(t)])
        inc_dir = (src.get("includes") or "").strip("/")
        data_dir = (src.get("data") or "").strip("/")
        run(["git", "sparse-checkout", "set", "--no-cone", f"/{path}/",
             *[f"/{d}/" for d in (inc_dir, data_dir) if d]], cwd=t)
        commit = run(["git", "rev-parse", "HEAD"], cwd=t)
        root = t / path
        if not root.is_dir():
            raise RuntimeError(f"{path} not found in {repo}@{ref}")
        # mdBook books: files outside the docs folder that pages pull in with
        # {{#include}}, and the asset manifest naming the figures git leaves out
        book_includes = mdbook_include_paths(root, path)
        manifest_path = (src.get("assets_manifest") or "").strip("/")
        extra = sorted(book_includes) + ([manifest_path] if manifest_path else [])
        if extra:
            run(["git", "sparse-checkout", "add", *[f"/{p}" for p in extra]], cwd=t)
        summary = (src.get("summary") or "").strip("/")
        subdirs = [d.strip("/") for d in src.get("subdirs") or []]
        exc = [re.compile(x) for x in src.get("exclude") or []]
        files = []
        for f in sorted(root.rglob("*")):
            if not f.is_file():
                continue
            ext = f.suffix.lower()
            if ext not in DOC_EXT and ext not in ASSET_EXT:
                continue
            rel = f.relative_to(root).as_posix()
            if ext in DOC_EXT:   # images are kept from any folder; docs link into them
                if subdirs and "/" in rel and rel.split("/", 1)[0] not in subdirs:
                    continue
                if any(e.search(rel) for e in exc) or rel == summary:
                    continue
            dest = out / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, dest)
            if ext in DOC_EXT:
                data = f.read_bytes()
                files.append({
                    "path": rel,
                    "url": f"https://github.com/{repo}/blob/{commit}/{path}/{rel}",
                    "sha256": sha256(data),
                })
        # snippets the pages pull in with {% include x.md %} (Jekyll's _includes),
        # kept in _includes/ for the site build to put back in place
        includes = []
        if inc_dir and (t / inc_dir).is_dir():
            for f in sorted((t / inc_dir).iterdir()):
                if f.is_file() and f.suffix.lower() in (".md", ".markdown"):
                    (out / "_includes").mkdir(parents=True, exist_ok=True)
                    shutil.copy2(f, out / "_includes" / f.name)
                    includes.append({"path": f"_includes/{f.name}", "sha256": sha256(f.read_bytes())})
        # data files a component renders (herdr's <ConfigReference /> reads a
        # JSON file outside the docs folder), kept in _data/
        if data_dir and (t / data_dir).is_dir():
            for f in sorted((t / data_dir).iterdir()):
                if f.is_file() and f.suffix.lower() in (".json", ".yml", ".yaml"):
                    (out / "_data").mkdir(parents=True, exist_ok=True)
                    shutil.copy2(f, out / "_data" / f.name)
                    includes.append({"path": f"_data/{f.name}", "sha256": sha256(f.read_bytes())})
        # mdBook's {{#include path}}: the file, kept at its repo path under
        # _includes/ for the site build to put back in place
        for p in sorted(book_includes):
            f = t / p
            if f.is_file():
                (out / "_includes" / p).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(f, out / "_includes" / p)
                includes.append({"path": f"_includes/{p}", "sha256": sha256(f.read_bytes())})
            else:
                log(f"   ! {{{{#include}}}} target {p} not in {repo}")
        # the book's sidebar is its SUMMARY.md: read it here, no browser needed
        if summary and (root / summary).is_file():
            nav = summary_nav(slug, src, (root / summary).read_text(encoding="utf-8"))
            (out / "_nav.json").write_text(json.dumps(nav, indent=1) + "\n")
        failed = []
        if manifest_path and (t / manifest_path).is_file():
            failed = manifest_assets(src, (t / manifest_path).read_text(encoding="utf-8"),
                                     path, out, mirror_dest)
    if not files:
        raise RuntimeError("no Markdown files found")
    return {"files": files, "commit": commit, "failed": failed, "includes": includes}


INCLUDE_RE = re.compile(r"(?<!\\)\{\{#(?:include|rustdoc_include)\s+([^}\s:]+)(?::[^}\s]*)?\s*\}\}")


def mdbook_include_paths(root: Path, path: str) -> set[str]:
    """Repo paths of the files mdBook pages pull in with {{#include x}}
    (relative to the page's own folder). Only paths inside the repo."""
    found = set()
    for f in root.rglob("*"):
        if not f.is_file() or f.suffix.lower() not in DOC_EXT:
            continue
        text = f.read_text(encoding="utf-8", errors="replace")
        if "{{#" not in text:
            continue
        page_dir = posixpath.join(path, f.relative_to(root).parent.as_posix())
        for m in INCLUDE_RE.finditer(text):
            p = posixpath.normpath(posixpath.join(page_dir, m.group(1)))
            if not p.startswith("../") and p != ".." and not p.startswith("/"):
                found.add(p)
    return found


SUMMARY_LINK = re.compile(r"^(\s*)[-*]\s+\[([^\]]+)\]\(([^)]*)\)\s*$")
SUMMARY_PREFIX = re.compile(r"^\[([^\]]+)\]\(([^)]*)\)\s*$")


def summary_nav(slug: str, src: dict, text: str) -> dict:
    """mdBook's SUMMARY.md as a _nav.json tree (the format navscrape.mjs
    writes): `# Part` titles become groups, nested `- [x](y.md)` items their
    children, a prefix chapter (a link before the first list) a top-level link."""
    base = src["site_base"].rstrip("/") + "/"
    suffix = src.get("site_suffix", "/")

    def href(link: str) -> str | None:
        link = link.strip()
        if not link:
            return None          # a draft chapter: no page yet
        stem = re.sub(r"\.md$", "", link)
        if stem == "index" or stem.endswith("/index"):
            stem = stem[:-5]
            return base + stem
        return base + stem + suffix

    def item(title: str, link: str) -> dict:
        h = href(link)
        return {"title": title, **({"href": h} if h else {})}

    top: list[dict] = []
    group = None          # the current part
    stack: list[tuple[int, dict]] = []
    for line in text.splitlines():
        if not line.strip() or line.strip() == "---":
            continue
        h = re.match(r"^#{1,6}\s+(.+?)\s*$", line)
        if h:
            if h.group(1).strip().lower() == "summary" and not top and group is None:
                continue
            group = {"title": h.group(1).strip(), "children": []}
            top.append(group)
            stack = []
            continue
        m = SUMMARY_LINK.match(line)
        if m:
            indent = len(m.group(1).expandtabs(4))
            node = item(m.group(2).strip(), m.group(3))
            while stack and stack[-1][0] >= indent:
                stack.pop()
            if stack:
                stack[-1][1].setdefault("children", []).append(node)
            else:
                (group["children"] if group is not None else top).append(node)
            stack.append((indent, node))
            continue
        p = SUMMARY_PREFIX.match(line.strip())
        if p:     # prefix / suffix chapter, outside any list
            node = item(p.group(1).strip(), p.group(2))
            (group["children"] if group is not None else top).append(node)
    return {
        "slug": slug,
        "start": src.get("nav_start") or base,
        "from": "SUMMARY.md",
        "scraped": now_iso(),
        "tabs": [{"title": src.get("name", slug), "href": base, "items": top}],
    }


def manifest_assets(src: dict, manifest: str, path: str, out: Path, dest: Path) -> list[str]:
    """Figures a repo keeps out of git and lists in a manifest
    (`<sha256>\\t<size>\\t<repo path>`, Tern's tools/assets/manifest.tsv),
    downloaded from `assets_url` + sha256 and checked against it. Files the
    previous mirror already holds with the same hash are reused."""
    base = src["assets_url"].rstrip("/") + "/"
    todo = []
    for line in manifest.splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        parts = line.split("\t")
        if len(parts) != 3 or not parts[2].startswith(path + "/"):
            continue
        digest, size, p = parts[0].strip().lower(), int(parts[1]), parts[2].strip()
        rel = p[len(path) + 1:]
        if Path(rel).suffix.lower() not in ASSET_EXT or ".." in rel.split("/"):
            continue
        todo.append((digest, size, rel))

    def work(item):
        digest, size, rel = item
        target = out / rel
        old = dest / rel
        if old.is_file() and old.stat().st_size == size and sha256(old.read_bytes()) == digest:
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(old, target)
            return rel, "kept"
        r = get(base + digest)
        if r is None or r.status_code != 200 or sha256(r.content) != digest:
            if old.is_file():   # keep the last good copy
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(old, target)
            return rel, "failed"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(r.content)
        return rel, "new"

    counts = {"kept": 0, "new": 0, "failed": 0}
    failed = []
    with cf.ThreadPoolExecutor(WORKERS) as pool:
        for rel, how in pool.map(work, todo):
            counts[how] += 1
            if how == "failed":
                failed.append(rel)
    log(f"   assets from {base}: {counts['new']} new, {counts['kept']} unchanged, {counts['failed']} failed")
    for rel in failed[:10]:
        log(f"   ! could not fetch asset {rel}")
    return failed


# --------------------------------------------------------------------------

def content_hash(files: list[dict]) -> str:
    h = hashlib.sha256()
    for f in sorted(files, key=lambda x: x["path"]):
        h.update(f["path"].encode() + b"\0" + f["sha256"].encode() + b"\n")
    return h.hexdigest()


def sync_one(slug: str, src: dict) -> bool:
    log(f"-> {slug} ({src['type']})")
    dest = MIRROR / slug
    prev = {}
    if (dest / "_manifest.json").exists():
        try:
            prev = json.loads((dest / "_manifest.json").read_text())
        except ValueError:
            prev = {}
    if src["type"] == "git" and not NO_CACHE and prev.get("type") == "git" and prev.get("commit") \
            and prev.get("source") == f"https://github.com/{src.get('repo')}" \
            and prev.get("path") == src["path"].strip("/") \
            and prev.get("includes_path") == ((src.get("includes") or "").strip("/") or None) \
            and prev.get("data_path") == ((src.get("data") or "").strip("/") or None):
        head = remote_commit(git_url(src), src.get("ref", "main"))
        if head and head == prev["commit"]:
            log(f"   ok {slug}: unchanged at {head[:7]} (cached, no clone)")
            return True
    tmp = Path(tempfile.mkdtemp(prefix=f"{slug}-", dir=MIRROR))
    try:
        if src["type"] == "llms":
            result = sync_llms(slug, src, tmp, dest, prev)
        elif src["type"] == "git":
            result = sync_git(slug, src, tmp, dest, prev)
        else:
            raise RuntimeError(f"unknown type {src['type']}")
    except Exception as e:  # keep previous mirror
        shutil.rmtree(tmp, ignore_errors=True)
        log(f"   x {slug} failed: {e}  (keeping previous mirror)")
        return False

    chash = content_hash(result["files"] + result.get("includes", []))
    old_manifest = dest / "_manifest.json"
    updated = now_iso()
    if old_manifest.exists():
        old = json.loads(old_manifest.read_text())
        if old.get("content_hash") == chash:
            updated = old.get("updated", updated)

    manifest = {
        "slug": slug,
        "type": src["type"],
        "source": src.get("index") or f"https://github.com/{src.get('repo')}",
        "commit": result.get("commit"),
        **({"path": src["path"].strip("/")} if src["type"] == "git" else {}),
        **({"includes_path": src["includes"].strip("/")} if src.get("includes") else {}),
        **({"data_path": src["data"].strip("/")} if src.get("data") else {}),
        "updated": updated,
        "content_hash": chash,
        "pages": len(result["files"]),
        "failed": result.get("failed", []),
        "files": result["files"],
    }
    (tmp / "_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    # the sidebar copy (navscrape.mjs), saved images (media.py) and the favicon
    # and logo (brand.py) aren't ours: keep them
    for keep in ("_nav.json", "_media.json", "_brand.json"):
        if (dest / keep).exists() and not (tmp / keep).exists():   # sync wrote a SUMMARY.md sidebar
            shutil.copy2(dest / keep, tmp / keep)
    for keep in ("_media", "_brand"):
        if (dest / keep).is_dir() and not (tmp / keep).exists():
            shutil.copytree(dest / keep, tmp / keep)
    shutil.rmtree(dest, ignore_errors=True)
    tmp.rename(dest)
    log(f"   ok {slug}: {manifest['pages']} pages"
        + ("" if updated != manifest["updated"] else ""))
    return True


def main(argv: list[str]) -> int:
    cfg = yaml.safe_load(SOURCES.read_text())["harnesses"]
    wanted = argv or [k for k, v in cfg.items() if v.get("enabled", True)]
    unknown = [w for w in wanted if w not in cfg]
    if unknown:
        log(f"unknown slug(s): {', '.join(unknown)}")
        return 2
    MIRROR.mkdir(exist_ok=True)
    ok = [sync_one(slug, cfg[slug]) for slug in wanted]
    # keep what other slugs had (a partial run), replace what this run saw
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    VALIDATORS_FILE.write_text(json.dumps({**VALIDATORS, **NEW_VALIDATORS}, indent=0, sort_keys=True) + "\n")
    # remove mirrors of harnesses deleted from sources.yaml
    for d in MIRROR.iterdir():
        if d.is_dir() and d.name not in cfg and not d.name.startswith("."):
            shutil.rmtree(d)
            log(f"   - removed stale mirror {d.name}")
    log(f"done: {sum(ok)}/{len(ok)} sources synced")
    return 0 if any(ok) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
