#!/usr/bin/env python3
"""Turn mirror/ into a Zensical project in build/.

mirror/<slug>/      untouched upstream files (exact mirror)
build/docs/<slug>/  render-ready copy: MDX components -> Zensical syntax,
                    site-absolute links -> relative links, source banner
build/docs/index.md front page (from theme/index.md.j2)
build/zensical.toml theme/zensical.base.toml + generated nav

Usage:  python scripts/build.py && (cd build && zensical build --clean)
"""
from __future__ import annotations

import datetime as dt
import json
import os
import posixpath
import re
import shutil
import sys
from pathlib import Path
from urllib.parse import urldefrag, urljoin

import yaml

ROOT = Path(__file__).resolve().parent.parent
MIRROR = ROOT / "mirror"
THEME = ROOT / "theme"
BUILD = ROOT / "build"
DOCS = BUILD / "docs"

sys.path.insert(0, str(Path(__file__).parent))
from mdx import convert  # noqa: E402

DOC_EXT = {".md", ".mdx", ".markdown"}


# --------------------------------------------------------------------------
# titles & front matter
# --------------------------------------------------------------------------

FM_RE = re.compile(r"\A---\s*\n(.*?)\n---\s*\n", re.S)


def split_front_matter(text: str) -> tuple[dict, str, str]:
    m = FM_RE.match(text)
    if not m:
        return {}, "", text
    try:
        fm = yaml.safe_load(m.group(1)) or {}
        if not isinstance(fm, dict):
            fm = {}
    except yaml.YAMLError:
        fm = {}
    return fm, m.group(0), text[m.end():]


def guess_title(text: str, fallback: str) -> str:
    fm, _, body = split_front_matter(text)
    for key in ("title", "sidebar_label", "nav_title"):
        if isinstance(fm.get(key), str) and fm[key].strip():
            return fm[key].strip()
    in_fence = False
    for line in body.splitlines():
        if line.lstrip().startswith(("```", "~~~")):
            in_fence = not in_fence
        if not in_fence and line.startswith("# "):
            t = re.sub(r"[`*_]|<[^>]+>|\{#[^}]*\}", "", line[2:]).strip()
            if t:
                return t
    name = Path(fallback).stem
    if name.lower() in ("index", "readme"):
        name = Path(fallback).parent.name or "Overview"
        if name in ("", "."):
            name = "Overview"
    return name.replace("-", " ").replace("_", " ").strip().capitalize()


# --------------------------------------------------------------------------
# link rewriting (llms sources: absolute site links -> local files)
# --------------------------------------------------------------------------

MD_LINK_RE = re.compile(r"(\]\()(<?)([^)\s>]+)(>?)((?:\s+\"[^\"]*\")?\))")
HREF_RE = re.compile(r'(href=")([^"]+)(")')


def norm_url(u: str) -> str:
    u = u.split("?", 1)[0].rstrip("/")
    for ext in (".md", ".mdx", ".html"):
        if u.endswith(ext):
            u = u[: -len(ext)]
    if u.endswith("/index"):
        u = u[: -len("/index")]
    return u


def make_rewriter(page_url: str, page_path: str, url_map: dict[str, str]):
    here = posixpath.dirname(page_path)

    def fix(target: str) -> str:
        if target.startswith(("#", "mailto:", "data:")):
            return target
        if re.match(r"^[a-z][a-z0-9+.-]*:", target) and not target.startswith(("http://", "https://")):
            return target
        absu, frag = urldefrag(urljoin(page_url, target))
        local = url_map.get(norm_url(absu))
        if not local:
            return target if target.startswith("http") else absu
        rel = posixpath.relpath(local, here or ".")
        return rel + (f"#{frag}" if frag else "")

    def sub_md(m: re.Match) -> str:
        return m.group(1) + m.group(2) + fix(m.group(3)) + m.group(4) + m.group(5)

    def sub_href(m: re.Match) -> str:
        return m.group(1) + fix(m.group(2)) + m.group(3)

    def rewrite(text: str) -> str:
        out, in_fence = [], False
        for line in text.split("\n"):
            if line.lstrip().startswith(("```", "~~~")):
                in_fence = not in_fence
            if not in_fence:
                line = MD_LINK_RE.sub(sub_md, line)
                line = HREF_RE.sub(sub_href, line)
            out.append(line)
        return "\n".join(out)

    return rewrite


# --------------------------------------------------------------------------
# nav
# --------------------------------------------------------------------------

def nav_from_llms(slug: str, files: list[dict]) -> list:
    """Group pages by the llms.txt headings they were listed under."""
    root: list = []
    groups: dict[tuple, list] = {(): root}
    for f in files:
        section = tuple(f.get("section") or [])
        # the top heading is usually the product name; skip single-root wrappers
        key: tuple = ()
        parent = root
        for s in section:
            key = key + (s,)
            if key not in groups:
                lst: list = []
                parent.append({s: lst})
                groups[key] = lst
            parent = groups[key]
        parent.append({f["title"]: f"{slug}/{f['path']}"})
    # collapse wrappers that hold exactly one group
    while len(root) == 1 and isinstance(root[0], dict):
        (only,) = root[0].values()
        if isinstance(only, list) and only and all(isinstance(x, dict) for x in only):
            root = only
        else:
            break
    return root


