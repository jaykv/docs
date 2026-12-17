#!/usr/bin/env python3
"""Check a built site (or the live one) for the problems a reader would hit.

    python scripts/check.py out                          # a local build
    python scripts/check.py https://jaykv.github.io/docs/  # the live site
    python scripts/check.py out --save before.json       # keep the result ...
    python scripts/check.py out --since before.json      # ... and show only what changed

Each problem has a kind and a page. The kinds, worst first:

  error   broken-link     a link or asset inside the site points at nothing
  error   remote-asset    the page loads a script, style, font, image or video
                          from another site (breaks offline / air-gapped)
  error   no-markdown     an HTML page without its Markdown twin (<page>.md)
  error   missing-file    a site-level file is missing (llms.txt, changelog files)
  error   no-title        a page without an <h1> or <title>
  warn    empty-page      a page whose article has almost no text
  warn    raw-markup      MDX/JSX components, admonition fences or converter markers left in the text
  warn    anchor-mismatch a link to #id that only differs from a heading's id
                          in punctuation (our slugger vs upstream's)
  warn    remote-embed    an <iframe> player from another site (no video offline)
  info    stale-anchor    a link to #id that no heading has: the upstream page
                          renamed it (kept as upstream wrote it)
  info    stale-deploy    (live only) the live site was built from an older commit

The exit code is 1 when there are errors (or, with --since, when there are new
ones), so the same command works before a push, in CI and against the live site.
"""
from __future__ import annotations

import argparse
import concurrent.futures as cf
import json
import posixpath
import re
import time
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit

from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent.parent
SEVERITY = {
    "broken-link": "error", "remote-asset": "error", "no-markdown": "error",
    "missing-file": "error", "no-title": "error",
    "empty-page": "warn", "raw-markup": "warn", "anchor-mismatch": "warn",
    "remote-embed": "warn", "stale-anchor": "info",
    "stale-deploy": "info",
}
SKIP_DIRS = ("_theme/", "pagefind/", "_media/")
RAW_RE = re.compile(
    r"<(?:Callout|Note|Tip|Warning|Info|Tabs?|Steps?|Card|CardGroup|Accordion|AccordionGroup|"
    r"CodeGroup|Frame|Aside|Badge|Expandable|ParamField|ResponseField|Icon|Check|Update)\b"
    r"|HDCALLOUT\w*|\{%-?\s*(?:if|for|assign|include|endif|endfor)\b|\{\{\s*[\w.]+\s*(?:\||\}\})|\{/\*|^:::\s*\w|^import\s+\w+.*from\s+['\"]|^export\s+(?:const|default)\b",
    re.M)


# ---------------------------------------------------------------- reading
class Site:
    """A built site on disk or on the web, read by site-relative path."""

    def __init__(self, where: str):
        self.web = bool(re.match(r"^https?://", where))
        self.base = where.rstrip("/") + "/" if self.web else str(Path(where))
        self._cache: dict[str, bytes | None] = {}
        if self.web:
            import requests
            self.http = requests.Session()
            self.http.headers["User-Agent"] = "agent-docs-check"

    def _get(self, path: str, head: bool = False):
        """One request, tried up to three times: under many parallel requests
        GitHub Pages now and then answers a page that exists with an error
        or nothing at all, which would read as a missing page."""
        r = None
        for k in range(3):
            if k:
                time.sleep(2 * k)
            try:
                if head:
                    r = self.http.head(self.base + path, timeout=30, allow_redirects=True)
                else:
                    r = self.http.get(self.base + path, timeout=30)
            except Exception:
                r = None
                continue
            if r.status_code == 200:
                break
        return r

    def read(self, path: str) -> bytes | None:
        if path in self._cache:
            return self._cache[path]
        if self.web:
            r = self._get(path)
            data = r.content if r is not None and r.status_code == 200 else None
        else:
            f = Path(self.base) / path
            data = f.read_bytes() if f.is_file() else None
        self._cache[path] = data
        return data

    def exists(self, path: str) -> bool:
        if path in self._cache:
            return self._cache[path] is not None
        if not self.web:
            return (Path(self.base) / path).is_file()
        r = self._get(path, head=True)
        ok = r is not None and r.status_code == 200
        if not ok:
            self._cache[path] = None
        return ok

    def pages(self, slug: str) -> list[str]:
        """Every HTML page of one harness (site-relative paths)."""
        if not self.web:
            d = Path(self.base) / slug
            return sorted(str(p.relative_to(self.base)) for p in d.rglob("*.html")
                          if not any(s in str(p.relative_to(d)) + "/" for s in SKIP_DIRS))
        # on the web, the harness's llms.txt lists its pages as .md files
        txt = (self.read(f"{slug}/llms.txt") or b"").decode("utf-8", "replace")
        out = {f"{slug}/index.html"}
        for m in re.finditer(r"\]\(([^)\s]+\.md)\)", txt):
            ref = m.group(1)
            if re.match(r"^[a-z]+:", ref):
                continue
            p = posixpath.normpath(posixpath.join(slug, ref))
            if p.startswith(slug + "/") and p.endswith("/index.md"):
                out.add(p[:-3] + ".html")
            elif p.endswith(".md"):
                out.add(p[:-3] + "/index.html")
        return sorted(out)


