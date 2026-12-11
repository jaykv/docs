#!/usr/bin/env python3
"""Save each harness's own favicon and header logo, for the harness bar,
browser tabs and each site's header.

For each harness this opens its `nav_start` page (else `homepage`) and saves:

  mirror/<slug>/_brand/favicon.<ext>   the page's <link rel="icon"> (SVG first,
                                       else the largest PNG, else /favicon.ico)
  mirror/<slug>/_brand/logo.<ext>      the element `brand.logo` selects in the
  mirror/<slug>/_brand/logo-dark.<ext> page (an <img> is downloaded, an inline
                                       <svg> copied); `brand.logo_dark` likewise
  mirror/<slug>/_brand.json            what was saved, from where, and when

The files are refreshed once a week (or with BRAND_FORCE=1); a harness whose
page can't be read keeps what it had. site.py falls back to the drawn icons in
themes/_shared/hbar/fav/ for a harness with nothing saved.

Usage: python scripts/brand.py [slug ...]
"""
from __future__ import annotations

import datetime as dt
import io
import json
import os
import re
import sys
from pathlib import Path
from urllib.parse import urljoin, urlsplit

import requests
import yaml
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent.parent
MIRROR = ROOT / "mirror"
UA = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/140.0 Safari/537.36")
MAX_AGE = dt.timedelta(days=7)
MAX_BYTES = 2 * 1024 * 1024
EXT = {"image/svg+xml": ".svg", "image/png": ".png", "image/x-icon": ".ico",
       "image/vnd.microsoft.icon": ".ico", "image/jpeg": ".jpg", "image/webp": ".webp",
       "image/gif": ".gif"}


def log(m: str) -> None:
    print(m, flush=True)


def get(url: str) -> requests.Response | None:
    try:
        r = requests.get(url, headers={"User-Agent": UA, "Accept": "*/*"}, timeout=30)
        return r if r.status_code == 200 else None
    except requests.RequestException:
        return None


def clean_svg(svg: str) -> str:
    """An inline <svg> as a standalone, script-free file."""
    s = BeautifulSoup(svg, "html.parser")
    el = s.find("svg")
    for bad in el.find_all(["script", "foreignobject", "foreignObject"]):
        bad.decompose()
    for t in [el, *el.find_all(True)]:
        for a in list(t.attrs):
            if a.lower().startswith("on") or (a.lower() in ("href", "xlink:href")
                                              and not str(t[a]).startswith("#")):
                del t[a]
    for a in ("aria-hidden", "focusable"):
        el.attrs.pop(a, None)
    el["xmlns"] = "http://www.w3.org/2000/svg"
    text = str(el)
    # html.parser lowercases attribute names; SVG needs these in camelCase
    for k in ("viewBox", "preserveAspectRatio", "gradientUnits", "gradientTransform",
              "stopColor", "stopOpacity", "clipPathUnits", "patternUnits", "linearGradient",
              "radialGradient", "clipPath", "textLength", "lengthAdjust", "fillRule", "clipRule"):
        text = re.sub(rf"(?<=[\s<]){k.lower()}(?=[=\s>])", k, text)
        text = re.sub(rf"</{k.lower()}>", f"</{k}>", text)
    return text


def image_ext(r: requests.Response, url: str) -> str | None:
    ctype = r.headers.get("content-type", "").split(";")[0].strip().lower()
    if ctype in EXT:
        return EXT[ctype]
    head = r.content[:256].lstrip()
    if head.startswith(b"<svg") or b"<svg" in head:
        return ".svg"
    if r.content[:8] == b"\x89PNG\r\n\x1a\n":
        return ".png"
    if r.content[:4] == b"\x00\x00\x01\x00":
        return ".ico"
    m = re.search(r"\.(svg|png|ico|jpe?g|webp|gif)(?:$|\?)", url, re.I)
    return "." + m.group(1).lower().replace("jpeg", "jpg") if m else None


