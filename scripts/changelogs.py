#!/usr/bin/env python3
"""Collect every harness's changelog into changelogs/<slug>.json.

Each harness publishes its release notes its own way, so `changelog:` in
sources.yaml says where to look:

  kind: mirror           a page this repo already mirrors (mirror/<slug>/<page>)
  kind: github_file      a changelog file in a GitHub repo (sparse git clone)
  kind: github_releases  the repo's GitHub releases (REST API)

The text is split into one entry per version: {version, date, title, group,
url, md}. `version_re` is a regex for the line that starts a version (named
groups `version`, optional `date`, `title`, and `sub`, which puts the version
in its own group named by `sub_format`); `group_re` marks a heading that
starts a group of versions (Antigravity lists several products).

Caching: a file source is skipped when the repo's commit hasn't moved, a
releases source is read every run (notes get edited after release; it's a few cheap
GraphQL calls), and a mirror source is skipped when the page is unchanged. Output is
only rewritten when the versions themselves changed, so nothing churns.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import urljoin

import yaml

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "changelogs"
MIRROR = ROOT / "mirror"
FORCE = bool(os.environ.get("SYNC_NO_CACHE"))
TOKEN = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
UA = "harness-docs-changelogs (+https://github.com/jaykv/docs)"

DATE_FORMATS = ("%Y-%m-%d", "%B %d, %Y", "%b %d, %Y", "%d %B %Y", "%B %d %Y")


def parse_date(text: str) -> str | None:
    t = re.sub(r"[*_`]", "", text or "").strip()
    t = re.sub(r"(\d)(st|nd|rd|th)\b", r"\1", t)
    m = re.search(r"\d{4}-\d{2}-\d{2}", t)
    if m:
        return m.group(0)
    for f in DATE_FORMATS:
        try:
            return dt.datetime.strptime(t, f).date().isoformat()
        except ValueError:
            pass
    return None


def load(slug: str) -> dict:
    p = OUT / f"{slug}.json"
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def save(slug: str, data: dict, prev: dict) -> bool:
    """Write only when the entries changed; keep the old `updated` otherwise."""
    if prev.get("versions") == data["versions"] and prev.get("source") == data["source"]:
        if prev.get("cache") != data.get("cache"):
            prev["cache"] = data.get("cache")
            (OUT / f"{slug}.json").write_text(dump(prev), encoding="utf-8")
        return False
    data["updated"] = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    (OUT / f"{slug}.json").write_text(dump(data), encoding="utf-8")
    return True


def dump(d: dict) -> str:
    return json.dumps(d, ensure_ascii=False, indent=1) + "\n"


# --------------------------------------------------------------------------
# Splitting a Markdown changelog into versions
# --------------------------------------------------------------------------

def split_markdown(text: str, cfg: dict, base_url: str) -> list[dict]:
    vre = re.compile(cfg["version_re"])
    gre = re.compile(cfg["group_re"]) if cfg.get("group_re") else None
    skip = [re.compile(s) for s in cfg.get("skip", [])]
    date_next = cfg.get("date_next_line", False)
    lines = text.splitlines()
    out: list[dict] = []
    cur: dict | None = None
    group = None
    in_fence = False
    for line in lines:
        if line.lstrip().startswith(("```", "~~~")):
            in_fence = not in_fence
        if not in_fence:
            g = gre.match(line) if gre else None
            if g:
                group = g.group("group").strip()
                if cur:
                    out.append(cur)
                cur = None
                continue
            m = vre.match(line)
            if m:
                if cur:
                    out.append(cur)
                gd = m.groupdict()
                ver = gd["version"].strip()
                sub = (gd.get("sub") or "").strip()
                cur = {"version": ver, "date": parse_date(gd.get("date") or ""),
                       "title": (gd.get("title") or "").strip() or None,
                       "group": cfg.get("sub_format", "{sub}").format(sub=sub) if sub else group, "url": None, "_lines": [],
                       "_want_date": date_next and not gd.get("date")}
                link = re.search(r"\]\(([^)\s]+)", line)
                if link:
                    cur["url"] = urljoin(base_url, link.group(1))
                if any(s.search(ver) for s in skip):
                    cur["_skip"] = True
                continue
        if cur is None:
            continue
        if cur.get("_want_date") and line.strip():
            d = parse_date(line)
            if d:
                cur["date"] = d
                cur["_want_date"] = False
                continue
            if len(cur["_lines"]) > 6 or not re.fullmatch(r"\s*\**\s*(latest|new)\s*\**\s*", line, re.I):
                cur["_want_date"] = False
            else:
                continue  # a "Latest" badge before the date
        cur["_lines"].append(line)
    if cur:
        out.append(cur)
    res = []
    for e in out:
        if e.pop("_skip", False):
            e.pop("_lines")
            continue
        e.pop("_want_date", None)
        body = e.pop("_lines")
        if cfg.get("title_first_heading"):
            first = next((i for i, l in enumerate(body) if l.strip()), None)
            h = re.match(r"^#{2,6}\s+(.+?)\s*#*\s*$", body[first]) if first is not None else None
            if h and not e["title"]:
                e["title"] = h.group(1)
                body = body[first + 1:]
        e["md"] = "\n".join(body).strip("\n")
        res.append(e)
    return res


# --------------------------------------------------------------------------
# Sources
# --------------------------------------------------------------------------

def from_mirror(slug: str, cfg: dict, prev: dict) -> dict | None:
    mdir = MIRROR / slug
    man = json.loads((mdir / "_manifest.json").read_text(encoding="utf-8"))
    entry = next((f for f in man.get("files", []) if f.get("path") == cfg["page"]), None)
    path = mdir / cfg["page"]
    if not path.exists():
        print(f"  {slug}: {cfg['page']} isn't mirrored", file=sys.stderr)
        return None
    text = path.read_text(encoding="utf-8")
    key = hashlib.sha256((text + json.dumps(cfg, sort_keys=True)).encode()).hexdigest()[:16]
    if not FORCE and prev.get("cache") == key:
        print(f"  {slug}: unchanged (page hash)")
        return None
    url = re.sub(r"\.md$", "", (entry or {}).get("url") or "")
    versions = split_markdown(text, cfg, url)
    for v in versions:
        v["url"] = v["url"] or url
    return {"source": {"kind": "mirror", "url": url, "label": "the official changelog page"},
            "cache": key, "versions": versions}


def git_head(repo: str, ref: str | None) -> str | None:
    try:
        r = subprocess.run(["git", "ls-remote", f"https://github.com/{repo}", ref or "HEAD"],
                           capture_output=True, text=True, timeout=60, check=True)
        return r.stdout.split()[0] if r.stdout.strip() else None
    except (subprocess.SubprocessError, IndexError):
        return None


def from_github_file(slug: str, cfg: dict, prev: dict) -> dict | None:
    repo, path, ref = cfg["repo"], cfg["path"], cfg.get("ref")
    head = git_head(repo, ref)
    key = f"{head}:{hashlib.sha256(json.dumps(cfg, sort_keys=True).encode()).hexdigest()[:8]}"
    if not FORCE and head and prev.get("cache") == key:
        print(f"  {slug}: unchanged (commit {head[:7]})")
        return None
    tmp = Path(tempfile.mkdtemp(prefix="cl-"))
    try:
        cmd = ["git", "clone", "-q", "--depth", "1", "--filter=blob:none", "--sparse"]
        if ref:
            cmd += ["--branch", ref]
        subprocess.run(cmd + [f"https://github.com/{repo}", str(tmp / "r")], check=True, timeout=300)
        subprocess.run(["git", "-C", str(tmp / "r"), "sparse-checkout", "set", "--no-cone", "/" + path],
                       check=True, timeout=300)
        text = (tmp / "r" / path).read_text(encoding="utf-8")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    blob = f"https://github.com/{repo}/blob/{ref or 'HEAD'}/{path}"
    versions = split_markdown(text, cfg, blob)
    for v in versions:
        v["url"] = v["url"] or blob
    if cfg.get("release_dates"):
        dates = {}
        try:
            rels = (releases_gql(repo, cfg.get("max_pages", 3)) if TOKEN
                    else releases(repo, cfg.get("max_pages", 3))[0] or [])
        except (urllib.error.URLError, OSError, ValueError, RuntimeError) as e:
            print(f"  {slug}: no release dates ({e})", file=sys.stderr)
            rels = []
            key = None  # try again next run
        for r in rels:
            if r.get("published_at"):
                dates[r["tag_name"].lstrip("v")] = r["published_at"][:10]
        for v in versions:
            v["date"] = v["date"] or dates.get(v["version"].lstrip("v"))
    return {"source": {"kind": "github_file", "url": blob, "label": f"{path} in {repo}"},
            "cache": key, "versions": versions}


def api(url: str, etag: str | None = None):
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json", "User-Agent": UA,
                                               "X-GitHub-Api-Version": "2022-11-28"})
    if TOKEN:
        req.add_header("Authorization", f"Bearer {TOKEN}")
    if etag:
        req.add_header("If-None-Match", etag)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read().decode("utf-8")), r.headers.get("ETag"), r.status
    except urllib.error.HTTPError as e:
        if e.code == 304:
            return None, etag, 304
        raise


def releases(repo: str, pages: int, etag: str | None = None) -> tuple[list | None, str | None]:
    """All releases (newest first), up to `pages` pages of 100.
    Returns (None, etag) when the first page is unchanged since `etag`."""
    out = []
    first_etag = None
    for p in range(1, pages + 1):
        data, tag, status = api(f"https://api.github.com/repos/{repo}/releases?per_page=100&page={p}",
                                etag if p == 1 else None)
        if p == 1:
            first_etag = tag
            if status == 304:
                return None, etag
        out += data or []
        if not data or len(data) < 100:
            break
    return out, first_etag


GH_REF = re.compile(r"(?<![\w/&#\[])#(\d{2,7})\b(?!\]\()")


def tidy_release_body(body: str, version: str, repo: str) -> str:
    body = (body or "").replace("\r\n", "\n").strip()
    lines = body.split("\n")
    # a leading H1 that only repeats the release's name
    if lines and lines[0].startswith("# ") and version.lstrip("v") in lines[0]:
        lines = lines[1:]
    body = "\n".join(lines).strip()
    body = re.sub(r"<!--.*?-->", "", body, flags=re.S)
    return GH_REF.sub(lambda m: f"[#{m.group(1)}](https://github.com/{repo}/pull/{m.group(1)})", body)


GQL = """query($owner: String!, $name: String!, $after: String) {
  repository(owner: $owner, name: $name) {
    releases(first: 100, after: $after, orderBy: {field: CREATED_AT, direction: DESC}) {
      pageInfo { hasNextPage endCursor }
      nodes { tagName name publishedAt createdAt isPrerelease isDraft url description }
    }
  }
}"""


def releases_gql(repo: str, pages: int) -> list[dict]:
    """Releases through GraphQL, which leaves out the asset lists that make
    REST pages huge (a page of Codex releases is ~30 MB over REST)."""
    owner, name = repo.split("/", 1)
    out, after = [], None
    for _ in range(pages):
        body = json.dumps({"query": GQL, "variables": {"owner": owner, "name": name, "after": after}}).encode()
        req = urllib.request.Request("https://api.github.com/graphql", data=body, method="POST",
                                     headers={"Authorization": f"Bearer {TOKEN}", "User-Agent": UA,
                                              "Content-Type": "application/json"})
        for attempt in range(3):
            try:
                with urllib.request.urlopen(req, timeout=90) as r:
                    data = json.loads(r.read().decode("utf-8"))
                break
            except (urllib.error.URLError, OSError) as e:
                if attempt == 2:
                    raise
                print(f"  {repo}: retrying ({e})", file=sys.stderr)
        if data.get("errors"):
            raise RuntimeError(data["errors"][0].get("message"))
        rel = data["data"]["repository"]["releases"]
        out += [{"tag_name": n["tagName"], "name": n["name"], "published_at": n["publishedAt"],
                 "created_at": n["createdAt"], "prerelease": n["isPrerelease"], "draft": n["isDraft"],
                 "html_url": n["url"], "body": n["description"]} for n in rel["nodes"]]
        if not rel["pageInfo"]["hasNextPage"]:
            break
        after = rel["pageInfo"]["endCursor"]
    return out


def from_github_releases(slug: str, cfg: dict, prev: dict) -> dict | None:
    """Release notes change after publishing (they get edited), so these are
    read every run; one GraphQL call per 100 releases is cheap, and the file is
    only rewritten when a version's notes actually changed."""
    repo = cfg["repo"]
    tre = re.compile(cfg.get("tag_re", r"^v?\d"))
    pages = cfg.get("max_pages", 3)
    rels = releases_gql(repo, pages) if TOKEN else (releases(repo, pages)[0] or [])
    versions = []
    for r in rels:
        tag = r.get("tag_name") or ""
        m = tre.search(tag)
        if r.get("draft") or (r.get("prerelease") and not cfg.get("prereleases")) or not m:
            continue
        ver = (m.groupdict().get("version") if m.groupdict() else None) or re.sub(r"^v", "", tag)
        name = (r.get("name") or "").strip()
        # keep only what the name adds after the version, e.g. "The Olympus Release"
        title = name.split(ver, 1)[1] if ver in name else ("" if name in (tag, "") else name)
        title = re.sub(r"^[\s\-–—:|]+", "", title).strip() or None
        versions.append({"version": ver, "date": (r.get("published_at") or r.get("created_at") or "")[:10] or None,
                         "title": title, "group": None, "url": r.get("html_url"),
                         "md": tidy_release_body(r.get("body"), ver, repo)})
        if cfg.get("max_versions") and len(versions) >= cfg["max_versions"]:
            break
    return {"source": {"kind": "github_releases", "url": f"https://github.com/{repo}/releases",
                       "label": f"GitHub releases of {repo}"},
            "cache": None, "versions": versions}