def page_order(p: Path) -> float:
    """nav_order / sidebar_position / weight from front matter, if any."""
    target = p if p.is_file() else next(
        (p / n for n in ("index.md", "README.md") if (p / n).exists()), None)
    if not target or target.suffix != ".md":
        return 1e9
    fm, _, _ = split_front_matter(target.read_text(encoding="utf-8", errors="replace")[:4000])
    for k in ("nav_order", "sidebar_position", "order", "weight", "position"):
        try:
            return float(fm[k])
        except (KeyError, TypeError, ValueError):
            continue
    return 1e9


def sort_key(p: Path) -> tuple:
    name = p.stem.lower()
    first = p.is_file() and name in ("index", "readme")
    intro = name in ("overview", "intro", "introduction", "get-started",
                     "getting-started", "quickstart", "installation")
    return (0 if first else 1, page_order(p), 0 if intro else 1,
            0 if p.is_file() else 1, name)


def nav_from_tree(slug: str, base: Path, titles: dict[str, str]) -> list:
    def walk(d: Path) -> list:
        items: list = []
        for p in sorted(d.iterdir(), key=sort_key):
            if p.name.startswith(("_", ".")):
                continue
            if p.is_dir():
                sub = walk(p)
                if sub:
                    items.append({p.name.replace("-", " ").replace("_", " ").title(): sub})
            elif p.suffix.lower() == ".md":
                rel = p.relative_to(base).as_posix()
                items.append({titles.get(rel, p.stem): f"{slug}/{rel}"})
        return items
    return walk(base)


def toml_nav(items: list, indent: int = 1) -> str:
    pad = "  " * indent
    lines = []
    for it in items:
        if isinstance(it, str):
            lines.append(f"{pad}{json.dumps(it)},")
            continue
        ((k, v),) = it.items()
        if isinstance(v, list):
            lines.append(f"{pad}{{ {json.dumps(k)} = [")
            lines.append(toml_nav(v, indent + 1))
            lines.append(f"{pad}] }},")
        else:
            lines.append(f"{pad}{{ {json.dumps(k)} = {json.dumps(v)} }},")
    return "\n".join(lines)


# --------------------------------------------------------------------------

SEARCH_WORD_LIMIT = 12000   # Zensical's index caps a section at 16384 tokens


def guard_search(text: str, where: str) -> str:
    """Keep pages with one giant section out of the search index instead of
    failing the whole build."""
    biggest, words, in_fence = 0, 0, False
    for line in text.split("\n"):
        if line.lstrip().startswith(("```", "~~~")):
            in_fence = not in_fence
        if not in_fence and re.match(r"^#{1,6} ", line):
            biggest, words = max(biggest, words), 0
        words += len(line.split())
    biggest = max(biggest, words)
    if biggest <= SEARCH_WORD_LIMIT:
        return text
    print(f"   ! {where}: a section has {biggest} words; excluded from search")
    fm, fm_raw, rest = split_front_matter(text)
    fm = dict(fm)
    fm["search"] = {**(fm.get("search") or {}), "exclude": True}
    return "---\n" + yaml.safe_dump(fm, sort_keys=False, allow_unicode=True) + "---\n" + rest


def banner(src: dict, upstream: str, converted: bool) -> str:
    note = " · converted from HTML" if converted else ""
    return (
        f'<div class="mirror-src" markdown>\n\n'
        f'Mirrored from [{src["name"]}]({upstream}){note} · '
        f'[official docs]({src["homepage"]})\n\n</div>\n\n'
    )


