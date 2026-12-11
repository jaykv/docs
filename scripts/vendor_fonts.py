#!/usr/bin/env python3
"""Copy each theme's web fonts into the repo, so pages never load them from
the internet (the site has to work air-gapped).

Reads the Google Fonts URLs under `fonts:` in themes/<theme>/theme.yaml,
downloads the WOFF2 files for the Latin subsets, and writes
themes/<theme>/assets/fonts/{fonts.css,*.woff2}. site.py links fonts.css
when it exists. Run it again after changing a theme's fonts:

    python scripts/vendor_fonts.py [theme ...]
"""
from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

import requests
import yaml

ROOT = Path(__file__).resolve().parent.parent
THEMES = ROOT / "themes"
# a current browser, so Google serves WOFF2 split into unicode subsets
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/130.0 Safari/537.36")
KEEP = {"latin", "latin-ext"}
BLOCK = re.compile(r"/\*\s*([\w\-\[\]0-9. ]+?)\s*\*/\s*(@font-face\s*\{[^}]*\})", re.S)


def vendor(theme: str, session: requests.Session) -> None:
    meta = yaml.safe_load((THEMES / theme / "theme.yaml").read_text()) or {}
    urls = meta.get("fonts") or []
    if not urls:
        return
    out = THEMES / theme / "assets" / "fonts"
    out.mkdir(parents=True, exist_ok=True)
    css_parts = [f"/* {theme}: fonts copied from Google Fonts by scripts/vendor_fonts.py (SIL OFL / Apache 2.0) */"]
    used = set()
    for url in urls:
        r = session.get(url, timeout=30)
        r.raise_for_status()
        blocks = BLOCK.findall(r.text)
        if not blocks:  # no subset comments: keep every block
            blocks = [("all", b) for b in re.findall(r"@font-face\s*\{[^}]*\}", r.text)]
        for subset, block in blocks:
            if subset not in KEEP and subset != "all":
                continue
            def swap(m):
                furl = m.group(1)
                name = hashlib.sha256(furl.encode()).hexdigest()[:16] + ".woff2"
                if not (out / name).exists():
                    f = session.get(furl, timeout=60)
                    f.raise_for_status()
                    (out / name).write_bytes(f.content)
                used.add(name)
                return f"url({name})"
            css_parts.append(f"/* {subset} */\n" + re.sub(r"url\((https://[^)]+)\)", swap, block))
    (out / "fonts.css").write_text("\n".join(css_parts) + "\n")
    for f in out.glob("*.woff2"):
        if f.name not in used:
            f.unlink()
    size = sum(f.stat().st_size for f in out.glob("*.woff2"))
    print(f"   {theme}: {len(used)} font files, {size / 1024:.0f} KB")


def main(argv: list[str]) -> int:
    session = requests.Session()
    session.headers["User-Agent"] = UA
    themes = argv or sorted(p.parent.name for p in THEMES.glob("*/theme.yaml"))
    for t in themes:
        vendor(t, session)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
