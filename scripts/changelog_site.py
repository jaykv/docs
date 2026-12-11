"""Render changelogs/<slug>.json into the /changelog/ part of the site.

out/changelog/index.html                  every harness, latest releases first
out/changelog/<slug>/index.html           newest versions of one harness
out/changelog/<slug>/page/<n>/index.html  older versions, PAGE_SIZE at a time

Every version has its own anchor, and every page lists every version of that
harness, so the sidebar and the "Jump to version" menu reach any version.
"""
from __future__ import annotations

import json
import re
import shutil
from pathlib import Path
from urllib.parse import urljoin

from bs4 import BeautifulSoup
from jinja2 import Environment, FileSystemLoader, select_autoescape

ROOT = Path(__file__).resolve().parent.parent
THEME = ROOT / "themes" / "_changelog"
PAGE_SIZE = 30
PAGE_BYTES = 400_000  # start a new page early when versions are long

UNSAFE_TAGS = ("script", "style", "iframe", "object", "embed", "form", "input", "button", "link", "meta", "base")


def anchor(v: dict) -> str:
    raw = (v["group"] + "-" if v.get("group") else "") + "v" + v["version"]
    return re.sub(r"[^A-Za-z0-9._-]+", "-", raw).strip("-").lower()


def paginate(versions: list[dict]) -> list[list[dict]]:
    pages, cur, size = [], [], 0
    for v in versions:
        n = len(v["md"])
        if cur and (len(cur) >= PAGE_SIZE or size + n > PAGE_BYTES):
            pages.append(cur)
            cur, size = [], 0
        cur.append(v)
        size += n
    if cur:
        pages.append(cur)
    return pages


def page_dir(n: int) -> str:
    return "" if n == 1 else f"page/{n}/"


def render_md(md, text: str, base: str) -> str:
    md.reset()
    body = md.convert(text or "")
    soup = BeautifulSoup(body, "lxml")
    for t in soup.find_all(UNSAFE_TAGS):
        t.decompose()
    for t in soup.find_all(True):
        for a in list(t.attrs):
            if a.lower().startswith("on") or (a in ("href", "src") and
                                               str(t[a]).strip().lower().startswith(("javascript:", "data:text"))):
                del t[a]
        if t.name in ("h1", "h2", "h3", "h4", "h5", "h6"):
            t.attrs.pop("id", None)
    # the version is the page's h2, so its own headings start at h3
    levels = [int(h.name[1]) for h in soup.find_all(re.compile(r"^h[1-6]$"))]
    if levels:
        shift = 3 - min(levels)
        for h in soup.find_all(re.compile(r"^h[1-6]$")):
            h.name = f"h{max(3, min(6, int(h.name[1]) + shift))}"
    for a in soup.find_all("a", href=True):
        href = a["href"]
        if not href.startswith(("#", "mailto:")):
            a["href"] = urljoin(base, href)
            a["target"] = "_blank"
            a["rel"] = "noopener"
    for img in soup.find_all("img", src=True):
        img["src"] = urljoin(base, img["src"])
        img["loading"] = "lazy"
    inner = soup.body.decode_contents() if soup.body else str(soup)
    return inner


def nav_groups(versions: list[dict], page_of: dict[str, int]) -> list[dict]:
    """Sidebar sections: by product where the harness has several, else by year."""
    has_groups = any(v.get("group") for v in versions)
    groups: dict[str, list] = {}
    for v in versions:
        name = v.get("group") if has_groups else ((v.get("date") or "")[:4] or "Undated")
        groups.setdefault(name or "Other", []).append(
            {"version": v["version"], "date": v.get("date"), "id": anchor(v), "page": page_of[anchor(v)]})
    return [{"name": k, "items": items} for k, items in groups.items()]


def nice_date(iso: str | None) -> str:
    if not iso:
        return ""
    try:
        import datetime as dt
        d = dt.date.fromisoformat(iso[:10])
        return f"{d:%b} {d.day}, {d.year}"
    except ValueError:
        return iso


