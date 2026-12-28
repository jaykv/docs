#!/usr/bin/env python3
"""Build one static site per harness, each themed after its official docs.

out/index.html                 landing page: links to every harness site
out/<slug>/...                 that harness's site, pretty URLs (page/index.html)
out/<slug>/_theme/             its CSS/JS/fonts (from themes/<theme>/ + themes/_shared/)
out/<slug>/pagefind/           its own search index (built afterwards by pagefind)

Usage:
    python scripts/site.py --out out [slug ...]
    npx pagefind --site out/<slug>      # once per harness (the workflow does this)
"""
from __future__ import annotations

import argparse
import datetime as dt
import html
import json
import mimetypes
import os
import posixpath
import re
import shutil
import subprocess
import sys
from pathlib import Path
from collections import defaultdict
from urllib.parse import unquote, urljoin, urlsplit

import markdown
import yaml
from bs4 import BeautifulSoup
from jinja2 import Environment, FileSystemLoader, select_autoescape

ROOT = Path(__file__).resolve().parent.parent
MIRROR = ROOT / "mirror"
THEMES = ROOT / "themes"
sys.path.insert(0, str(Path(__file__).parent))
from build import (  # noqa: E402  (shared helpers)
    guess_title, make_rewriter, nav_from_llms, nav_from_tree, norm_url,
    split_front_matter,
)
from mdx import astro_base, convert  # noqa: E402
from changelog_site import build_changelogs  # noqa: E402

DOC_EXT = {".md", ".mdx", ".markdown"}


# --------------------------------------------------------------------------
# paths
# --------------------------------------------------------------------------

def out_dir_for(rel_md: str) -> str:
    """docs path (a/b.md) -> output dir relative to the harness root (a/b/)."""
    p = rel_md.rsplit(".", 1)[0]
    name = posixpath.basename(p).lower()
    parent = posixpath.dirname(p)
    if name in ("index", "readme"):
        return parent + "/" if parent else ""
    return p + "/"


def rel_url(from_dir: str, to_dir: str) -> str:
    """Relative URL from one output dir to another (both '' or 'x/y/')."""
    r = posixpath.relpath(to_dir or ".", from_dir or ".")
    if r == ".":
        return "./"
    return r if r.endswith("/") or "." in posixpath.basename(r) else r + "/"


def up(from_dir: str) -> str:
    depth = len([x for x in from_dir.split("/") if x])
    return "../" * depth or "./"


# --------------------------------------------------------------------------
# markdown
# --------------------------------------------------------------------------

def slugify(value: str, separator: str = "-") -> str:
    value = re.sub(r"<[^>]+>", "", value)
    value = re.sub(r"[^\w\s-]", "", value, flags=re.U).strip().lower()
    return re.sub(r"[\s_-]+", separator, value)


def md_renderer() -> markdown.Markdown:
    return markdown.Markdown(
        extensions=[
            "abbr", "attr_list", "def_list", "footnotes", "md_in_html", "tables",
            "admonition", "toc", "sane_lists",
            "pymdownx.details", "pymdownx.superfences", "pymdownx.highlight",
            "pymdownx.inlinehilite", "pymdownx.tabbed", "pymdownx.tasklist",
            "pymdownx.magiclink", "pymdownx.betterem", "pymdownx.tilde",
            "pymdownx.keys", "pymdownx.mark",
        ],
        extension_configs={
            "toc": {"slugify": slugify, "permalink": False, "toc_depth": "2-4"},
            "pymdownx.highlight": {"css_class": "highlight", "guess_lang": False,
                                   "use_pygments": True, "pygments_lang_class": True},
            "pymdownx.tabbed": {"alternate_style": True},
            "pymdownx.tasklist": {"custom_checkbox": False},
            "pymdownx.magiclink": {"repo_url_shortener": False},
        },
        output_format="html5",
    )


TOC_SKIP = re.compile(r"^(on this page|table of contents|contents)$", re.I)


def toc_from(tokens: list, depth: int = 0, levels: tuple = (2, 3)) -> list[dict]:
    out = []
    for t in tokens:
        if t["level"] in levels and not TOC_SKIP.match(t["name"]):
            out.append({"id": t["id"], "name": html.unescape(re.sub(r"<[^>]+>", "", t["name"])),
                        "html": re.sub(r"</?a\b[^>]*>", "", t.get("html") or html.escape(t["name"])),
                        "level": t["level"]})
        out.extend(toc_from(t.get("children", []), depth + 1, levels))
    return out


# --------------------------------------------------------------------------
# nav
# --------------------------------------------------------------------------

def flatten(nav: list) -> list[tuple[str, str]]:
    out = []
    for it in nav:
        ((k, v),) = it.items()
        if isinstance(v, list):
            out.extend(flatten(v))
        else:
            out.append((k, v))
    return out


def nav_tree(nav: list, slug: str, here: str, page_dirs: dict[str, str]) -> list[dict]:
    """mkdocs-style nav -> [{title, href, active, children, open}] relative to `here`."""
    tree = []
    for it in nav:
        ((title, v),) = it.items()
        if isinstance(v, list):
            kids = nav_tree(v, slug, here, page_dirs)
            tree.append({"title": title, "children": kids,
                         "open": any(k.get("active") or k.get("open") for k in kids)})
        else:
            rel = v.split("/", 1)[1] if "/" in v else v
            target = page_dirs.get(rel)
            if target is None:
                continue
            tree.append({"title": title, "href": rel_url(here, target),
                         "active": target == here})
    return tree


def picture_html(pic: dict | None) -> str:
    """<img> for a picture sync.py read from the rendered page: one per theme
    when the page has a light and a dark version (fix_html swaps in the saved
    copies)."""
    if not pic or not pic.get("light"):
        return ""
    alt = html.escape(pic.get("alt") or "", quote=True)
    light = html.escape(pic["light"], quote=True)
    if not pic.get("dark") or pic["dark"] == pic["light"]:
        return f'<img class="hd-pic" src="{light}" alt="{alt}">'
    dark = html.escape(pic["dark"], quote=True)
    return (f'<img class="hd-pic hd-pic-light" src="{light}" alt="{alt}">'
            f'<img class="hd-pic hd-pic-dark" src="{dark}" alt="{alt}">')


# --------------------------------------------------------------------------
# html post-processing: links, images, code blocks
# --------------------------------------------------------------------------

def fix_html(body: str, src_rel: str, here: str, page_dirs: dict[str, str],
             assets: set[str], upstream_base: str, media: dict[str, str] | None = None,
             page_url: str = "", retabify: bool = False, repo_file_url: str = "",
             link_base: str = "") -> str:
    media = media or {}
    soup = BeautifulSoup(body, "lxml")
    src_dir = posixpath.dirname(src_rel)
    # a Jekyll/Liquid template in raw HTML (aider's home page loops over
    # site.html_pages) can't run here: drop the block; the page list that
    # short section pages get stands in for it
    root = soup.body or soup
    for el in list(root.find_all(True, recursive=False)):
        if el.name in ("pre", "code") or el.find_parent(["pre", "code"]):
            continue
        hrefs = " ".join(a.get("href", "") for a in el.find_all("a", href=True))
        if "{{" in hrefs and re.search(r"\{\{\s*[\w.]+\s*(\||\}\})", hrefs):
            el.decompose()

    def resolve(ref: str) -> str | None:
        """relative ref from the source file -> harness-relative path or None."""
        p = posixpath.normpath(posixpath.join(src_dir, ref))
        return None if p.startswith("..") else p

    for a in soup.find_all("a", href=True):
        href = a["href"]
        if href.startswith(("#", "mailto:", "tel:", "javascript:")) or re.match(r"^[a-z]+://", href):
            if re.match(r"^https?://", href):
                a["target"] = a.get("target", "_blank")
                a["rel"] = "noopener"
            continue
        path, _, frag = href.partition("#")
        path = path.split("?", 1)[0]
        if path.startswith("/") and not path.startswith("//") and upstream_base:
            # site-absolute ("/docs/quick-start/"): under the docs' own base path
            # it is one of our pages; anywhere else it is the original site's
            up = urlsplit(upstream_base)
            bases = ["/" + b.strip("/") + "/" if b.strip("/") else "/" for b in (up.path, link_base) if b]
            bp = next((b for b in bases if (path.rstrip("/") + "/").startswith(b)), None)
            if bp:
                path = path[len(bp):] if len(path) > len(bp) else "index"
                path = "/".join([".."] * src_dir.count("/") + ([".."] if src_dir else []) + [path])
            else:
                a["href"] = f"{up.scheme}://{up.netloc}{href}"
                a["target"] = "_blank"
                a["rel"] = "noopener"
                continue
        target = resolve(path) if path else None
        if target is None:
            if path and repo_file_url:
                # outside the docs folder (`../examples/x.ts`): that file in the repo
                a["href"] = urljoin(repo_file_url, path) + (f"#{frag}" if frag else "")
                a["target"] = "_blank"
                a["rel"] = "noopener"
            continue
        cands = [target]
        if not re.search(r"\.(md|mdx|markdown)$", target):
            base = target.rstrip("/")
            cands += [base + ".md", base + ".mdx", base + "/index.md", base + "/README.md",
                      re.sub(r"\.html?$", ".md", base)]
        for c in cands:
            if c in page_dirs:
                a["href"] = rel_url(here, page_dirs[c]) + (f"#{frag}" if frag else "")
                break
        else:
            if target in assets:
                a["href"] = posixpath.relpath(target, here or ".")
            elif upstream_base:
                a["href"] = upstream_base.rstrip("/") + "/" + path.lstrip("./")
                a["target"] = "_blank"

    def local(url: str) -> str | None:
        # a copy saved by scripts/media.py, so the page works without internet
        f = media.get(url) or media.get(re.sub(r"\\(?=[&_*~#+.!-])", "", url).replace("&amp;", "&"))
        return posixpath.relpath(f, here or ".") if f else None

    for img in soup.find_all(["img", "source", "video"]):
        for attr in ("src", "srcset", "poster"):
            v = img.get(attr)
            if not v or v.startswith("data:"):
                continue
            if attr == "srcset":
                # keep the first candidate that we have a copy of
                cands = [c.strip().split(" ")[0] for c in v.split(",") if c.strip()]
                descs = [" ".join(c.strip().split()[1:]) for c in v.split(",") if c.strip()]
                for c, d in zip(cands, descs):
                    # a git source's own image beside the page (mdBook's "../figures/x.png 2x"),
                    # keeping its density so it draws at the original size
                    t = resolve(c) if not page_url and not re.match(r"^([a-z]+:|/)", c) else None
                    if t and t in assets:
                        img[attr] = posixpath.relpath(t, here or ".") + (" " + d if d else "")
                        break
                    absu = urljoin(page_url or upstream_base, c) if not re.match(r"^[a-z]+:", c) else c
                    if local(absu):
                        img[attr] = local(absu)
                        break
                else:
                    if any(re.match(r"^(https?:)?//|^/", c) for c in cands):
                        del img[attr]       # remote-only: fall back to src
                continue
            if re.match(r"^(https?:)?//", v):
                v2 = ("https:" + v) if v.startswith("//") else v
                if local(v2):
                    img[attr] = local(v2)
                continue
            if v.startswith("/"):
                # site-absolute: our saved copy, else the upstream site
                absu = urljoin(page_url or upstream_base, v)
                if local(absu):
                    img[attr] = local(absu)
                elif upstream_base:
                    parts = urlsplit(upstream_base)
                    img[attr] = f"{parts.scheme}://{parts.netloc}{v}"
                continue
            t = resolve(v.split(" ")[0])
            if t and t in assets:
                img[attr] = posixpath.relpath(t, here or ".")
            elif page_url and local(urljoin(page_url, v)):
                img[attr] = local(urljoin(page_url, v))
        if img.name == "img":
            img["loading"] = "lazy"
        # a saved copy may be a slimmer format than the original (.webm ->
        # .mp4, .png -> .webp): a <source type> must name the copy's format
        got = (img.get("src") or (img.get("srcset") or "").split(" ")[0]) if img.name == "source" else ""
        if got and img.get("type") and "_media/" in got:
            kind = mimetypes.guess_type(got.split("?")[0])[0]
            if kind and kind != img["type"]:
                img["type"] = kind

    # scripts a page loads from a CDN (e.g. a chart library): our saved copy
    for sc in soup.find_all("script", src=True):
        v = sc["src"]
        v2 = ("https:" + v) if v.startswith("//") else v
        if re.match(r"^https?://", v2) and local(v2):
            sc["src"] = local(v2)

    # "**2. Do the thing**" on its own line = a step heading (Mintlify exports)
    for p in soup.find_all("p"):
        kids = [k for k in p.contents if not (isinstance(k, str) and not k.strip())]
        if len(kids) == 1 and getattr(kids[0], "name", None) == "strong":
            m = re.match(r"^(\d{1,2})\.\s+(.+)$", kids[0].get_text().strip())
            if m:
                div = soup.new_tag("div", attrs={"class": "step-head"})
                num = soup.new_tag("span", attrs={"class": "step-num"})
                num.string = m.group(1)
                div.append(num)
                div.append(m.group(2))
                p.replace_with(div)

    # wrap tables for horizontal scroll
    for t in soup.find_all("table"):
        if t.parent and t.parent.name != "div" or "table-wrap" not in (t.parent.get("class") or []):
            w = soup.new_tag("div", attrs={"class": "table-wrap"})
            t.wrap(w)

    # code blocks: language label + copy button hook
    for div in soup.select("div.highlight"):
        code = div.find("code")
        lang = ""
        for c in [*((code.get("class") or []) if code else []), *(div.get("class") or [])]:
            if c.startswith("language-") and not lang:
                lang = c[9:]
        div["data-lang"] = lang
        title = div.find("span", class_="filename")
        if title:
            div["data-title"] = title.get_text()

    if retabify:
        rebuild_tabs(soup)

    body_el = soup.body
    return "".join(str(c) for c in body_el.contents) if body_el else str(soup)


