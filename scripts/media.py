#!/usr/bin/env python3
"""Save the images, videos and scripts the docs load from other sites, so the mirror
works with no internet (an air-gapped install, a laptop on a plane).

For each harness this scans mirror/<slug>/**/*.md for <img>, <video>,
<source>, <script src> (charts on a page), ![](...) and ![][ref] images, links
to video files, and the src/poster of components like <VideoPlayer>, that
point at another site (or at the docs site's own root, like "/images/x.png"),
plus the pictures sync.py read from rendered pages (_fills.json, html_images),
and downloads each once into mirror/<slug>/_media/,
and records url -> file in mirror/<slug>/_media.json. site.py swaps the
addresses for the saved copies when it builds the pages.

Already-saved files are never fetched again; a file that failed is retried
after a day; files no page uses any more are deleted.

Usage: python scripts/media.py [slug ...]
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import mimetypes
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urljoin, urlsplit

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mdx import astro_base  # noqa: E402

import requests
import yaml

ROOT = Path(__file__).resolve().parent.parent
MIRROR = ROOT / "mirror"
MAX_BYTES = 25 * 1024 * 1024          # one file
MAX_TOTAL = 200 * 1024 * 1024         # one harness
RETRY_AFTER = dt.timedelta(days=1)
UA = "agent-docs-mirror/1.0 (+https://github.com/)"
EXT = {"image/png": ".png", "image/jpeg": ".jpg", "image/gif": ".gif", "image/webp": ".webp",
       "image/svg+xml": ".svg", "image/avif": ".avif", "video/mp4": ".mp4", "video/webm": ".webm",
       "image/x-icon": ".ico", "video/quicktime": ".mov", "application/javascript": ".js",
       "text/javascript": ".js"}

MD_IMG = re.compile(r"!\[[^\]]*\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)")
# ![alt][id] / ![id] with a "[id]: url" definition elsewhere on the page
MD_IMG_REF = re.compile(r"!\[([^\]]*)\](?:\[([^\]]*)\])?")
MD_DEF = re.compile(r"^[ ]{0,3}\[([^\]]+)\]:\s*<?(\S+?)>?(?:\s+[\"'(].*)?$", re.M)
VIDEO_EXT = r"\.(?:mp4|webm|mov|m4v|ogv)"
# a link to a video file: the original page plays it, so we keep a copy
MD_VIDEO_LINK = re.compile(r"(?<!!)\[[^\]]*\]\(\s*<?([^)\s>]+" + VIDEO_EXT + r")>?(?:\s+\"[^\"]*\")?\s*\)", re.I)
TAG = re.compile(r"<(?:img|video|source|script)\b[^>]*>", re.I)
# components such as <VideoPlayer src="..." poster="..." /> (attributes may span lines)
COMPONENT = re.compile(r"<[A-Z][\w.]*\b[^<>]*?/?>", re.S)
MEDIA_EXT = re.compile(r"\.(?:png|jpe?g|gif|webp|avif|svg|mp4|webm|mov|m4v|ogv)(?:[?#]|$)", re.I)
ATTR = re.compile(r"\b(src|poster|srcset)\s*=\s*(?:\"([^\"]*)\"|'([^']*)'|\{\s*[\"']([^\"']*)[\"']\s*\})", re.I)
CODE = re.compile(r"```.*?```|`[^`\n]*`", re.S)


def log(m: str) -> None:
    print(m, flush=True)


def refs(text: str) -> list[str]:
    text = CODE.sub("", text)
    out = [m.group(1) for m in MD_IMG.finditer(text)]
    defs = {k.strip().lower(): v for k, v in MD_DEF.findall(text)}
    for m in MD_IMG_REF.finditer(text):
        if text[m.end():m.end() + 1] == "(":
            continue   # an inline image, done above
        key = (m.group(2) or m.group(1) or "").strip().lower()
        if key in defs:
            out.append(defs[key])
    out += [m.group(1) for m in MD_VIDEO_LINK.finditer(text)]
    for t in COMPONENT.finditer(text):
        for m in ATTR.finditer(t.group(0)):
            v = m.group(2) or m.group(3) or m.group(4) or ""
            if m.group(1).lower() in ("src", "poster") and MEDIA_EXT.search(v):
                out.append(v)
    for t in TAG.finditer(text):
        for m in ATTR.finditer(t.group(0)):
            v = m.group(2) or m.group(3) or m.group(4) or ""
            if m.group(1).lower() == "srcset":
                out += [c.strip().split(" ")[0] for c in v.split(",") if c.strip()]
            else:
                out.append(v)
    return out


MD_ESC = re.compile(r"\\([\\`*_{}\[\]()#+\-.!&|~<>])")


def unescape(ref: str) -> str:
    """Markdown backslash escapes in a URL (`?a=1\\&b=2`) mean the plain character."""
    return MD_ESC.sub(r"\1", ref.strip()).replace("&amp;", "&")


def absolute(ref: str, page_url: str, base: str) -> str | None:
    ref = unescape(ref)
    if not ref or ref.startswith(("data:", "#")):
        return None
    if ref.startswith("//"):
        return "https:" + ref
    if re.match(r"^https?://", ref):
        return ref
    if ref.startswith("/"):
        b = page_url or base
        return urljoin(b, ref) if b else None
    # relative: a file in the mirror itself, else the docs site's (llms sources)
    return urljoin(page_url, ref) if page_url else None


def name_for(url: str, ctype: str) -> str:
    h = hashlib.sha256(url.encode()).hexdigest()[:20]
    ext = EXT.get(ctype.split(";")[0].strip().lower()) or Path(urlsplit(url).path).suffix.lower()
    if not re.fullmatch(r"\.[a-z0-9]{2,5}", ext or ""):
        ext = mimetypes.guess_extension(ctype.split(";")[0].strip()) or ".bin"
    return f"_media/{h}{ext}"


def fetch(session: requests.Session, url: str, dest_dir: Path) -> dict:
    try:
        with session.get(url, timeout=(10, 60), stream=True) as r:
            if r.status_code != 200:
                return {"error": f"HTTP {r.status_code}"}
            ctype = r.headers.get("content-type", "")
            if not ctype.startswith(("image/", "video/")) and "octet-stream" not in ctype \
                    and "javascript" not in ctype:
                return {"error": f"not an image, video or script ({ctype or 'no type'})"}
            size = int(r.headers.get("content-length") or 0)
            if size > MAX_BYTES:
                return {"error": f"too big ({size // 1048576} MB)"}
            data = bytearray()
            for chunk in r.iter_content(1 << 16):
                data += chunk
                if len(data) > MAX_BYTES:
                    return {"error": f"too big (over {MAX_BYTES // 1048576} MB)"}
            rel = name_for(url, ctype)
            (dest_dir / rel).parent.mkdir(parents=True, exist_ok=True)
            (dest_dir / rel).write_bytes(bytes(data))
            return {"file": rel, "bytes": len(data), "type": ctype.split(";")[0]}
    except requests.RequestException as e:
        return {"error": type(e).__name__}


def run_one(slug: str, src: dict, session: requests.Session) -> None:
    mdir = MIRROR / slug
    man = mdir / "_manifest.json"
    if not man.exists():
        return
    manifest = json.loads(man.read_text())
    # an llms source's pages have their own web address; a git source's are
    # files in a repo, so "/x.png" means the docs site's root
    web = manifest.get("type", src.get("type")) == "llms"
    urls_of = {f["path"]: f.get("url", "") for f in manifest.get("files", [])} if web else {}
    base = src.get("site_base") or src.get("strip") or src.get("homepage") or ""
    wanted: set[str] = set()
    for p in mdir.rglob("*"):
        if p.suffix.lower() not in (".md", ".mdx", ".markdown") or p.name.startswith("_"):
            continue
        rel = p.relative_to(mdir).as_posix()
        text = astro_base(p.read_text(encoding="utf-8", errors="replace"), urlsplit(base).path)
        for r in refs(text):
            if not re.match(r"^([a-z]+:|/)", r) and (p.parent / r.split("#")[0].split("?")[0]).exists():
                continue   # the mirror has this file
            u = absolute(r, urls_of.get(rel, ""), base)
            if u:
                wanted.add(u)
    # pictures sync.py read from the rendered pages (html_images)
    fp = mdir / "_fills.json"
    if fp.exists():
        try:
            for fill in json.loads(fp.read_text()).values():
                for pic in fill.get("images") or []:
                    for k in ("light", "dark"):
                        if pic and re.match(r"^https?://", pic.get(k) or ""):
                            wanted.add(pic[k])
        except (ValueError, AttributeError):
            pass
    mp = mdir / "_media.json"
    old = json.loads(mp.read_text()) if mp.exists() else {}
    files = {u: m for u, m in old.get("files", {}).items() if u in wanted and (mdir / m["file"]).exists()}
    failed = {u: m for u, m in old.get("failed", {}).items() if u in wanted}
    now = dt.datetime.now(dt.timezone.utc)
    todo = []
    for u in sorted(wanted):
        if u in files:
            continue
        f = failed.get(u)
        if f and now - dt.datetime.fromisoformat(f["at"]) < RETRY_AFTER:
            continue
        todo.append(u)
    total = sum(m.get("bytes", 0) for m in files.values())
    got = 0
    with ThreadPoolExecutor(8) as ex:
        for u, res in zip(todo, ex.map(lambda u: fetch(session, u, mdir), todo)):
            if "file" in res and total + res["bytes"] <= MAX_TOTAL:
                files[u] = res
                total += res["bytes"]
                failed.pop(u, None)
                got += 1
            else:
                if "file" in res:
                    (mdir / res["file"]).unlink(missing_ok=True)
                    res = {"error": "harness media budget used up"}
                failed[u] = {"error": res["error"], "at": now.isoformat(timespec="seconds")}
    # delete copies nothing uses any more
    keep = {m["file"] for m in files.values()}
    if (mdir / "_media").is_dir():
        for f in (mdir / "_media").iterdir():
            if f"_media/{f.name}" not in keep:
                f.unlink()
    data = {"files": dict(sorted(files.items())), "failed": dict(sorted(failed.items()))}
    if data != old:
        if files or failed:
            mp.write_text(json.dumps(data, indent=1) + "\n")
        elif mp.exists():
            mp.unlink()
    log(f"   {slug}: {len(files)} saved ({total / 1048576:.1f} MB), {got} new, {len(failed)} unavailable")


def main(argv: list[str]) -> int:
    cfg = yaml.safe_load((ROOT / "sources.yaml").read_text())["harnesses"]
    session = requests.Session()
    session.headers["User-Agent"] = UA
    for slug, src in cfg.items():
        if src.get("enabled", True) and (not argv or slug in argv):
            try:
                run_one(slug, src, session)
            except Exception as e:  # one harness failing never stops the rest
                log(f"   x {slug}: {e}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
