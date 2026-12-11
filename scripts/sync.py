#!/usr/bin/env python3
"""Fetch every harness listed in sources.yaml into mirror/<slug>/.

The mirror is byte-for-byte what upstream serves: Markdown files from the
upstream repo (type: git) or the Markdown twins listed in an llms.txt
(type: llms). Nothing in mirror/ is edited; scripts/build.py makes the
render-ready copy.

A source that fails (network, upstream moved, 0 pages) keeps its previous
mirror, so one broken upstream never empties the site.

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
UA = "harness-docs-mirror/1.0 (+https://github.com/)"
WORKERS = int(os.environ.get("SYNC_WORKERS", "8"))
MAX_PAGES = int(os.environ.get("SYNC_MAX_PAGES", "2000"))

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


def get(url: str, tries: int = 3) -> requests.Response | None:
    for i in range(tries):
        try:
            r = session.get(url, timeout=30)
            if r.status_code in (429, 502, 503, 504):
                time.sleep(2 * (i + 1))
                continue
            return r
        except requests.RequestException:
            time.sleep(2 * (i + 1))
    return None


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
        "[aria-label*=readcrumb], .breadcrumbs, [class*=breadcrumb]"
    ):
        bad.decompose()
    for h in node.select("h1 a[href^='#'], h2 a[href^='#'], h3 a[href^='#'], h4 a[href^='#']"):
        h.unwrap()
    # callouts -> GitHub alerts ("> [!NOTE]"), which the site renders as callouts
    for c in node.select("[role=note], [class*=callout], [class*=admonition], [class*=Callout]"):
        if c.find_parent(attrs={"data-hd-callout": True}):
            continue
        cls = " ".join(c.get("class") or []).lower() + " " + (c.get("data-type") or "").lower()
        kind = next((k for k in ("warning", "danger", "error", "tip", "success", "info", "note")
                     if k in cls), "note")
        kind = {"danger": "caution", "error": "caution", "success": "tip", "info": "note"}.get(kind, kind)
        q = soup.new_tag("blockquote")
        q["data-hd-callout"] = "1"
        p0 = soup.new_tag("p")
        p0.string = f"[!{kind.upper()}]"
        q.append(p0)
        for child in list(c.children):
            q.append(child.extract())
        c.replace_with(q)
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
    md = re.sub(r"\n{3,}", "\n\n", md).strip() + "\n"
    return f"<!-- converted from HTML: {url} -->\n\n{md}"


def fetch_page(page: dict) -> dict:
    url = page["url"]
    for cand in md_candidates(url):
        r = get(cand)
        if r is not None and looks_like_markdown(r):
            return {**page, "data": r.content, "fetched": cand, "html": False}
    r = get(url)
    if r is not None and r.status_code == 200 and r.text.strip():
        if looks_like_markdown(r):
            return {**page, "data": r.content, "fetched": url, "html": False}
        md = html_to_markdown(r.text, url)
        return {**page, "data": md.encode(), "fetched": url, "html": True}
    return {**page, "data": None, "fetched": None, "html": False}


def sync_llms(slug: str, src: dict, out: Path) -> dict:
    r = get(src["index"])
    if r is None or r.status_code != 200:
        raise RuntimeError(f"cannot read {src['index']}")
    (out / "_llms.txt").write_bytes(r.content)
    pages = parse_llms(r.text, src["index"])
    inc = src.get("include") or []
    exc = [re.compile(p) for p in src.get("exclude") or []]
    pages = [
        p for p in pages
        if (not inc or any(p["url"].startswith(i) for i in inc))
        and not any(e.search(p["url"]) for e in exc)
    ][:MAX_PAGES]
    if not pages:
        raise RuntimeError("llms.txt listed no matching pages")

    strip = src.get("strip", "")
    used: dict[str, str] = {}
    for p in pages:
        path = url_to_path(p["url"], strip)
        if path in used and used[path] != p["url"]:
            stem = path[:-3]
            path = f"{stem}--{hashlib.md5(p['url'].encode()).hexdigest()[:6]}.md"
        used[path] = p["url"]
        p["path"] = path

    files, failed = [], []
    with cf.ThreadPoolExecutor(WORKERS) as pool:
        for res in pool.map(fetch_page, pages):
            if res["data"] is None:
                failed.append(res["url"])
                continue
            dest = out / res["path"]
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(res["data"])
            files.append({
                "path": res["path"],
                "title": res["title"],
                "url": res["url"],
                "section": res["section"],
                "source": res["fetched"],
                "converted_from_html": res["html"],
                "sha256": sha256(res["data"]),
            })
    if not files:
        raise RuntimeError("no page could be downloaded")
    for u in failed:
        log(f"   ! could not fetch {u}")
    return {"files": files, "failed": failed}


# --------------------------------------------------------------------------
# git sources
# --------------------------------------------------------------------------

def run(cmd: list[str], cwd: Path | None = None) -> str:
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)
    if p.returncode != 0:
        raise RuntimeError(f"{' '.join(cmd[:3])}: {p.stderr.strip()[-300:]}")
    return p.stdout.strip()


def sync_git(slug: str, src: dict, out: Path) -> dict:
    repo, ref, path = src["repo"], src.get("ref", "main"), src["path"].strip("/")
    url = f"{os.environ.get('SYNC_GIT_BASE', 'https://github.com')}/{repo}.git"
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp) / "repo"
        run(["git", "clone", "--quiet", "--depth", "1", "--filter=blob:none",
             "--sparse", "--branch", ref, url, str(t)])
        run(["git", "sparse-checkout", "set", "--no-cone", f"/{path}/"], cwd=t)
        commit = run(["git", "rev-parse", "HEAD"], cwd=t)
        root = t / path
        if not root.is_dir():
            raise RuntimeError(f"{path} not found in {repo}@{ref}")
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
                if any(e.search(rel) for e in exc):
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
    if not files:
        raise RuntimeError("no Markdown files found")
    return {"files": files, "commit": commit, "failed": []}


# --------------------------------------------------------------------------

def content_hash(files: list[dict]) -> str:
    h = hashlib.sha256()
    for f in sorted(files, key=lambda x: x["path"]):
        h.update(f["path"].encode() + b"\0" + f["sha256"].encode() + b"\n")
    return h.hexdigest()


def sync_one(slug: str, src: dict) -> bool:
    log(f"-> {slug} ({src['type']})")
    dest = MIRROR / slug
    tmp = Path(tempfile.mkdtemp(prefix=f"{slug}-", dir=MIRROR))
    try:
        if src["type"] == "llms":
            result = sync_llms(slug, src, tmp)
        elif src["type"] == "git":
            result = sync_git(slug, src, tmp)
        else:
            raise RuntimeError(f"unknown type {src['type']}")
    except Exception as e:  # keep previous mirror
        shutil.rmtree(tmp, ignore_errors=True)
        log(f"   x {slug} failed: {e}  (keeping previous mirror)")
        return False

    chash = content_hash(result["files"])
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
        "updated": updated,
        "content_hash": chash,
        "pages": len(result["files"]),
        "failed": result.get("failed", []),
        "files": result["files"],
    }
    (tmp / "_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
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
    # remove mirrors of harnesses deleted from sources.yaml
    for d in MIRROR.iterdir():
        if d.is_dir() and d.name not in cfg and not d.name.startswith("."):
            shutil.rmtree(d)
            log(f"   - removed stale mirror {d.name}")
    log(f"done: {sum(ok)}/{len(ok)} sources synced")
    return 0 if any(ok) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