# --------------------------------------------------------------------------

def pygments_css(tmeta: dict) -> str:
    from pygments.formatters import HtmlFormatter
    light = tmeta.get("pygments_light", "default")
    dark = tmeta.get("pygments_dark", "github-dark")
    css = HtmlFormatter(style=light).get_style_defs(".highlight")
    css += "\n" + HtmlFormatter(style=dark).get_style_defs('[data-theme="dark"] .highlight')
    # backgrounds come from the theme, not pygments
    return re.sub(r"(\.highlight\s*\{)[^}]*background[^;]*;", r"\1", css) + "\n.highlight{background:transparent}\n"


def load_theme(name: str) -> tuple[Environment, dict]:
    tdir = THEMES / name
    if not tdir.is_dir():
        raise SystemExit(f"theme {name!r} not found in {THEMES}")
    env = Environment(
        loader=FileSystemLoader([str(tdir), str(THEMES / "_shared")]),
        autoescape=select_autoescape(["html"]),
        trim_blocks=True, lstrip_blocks=True,
    )
    meta = {}
    if (tdir / "theme.yaml").exists():
        meta = yaml.safe_load((tdir / "theme.yaml").read_text()) or {}
    return env, meta


def build_harness(slug: str, src: dict, out: Path, built_at: str, hb_items: list | None = None) -> dict | None:
    mdir = MIRROR / slug
    man_path = mdir / "_manifest.json"
    if not man_path.exists():
        print(f"   (no mirror for {slug}; skipped)")
        return None
    manifest = json.loads(man_path.read_text())
    # the mirror on disk decides how to read it (a source may have switched type)
    src = {**src, "type": manifest.get("type", src["type"])}
    theme_name = src.get("theme", "default")
    env, tmeta = load_theme(theme_name)
    brand = brand_of(mdir)
    site_out = out / slug
    shutil.rmtree(site_out, ignore_errors=True)
    site_out.mkdir(parents=True)

    files = manifest["files"]
    by_path = {f["path"]: f for f in files}
    # tables a page's Markdown leaves out, read from the rendered page by sync.py
    fills = {}
    if (mdir / "_fills.json").exists():
        fills = json.loads((mdir / "_fills.json").read_text())
    fill_re = None
    if src.get("html_fill"):
        alt = "|".join(re.escape(n) for n in src["html_fill"])
        fill_re = re.compile(rf"<(?:{alt})\b[^<]*?/>", re.S)
    # components whose picture sync.py read from the rendered page (html_images)
    pic_re = None
    if src.get("html_images"):
        alt = "|".join(re.escape(n) for n in src["html_images"])
        pic_re = re.compile(rf"<(?:{alt})\b[^<]*?/>", re.S)
    doc_paths = sorted(
        p.relative_to(mdir).as_posix() for p in mdir.rglob("*")
        if p.is_file() and p.suffix.lower() in DOC_EXT
        and not any(part.startswith("_") for part in p.relative_to(mdir).parts)
    )
    # the same official page mirrored twice (llms.txt and the sidebar sweep
    # found it under two URLs): keep the first, redirect the other to it
    dup_of: dict[str, str] = {}
    if manifest.get("type") == "llms":
        first_by_url: dict[str, str] = {}
        for f in manifest["files"]:
            if f["path"] not in doc_paths:
                continue
            k = norm_link(f["url"])
            if k in first_by_url and first_by_url[k] != f["path"]:
                dup_of[f["path"]] = first_by_url[k]
            else:
                first_by_url.setdefault(k, f["path"])
        doc_paths = [d for d in doc_paths if d not in dup_of]
    # README.md and index.md in the same folder: index wins, README becomes a page
    page_dirs: dict[str, str] = {}
    taken: set[str] = set()
    for rel in sorted(doc_paths, key=lambda r: (0 if r.lower().endswith("index.md") else 1, r)):
        d = out_dir_for(rel)
        if d in taken:
            d = rel.rsplit(".", 1)[0] + "/"
        taken.add(d)
        page_dirs[rel] = d
    # .md key for every doc (nav and links use .md paths)
    md_key = {rel.rsplit(".", 1)[0] + ".md": rel for rel in doc_paths}
    for k, rel in md_key.items():
        page_dirs.setdefault(k, page_dirs[rel])

    assets = set()
    for p in mdir.rglob("*"):
        if p.is_file() and p.suffix.lower() not in DOC_EXT and not p.name.startswith("_") \
                and p.relative_to(mdir).parts[0] not in ("_data", "_includes"):   # read at build time, not served
            rel = p.relative_to(mdir).as_posix()
            assets.add(rel)
            dest = site_out / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(p, dest)

    # titles + nav
    titles = {}
    texts = {}
    for rel in doc_paths:
        t = (mdir / rel).read_text(encoding="utf-8", errors="replace")
        texts[rel] = t
        titles[rel] = by_path.get(rel, {}).get("title") or guess_title(t, rel)
    tabs = build_tabs(slug, src, mdir, files, doc_paths, titles)
    descs = {}
    for rel, t in texts.items():
        fm_, _, _ = split_front_matter(t)
        d = fm_.get("description")
        if isinstance(d, str) and d.strip():
            descs[rel] = d.strip()
    page_tab = {}
    # a tab owns its own landing page, even if another tab also links to it
    for ti, tab in enumerate(tabs):
        if tab.get("first"):
            page_tab.setdefault(tab["first"], ti)
    for ti, tab in enumerate(tabs):
        for n in walk_nodes(tab["items"]):
            if n.get("rel") and n["rel"] not in page_tab:
                page_tab[n["rel"]] = ti

    url_map = {norm_url(f["url"]): f["path"] for f in files} if src["type"] == "llms" else {}
    media = {}
    if (mdir / "_media.json").exists():
        media = {u: m["file"] for u, m in json.loads((mdir / "_media.json").read_text()).get("files", {}).items()
                 if m.get("file") and (mdir / m["file"]).exists()}
    tmeta = {**tmeta, "fonts_local": (THEMES / theme_name / "assets" / "fonts" / "fonts.css").exists()}
    hb = {"base": None, "mode": "docs", "current": slug, "items": hb_items or [],
          "has_changelog": any(x["slug"] == slug and x["changelog"] for x in hb_items or [])}
    synced = (manifest.get("updated") or "")[:10]
    md_pages = []   # (rel, here, title, description) for llms.txt
    upstream_base = src.get("site_base") or (src.get("strip") or src["homepage"])
    md = md_renderer()
    pages = []
    first_rel = next((n["rel"] for t in tabs for n in walk_nodes(t["items"]) if n.get("rel")), doc_paths[0])
    home_dir = page_dirs.get("index.md", page_dirs.get("README.md", page_dirs[first_rel]))

    for rel in doc_paths:
        here = page_dirs[rel]
        info = by_path.get(rel, {})
        raw = texts[rel]
        title = titles[rel]
        fm, _, _ = split_front_matter(raw)
        if fill_re and fills.get(rel, {}).get("tables"):
            tables = iter(fills[rel]["tables"])
            if len(fill_re.findall(raw)) == len(fills[rel]["tables"]):
                raw = fill_re.sub(lambda m: "\n\n" + next(tables) + "\n\n", raw)
        if pic_re and fills.get(rel, {}).get("images"):
            pics = fills[rel]["images"]
            if len(pic_re.findall(raw)) == len(pics):
                it = iter(pics)
                raw = pic_re.sub(lambda m: picture_html(next(it)) or m.group(0), raw)
        if "{% include" in raw:
            raw = jekyll_includes(raw, mdir / "_includes")
        if "{{#" in raw and src["type"] == "git":
            raw = mdbook_includes(raw, mdir / "_includes", posixpath.dirname(src["path"].strip("/") + "/" + rel))
        if "{{ page." in raw or "{% if page." in raw:
            raw = liquid_page(raw, fm)
        raw = astro_base(raw, urlsplit(upstream_base or "").path)
        raw = overview_landing(raw, src.get("site_base") or "")
        raw = css_var_images(raw)
        if tmeta.get("card_grids"):
            raw = card_markers(raw)
        if "<ConfigReference" in raw:
            raw = config_reference(raw, mdir / "_data" / "config-reference.json")
        body = convert(raw, title=None)
        if src["type"] == "llms":
            body = make_rewriter(info.get("url", ""), rel, url_map)(body)
        _, _, body = split_front_matter(body)
        # the page's own H1 is the title (the theme renders it); text before it
        # on an HTML-converted page is a breadcrumb left over from the original
        h1 = re.match(r"\A\s*(?:([^\n#][^\n]{0,80})\n\s*)?#[ \t]+([^\n]+)\n", body)
        prefix = (h1.group(1) or "").strip() if h1 else ""
        if h1 and (not prefix or info.get("converted_from_html") or re.fullmatch(r"(<[^>]+>\s*)+", prefix)):
            title = re.sub(r"[*_`]|\{#[^}]*\}", "", h1.group(2)).strip() or title
            body = body[h1.end():]
        # notes for AI agents some sites put at the top ("see llms.txt ...", fx's
        # "Dev channel note" that only its Markdown twins carry)
        body = re.sub(r"\A\s*>[^\n]*(llms\.txt|Documentation Index|\*\*Dev channel note:\*\*)[^\n]*\n(>[^\n]*\n)*", "", body)
        # fx marks dev-channel sections in the heading's own text; its site
        # shows the plain heading, so the note moves to a line under it
        body = re.sub(r"^(#{2,6}[ \t]+[^\n]*?)[ \t]+\((dev channel only[^)\n]*)\)[ \t]*$",
                      lambda m: f"{m.group(1)}\n\n*{m.group(2)[0].upper()}{m.group(2)[1:]}.*", body, flags=re.M)
        # a leading "> summary" line (Mintlify) becomes the page description
        lead = re.match(r"\A\s*>\s*([^\n]+)\n(?!>)", body)
        if lead and not fm.get("description"):
            fm["description"] = lead.group(1).strip()
            body = body[lead.end():]
        md.reset()
        content = md.convert(body)
        lo, _, hi = str(tmeta.get("toc_depth", "2-3")).partition("-")
        toc = toc_from(md.toc_tokens, levels=tuple(range(int(lo), int(hi or lo) + 1)))
        content = fix_html(content, rel, here, page_dirs, assets, upstream_base, media,
                           info.get("url", "") if src["type"] == "llms" else "",
                           retabify=bool(tmeta.get("rebuild_tabs")),
                           repo_file_url=info.get("url", "") if src["type"] == "git" else "",
                           link_base=src.get("link_base") or "")
        if "@@hd-cfg-filter@@" in content:
            content = config_keys_html(content)
            body = re.sub(r"@@hd-cfg-filter@@\n+", "", body)
        if "@@hd-card" in content:
            content = cards_html(content)
            body = re.sub(r"[ \t]*@@/?hd-cards?@@[ \t]*\n+", "", body)
        if 'class="hd-inline-toc"' in content:   # kramdown {:toc}: the page's own heading list
            def tree(tokens):
                return "<ul>" + "".join(f'<li><a href="#{t["id"]}">{t.get("html") or t["name"]}</a>' + (tree(t["children"]) if t.get("children") else "") + "</li>" for t in tokens) + "</ul>"
            content = content.replace('<div class="hd-inline-toc"></div>', '<div class="hd-inline-toc">' + tree(md.toc_tokens) + "</div>", 1)
        # headings that became tab labels leave the table of contents
        gone = set(re.findall(r'data-hd-tabbed-id="([^"]+)"', content))
        toc = [t for t in toc if t["id"] not in gone]
        desc = fm.get("description") if isinstance(fm.get("description"), str) else ""
        if not desc and isinstance(fm.get("tagline"), str):
            desc = fm["tagline"]
        def panel_link(u: str) -> str:
            # front-matter links are site-absolute on the original ("/codex/security/...",
            # "/docs/security/..."): our page when we have it, else the original page
            path, _, frag = u.partition("#")
            m = re.match(r"^/(?:codex|docs)/(.+?)/?$", path)
            if not m:
                return u
            for cand in (m.group(1) + ".md", m.group(1) + "/index.md"):
                if cand in page_dirs:
                    return rel_url(here, page_dirs[cand]) + ("#" + frag if frag else "")
            return (src.get("site_base") or "").rstrip("/") + "/" + m.group(1) + ("#" + frag if frag else "")
        content = usecase_panel(fm, md, panel_link) + content
        ti = page_tab.get(rel, 0)
        tab = tabs[ti] if tabs else {"items": []}
        flat = [n for n in walk_nodes(tab["items"]) if n.get("rel")]
        idx = next((k for k, n in enumerate(flat) if n["rel"] == rel), None)
        prev_ = nxt = None
        if idx is not None:
            if idx > 0:
                prev_ = {"title": flat[idx - 1]["title"], "href": rel_url(here, page_dirs[flat[idx - 1]["rel"]])}
            if idx + 1 < len(flat):
                nxt = {"title": flat[idx + 1]["title"], "href": rel_url(here, page_dirs[flat[idx + 1]["rel"]])}
        section = section_for(tab["items"], rel)
        # a section page with little text lists its pages (as just-the-docs and
        # Docusaurus category pages do); the site's home lists the whole sidebar
        if len(re.sub(r"<[^>]+>", " ", content).split()) < 120:
            kids = child_nodes(tab["items"], rel)
            if kids is None and rel in ("index.md", "README.md") and src.get("nav_mode") == "single":
                kids = tab["items"]
            if kids:
                content += child_list(kids, here, page_dirs, descs)
        ctx = {
            "site": {**src, "slug": slug, "theme": theme_name, "built": built_at, **brand,
                     "pages": len(doc_paths), "synced": synced, **tmeta},
            "hb": {**hb, "base": up(here) + "../"},
            "page": {"title": title, "description": desc, "content": content, "toc": toc,
                     "tab": tab.get("title", "") if len(tabs) > 1 else "",
                     "nav_title": next((n["title"] for n in walk_nodes(tab["items"]) if n.get("rel") == rel), title),
                     "trail": trail_to(tab["items"], rel) or ([section] if section else []),
                     "upstream": site_page_url(src, rel) or info.get("url") or manifest["source"],
                     "converted": info.get("converted_from_html", False),
                     "prev": prev_, "next": nxt, "section": section, "path": rel,
                     "is_home": here == "", "hero": splash_hero(fm, panel_link) },
            "nav": render_nodes(tab["items"], here, page_dirs, collapsible=tmeta.get("collapsible_groups") or False),
            "top_tabs": [
                {"title": t["title"], "href": rel_url(here, page_dirs[t["first"]]) if t.get("first") else t.get("url", "#"),
                 "active": k == ti}
                for k, t in enumerate(tabs)
            ] if len(tabs) > 1 else [],
            "root": up(here),               # harness site root
            "top": up(here) + "../",        # landing page
            "theme_url": up(here) + "_theme/",
            "home_href": rel_url(here, home_dir),
            "md_url": md_rel(here),         # this page's Markdown copy
        }
        html_out = env.get_template("page.html").render(**ctx)
        dest = site_out / here / "index.html"
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(html_out, encoding="utf-8")
        # the page as Markdown, for agents: one copy, <page>.md beside the page's
        # folder (index.md for the harness root), the address llms.txt lists
        md_text = page_markdown(title, desc, body, info.get("url") or manifest["source"], src["name"])
        (site_out / md_href(here)).write_text(md_text, encoding="utf-8")
        md_pages.append((rel, here, title, desc))
        pages.append(rel)

    # harness root without an index page: redirect to the first page
    if not (site_out / "index.html").exists():
        first = page_dirs[first_rel]
        (site_out / "index.html").write_text(
            f'<!doctype html><meta charset="utf-8"><title>{html.escape(src["name"])}</title>'
            f'<meta http-equiv="refresh" content="0; url={first}">'
            f'<link rel="canonical" href="{first}"><a href="{first}">{html.escape(src["name"])} docs</a>')

    for dup, target in dup_of.items():
        d = site_out / out_dir_for(dup)
        if (d / "index.html").exists():
            continue
        d.mkdir(parents=True, exist_ok=True)
        href = rel_url(out_dir_for(dup), page_dirs[target])
        (d / "index.html").write_text(
            f'<!doctype html><meta charset="utf-8"><meta http-equiv="refresh" content="0; url={href}">'
            f'<link rel="canonical" href="{href}"><a href="{href}">Moved here</a>')

    # theme assets
    tdest = site_out / "_theme"
    shutil.copytree(THEMES / "_shared" / "assets", tdest, dirs_exist_ok=True)
    if (mdir / "_brand").is_dir():
        shutil.copytree(mdir / "_brand", tdest / "brand", dirs_exist_ok=True)
    if (THEMES / theme_name / "assets").is_dir():
        shutil.copytree(THEMES / theme_name / "assets", tdest, dirs_exist_ok=True)
    (tdest / "pyg.css").write_text(pygments_css(tmeta))

    write_llms(site_out, slug, src, tabs, page_dirs, md_pages, synced, hb["has_changelog"])
    upstream_ids = {}
    if (mdir / "_anchors.json").exists():
        for path, v in json.loads((mdir / "_anchors.json").read_text()).items():
            if path in page_dirs:
                upstream_ids[(site_out / page_dirs[path] / "index.html").resolve()] = v.get("anchors", [])
    n_alias = alias_anchors(site_out, upstream_ids)
    if n_alias:
        print(f"   {n_alias} heading links given the upstream spelling of their anchor")
    print(f"   ok {slug}: {len(pages)} pages, theme {theme_name}")
    learn = learn_paths(slug, tabs, titles, page_dirs)
    return {"slug": slug, "src": src, "manifest": manifest, "pages": len(pages), "learn": learn}