def target_of(page: str, ref: str) -> tuple[str | None, str]:
    """A link on `page` -> (site-relative file it needs, fragment)."""
    ref, _, frag = ref.partition("#")
    ref = unquote(ref.split("?", 1)[0])
    if not ref:
        return page, frag
    p = posixpath.normpath(posixpath.join(posixpath.dirname(page), ref))
    if p.startswith("..") or p == ".":
        return (None if p.startswith("..") else "index.html"), frag
    if ref.endswith("/") or not posixpath.splitext(p)[1]:
        p = posixpath.join(p, "index.html")
    return p, frag


# ---------------------------------------------------------------- checks
def anchor_key(frag: str) -> str:
    return "".join(ch for ch in unquote(frag).lower() if ch.isalnum())


def check_page(site: Site, page: str) -> tuple[list[tuple], list[tuple], set[str]]:
    """-> (problems, (target, fragment, page) links to verify, ids on page)."""
    probs: list[tuple] = []
    links: list[tuple] = []
    raw = site.read(page)
    if raw is None:
        return [("broken-link", page, "page itself is missing")], [], set()
    soup = BeautifulSoup(raw, "lxml")
    if soup.find("meta", attrs={"http-equiv": re.compile("refresh", re.I)}):
        # a "moved here" stub: only its target matters
        m = re.search(r"url=([^\s\"']+)", soup.find("meta", attrs={"http-equiv": re.compile("refresh", re.I)}).get("content", ""))
        if m:
            t, _ = target_of(page, m.group(1))
            return [], ([(t, "", page, "broken-link")] if t else []), set()
        return [], [], set()
    ids = {t["id"] for t in soup.find_all(id=True)} | {t["name"] for t in soup.find_all("a", attrs={"name": True})}

    if not (soup.title and soup.title.get_text(strip=True)) or not soup.find("h1"):
        probs.append(("no-title", page, ""))

    art = soup.find("article") or soup.find("main")
    is_doc = bool(soup.find(attrs={"data-pagefind-body": True}))
    if is_doc and art is not None:
        text = art.get_text(" ", strip=True)
        h1 = soup.find("h1")
        body = text.replace(h1.get_text(" ", strip=True), "", 1) if h1 else text
        if len(body) < 80 and not art.find(["img", "video", "a"], recursive=True):
            probs.append(("empty-page", page, f"{len(body)} chars"))
        prose = art.find(class_="prose") or art
        for el in prose.find_all(string=True):
            if el.parent.name in ("code", "pre", "script", "style") or el.find_parent(["code", "pre"]):
                continue
            m = RAW_RE.search(str(el))
            if m:
                probs.append(("raw-markup", page, m.group(0).strip()[:40]))
                break
        if not page.startswith("changelog/") and page.endswith("index.html"):
            alt = soup.find("link", attrs={"rel": "alternate", "type": "text/markdown"})
            md = target_of(page, alt["href"])[0] if alt and alt.get("href") else None
            links.append((md or posixpath.join(posixpath.dirname(page), "index.md"), "", page, "no-markdown"))

    for tag, attr in (("a", "href"), ("link", "href"), ("script", "src"), ("img", "src"),
                      ("source", "src"), ("video", "src"), ("video", "poster"),
                      ("iframe", "src"), ("img", "srcset"), ("source", "srcset")):
        for el in soup.find_all(tag, attrs={attr: True}):
            vals = [el[attr]] if attr != "srcset" else [c.strip().split(" ")[0] for c in el[attr].split(",") if c.strip()]
            for v in vals:
                v = v.strip()
                if not v or v.startswith(("data:", "mailto:", "tel:", "javascript:", "blob:")):
                    continue
                remote = bool(re.match(r"^(https?:)?//", v))
                loads = tag != "a" and not (tag == "link" and set(el.get("rel") or []) & {"canonical", "alternate", "help", "preconnect", "dns-prefetch"})
                if tag == "iframe":
                    loads = remote  # an embedded player is a page, not an asset; report remote ones
                if remote:
                    if tag == "iframe":
                        probs.append(("remote-embed", page, v[:120]))
                    elif loads:
                        probs.append(("remote-asset", page, f"<{tag}> {v[:120]}"))
                    continue
                if re.match(r"^[a-z][a-z0-9+.-]*:", v):
                    continue
                if v.startswith("/"):
                    probs.append(("broken-link", page, f"site-absolute {v[:120]} (breaks when hosted elsewhere)"))
                    continue
                t, frag = target_of(page, v)
                if t is None:
                    probs.append(("broken-link", page, f"{v[:120]} leaves the site"))
                    continue
                links.append((t, frag if tag == "a" else "", page, "broken-link"))
    return probs, links, ids


