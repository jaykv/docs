#!/usr/bin/env python3
"""Put each original screenshot beside ours: <slug>-<n>-compare.png.

    python scripts/compare.py shots-dir
"""
import sys
from pathlib import Path

from PIL import Image, ImageDraw

d = Path(sys.argv[1])
for orig in sorted(d.glob("*-original.png")):
    stem = orig.name[: -len("-original.png")]
    ours = d / f"{stem}-ours.png"
    a = Image.open(orig).convert("RGB")
    b = Image.open(ours).convert("RGB") if ours.exists() else Image.new("RGB", a.size, "#ddd")
    w, h = a.width + b.width + 12, max(a.height, b.height) + 28
    img = Image.new("RGB", (w, h), "#111")
    img.paste(a, (0, 28))
    img.paste(b, (a.width + 12, 28))
    dr = ImageDraw.Draw(img)
    dr.text((8, 8), f"ORIGINAL  {stem}", fill="#fff")
    dr.text((a.width + 20, 8), "OURS", fill="#fff")
    # half-size to keep the branch small and quick to read
    img = img.resize((w // 2, h // 2), Image.LANCZOS)
    img.save(d / f"{stem}-compare.png")
    for suffix in ("-scrolled",):
        o2, u2 = d / f"{stem}-original{suffix}.png", d / f"{stem}-ours{suffix}.png"
        if o2.exists():
            a = Image.open(o2).convert("RGB")
            b = Image.open(u2).convert("RGB") if u2.exists() else Image.new("RGB", a.size, "#ddd")
            img = Image.new("RGB", (a.width + b.width + 12, max(a.height, b.height)), "#111")
            img.paste(a, (0, 0))
            img.paste(b, (a.width + 12, 0))
            img = img.resize((img.width // 2, img.height // 2), Image.LANCZOS)
            img.save(d / f"{stem}-compare{suffix}.png")
print("compared", len(list(d.glob("*-compare.png"))))