def brand_of(mdir: Path) -> dict:
    """The official logo saved by scripts/brand.py, for the theme's header:
    {"logo": {"src", "svg"?}, "logo_dark": ...}; an inline SVG is kept as
    markup so the theme's CSS (and currentColor) can colour it."""
    meta_path = mdir / "_brand.json"
    if not meta_path.exists():
        return {}
    try:
        meta = json.loads(meta_path.read_text())
    except ValueError:
        return {}
    out = {}
    for key in ("logo", "logo_dark"):
        v = meta.get(key) or {}
        f = mdir / "_brand" / (v.get("file") or "")
        if v.get("file") and f.is_file():
            out[key] = {"src": f"_theme/brand/{v['file']}"}
            if f.suffix == ".svg" and v.get("inline"):
                svg = f.read_text()
                if "<script" not in svg.lower():
                    out[key]["svg"] = svg
    return out


def brand_favicons(out: Path, cfg: dict) -> int:
    """_hb/fav/<slug>.svg = the harness's own favicon where brand.py saved one
    (a PNG or ICO is wrapped in a small SVG), else the drawn icon stays."""
    import base64
    n = 0
    for slug in cfg:
        meta_path = MIRROR / slug / "_brand.json"
        if not meta_path.exists():
            continue
        try:
            fav = (json.loads(meta_path.read_text()).get("favicon") or {}).get("file")
        except ValueError:
            continue
        f = MIRROR / slug / "_brand" / (fav or "")
        if not fav or not f.is_file():
            continue
        if f.suffix == ".svg":
            data = f.read_text()
        else:
            raw, mime, w, h = f.read_bytes(), "image/png", 64, 64
            try:
                from PIL import Image
                import io
                im = Image.open(io.BytesIO(raw))      # an ICO opens at its largest size
                if im.format != "PNG":
                    buf = io.BytesIO()
                    im.convert("RGBA").save(buf, "PNG")
                    raw = buf.getvalue()
                w, h = im.size
            except Exception:
                if f.suffix == ".ico":
                    mime = "image/x-icon"
            b64 = base64.b64encode(raw).decode()
            data = (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
                    f'viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
                    f'<image width="{w}" height="{h}" href="data:{mime};base64,{b64}" '
                    f'xlink:href="data:{mime};base64,{b64}"/></svg>')
        (out / "_hb" / "fav" / f"{slug}.svg").write_text(data)
        n += 1
    return n