SITE_FILES = ["index.html", "llms.txt", "changelog/index.html", "changelog/llms.txt"]
HARNESS_FILES = ["index.html", "llms.txt", "llms-full.txt"]
CHANGELOG_FILES = ["index.html", "llms.txt", "latest.md", "versions.json"]


def harnesses() -> list[str]:
    import yaml
    cfg = yaml.safe_load((ROOT / "sources.yaml").read_text())["harnesses"]
    return [k for k, v in cfg.items() if v.get("enabled", True)]


def run(where: str, only: list[str], jobs: int, expect: str = "") -> dict:
    site = Site(where)
    slugs = [s for s in harnesses() if not only or s in only]
    probs: list[tuple] = []

    for f in SITE_FILES:
        if not only and not site.exists(f):
            probs.append(("missing-file", f, ""))
    for s in slugs:
        for f in HARNESS_FILES:
            if not site.exists(f"{s}/{f}"):
                probs.append(("missing-file", f"{s}/{f}", ""))
        for f in CHANGELOG_FILES:
            if (only and not site.web and not site.exists("changelog/index.html")):
                break
            if not site.exists(f"changelog/{s}/{f}"):
                probs.append(("missing-file", f"changelog/{s}/{f}", ""))
        # every Markdown file the harness's llms.txt lists (on the web, these
        # are the pages checked below, so a missing one shows up there)
        if not site.web:
            txt = (site.read(f"{s}/llms.txt") or b"").decode("utf-8", "replace")
            for m in re.finditer(r"\]\(([^)\s#]+\.md)\)", txt):
                ref = m.group(1)
                p = posixpath.normpath(posixpath.join(s, ref))
                if not re.match(r"^[a-z]+:", ref) and not site.exists(p):
                    probs.append(("broken-link", f"{s}/llms.txt", f"-> {p}"))
    cl = (site.read("changelog/index.html") or b"").decode("utf-8", "replace")
    for s in slugs:
        if cl and f'href="{s}/"' not in cl and f"href='{s}/'" not in cl:
            probs.append(("missing-file", "changelog/index.html", f"no link to {s}/"))
    if site.web:
        probs += stale_check(site, expect)

    pages = [p for s in slugs for p in site.pages(s)]
    if not only:
        pages += ["index.html", "changelog/index.html"]
    ids: dict[str, set[str]] = {}
    links: list[tuple] = []
    with cf.ThreadPoolExecutor(jobs if site.web else 1) as ex:
        for page, (pp, ll, ii) in zip(pages, ex.map(lambda p: check_page(site, p), pages)):
            probs += pp
            links += ll
            ids[page] = ii

    # every link target, once
    targets = sorted({t for t, *_ in links})
    with cf.ThreadPoolExecutor(jobs if site.web else 1) as ex:
        ok = dict(zip(targets, ex.map(site.exists, targets)))
    for t, frag, page, kind in links:
        if only and t.split("/", 1)[0] not in only:
            continue    # a partial build: other harnesses aren't there to link to
        if not ok[t]:
            probs.append((kind, page, f"-> {t}"))
        elif frag and t.endswith(".html"):
            if t not in ids:
                raw = site.read(t)
                s = BeautifulSoup(raw, "lxml") if raw else None
                ids[t] = ({x["id"] for x in s.find_all(id=True)} | {x["name"] for x in s.find_all("a", attrs={"name": True})}) if s else set()
            if unquote(frag) not in ids[t] and frag not in ids[t]:
                key = anchor_key(frag)
                close = key and any(anchor_key(i) == key for i in ids[t])
                probs.append(("anchor-mismatch" if close else "stale-anchor", page, f"-> {t}#{frag}"))

    seen, uniq = set(), []
    for p in probs:
        if p not in seen:
            seen.add(p)
            uniq.append(p)
    return {"where": where, "pages": len(pages), "problems": [list(p) for p in uniq]}


