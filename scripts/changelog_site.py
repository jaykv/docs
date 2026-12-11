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


def order_groups(versions: list[dict], first: list[str] | None) -> list[dict]:
    """Products named in the changelog's group_order come first, in that order;
    the rest keep the order they have on the source page."""
    if not first or not any(v.get("group") for v in versions):
        return versions
    rank = {g: i for i, g in enumerate(first)}
    seen: dict[str, int] = {}
    for v in versions:
        seen.setdefault(v.get("group") or "", len(seen))
    return sorted(versions, key=lambda v: (rank.get(v.get("group") or "", len(rank)),
                                           seen[v.get("group") or ""]))


def gslug(g: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", g.lower()).strip("-")


def version_md(slug: str, name: str, v: dict, newer: dict | None, older: dict | None, source: dict) -> str:
    """One release as a Markdown file with YAML front matter."""
    def q(x):
        return json.dumps(x, ensure_ascii=False)
    fm = ["---", f"harness: {slug}", f"name: {q(name)}"]
    if v.get("group"):
        fm.append(f"product: {q(v['group'])}")
    fm.append(f"version: {q(v['version'])}")
    if v.get("date"):
        fm.append(f"date: {v['date'][:10]}")
    if v.get("title"):
        fm.append(f"title: {q(v['title'])}")
    fm.append(f"newer: {anchor(newer) + '.md' if newer else 'null'}")
    fm.append(f"older: {anchor(older) + '.md' if older else 'null'}")
    fm.append(f"html: ./#{anchor(v)}")
    fm.append(f"source: {q(v.get('url') or source.get('url', ''))}")
    fm.append("---")
    head = f"# {v.get('group') or name} {v['version']}"
    if v.get("title"):
        head += f": {v['title']}"
    body = (v.get("md") or "").strip() or "_No notes were published for this version._"
    return "\n".join(fm) + "\n\n" + head + "\n\n" + body + "\n"


def write_agent_files(dest: Path, slug: str, name: str, d: dict, versions: list[dict]) -> None:
    """changelog/<slug>/: <anchor>.md per version, latest.md, versions.json,
    llms.txt and llms-full.txt, so an agent can read any release as text."""
    hd = dest / slug
    groups: dict[str, list[dict]] = {}
    for v in versions:
        groups.setdefault(v.get("group") or "", []).append(v)
    # newer/older run within one product, which is what an agent usually wants
    nbr: dict[str, tuple] = {}
    for g, vs in groups.items():
        for i, v in enumerate(vs):
            nbr[anchor(v)] = (vs[i - 1] if i else None, vs[i + 1] if i + 1 < len(vs) else None)
    for v in versions:
        newer, older = nbr[anchor(v)]
        (hd / f"{anchor(v)}.md").write_text(version_md(slug, name, v, newer, older, d["source"]), encoding="utf-8")
    latest = versions[0]
    shutil.copyfile(hd / f"{anchor(latest)}.md", hd / "latest.md")
    for g, vs in groups.items():
        if g:
            shutil.copyfile(hd / f"{anchor(vs[0])}.md", hd / f"{gslug(g)}-latest.md")
    (hd / "versions.json").write_text(json.dumps({
        "harness": slug, "name": name, "updated": d.get("updated"),
        "versions": [{"version": v["version"], "product": v.get("group"), "date": v.get("date"),
                      "title": v.get("title"), "md": f"{anchor(v)}.md", "html": f"./#{anchor(v)}"}
                     for v in versions]}, indent=1, ensure_ascii=False), encoding="utf-8")
    lines = [f"# {name} changelog", "",
             f"> {len(versions)} releases of {name}" + (f" across {len(groups)} products" if len(groups) > 1 else "")
             + ", newest first. Each release is a Markdown file with YAML front matter"
             " (version, date, product, and the `newer`/`older` file names, so you can walk the history).", "",
             "Quick links:",
             f"- [Latest release]({'latest.md'})"]
    for g, vs in groups.items():
        if g:
            lines.append(f"- [Latest {g}]({gslug(g)}-latest.md): {vs[0]['version']}")
    lines += ["- [All versions as JSON](versions.json): version, product, date, title and file for each",
              "- [Every release in one file](llms-full.txt)",
              f"- [{name} docs](../../{slug}/llms.txt)",
              "", "File names: `<product>-v<version>.md` for harnesses with several products,"
              " otherwise `v<version>.md`, e.g. `" + anchor(latest) + ".md`.", ""]
    for g, vs in groups.items():
        if g:
            lines += [f"## {g}", ""]
        elif len(groups) > 1:
            lines += ["## Other", ""]
        else:
            lines += ["## Releases", ""]
        for v in vs:
            bits = [x for x in (v.get("date", "") and v["date"][:10], v.get("title")) if x]
            lines.append(f"- [{v['version']}]({anchor(v)}.md)" + (": " + " · ".join(bits) if bits else ""))
        lines.append("")
    (hd / "llms.txt").write_text("\n".join(lines), encoding="utf-8")
    (hd / "llms-full.txt").write_text("\n\n".join(
        (hd / f"{anchor(v)}.md").read_text(encoding="utf-8") for v in versions), encoding="utf-8")


def write_index_agent_files(dest: Path, harnesses: list[dict], recent: list[dict]) -> None:
    lines = ["# Harness changelogs", "",
             "> Release notes of every AI coding-agent harness in this mirror, as plain Markdown."
             " All links are relative to this file.", "",
             "How to navigate:",
             "- `<harness>/llms.txt`: every release of one harness, newest first, grouped by product.",
             "- `<harness>/latest.md`: its newest release. `<harness>/<product>-latest.md` for one product.",
             "- `<harness>/<anchor>.md`: one release, e.g. `antigravity/antigravity-cli-v1.0.0.md`"
             " or `claude-code/v2.1.0.md`. Its front matter names the `newer` and `older` files.",
             "- `<harness>/versions.json`: the version list as JSON.",
             "- `latest.md`: the newest release of every harness in one file.", "",
             "## Harnesses", ""]
    for h in harnesses:
        lines.append(f"- [{h['name']}]({h['slug']}/llms.txt): {h['count']} releases, latest "
                     f"[{h['latest']['version']}]({h['slug']}/{h['latest_id']}.md)"
                     + (f" on {h['latest']['date'][:10]}" if h['latest'].get('date') else "")
                     + (f"; products: {', '.join(h['groups'])}" if h["groups"] else ""))
    lines += ["", "## Newest releases", ""]
    for r in recent[:25]:
        lines.append(f"- {r['date'][:10]} [{r['name']} {(r['group'] + ' ') if r.get('group') else ''}{r['version']}]"
                     f"({r['slug']}/{r['id']}.md)" + (f": {r['title']}" if r.get("title") else ""))
    (dest / "llms.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")
    parts = ["# Newest release of every harness", ""]
    for h in harnesses:
        parts.append(f"<!-- {h['slug']}/{h['latest_id']}.md -->")
        parts.append((dest / h["slug"] / f"{h['latest_id']}.md").read_text(encoding="utf-8"))
    (dest / "latest.md").write_text("\n".join(parts), encoding="utf-8")


def build_changelogs(out: Path, cfg: dict, built_at: str, md_factory, pygments_css: str,
                     hb_items: list | None = None) -> int:
    data = {}
    for slug, src in cfg.items():
        p = ROOT / "changelogs" / f"{slug}.json"
        if src.get("enabled", True) and src.get("changelog") and p.exists():
            data[slug] = json.loads(p.read_text(encoding="utf-8"))
            data[slug]["versions"] = order_groups(data[slug]["versions"],
                                                  (src.get("changelog") or {}).get("group_order"))
    if not data:
        return 0
    dest = out / "changelog"
    shutil.rmtree(dest, ignore_errors=True)
    dest.mkdir(parents=True)
    shutil.copytree(THEME / "assets", dest / "_assets")
    (dest / "_assets" / "pyg.css").write_text(pygments_css, encoding="utf-8")
    env = Environment(loader=FileSystemLoader([str(THEME), str(ROOT / "themes" / "_shared")]),
                      autoescape=select_autoescape(["html"]))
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
        harnesses=harnesses, recent=recent[:40], built=built_at, root="../", here="",
        hb={"base": "../", "mode": "changelog", "current": None, "items": hb_items or []}), encoding="utf-8")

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
                page_dir=page_dir, built=built_at, source=d["source"], updated=d.get("updated", ""),
                hb={"base": up + "../../", "mode": "changelog", "current": slug, "items": hb_items or []}),
                encoding="utf-8")
            total += 1
        write_agent_files(dest, slug, src["name"], d, versions)
    write_index_agent_files(dest, harnesses, recent)
    return total