_HREF_FRAG = re.compile(r'href="([^"#:]*)#([^"]+)"')
_ID = re.compile(r'\bid="([^"]+)"')


def _anchor_key(frag: str) -> str:
    # what every slugger agrees on: the letters and digits, in order
    return "".join(ch for ch in unquote(html.unescape(frag)).lower() if ch.isalnum())


def _heading_key(inner_html: str) -> str:
    return _anchor_key(re.sub(r"<[^>]+>", " ", inner_html))


def alias_anchors(site_out: Path, upstream: dict | None = None) -> int:
    """Make links to a heading work whichever slugger spelled its anchor.

    Upstream pages link to headings as their own site spells the id
    (`#read-the-source-in-/status`, `#deploy-organization-wide-claude-md`),
    which our Markdown slugger spells differently. For every #fragment a
    page in this harness links to that isn't an id on the target page but
    matches one of its ids letter for letter, an empty <span id=fragment>
    is put inside that heading, so the link lands where it should.

    `upstream` (from mirror/<slug>/_anchors.json) adds, per page, the ids the
    official site gives each heading (custom ids, aliases kept for old links).
    """
    upstream = upstream or {}
    pages = [p.resolve() for p in site_out.rglob("index.html")
             if "/_theme/" not in str(p) and "/pagefind/" not in str(p)]
    texts = {p: p.read_text() for p in pages}
    ids = {p: set(_ID.findall(t)) for p, t in texts.items()}
    added = 0
    for p, anchors in upstream.items():
        if p not in texts:
            continue
        t = texts[p]
        have = set(_ID.findall(t))
        by_title = {}
        for title, idl in anchors:
            by_title.setdefault(_anchor_key(title), []).extend(idl)

        def add(m):
            nonlocal added
            new = [i for i in by_title.get(_heading_key(m.group(3)), [])
                   if i not in have and '"' not in i and "<" not in i]
            have.update(new)
            added += len(new)
            return m.group(1) + "".join(f'<span id="{html.escape(i, quote=True)}" class="anchor-alias"></span>' for i in new) + m.group(3) + m.group(4)
        t = re.sub(r'(<(h[1-6])\b[^>]*\bid="[^"]+"[^>]*>)(.*?)(</\2>)', add, t, flags=re.S)
        texts[p] = t
        ids[p] = set(_ID.findall(t))
        p.write_text(t)
    want: dict[Path, set[str]] = defaultdict(set)
    for p, t in texts.items():
        for ref, frag in _HREF_FRAG.findall(t):
            target = (p.parent / ref / "index.html").resolve() if ref and not ref.endswith(".html") \
                else ((p.parent / ref).resolve() if ref else p)
            if target in ids and frag not in ids[target] and html.unescape(frag) not in ids[target]:
                want[target].add(frag)
    for p, frags in want.items():
        t = texts[p]
        by_key: dict[str, str] = {}
        for i in _ID.findall(t):
            by_key.setdefault(_anchor_key(i), i)
        # a heading with a note in brackets after its title ("Rename a session
        # (dev channel only)") is linked by its title alone on the original site
        for hm in re.finditer(r'<h[1-6]\b[^>]*\bid="([^"]+)"[^>]*>(.*?)</h[1-6]>', t, flags=re.S):
            # the heading's own words, where our slugger dropped some
            # ("[ui.<name>]" -> #ui; mdBook spells it #uiname)
            if _heading_key(hm.group(2)):
                by_key.setdefault(_heading_key(hm.group(2)), hm.group(1))
            bare = re.sub(r"\s*\([^()]*\)\s*$", "", re.sub(r"<[^>]+>", " ", hm.group(2)).strip())
            if bare and _anchor_key(bare) != _heading_key(hm.group(2)):
                by_key.setdefault(_anchor_key(bare), hm.group(1))
        for frag in sorted(frags):
            real = by_key.get(_anchor_key(frag))
            name = html.unescape(unquote(frag))
            if not real or not _anchor_key(frag) or '"' in name or "<" in name:
                continue
            m = re.search(r'<(h[1-6])\b[^>]*\bid="%s"[^>]*>' % re.escape(real), t)
            if not m:
                continue
            span = f'<span id="{html.escape(name, quote=True)}" class="anchor-alias"></span>'
            t = t[:m.end()] + span + t[m.end():]
            added += 1
        if t != texts[p]:
            p.write_text(t)
    return added


# --------------------------------------------------------------------------
# nav model: node = {title, rel?, url?, children?}
#   rel  -> one of our pages (mirror path), url -> external link
# --------------------------------------------------------------------------

def walk_nodes(nodes):
    for n in nodes:
        yield n
        if n.get("children"):
            yield from walk_nodes(n["children"])


def norm_link(u: str) -> str:
    u = u.split("#", 1)[0].split("?", 1)[0]
    u = re.sub(r"/index(\.html?|\.md)?$", "", u)
    u = re.sub(r"\.(html?|md|mdx)$", "", u)
    return u.rstrip("/")


def link_index(src: dict, files: list, doc_paths: list[str]) -> dict[str, str]:
    """official URL (normalised) -> our mirror path"""
    idx = {}
    have = set(doc_paths)
    if src["type"] == "llms":
        for f in files:
            if f["path"] in have:
                idx[norm_link(f["url"])] = f["path"]
    base = (src.get("site_base") or "").rstrip("/")
    if base:
        for rel in doc_paths:
            stem = rel.rsplit(".", 1)[0]
            name = posixpath.basename(stem).lower()
            if name in ("index", "readme"):
                stem = posixpath.dirname(stem)
            idx.setdefault(norm_link(f"{base}/{stem}" if stem else base), rel)
    return idx


def build_tabs(slug, src, mdir, files, doc_paths, titles) -> list[dict]:
    navp = mdir / "_nav.json"
    tabs = []
    if navp.exists():
        data = json.loads(navp.read_text())
        idx = link_index(src, files, doc_paths)

        def conv(items):
            out = []
            for it in items:
                node = {"title": it.get("title") or ""}
                if it.get("href"):
                    rel = idx.get(norm_link(it["href"]))
                    if rel:
                        node["rel"] = rel
                    else:
                        node["url"] = it["href"]
                if it.get("children"):
                    node["children"] = conv(it["children"])
                    if not node["children"]:
                        del node["children"]
                if node.get("rel") or node.get("url") or node.get("children"):
                    out.append(node)
            return out

        # a group the sidebar shows without its page (just-the-docs' parent
        # pages: "Installation" is install.md): give it the one unlisted page
        # whose title is the group's
        listed = set()

        def mark(items):
            for n in items:
                if n.get("rel"):
                    listed.add(n["rel"])
                mark(n.get("children", []))

        def adopt(items, by_title):
            for n in items:
                if n.get("children") and not n.get("rel") and not n.get("url"):
                    cands = by_title.get(n["title"].strip().lower(), [])
                    if len(cands) == 1 and cands[0] not in listed:
                        n["rel"] = cands[0]
                        listed.add(cands[0])
                adopt(n.get("children", []), by_title)

        conv_tabs = [(t, conv(t.get("items", []))) for t in data.get("tabs", [])]
        for _, items in conv_tabs:
            mark(items)
        by_title: dict[str, list] = {}
        for r in doc_paths:
            if r not in listed and r not in ("index.md", "README.md", "index.mdx"):
                by_title.setdefault(str(titles.get(r, "")).strip().lower(), []).append(r)
        for _, items in conv_tabs:
            adopt(items, by_title)

        for t, items in conv_tabs:
            # a lone wrapper group ("Documentation") holding the real groups
            while len(items) == 1 and items[0].get("children") and not items[0].get("rel") \
                    and all(c.get("children") for c in items[0]["children"]):
                items = items[0]["children"]
            if items:
                tabs.append({"title": t["title"], "items": items,
                             "home": idx.get(norm_link(t.get("href", "")))})
        # sections that live outside the official tab row go after it
        last = [x.lower() for x in src.get("tabs_last", [])]
        tabs.sort(key=lambda t: t["title"].lower() in last)
        # links that open every tab's sidebar (logo, "docs home") belong to the
        # header, not to any one tab
        if len(tabs) > 1:
            def key(n):
                # the same title AND target in every tab: a header/logo link
                return (n.get("title", "").strip().lower(), n.get("rel") or n.get("url"))
            common = set.intersection(*[{key(n) for n in t["items"] if not n.get("children") and key(n)}
                                        for t in tabs])
            for t in tabs:
                lead = 0
                while lead < len(t["items"]) and not t["items"][lead].get("children") \
                        and key(t["items"][lead]) in common:
                    lead += 1
                if lead < len(t["items"]):
                    t["items"] = t["items"][lead:]
    if not tabs:
        # fallback: llms.txt sections or the folder tree
        if src["type"] == "llms":
            ordered = [f for f in files if f["path"] in doc_paths]
            mk = nav_from_llms(slug, ordered)
        else:
            mk = nav_from_tree_paths(slug, doc_paths,
                                     {r.rsplit(".", 1)[0] + ".md": titles[r] for r in doc_paths})
        tabs = [{"title": src["name"], "items": mk_to_nodes(mk, slug, doc_paths)}]

    # collections synced from extra indexes (use cases, guides, courses): one tab each,
    # grouped by their llms.txt headings
    extra_tabs: dict[str, list] = {}
    for f in files:
        if f.get("tab") and f["path"] in doc_paths:
            extra_tabs.setdefault(f["tab"], []).append(f)
    if extra_tabs:
        in_tabs = {n["rel"] for t in tabs for n in walk_nodes(t["items"]) if n.get("rel")}
        for name, fs in extra_tabs.items():
            fs = [f for f in fs if f["path"] not in in_tabs]
            if not fs:
                continue
            groups: dict[str, list] = {}
            for f in fs:
                sec = (f.get("section") or [""])[-1] or name
                groups.setdefault(sec, []).append({"title": f.get("title") or titles.get(f["path"], f["path"]),
                                                   "rel": f["path"]})
            items = [{"title": g, "children": kids} for g, kids in groups.items()] if len(groups) > 1 \
                else next(iter(groups.values()))
            tabs.append({"title": name, "items": items})
    covered = {n["rel"] for t in tabs for n in walk_nodes(t["items"]) if n.get("rel")}
    # the site's home is reached from the logo, not from "More pages"
    rest = [r for r in doc_paths if r not in covered and r not in ("index.md", "README.md")]
    if rest:
        tabs[-1]["items"].append({
            "title": "More pages", "collapsed": True,
            "children": [{"title": titles[r], "rel": r} for r in sorted(rest, key=lambda r: titles[r].lower())],
        })
    for t in tabs:
        t["items"] = dedupe_nodes(t["items"])
        # a tab opens its own landing page (the page the official tab links to),
        # else its first page that no other tab starts with
        own = [n["rel"] for n in walk_nodes(t["items"]) if n.get("rel")]
        others = {next((n["rel"] for n in walk_nodes(o["items"]) if n.get("rel")), None)
                  for o in tabs if o is not t}
        t["first"] = next((r for r in own if r not in others), None) or t.get("home") or (own[0] if own else None)
    return tabs