def stale_check(site: Site, expect: str = "") -> list[tuple]:
    """Compare the commit the live site was built from with `expect` (default: main)."""
    built = (site.read("build.json") or b"").decode()
    try:
        live = json.loads(built).get("commit", "")
    except ValueError:
        return [("stale-deploy", "build.json", "live site has no build.json yet")]
    head = expect
    if not head:
        try:
            head = subprocess.run(["git", "ls-remote", "origin", "refs/heads/main"], cwd=ROOT,
                                  capture_output=True, text=True, timeout=60).stdout.split()[0]
        except Exception:
            return []
    if live and not head.startswith(live) and not live.startswith(head[:7]):
        return [("stale-deploy", "build.json", f"live {live[:7]}, main {head[:7]}")]
    return []


# ---------------------------------------------------------------- report
def harness_of(page: str) -> str:
    first = page.split("/", 1)[0]
    if first == "changelog":
        parts = page.split("/")
        return "changelog" + (f"/{parts[1]}" if len(parts) > 2 else "")
    return first if "/" in page else "(site)"


def report(res: dict, since: dict | None, show: int) -> int:
    probs = [tuple(p) for p in res["problems"]]
    if since is not None:
        before = {tuple(p) for p in since["problems"]}
        now = set(probs)
        new = [p for p in probs if p not in before]
        fixed = [p for p in since["problems"] if tuple(p) not in now]
        print(f"{res['where']}: {res['pages']} pages; {len(new)} new problems, {len(fixed)} fixed "
              f"(was {len(before)}, now {len(now)})")
        for title, rows in (("NEW", new), ("FIXED", fixed)):
            by = Counter(p[0] for p in rows)
            if rows:
                print(f"\n{title}: " + ", ".join(f"{k} {n}" for k, n in by.most_common()))
                for p in rows[:show]:
                    print(f"  {p[0]:13} {p[1]}  {p[2]}")
                if len(rows) > show:
                    print(f"  ... and {len(rows) - show} more")
        return 1 if any(SEVERITY[p[0]] == "error" for p in new) else 0

    table: dict[str, Counter] = defaultdict(Counter)
    for k, page, _ in probs:
        table[harness_of(page)][k] += 1
    kinds = [k for k in SEVERITY if any(k in c for c in table.values())]
    print(f"{res['where']}: {res['pages']} pages, {len(probs)} problems")
    if kinds:
        w = max(len(h) for h in table) + 2
        print("\n" + "".ljust(w) + "".join(k[:12].rjust(13) for k in kinds))
        for h in sorted(table):
            print(h.ljust(w) + "".join(str(table[h][k] or "").rjust(13) for k in kinds))
        for k in kinds:
            rows = [p for p in probs if p[0] == k]
            print(f"\n{k} ({SEVERITY[k]}), {len(rows)}:")
            for p in rows[:show]:
                print(f"  {p[1]}  {p[2]}")
            if len(rows) > show:
                print(f"  ... and {len(rows) - show} more")
    return 1 if any(SEVERITY[p[0]] == "error" for p in probs) else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("where", help="built site folder, or the live site's URL")
    ap.add_argument("only", nargs="*", help="agent slugs (default: all)")
    ap.add_argument("--save", help="write the problems to this JSON file")
    ap.add_argument("--since", help="compare with a JSON file from --save; show only the difference")
    ap.add_argument("--show", type=int, default=8, help="examples to print per kind")
    ap.add_argument("--jobs", type=int, default=16, help="parallel requests (live site)")
    ap.add_argument("--expect-commit", default="", help="(live) the commit the site should be built from")
    a = ap.parse_args()
    res = run(a.where, a.only, a.jobs, a.expect_commit)
    if a.save:
        Path(a.save).write_text(json.dumps(res, indent=0))
    since = json.loads(Path(a.since).read_text()) if a.since else None
    if since is not None and a.only:
        # compare like with like: only the harnesses checked this time
        since["problems"] = [p for p in since["problems"] if p[1].split("/", 1)[0] in a.only]
    return report(res, since, a.show)


if __name__ == "__main__":
    sys.exit(main())
