#!/usr/bin/env python3
"""Makes smaller copies of the essay covers for the homepage, in writing/img/sized/.

  <cover>-<hash>-card.webp   800 px wide, for the homepage cards
  <cover>-<hash>-phone.webp  4:5 center crop, for the homepage hero on phones. The phone
                             layout already cuts off the sides, so nothing visible is lost.

The hash comes from the original photo, so a replaced cover gets new copies and the old
ones are removed. build_writing.py falls back to the original when a copy is missing.
Needs Pillow. GitHub Actions runs this before the build.
"""
import os

from PIL import Image

import build_writing as bw


def main():
    os.makedirs(bw.SIZED_DIR, exist_ok=True)
    keep = set()
    for post in bw.load_posts():
        source = bw.cover_path(post)
        if not source:
            continue
        for kind in ("card", "phone"):
            target = bw.sized_path(source, kind)
            keep.add(os.path.basename(target))
            if os.path.exists(target):
                continue
            with Image.open(source) as original:
                photo = original.convert("RGB")
            width, height = photo.size
            if kind == "card":
                if width > 800:
                    photo = photo.resize((800, round(height * 800 / width)), Image.LANCZOS)
            else:
                crop = min(width, round(height * 4 / 5))
                left = (width - crop) // 2
                photo = photo.crop((left, 0, left + crop, height))
            photo.save(target, quality=78, method=6)
            print(f"Made {os.path.relpath(target, bw.ROOT)} ({os.path.getsize(target) // 1024} KB)")
    for name in os.listdir(bw.SIZED_DIR):
        if name.endswith(".webp") and name not in keep:
            os.remove(os.path.join(bw.SIZED_DIR, name))
            print(f"Removed old copy {name}")


if __name__ == "__main__":
    main()