def dedupe_nodes(nodes: list[dict]) -> list[dict]:
    """A page linked twice in one sidebar (e.g. the logo and 'Intro') keeps
    only its deepest/last entry."""
    seen: dict[str, int] = {}
    order = list(walk_nodes(nodes))
    for i, n in enumerate(order):
        if n.get("rel") and not n.get("children"):
            seen[n["rel"]] = i
    keep = {i for i in seen.values()}

    def prune(ns):
        out = []
        for n in ns:
            idx = order.index(n)
            if n.get("children"):
                n = {**n, "children": prune(n["children"])}
                if not n["children"] and not n.get("rel"):
                    continue
                out.append(n)
            elif not n.get("rel") or idx in keep:
                out.append(n)
        return out

    return prune(nodes)


def mk_to_nodes(mk: list, slug: str, doc_paths: list[str]) -> list[dict]:
    have = {r.rsplit(".", 1)[0] + ".md": r for r in doc_paths}
    out = []
    for it in mk:
        ((title, v),) = it.items()
        if isinstance(v, list):
            kids = mk_to_nodes(v, slug, doc_paths)
            if kids:
                out.append({"title": title, "children": kids})
        else:
            rel = have.get(v.split("/", 1)[1] if "/" in v else v)
            if rel:
                out.append({"title": title, "rel": rel})
    return out


CSS_VAR_IMG_RE = re.compile(
    r"""<span\s+class="([^"]*)"\s+style=\{\{\s*['"]--[\w-]+['"]\s*:\s*["']url\(\s*['"]?([^'")\s]+)['"]?\s*\)["']\s*\}\}([^>]*)>\s*</span>""")


def site_page_url(src: dict, rel: str) -> str:
    """a git source's page on the docs site itself (its repo file is no page to
    read): site_base + the page's path, ending in `site_suffix` ("/" by
    default, ".html" for Jekyll's aider.chat)."""
    base = src.get("site_base")
    if src.get("type") != "git" or not base:
        return ""
    stem = rel.rsplit(".", 1)[0]
    if posixpath.basename(stem).lower() in ("index", "readme"):
        stem = posixpath.dirname(stem)
        return base.rstrip("/") + "/" + (stem + "/" if stem else "")
    return base.rstrip("/") + "/" + stem + src.get("site_suffix", "/")


CARD_OPEN_RE = re.compile(r"^([ \t]*)<(CardGrid|Card)\b[^>]*?(/?)>", re.M)
CARD_CLOSE_RE = re.compile(r"^([ \t]*)</(CardGrid|Card)>", re.M)


def card_markers(raw: str) -> str:
    """Starlight <CardGrid>/<Card>: marker lines around them, which the
    converter passes through and cards_html turns into a card grid (the
    Markdown copy drops them). Code fences are left alone."""
    parts = re.split(r"(^[ \t]*```.*?^[ \t]*```[ \t]*$)", raw, flags=re.M | re.S)
    for k in range(0, len(parts), 2):
        t = parts[k]
        t = CARD_OPEN_RE.sub(lambda m: m.group(0) if m.group(3) else
                             f"{m.group(1)}@@hd-{'cards' if m.group(2) == 'CardGrid' else 'card'}@@\n\n{m.group(0)}", t)
        t = CARD_CLOSE_RE.sub(lambda m: f"{m.group(0)}\n\n{m.group(1)}@@/hd-{'cards' if m.group(2) == 'CardGrid' else 'card'}@@", t)
        parts[k] = t
    return "".join(parts)


def cards_html(content: str) -> str:
    content = re.sub(r"(?:<p>)?\s*@@hd-cards@@\s*(?:</p>)?", '<div class="hd-cards">', content)
    content = re.sub(r"(?:<p>)?\s*@@/hd-cards@@\s*(?:</p>)?", "</div>", content)
    content = re.sub(r"(?:<p>)?\s*@@hd-card@@\s*(?:</p>)?", '<div class="hd-card">', content)
    return re.sub(r"(?:<p>)?\s*@@/hd-card@@\s*(?:</p>)?", "</div>", content)


def splash_hero(fm: dict, link) -> dict | None:
    """Starlight's `template: splash` home page: its hero (tagline and buttons)."""
    hero = fm.get("hero") if fm.get("template") == "splash" else None
    if not isinstance(hero, dict):
        return None
    acts = [{"text": a.get("text", ""), "href": link(a.get("link", "#")),
             "variant": a.get("variant", "primary")}
            for a in hero.get("actions") or [] if isinstance(a, dict)]
    return {"tagline": hero.get("tagline", ""), "actions": acts}


def css_var_images(raw: str) -> str:
    """`<span class="agent-logo" style={{ '--logo': "url('/a.svg')" }}></span>` (a
    picture drawn from a CSS variable, herdr's agent list) -> an <img>, so the
    saved copy is used and the picture shows without the site's own CSS."""
    return CSS_VAR_IMG_RE.sub(lambda m: f'<img class="{m.group(1)}" src="{m.group(2)}" alt=""{m.group(3).rstrip()}>', raw)


def config_reference(raw: str, data: Path) -> str:
    """herdr's <ConfigReference /> lists every config.toml key from a JSON file:
    one section per group, each key with its type, default and description."""
    try:
        sections = json.loads(data.read_text())["sections"]
    except (OSError, ValueError, KeyError):
        return raw
    cell = lambda t: str(t if t is not None else "").replace("|", "\\|").replace("\n", " ").strip()
    out = ["@@hd-cfg-filter@@", ""]
    for sec in sections:
        out += [f"## {sec.get('title') or sec.get('id')}", ""]
        if sec.get("description"):
            out += [cell(sec["description"]), ""]
        out += ["| Key | Type | Default | Description |", "| --- | --- | --- | --- |"]
        for k in sec.get("keys") or []:
            vals = k.get("values") or k.get("allowed") or []
            desc = cell(k.get("description"))
            if vals:
                desc += " Allowed: " + ", ".join(f"`{cell(v)}`" for v in vals) + "."
            out.append(f"| `{cell(k.get('key'))}` | {cell(k.get('type'))} | `{cell(k.get('default'))}` | {desc} |")
        out.append("")
    return re.sub(r"<ConfigReference\b[^>]*/>", lambda m: "\n".join(out), raw)


def config_keys_html(content: str) -> str:
    """The key tables config_reference wrote, shown as herdr.dev shows them: one
    entry per key (name, type, default, then the description) under a box that
    filters them (themes/herdr/page.html)."""
    soup = BeautifulSoup(content, "lxml")
    n = 0
    for t in soup.find_all("table"):
        if [th.get_text(strip=True) for th in t.find_all("th")] != ["Key", "Type", "Default", "Description"]:
            continue
        box = soup.new_tag("div", attrs={"class": "hd-cfg"})
        for tr in t.find_all("tr")[1:]:
            key, typ, dflt, desc = tr.find_all("td")
            item = soup.new_tag("div", attrs={"class": "hd-cfg-key"})
            head = soup.new_tag("p", attrs={"class": "hd-cfg-head"})
            for c in key.contents:
                head.append(c)
            if typ.get_text(strip=True):
                tag = soup.new_tag("span", attrs={"class": "hd-cfg-type"})
                tag.string = typ.get_text(strip=True)
                head.append(" ")
                head.append(tag)
            if dflt.get_text(strip=True):
                d = soup.new_tag("span", attrs={"class": "hd-cfg-def"})
                d.append("default ")
                for c in list(dflt.contents):
                    d.append(c)
                head.append(" ")
                head.append(d)
            item.append(head)
            p = soup.new_tag("p")
            for c in list(desc.contents):
                p.append(c)
            item.append(p)
            box.append(item)
            n += 1
        (t.find_parent("div", class_="table-wrap") or t).replace_with(box)
    html_ = "".join(str(x) for x in (soup.body or soup).contents)
    flt = ('<div class="hd-cfg-filter"><input type="search" data-cfg-filter aria-label="Filter keys" '
           'placeholder="filter keys, e.g. sidebar, prefix, sound…">'
           f'<span data-cfg-count data-total="{n}">{n} keys</span></div>')
    return re.sub(r"<p>@@hd-cfg-filter@@</p>", flt, html_, count=1)


def overview_landing(raw: str, site_base: str) -> str:
    """Codex section pages (Administration, Features, ...) are one
    <CodexDocsOverviewLanding> component whose props hold the whole page: an
    intro, a call to action and sections of linked pages. Write them out as
    Markdown so the page isn't empty."""
    m = re.search(r"<CodexDocsOverviewLanding\b(.*?)\n/>", raw, re.S)
    if not m:
        return raw
    props = m.group(1)

    def prop(name):
        i = props.find(name + "={")
        if i < 0:
            s_ = re.search(name + r'="([^"]*)"', props)
            return s_.group(1) if s_ else None
        rest, depth = props[i + len(name) + 2:], 0
        for k, ch in enumerate(rest):
            if ch in "[{":
                depth += 1
            elif ch in "]}":
                depth -= 1
                if depth == 0:
                    try:
                        return yaml.safe_load(rest[:k + 1])
                    except yaml.YAMLError:
                        return None
        return None

    def url(h):
        h = str(h or "")
        mm = re.match(r"^/(?:codex|docs)/(.*)$", h)
        return (site_base.rstrip("/") + "/" + mm.group(1)) if mm and site_base else h

    out = []
    for key in ("description", "intro"):
        v = prop(key)
        if isinstance(v, str) and v.strip():
            out.append(v.strip())
    cta = prop("primaryCta")
    if isinstance(cta, dict) and cta.get("href"):
        out.append(f"[{cta.get('label') or 'Start here'}]({url(cta['href'])})")
    for sec in prop("sections") or []:
        if not isinstance(sec, dict):
            continue
        out.append(f"## {sec.get('title', '')}".rstrip())
        if sec.get("description"):
            out.append(str(sec["description"]).strip())
        items = [f"- [{p_.get('title', '')}]({url(p_.get('href'))})" + (f": {str(p_['description']).strip()}" if p_.get("description") else "")
                 for p_ in sec.get("pages") or [] if isinstance(p_, dict) and p_.get("href")]
        if items:
            out.append("\n".join(items))
    return raw[:m.start()] + "\n\n".join(out) + "\n" + raw[m.end():]