def build_harness(slug: str, src: dict) -> dict | None:
    mdir = MIRROR / slug
    man_path = mdir / "_manifest.json"
    if not man_path.exists():
        print(f"   (no mirror for {slug} yet; skipped)")
        return None
    manifest = json.loads(man_path.read_text())
    out = DOCS / slug
    out.mkdir(parents=True, exist_ok=True)

    files = manifest["files"]
    by_path = {f["path"]: f for f in files}
    url_map = {norm_url(f["url"]): f["path"].rsplit(".", 1)[0] + ".md"
               for f in files if src["type"] == "llms"}
    titles: dict[str, str] = {}
    warnings = 0

    # copy assets, convert docs
    for p in sorted(mdir.rglob("*")):
        if not p.is_file() or p.name.startswith("_"):
            continue
        rel = p.relative_to(mdir).as_posix()
        if p.suffix.lower() not in DOC_EXT:
            dest = out / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, dest)
            continue
        info = by_path.get(rel, {})
        text = p.read_text(encoding="utf-8", errors="replace")
        out_rel = rel.rsplit(".", 1)[0] + ".md"
        titles[out_rel] = info.get("title") or guess_title(text, rel)
        try:
            body = convert(text, title=titles[out_rel])
        except Exception as e:  # never let one page break the site
            print(f"   ! convert failed for {slug}/{rel}: {e}")
            body, warnings = text, warnings + 1
        if src["type"] == "llms":
            body = make_rewriter(info.get("url", ""), out_rel, url_map)(body)
        else:
            # .mdx links inside git docs point at files we renamed to .md
            body = re.sub(r"(\]\([^)\s]+?)\.mdx(#[^)]*)?\)", r"\1.md\2)", body)
        body = guard_search(body, f"{slug}/{out_rel}")
        fm, fm_raw, rest = split_front_matter(body)
        upstream = info.get("url") or manifest["source"]
        ban = banner(src, upstream, info.get("converted_from_html", False))
        h1 = re.search(r"^# .*\n", rest, re.M)
        if h1 and h1.start() < 400:
            rest = rest[: h1.end()] + "\n" + ban + rest[h1.end():].lstrip("\n")
        else:
            rest = ban + rest
        body = fm_raw + rest
        dest = out / out_rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(body, encoding="utf-8")

    # harness landing page if upstream has none at the root
    if not any((out / n).exists() for n in ("index.md", "README.md")):
        (out / "index.md").write_text(
            f"# {src['name']}\n\n"
            f"Mirror of the [{src['name']} docs]({src['homepage']}) by {src['vendor']}. "
            f"Use the sidebar to browse {manifest['pages']} pages.\n"
        )
        titles["index.md"] = "Overview"

    if src["type"] == "llms":
        ordered = [{**f, "path": f["path"].rsplit(".", 1)[0] + ".md"} for f in files]
        nav = nav_from_llms(slug, ordered)
        if (out / "index.md").exists() and not any(
            f["path"] == "index.md" for f in ordered
        ):
            nav.insert(0, {"About": f"{slug}/index.md"})
    else:
        nav = nav_from_tree(slug, out, titles)

    return {"slug": slug, "src": src, "manifest": manifest, "nav": nav,
            "warnings": warnings}


def fmt_date(iso: str) -> str:
    try:
        return dt.datetime.fromisoformat(iso).strftime("%Y-%m-%d %H:%M UTC")
    except Exception:
        return iso or "never"


def front_page(built: list[dict], cfg: dict) -> str:
    cards = []
    rows = []
    for b in built:
        s, m = b["src"], b["manifest"]
        land = f"{b['slug']}/" + ("index.md" if (DOCS / b["slug"] / "index.md").exists() else "README.md")
        cards.append(
            f"-   **[{s['name']}]({land})**"
            f"\n\n    ---\n\n"
            f"    {s['vendor']} · {m['pages']} pages\n\n"
            f"    [Official docs ↗]({s['homepage']})\n"
        )
        rows.append(
            f"| [{s['name']}]({land}) | {s['vendor']} | {m['pages']} | "
            f"{s['type']} | {fmt_date(m.get('updated', ''))} | {s.get('license', '')} |"
        )
    missing = [cfg[k]["name"] for k in cfg
               if cfg[k].get("enabled", True) and k not in {b["slug"] for b in built}]
    tpl = (THEME / "index.md.tmpl").read_text()
    return (tpl
            .replace("{{CARDS}}", "\n".join(cards))
            .replace("{{ROWS}}", "\n".join(rows))
            .replace("{{TOTAL}}", str(sum(b["manifest"]["pages"] for b in built)))
            .replace("{{COUNT}}", str(len(built)))
            .replace("{{BUILT}}", dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"))
            .replace("{{MISSING}}",
                     ("Not synced yet: " + ", ".join(missing) + ".") if missing else ""))


def main() -> int:
    cfg = yaml.safe_load((ROOT / "sources.yaml").read_text())["harnesses"]
    shutil.rmtree(BUILD, ignore_errors=True)
    DOCS.mkdir(parents=True)

    built = []
    for slug, src in cfg.items():
        if not src.get("enabled", True):
            continue
        print(f"-> {slug}")
        b = build_harness(slug, src)
        if b:
            built.append(b)

    (DOCS / "index.md").write_text(front_page(built, cfg))
    shutil.copytree(THEME / "assets", DOCS / "assets", dirs_exist_ok=True)

    nav = [{"Home": "index.md"}]
    nav += [{b["src"]["name"]: b["nav"]} for b in built]
    base = (THEME / "zensical.base.toml").read_text()
    repo = os.environ.get("GITHUB_REPOSITORY", "")
    owner, _, name = repo.partition("/")
    site_url = os.environ.get("SITE_URL") or (
        f"https://{owner}.github.io/{name}/" if repo else "")
    repo_url = f"https://github.com/{repo}" if repo else ""
    if site_url:
        base = base.replace("{{SITE_URL}}", site_url)
    else:
        base = re.sub(r'^site_url = .*\n', "", base, flags=re.M)
    if repo_url:
        base = base.replace("{{REPO_URL}}", repo_url)
    else:
        base = re.sub(r'^repo_(url|name) = .*\n', "", base, flags=re.M)
    base = base.replace("{{REPO_NAME}}", repo or "harness-docs")
    toml = base.replace("{{NAV}}", "nav = [\n" + toml_nav(nav) + "\n]")
    (BUILD / "zensical.toml").write_text(toml)

    pages = sum(b["manifest"]["pages"] for b in built)
    print(f"built {len(built)} harnesses, {pages} pages -> {BUILD}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