KINDS = {"mirror": from_mirror, "github_file": from_github_file, "github_releases": from_github_releases}


def main(argv: list[str]) -> int:
    cfg = yaml.safe_load((ROOT / "sources.yaml").read_text())["harnesses"]
    OUT.mkdir(exist_ok=True)
    wanted = set(argv)
    failed = 0
    for slug, src in cfg.items():
        cl = src.get("changelog")
        if not cl or not src.get("enabled", True) or (wanted and slug not in wanted):
            continue
        prev = load(slug)
        try:
            data = KINDS[cl["kind"]](slug, cl, prev)
        except Exception as e:  # keep the last good copy; one source mustn't sink the rest
            print(f"  {slug}: failed ({e.__class__.__name__}: {e})", file=sys.stderr)
            failed += 1
            continue
        if data is None:
            continue
        data = {"slug": slug, "name": src["name"], **data}
        if not data["versions"]:
            print(f"  {slug}: no versions found, keeping the previous copy", file=sys.stderr)
            failed += 1
            continue
        changed = save(slug, data, prev)
        v = data["versions"][0]
        print(f"  {slug}: {len(data['versions'])} versions, latest {v['version']} ({v['date']})"
              f"{'' if changed else ', no change'}")
    # drop files of harnesses that no longer have a changelog
    keep = {s for s, v in cfg.items() if v.get("changelog")}
    for p in OUT.glob("*.json"):
        if p.stem not in keep and not wanted:
            p.unlink()
    return 1 if failed and failed == len([s for s in cfg if cfg[s].get("changelog")]) else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