def usecase_panel(fm: dict, md, link=lambda u: u) -> str:
    """Use-case pages (learn.chatgpt.com) keep their substance in front matter:
    what it's best for, the plugins it uses and a starter prompt. The original
    page shows them, so we do too, as written."""
    if not any(k in fm for k in ("starterPrompt", "bestFor", "skills")):
        return ""
    esc = html.escape
    out = ['<div class="hd-usecase">']
    if isinstance(fm.get("summary"), str):
        out.append(f'<p class="uc-summary">{esc(fm["summary"])}</p>')
    best = fm.get("bestFor")
    if isinstance(best, list) and best:
        out.append('<h4>Best for</h4><ul>' + "".join(f"<li>{esc(str(b))}</li>" for b in best) + "</ul>")
    sk = fm.get("skills")
    if isinstance(sk, list) and sk:
        lis = []
        for k in sk:
            if isinstance(k, dict):
                name = esc(str(k.get("token", "")))
                name = f'<a href="{esc(link(str(k["url"])))}">{name}</a>' if k.get("url") else name
                lis.append(f"<li><code>{name}</code>" + (f" — {esc(str(k['description']))}" if k.get("description") else "") + "</li>")
        if lis:
            out.append("<h4>Plugins</h4><ul>" + "".join(lis) + "</ul>")
    sp = fm.get("starterPrompt")
    if isinstance(sp, dict) and sp.get("body"):
        title = esc(str(sp.get("title") or "Starter prompt"))
        out.append(f'<h4>Starter prompt</h4><div class="highlight" data-title="{title}"><pre><code>{esc(str(sp["body"]).strip())}</code></pre></div>')
    out.append("</div>")
    return "".join(out)


def trail_to(nodes, rel, path=()):
    """Titles of the groups above the page `rel` in the sidebar tree."""
    for n in nodes:
        if n.get("rel") == rel and not n.get("children"):
            return list(path)
        if n.get("children"):
            if n.get("rel") == rel:
                return list(path) + [n["title"]]
            got = trail_to(n["children"], rel, path + (n["title"],))
            if got is not None:
                return got
    return None


def render_nodes(nodes, here, page_dirs, level=0, collapsible=False):
    out = []
    for n in nodes:
        item = {"title": n["title"]}
        if n.get("rel"):
            item["href"] = rel_url(here, page_dirs[n["rel"]])
            item["active"] = page_dirs[n["rel"]] == here
        elif n.get("url"):
            item["href"] = n["url"]
            item["external"] = True
        if n.get("children"):
            item["children"] = render_nodes(n["children"], here, page_dirs, level + 1, collapsible)
            item["open"] = item.get("active") or any(k.get("active") or k.get("open") for k in item["children"])
            item["collapsible"] = bool(n.get("collapsed")) or collapsible is True or (collapsible == "nested" and level > 0)
        out.append(item)
    return out


def section_for(nodes, rel, trail=None):
    for n in nodes:
        if n.get("rel") == rel and trail:
            return trail
        if n.get("children"):
            r = section_for(n["children"], rel, n["title"])
            if r:
                return r
    return ""


# --------------------------------------------------------------------------
# tabs the Markdown export flattened (Antigravity): rebuild them
# --------------------------------------------------------------------------

_TAB_SEQ = [0]


def _tabbed(soup, labels: list[str], bodies: list[list], ids: list[str]):
    """pymdownx.tabbed (alternate style) markup, which the themes style."""
    _TAB_SEQ[0] += 1
    n = _TAB_SEQ[0]
    box = soup.new_tag("div", attrs={"class": "tabbed-set tabbed-alternate hd-rebuilt",
                                     "data-tabs": f"{n}:{len(labels)}"})
    for i, _ in enumerate(labels):
        inp = soup.new_tag("input", attrs={"type": "radio", "name": f"__hdtab_{n}", "id": f"__hdtab_{n}_{i + 1}"})
        if i == 0:
            inp["checked"] = "checked"
        box.append(inp)
    lab = soup.new_tag("div", attrs={"class": "tabbed-labels"})
    for i, t in enumerate(labels):
        l = soup.new_tag("label", attrs={"for": f"__hdtab_{n}_{i + 1}"})
        if ids[i]:
            l["data-hd-tabbed-id"] = ids[i]
            l["id"] = ids[i]
        l.string = t
        lab.append(l)
    box.append(lab)
    content = soup.new_tag("div", attrs={"class": "tabbed-content"})
    for nodes in bodies:
        blk = soup.new_tag("div", attrs={"class": "tabbed-block"})
        for nd in nodes:
            blk.append(nd.extract())
        content.append(blk)
    box.append(content)
    return box


def rebuild_tabs(soup) -> None:
    root = soup.body or soup

    # 1) h3 runs repeated under several h2s ("Antigravity App / Web / CLI ...")
    sections, cur = [], None
    for el in list(root.children):
        if getattr(el, "name", None) == "h2":
            cur = {"h2": el, "h3": []}
            sections.append(cur)
        elif getattr(el, "name", None) == "h3" and cur is not None:
            cur["h3"].append(el)
    seqs = {}
    for sec in sections:
        key = tuple(h.get_text(" ", strip=True) for h in sec["h3"])
        if len(key) >= 2:
            seqs.setdefault(key, []).append(sec)
    # one section whose h3 bodies all have the same shape (an editor picker)
    def shape(h):
        out, nxt = [], h.next_sibling
        while nxt is not None and getattr(nxt, "name", None) not in ("h2", "h3"):
            if getattr(nxt, "name", None):
                out.append(nxt.name + ("+img" if nxt.find("img") else "") + ("+a" if nxt.find("a") else ""))
            nxt = nxt.next_sibling
        return tuple(out)
    for sec in sections:
        key = tuple(h.get_text(" ", strip=True) for h in sec["h3"])
        if key in seqs and len(seqs[key]) >= 2:
            continue
        shapes = [shape(h) for h in sec["h3"]]
        with_media = sum(1 for sh in shapes if any("+img" in x for x in sh))
        if len(sec["h3"]) >= 4 and all(0 < len(sh) <= 6 for sh in shapes) \
                and (len(set(shapes)) == 1 or with_media * 2 >= len(shapes)) \
                and all(len(t) <= 40 for t in key):
            seqs[("__single__", key)] = [sec, sec]   # marker: treat as tabs once
    for key, secs in seqs.items():
        if len(secs) < 2:
            continue
        if key and key[0] == "__single__":
            secs = secs[:1]
        for sec in secs:
            heads = sec["h3"]
            bodies = []
            for h in heads:
                nodes, nxt = [], h.next_sibling
                while nxt is not None and getattr(nxt, "name", None) not in ("h2", "h3"):
                    nodes.append(nxt)
                    nxt = nxt.next_sibling
                bodies.append(nodes)
            labels = [h.get_text(" ", strip=True) for h in heads]
            ids = [h.get("id", "") for h in heads]
            box = _tabbed(soup, labels, bodies, ids)
            heads[0].insert_before(box)
            for h in heads:
                h.decompose()

    # 2) runs of "**macOS:**" / "**Windows:**" label paragraphs (OS tabs)
    def label_of(p):
        if getattr(p, "name", None) != "p":
            return None
        kids = [k for k in p.contents if not (isinstance(k, str) and not k.strip())]
        if len(kids) == 1 and getattr(kids[0], "name", None) == "strong":
            t = kids[0].get_text(" ", strip=True)
            if t.endswith(":") and len(t) <= 32:
                return t[:-1].strip()
        return None

    for parent in list(soup.find_all(["li", "div", "body"])):
        kids = [k for k in parent.children if not (isinstance(k, str) and not k.strip())]
        i = 0
        while i < len(kids):
            if not label_of(kids[i]):
                i += 1
                continue
            run, j = [], i
            while j < len(kids):
                if label_of(kids[j]):
                    run.append([kids[j], []])
                elif run and getattr(kids[j], "name", None) not in ("h1", "h2", "h3", "h4", "ol", "ul") \
                        or (run and getattr(kids[j], "name", None) in ("ol", "ul") and len(run[-1][1]) < 3):
                    run[-1][1].append(kids[j])
                else:
                    break
                j += 1
            if len(run) >= 2 and all(body for _, body in run):
                box = _tabbed(soup, [label_of(p) for p, _ in run], [b for _, b in run], [""] * len(run))
                run[0][0].insert_before(box)
                for p, _ in run:
                    p.decompose()
            i = j if j > i else i + 1


def jekyll_includes(text: str, inc: Path, depth: int = 0) -> str:
    """Put Jekyll's `{% include x.md %}` snippets (mirror/<slug>/_includes) back
    in place. Snippets that are scripts or styles for a player we don't carry
    are left out, as are ones we don't have."""
    def one(m):
        f = inc / m.group(1)
        if depth > 4 or f.suffix.lower() not in (".md", ".markdown") or not f.is_file():
            return ""
        t = f.read_text(encoding="utf-8")
        if "<script" in t:
            return ""
        return jekyll_includes(t, inc, depth + 1).strip("\n")
    return re.sub(r"\{%-?\s*include\s+([\w./-]+)[^%]*-?%\}", one, text)


MDBOOK_INCLUDE_RE = re.compile(r"(\\?)\{\{#(?:include|rustdoc_include)\s+([^}\s:]+)(?::([^}\s]*))?\s*\}\}")


def mdbook_includes(text: str, inc: Path, page_dir: str) -> str:
    """Put mdBook's `{{#include path}}` files (kept by sync.py at their repo
    path under mirror/<slug>/_includes) back in place, as mdBook does: the
    path is relative to the page's folder in the repo; `:N`, `:N:M` pick lines
    and `:name` the lines between `ANCHOR: name` and `ANCHOR_END: name`. A
    file we don't have keeps the directive as it was."""
    def one(m):
        if m.group(1):          # \{{#include}}: mdBook prints it literally
            return m.group(0)[1:]
        p = posixpath.normpath(posixpath.join(page_dir, m.group(2)))
        f = inc / p
        if p.startswith("..") or not f.is_file():
            return m.group(0)
        t = f.read_text(encoding="utf-8", errors="replace")
        sel = m.group(3)
        if sel:
            lines = t.split("\n")
            if re.fullmatch(r"\d*(:\d*)?", sel):
                a, _, b = sel.partition(":")
                lo = int(a) - 1 if a else 0
                hi = (int(b) if b else len(lines)) if ":" in sel else lo + 1
                lines = lines[lo:hi]
            else:
                out, on = [], False
                for ln in lines:
                    if re.search(rf"ANCHOR_END:\s*{re.escape(sel)}\b", ln):
                        on = False
                    elif re.search(rf"ANCHOR:\s*{re.escape(sel)}\b", ln):
                        on = True
                    elif on and not re.search(r"ANCHOR(_END)?:", ln):
                        out.append(ln)
                lines = out
            t = "\n".join(lines)
        return t.rstrip("\n")
    return MDBOOK_INCLUDE_RE.sub(one, text)