def build_changelogs(out: Path, cfg: dict, built_at: str, md_factory, pygments_css: str) -> int:
    data = {}
    for slug, src in cfg.items():
        p = ROOT / "changelogs" / f"{slug}.json"
        if src.get("enabled", True) and src.get("changelog") and p.exists():
            data[slug] = json.loads(p.read_text(encoding="utf-8"))
    if not data:
        return 0
    dest = out / "changelog"
    shutil.rmtree(dest, ignore_errors=True)
    dest.mkdir(parents=True)
    shutil.copytree(THEME / "assets", dest / "_assets")
    (dest / "_assets" / "pyg.css").write_text(pygments_css, encoding="utf-8")
    env = Environment(loader=FileSystemLoader(str(THEME)), autoescape=select_autoescape(["html"]))
    env.filters["nice"] = nice_date
    md = md_factory()

    harnesses = []
    for slug, d in data.items():
        src = cfg[slug]
        latest = d["versions"][0]
        harnesses.append({"slug": slug, "name": src["name"], "vendor": src.get("vendor", ""),
                          "count": len(d["versions"]), "latest": latest, "latest_id": anchor(latest),
                          "source": d["source"], "groups": sorted({v["group"] for v in d["versions"] if v.get("group")})})

    # the index: every harness, plus the newest releases across all of them
    recent = []
    for slug, d in data.items():
        for v in d["versions"]:
            if v.get("date"):
                recent.append({"slug": slug, "name": cfg[slug]["name"], "version": v["version"],
                               "group": v.get("group"), "date": v["date"], "title": v.get("title"),
                               "id": anchor(v)})
    recent.sort(key=lambda r: r["date"], reverse=True)
    pages_of = {}
    for slug, d in data.items():
        pages = paginate(d["versions"])
        pages_of[slug] = {anchor(v): i + 1 for i, pg in enumerate(pages) for v in pg}
    for r in recent:
        r["href"] = f"{r['slug']}/{page_dir(pages_of[r['slug']][r['id']])}#{r['id']}"
    (dest / "index.html").write_text(env.get_template("index.html").render(
        harnesses=harnesses, recent=recent[:40], built=built_at, root="../", here=""), encoding="utf-8")

    total = 0
    for slug, d in data.items():
        src = cfg[slug]
        versions = d["versions"]
        pages = paginate(versions)
        page_of = pages_of[slug]
        flat = [anchor(v) for v in versions]
        index = {a: i for i, a in enumerate(flat)}
        groups = nav_groups(versions, page_of)
        for n, pg in enumerate(pages, start=1):
            here = page_dir(n)
            up = "../" * here.count("/")  # from this page to out/changelog/<slug>/
            entries = []
            for v in pg:
                a = anchor(v)
                i = index[a]
                newer = versions[i - 1] if i > 0 else None
                older = versions[i + 1] if i + 1 < len(versions) else None

                def link(x):
                    if not x:
                        return None
                    xa = anchor(x)
                    p = page_of[xa]
                    href = f"#{xa}" if p == n else f"{up}{page_dir(p)}#{xa}"
                    return {"href": href, "version": x["version"], "group": x.get("group")}
                entries.append({**v, "id": a, "html": render_md(md, v["md"], v.get("url") or d["source"]["url"]),
                                "newer": link(newer), "older": link(older)})
            out_dir = dest / slug / here
            out_dir.mkdir(parents=True, exist_ok=True)
            (out_dir / "index.html").write_text(env.get_template("harness.html").render(
                h=next(x for x in harnesses if x["slug"] == slug), harnesses=harnesses, src=src,
                entries=entries, groups=groups, page=n, pages=len(pages), up=up,
                root=up + "../",  # to out/changelog/
                page_dir=page_dir, built=built_at, source=d["source"], updated=d.get("updated", "")),
                encoding="utf-8")
            total += 1
    return total