def icon_candidates(soup: BeautifulSoup, base: str) -> list[str]:
    def score(link) -> tuple:
        href = link.get("href", "")
        rels = [r.lower() for r in (link.get("rel") or [])]
        svg = link.get("type") == "image/svg+xml" or href.lower().split("?")[0].endswith(".svg")
        sizes = [int(x) for x in re.findall(r"(\d+)x\d+", link.get("sizes") or "")] or [0]
        apple = "apple-touch-icon" in rels
        # an SVG favicon first, then the biggest raster that isn't the apple one
        return (svg, not apple, max(sizes))

    links = [l for l in soup.find_all("link", href=True)
             if any("icon" in r.lower() for r in (l.get("rel") or []))
             and "mask-icon" not in [r.lower() for r in (l.get("rel") or [])]]
    hrefs = [urljoin(base, l["href"]) for l in sorted(links, key=score, reverse=True)]
    parts = urlsplit(base)
    return hrefs + [f"{parts.scheme}://{parts.netloc}/favicon.ico"]


def save_url(url: str, dest: Path, name: str) -> str | None:
    if url.startswith("data:"):
        return None
    r = get(url)
    if r is None or not r.content or len(r.content) > MAX_BYTES:
        return None
    ext = image_ext(r, url)
    if not ext:
        return None
    data = r.content
    if ext == ".svg":
        try:
            data = clean_svg(data.decode("utf-8", "replace")).encode()
        except Exception:
            return None
    for old in dest.glob(name + ".*"):
        old.unlink()
    (dest / (name + ext)).write_bytes(data)
    return name + ext


def logo(soup: BeautifulSoup, sel: str, base: str, dest: Path, name: str) -> dict | None:
    el = soup.select_one(sel)
    if el is None:
        return None
    if el.name == "svg":
        for old in dest.glob(name + ".*"):
            old.unlink()
        (dest / f"{name}.svg").write_text(clean_svg(str(el)))
        return {"file": f"{name}.svg", "inline": True}
    src = el.get("src") or ""
    if el.name != "img" or not src:
        img = el.find("img")
        if img is None:
            return None
        src = img.get("src") or ""
    f = save_url(urljoin(base, src), dest, name)
    return {"file": f, "inline": False, "from": urljoin(base, src)} if f else None


def brand_one(slug: str, src: dict) -> bool:
    page = src.get("nav_start") or src.get("homepage")
    dest = MIRROR / slug / "_brand"
    meta_path = MIRROR / slug / "_brand.json"
    meta = {}
    if meta_path.exists():
        try:
            meta = json.loads(meta_path.read_text())
        except ValueError:
            meta = {}
    if meta.get("fetched") and not os.environ.get("BRAND_FORCE"):
        age = dt.datetime.now(dt.timezone.utc) - dt.datetime.fromisoformat(meta["fetched"])
        if age < MAX_AGE and meta.get("config") == src.get("brand", {}):
            log(f"   ok {slug}: brand saved {age.days} day(s) ago")
            return True
    r = get(page)
    if r is None:
        log(f"   ! {slug}: {page} unreadable; keeping the saved brand")
        return False
    soup = BeautifulSoup(r.text, "lxml")
    dest.mkdir(parents=True, exist_ok=True)
    new = {"page": page, "config": src.get("brand", {})}
    for url in icon_candidates(soup, r.url):
        f = save_url(url, dest, "favicon")
        if f:
            new["favicon"] = {"file": f, "from": url}
            break
    cfg = src.get("brand") or {}
    for key, name in (("logo", "logo"), ("logo_dark", "logo-dark")):
        if cfg.get(key):
            got = logo(soup, cfg[key], r.url, dest, name)
            if got:
                new[key] = got
            elif meta.get(key):
                new[key] = meta[key]       # selector found nothing: keep the old file
                log(f"   ! {slug}: no element matches {cfg[key]!r}; keeping the saved {name}")
    if "favicon" not in new and meta.get("favicon"):
        new["favicon"] = meta["favicon"]
    new["fetched"] = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    # only what's listed stays
    keep = {v["file"] for k, v in new.items() if isinstance(v, dict) and v.get("file")}
    for f in dest.iterdir():
        if f.name not in keep:
            f.unlink()
    meta_path.write_text(json.dumps(new, indent=1) + "\n")
    log(f"   ok {slug}: " + ", ".join(f"{k} {new[k]['file']}" for k in ("favicon", "logo", "logo_dark") if k in new))
    return True


def main(argv: list[str]) -> int:
    cfg = yaml.safe_load((ROOT / "sources.yaml").read_text())["harnesses"]
    only = set(argv)
    ok = True
    for slug, src in cfg.items():
        if not src.get("enabled", True) or (only and slug not in only):
            continue
        log(f"-> {slug}")
        ok &= brand_one(slug, src)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