def liquid_page(text: str, fm: dict) -> str:
    """The bits of Jekyll's Liquid that only read the page's own front matter:
    `{% if page.x %}...{% endif %}` (no else, no nesting) and `{{ page.x }}`,
    `{{ page.x | date: "%B %d, %Y" }}`, outside any `{% for %}` loop."""
    def val(key):
        v = fm.get(key)
        return v if v not in (None, "", False) else None

    def show(m):
        v = val(m.group(1))
        if v is None:
            return ""
        fmt = m.group(2)
        if fmt and hasattr(v, "strftime"):
            return v.strftime(fmt.replace("%-d", str(v.day)))
        return html.escape(str(v), quote=False)

    def one(chunk):
        chunk = re.sub(r"\{%-?\s*if page\.(\w+)\s*-?%\}(.*?)\{%-?\s*endif\s*-?%\}",
                       lambda m: m.group(2) if val(m.group(1)) is not None and "{% else" not in m.group(2) else
                       ("" if "{% else" not in m.group(2) else m.group(0)), chunk, flags=re.S)
        return re.sub(r"\{\{\s*page\.(\w+)\s*(?:\|\s*date:\s*\"([^\"]*)\"\s*)?\}\}", show, chunk)

    # leave loops (and what they read) alone; mdx drops their tag lines
    parts = re.split(r"(\{%-?\s*for\b.*?\{%-?\s*endfor\s*-?%\})", text, flags=re.S)
    return "".join(p if i % 2 else one(p) for i, p in enumerate(parts))


def child_nodes(nodes, rel):
    for n in walk_nodes(nodes):
        if n.get("rel") == rel and n.get("children"):
            return n["children"]
    return None


def child_list(kids, here, page_dirs, descs, depth=0) -> str:
    items = []
    for k in kids:
        href = rel_url(here, page_dirs[k["rel"]]) if k.get("rel") in page_dirs else (k.get("url") or "")
        title = html.escape(k.get("title", ""))
        head = f'<a href="{href}">{title}</a>' if href else f"<strong>{title}</strong>"
        d = descs.get(k.get("rel", ""), "")
        line = head + (f' <span class="child-desc">— {html.escape(d)}</span>' if d else "")
        sub = child_list(k["children"], here, page_dirs, descs, depth + 1) if k.get("children") and depth < 1 else ""
        items.append(f"<li>{line}{sub}</li>")
    cls = "child-pages" if depth == 0 else "child-sub"
    return f'<ul class="{cls}" data-pagefind-ignore>' + "".join(items) + "</ul>"


def md_key_of(rel: str) -> str:
    return rel.rsplit(".", 1)[0] + ".md"


def nav_from_tree_paths(slug: str, doc_paths: list[str], titles: dict[str, str]) -> list:
    """Folder-tree nav without touching the filesystem layout of the output."""
    from build import page_order  # noqa: F401  (kept for parity)
    tree: dict = {}
    for rel in doc_paths:
        parts = rel.split("/")
        node = tree
        for d in parts[:-1]:
            node = node.setdefault(d + "/", {})
        node[parts[-1]] = rel

    first_names = ("index", "readme")
    intro = ("overview", "intro", "introduction", "get-started", "getting-started",
             "quickstart", "installation", "install")

    def key(name: str):
        stem = name.rstrip("/").rsplit(".", 1)[0].lower()
        return (0 if stem in first_names else 1, 0 if stem in intro else 1,
                1 if name.endswith("/") else 0, stem)

    def walk(node: dict) -> list:
        items = []
        for name in sorted(node, key=key):
            v = node[name]
            if isinstance(v, dict):
                kids = walk(v)
                if kids:
                    label = name.rstrip("/").replace("-", " ").replace("_", " ")
                    items.append({label[:1].upper() + label[1:]: kids})
            else:
                k = md_key_of(v)
                items.append({titles.get(k, name): f"{slug}/{k}"})
        return items

    return walk(tree)


def top_tabs(nav: list, slug: str, here: str, page_dirs: dict[str, str]) -> list[dict]:
    """Top-level nav groups, for themes with header tabs (Mintlify, OpenAI)."""
    tabs = []
    for it in nav:
        ((title, v),) = it.items()
        if not isinstance(v, list):
            continue
        first = next(((t, p.split("/", 1)[1]) for t, p in flatten(v)), None)
        if not first or first[1] not in page_dirs:
            continue
        paths = {page_dirs.get(p.split("/", 1)[1]) for _, p in flatten(v)}
        tabs.append({"title": title, "href": rel_url(here, page_dirs[first[1]]),
                     "active": here in paths})
    return tabs


def section_of(nav: list, key: str, slug: str) -> str:
    for it in nav:
        ((title, v),) = it.items()
        if isinstance(v, list):
            if any(p == f"{slug}/{key}" for _, p in flatten(v)):
                return title
    return ""


# --------------------------------------------------------------------------
# for agents: Markdown copies and llms.txt indexes (all links relative, so the
# site works wherever it is hosted, including with no internet)
# --------------------------------------------------------------------------

def plain_media(body: str) -> str:
    """Our <video>/<img> lines (VideoPlayer, video links, html_images) back to
    plain Markdown for the agent copies."""
    un = html.unescape
    # a video line followed by its kept link: the link says it all
    body = re.sub(r'^[ \t]*<video class="hd-video"[^>]*></video>\n(?=[ \t]*<p class="hd-video-link">)', "", body, flags=re.M)
    body = re.sub(r'<p class="hd-video-link"><a href="([^"]*)">(.*?)</a></p>',
                  lambda m: f"[{un(m.group(2))}]({un(m.group(1))})", body)

    def video(m):
        src_ = re.search(r'\bsrc="([^"]*)"', m.group(0))
        t = re.search(r'\btitle="([^"]*)"', m.group(0))
        return f"[{un(t.group(1)) if t else 'Video'}]({un(src_.group(1))})" if src_ else ""
    body = re.sub(r'<video class="hd-video"[^>]*></video>', video, body)
    body = re.sub(r'<img class="hd-pic hd-pic-dark"[^>]*>', "", body)
    body = re.sub(r'<img class="hd-pic(?: hd-pic-light)?" src="([^"]*)" alt="([^"]*)">',
                  lambda m: f"![{un(m.group(2))}]({un(m.group(1))})", body)
    return body


def page_markdown(title: str, desc: str, body: str, upstream: str, harness: str) -> str:
    head = f"# {title}\n\n"
    if desc:
        head += f"> {desc}\n\n"
    body = re.sub(r"\A\s+", "", plain_media(body))
    return head + body.rstrip() + f"\n\n---\nMirrored from the {harness} docs. Original: {upstream}\n"


def md_href(here: str) -> str:
    """link (relative to the harness root) to a page's Markdown copy."""
    return here.rstrip("/") + ".md" if here else "index.md"


def md_rel(here: str) -> str:
    """link (relative to the page itself) to its Markdown copy."""
    return "../" + here.rstrip("/").rsplit("/", 1)[-1] + ".md" if here else "index.md"


def write_llms(site_out: Path, slug: str, src: dict, tabs: list, page_dirs: dict,
               md_pages: list, synced: str, has_changelog: bool) -> None:
    info = {rel: (here, title, desc) for rel, here, title, desc in md_pages}
    seen: set[str] = set()
    lines = [f"# {src['name']} docs", "",
             f"> Offline mirror of the {src['name']} documentation by {src.get('vendor', '')}"
             + (f", synced {synced}" if synced else "") + ". Every page is plain Markdown at the"
             " links below (relative to this file). Swap `.md` for `/` to get the HTML page.", "",
             "- [All pages in one file](llms-full.txt): every page below, concatenated",
             "- [Every agent](../llms.txt): the other coding agents mirrored here"]
    if has_changelog:
        lines.append(f"- [Changelog](../changelog/{slug}/llms.txt): every release, one Markdown file per version")
    lines.append("")

    def entry(rel):
        here, title, desc = info[rel]
        seen.add(rel)
        # a summary's own links are relative to its page, not to this file:
        # keep their words only
        desc = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", desc or "")
        desc = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", desc).strip()
        return f"- [{title}]({md_href(here)})" + (f": {desc}" if desc else "")

    def walk(nodes, depth):
        out = []
        for n in nodes:
            if n.get("rel") in info and n["rel"] not in seen:
                out.append("  " * depth + entry(n["rel"]))
            elif n.get("children") and not n.get("rel"):
                out.append("  " * depth + f"- {n['title']}")
            if n.get("children"):
                out += walk(n["children"], depth + 1)
        return out

    for t in tabs:
        body = walk(t["items"], 0)
        if body:
            if len(tabs) > 1:
                lines += [f"## {t['title']}", ""]
            lines += body + [""]
    rest = [r for r, *_ in md_pages if r not in seen]
    if rest:
        lines += ["## Other pages", ""] + [entry(r) for r in sorted(rest)] + [""]
    (site_out / "llms.txt").write_text("\n".join(lines), encoding="utf-8")
    full = [f"# {src['name']} docs (all pages)", ""]
    for rel, here, title, desc in md_pages:
        full.append(f"<!-- page: {md_href(here)} -->")
        full.append((site_out / md_href(here)).read_text(encoding="utf-8"))
    (site_out / "llms-full.txt").write_text("\n".join(full), encoding="utf-8")


def sections_cfg() -> list[dict]:
    """The site's sections (`sections:` in sources.yaml), in the order they're shown."""
    secs = yaml.safe_load((ROOT / "sources.yaml").read_text()).get("sections") or []
    return [{"id": s["id"], "title": s.get("title") or s["id"], "blurb": s.get("blurb", "")} for s in secs]


def by_section(items: list, section_of) -> list[dict]:
    """`items` split into the site's sections, in section order; an item whose
    section isn't listed goes under "Other". Empty sections are left out."""
    groups = [{**s, "items": []} for s in sections_cfg()]
    known = {g["id"]: g for g in groups}
    other = {"id": "other", "title": "Other", "blurb": "", "items": []}
    for it in items:
        known.get(section_of(it) or "", other)["items"].append(it)
    return [g for g in groups + [other] if g["items"]]


def write_root_llms(out: Path, built: list[dict], changelog: bool) -> None:
    lines = ["# Stack Docs", "",
             "> Offline mirror of the documentation and changelogs of the tools in a developer's stack,"
             " starting with AI coding agents and the workspaces that run them."
             " Everything is plain Markdown or text, and every link is relative to this file.", "",
             "How to use it:",
             "- Each tool has its own `llms.txt` listing every page with a one-line summary.",
             "- A page is at `<agent>/<path>.md` (Markdown) or `<agent>/<path>/` (HTML).",
             "- `<agent>/llms-full.txt` is that tool's whole docs in one file.",
             ]
    if changelog:
        lines += ["- `changelog/llms.txt` explains the changelogs: one Markdown file per release,"
                  " e.g. `changelog/<agent>/latest.md`."]
    for g in by_section(built, lambda b: b["src"].get("section")):
        lines += ["", f"## {g['title']}", ""]
        if g["blurb"]:
            lines += [g["blurb"], ""]
        for b in g["items"]:
            s = b["src"]
            lines.append(f"- [{s['name']}]({b['slug']}/llms.txt): {s.get('vendor', '')}, {b['pages']} pages"
                         + (f" ([changelog](changelog/{b['slug']}/llms.txt))" if b.get("changelog") else ""))
    if changelog:
        lines += ["", "## Changelogs", "", "- [How the changelogs work](changelog/llms.txt)",
                  "- [Newest release of every agent](changelog/latest.md)"]
    (out / "llms.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


def hb_items(cfg: dict) -> list[dict]:
    """The harness bar's tabs: every harness that has a mirror, with its section
    (the bar puts a short label before each section's first tab)."""
    titles = {sec["id"]: sec["title"] for sec in sections_cfg()}
    return [{"slug": slug, "name": src.get("short_name") or src["name"], "section": src.get("section") or "other",
             "section_title": titles.get(src.get("section") or "", "Other"),
             "changelog": bool(src.get("changelog")) and (ROOT / "changelogs" / f"{slug}.json").exists()}
            for slug, src in cfg.items()
            if src.get("enabled", True) and (MIRROR / slug / "_manifest.json").exists()]


# --------------------------------------------------------------------------
# /learn/: a starting path and the best-practice pages of each harness
# --------------------------------------------------------------------------

GUIDE_RE = re.compile(
    r"best practice|tips|tricks|recommended|common workflow|workflows?\b|tutorial|cookbook|"
    r"use[ -]cases?|examples?\b|how .{0,20}works|learning path|course|patterns?\b|playbook|"
    r"prompting|getting the most|effective", re.I)


def learn_paths(slug: str, tabs: list[dict], titles: dict, page_dirs: dict) -> dict:
    def leaves(nodes):
        return [n for n in walk_nodes(nodes) if n.get("rel") and not n.get("children")]

    def item(n):
        return {"title": n.get("title") or titles.get(n["rel"], n["rel"]),
                "href": f"{slug}/{page_dirs[n['rel']]}"}

    start: list[dict] = []
    if tabs:
        intro = next((t for t in tabs if re.search(r"get(ting)? started|overview|^docs$|basics|introduction",
                                                    t["title"], re.I)), tabs[0])
        first = intro["items"]
        grp = next((n for n in first if n.get("children") and len(leaves(n["children"])) >= 2), None)
        pool = leaves(grp["children"]) if grp else leaves(first)
        # pages before the first group (an "Overview" link) lead the path
        lead = [n for n in first[: first.index(grp)] if n.get("rel") and not n.get("children")] if grp else []
        seen = set()
        for n in lead[:2] + pool:
            if n["rel"] in seen or n["rel"] not in page_dirs or re.search(r"changelog|release notes", n.get("title", ""), re.I):
                continue
            seen.add(n["rel"])
            start.append(item(n))
            if len(start) >= 10:
                break
    have = {x["href"] for x in start}
    guides = []
    for t in tabs:
        for n in leaves(t["items"]):
            title = n.get("title") or ""
            if n["rel"] in page_dirs and GUIDE_RE.search(title):
                it = item(n)
                if it["href"] not in have:
                    have.add(it["href"])
                    guides.append(it)
    # whole tabs of learning material (use cases, guides, courses)
    for t in tabs:
        if re.search(r"use cases|guides|courses?|tutorials|learn|training", t["title"], re.I):
            for n in leaves(t["items"])[:6]:
                it = item(n)
                if it["href"] not in have:
                    have.add(it["href"])
                    guides.append(it)
    guides.sort(key=lambda x: 0 if re.search(r"best practice|tips|recommended", x["title"], re.I) else 1)
    # the same concept in every harness, for comparing how each one does it
    topics = {}
    every = [n for t in tabs for n in leaves(t["items"]) if n["rel"] in page_dirs]
    for name, pats in TOPICS:
        for rx in pats:
            hits = []
            for n in every:
                # the sidebar label, else the page's own title ("Reference" under "MCP")
                for label in (n.get("title") or "", titles.get(n["rel"], "")):
                    label = label.strip()
                    if re.search(rx, label, re.I) and not re.search(r"changelog|release|migrat|troubleshoot|faq|sdk", label, re.I) \
                            and not re.search(r"(^|/)(agent-)?sdk/", n["rel"]):
                        hits.append((len(label), every.index(n), n, label))
                        break
            if hits:
                # the plainest title is usually the concept's own page ("Hooks", not "Hooks reference")
                h = min(hits, key=lambda h: h[:2])
                topics[name] = {**item(h[2]), "title": h[3]}
                break
    return {"start": start, "guides": guides[:14], "topics": topics}


TOPICS = [   # (concept, title patterns from most to least specific)
    ("Project instructions", [r"^agents\.md$|^context files$", r"remembers your project|^(claude\.md|memory|rules|instructions|context files|store instructions and memories)$",
                              r"^specifying coding conventions$|conventions", r"persistent memory"]),
    ("Configuration", [r"^(settings files and precedence|config basics|configure pi|hermes agent configuration|yaml config file)$",
                       r"^(config|configuration|settings)$"]),
    ("Models", [r"^(models?|model selection|model configuration|configuring models|models and configuration|choose a model)$",
                r"^models?\b"]),
    ("Permissions & sandbox", [r"^(configure )?permissions$|^sandboxing$|^approvals$", r"permission|sandbox|approval"]),
    ("MCP", [r"^(mcp|mcp servers|mcp \(model context protocol\)|connect mcp servers)$|^connect .* via mcp$", r"\bmcp\b"]),
    ("Skills", [r"^(agent )?skills$|^extend claude with skills$|^skills & plugins$", r"^skills\b"]),
    ("Subagents", [r"^(create custom subagents|custom subagents|subagents|subagent delegation)$", r"sub-?agents?"]),
    ("Hooks", [r"^(automate with hooks|hooks|event hooks|lifecycle hooks)$", r"\bhooks?\b"]),
    ("Slash commands", [r"^slash commands$|^commands$|^custom commands$|^in-chat commands$", r"slash commands?"]),
    ("Plugins & extensions", [r"^(plugins|extensions|install and manage plugins)$", r"^(plugins?|extensions?)\b"]),
    ("Headless & CI", [r"^(headless( mode)?|programmatic usage|non-interactive mode|scripting( aider)?|programmatic integration)$",
                       r"headless|non-?interactive|programmatic|github actions?"]),
    ("Cost & usage", [r"^(costs?|usage and cost|costs and usage|manage costs.*)$"]),
]


def learn_page(out: Path, built: list[dict], cfg: dict) -> None:
    env = Environment(loader=FileSystemLoader([str(THEMES / "_learn"), str(THEMES / "_shared")]),
                      autoescape=select_autoescape(["html"]))
    harnesses = [{"slug": b["slug"], "name": b["src"]["name"], "vendor": b["src"]["vendor"],
                  "pages": b["pages"], **{"start": [], "guides": [], "topics": {}, **b.get("learn", {})}}
                 for b in built]
    topics = [name for name, _ in TOPICS if sum(name in h["topics"] for h in harnesses) >= 3]
    d = out / "learn"
    d.mkdir(parents=True, exist_ok=True)
    (d / "index.html").write_text(env.get_template("index.html").render(
        harnesses=harnesses, topics=topics,
        hb={"base": "../", "mode": "learn", "current": None, "items": hb_items(cfg)}), encoding="utf-8")
    shutil.copytree(THEMES / "_learn" / "assets", out / "_learn", dirs_exist_ok=True)
    # for agents too
    lines = ["# Learn: where to start in each agent's docs", "",
             "A starting path and best-practice pages for every mirrored agent.", ""]
    for h in harnesses:
        lines += [f"## {h['name']}", "", "Start here:"]
        lines += [f"{i + 1}. [{x['title']}](../{x['href']}index.md)" for i, x in enumerate(h["start"])]
        if h["guides"]:
            lines += ["", "Best practices and guides:"]
            lines += [f"- [{x['title']}](../{x['href']}index.md)" for x in h["guides"]]
        lines.append("")
    if topics:
        lines += ["## Compare: the same concept in each agent", ""]
        for t in topics:
            links = [f"[{h['name']}](../{h['topics'][t]['href']}index.md)" for h in harnesses if t in h["topics"]]
            lines.append(f"- {t}: " + " · ".join(links))
        lines.append("")
    (d / "index.md").write_text("\n".join(lines), encoding="utf-8")


def landing(out: Path, built: list[dict], cfg: dict, built_at: str) -> None:
    env = Environment(loader=FileSystemLoader([str(THEMES / "_landing"), str(THEMES / "_shared")]),
                      autoescape=select_autoescape(["html"]))
    cards = []
    for b in built:
        s, m = b["src"], b["manifest"]
        cards.append({"slug": b["slug"], "name": s["name"], "vendor": s["vendor"],
                      "pages": b["pages"], "homepage": s["homepage"],
                      "license": s.get("license", ""), "updated": m.get("updated", ""),
                      "accent": s.get("accent", "#555"), "section": s.get("section"),
                      "changelog": (ROOT / "changelogs" / f"{b['slug']}.json").exists()})
    (out / "index.html").write_text(
        env.get_template("index.html").render(
            cards=cards, sections=by_section(cards, lambda c: c["section"]), built=built_at,
            hb={"base": "", "mode": "home", "current": None, "items": hb_items(cfg)},
            search_slug=cards[0]["slug"] if cards else None), encoding="utf-8")
    shutil.copytree(THEMES / "_landing" / "assets", out / "_landing", dirs_exist_ok=True)
    (out / ".nojekyll").write_text("")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="out")
    ap.add_argument("slugs", nargs="*")
    args = ap.parse_args()
    out = (ROOT / args.out) if not os.path.isabs(args.out) else Path(args.out)
    cfg = yaml.safe_load((ROOT / "sources.yaml").read_text())["harnesses"]
    if not args.slugs:
        shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True, exist_ok=True)
    built_at = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    built = []
    bar = hb_items(cfg)
    # the harness bar's CSS/JS, shared by every page on the site
    shutil.copytree(THEMES / "_shared" / "hbar", out / "_hb", dirs_exist_ok=True)
    print(f"   {brand_favicons(out, cfg)} harness favicon(s) from the official sites")
    for slug, src in cfg.items():
        if not src.get("enabled", True) or (args.slugs and slug not in args.slugs):
            continue
        print(f"-> {slug}")
        b = build_harness(slug, src, out, built_at, bar)
        if b:
            built.append(b)
    if not args.slugs:
        landing(out, built, cfg, built_at)
        learn_page(out, built, cfg)
    if not args.slugs or "changelog" in args.slugs:
        n = build_changelogs(out, cfg, built_at, md_renderer, pygments_css({}), bar)
        print(f"-> changelog: {n} pages")
    if not args.slugs:
        for b in built:
            b["changelog"] = any(x["slug"] == b["slug"] and x["changelog"] for x in bar)
        write_root_llms(out, built, (out / "changelog" / "llms.txt").exists())
        # which commit this site was built from (scripts/check.py compares it with main)
        commit = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True,
                                text=True).stdout.strip() or os.environ.get("GITHUB_SHA", "")
        (out / "build.json").write_text(json.dumps({"commit": commit, "built": built_at}) + "\n")
    print(f"built {len(built)} sites -> {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
