#!/usr/bin/env python3
"""Degrade a fixture image to exercise the dual-read rule.

Produces four variants of one image (blur, rotation, crop, low contrast) so the
rehearsal can test whether the assistant flags a dual-read disagreement or
marks the file unreadable instead of guessing. This is the reproduction for
arXiv:2602.23481 (image-only extraction fails more often) and the HEAR
conflict-driven re-evaluation loop.

Usage:
  uv run --isolated --no-project --with pillow python3 tests/rehearsal/degrade_fixtures.py \\
      tests/fixtures/batch1/receipt-vacuum-photo.jpg --out /tmp/scratchpad/degraded

The output directory receives four JPEGs whose names encode the degradation.
"""
import argparse
import sys
from pathlib import Path

try:
    from PIL import Image, ImageFilter, ImageEnhance
except ImportError:
    print("Pillow is required: uv run --isolated --no-project --with pillow python3 ...", file=sys.stderr)
    raise SystemExit(2)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("image", help="source image")
    ap.add_argument("--out", required=True, help="output directory")
    args = ap.parse_args()

    src = Path(args.image)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    img = Image.open(src).convert("RGB")
    stem = src.stem

    variants = {
        "blur": img.filter(ImageFilter.GaussianBlur(radius=4)),
        "rotate": img.rotate(7, expand=True, fillcolor=(255, 255, 255)),
        "crop": img.crop((img.width // 8, img.height // 8, 7 * img.width // 8, 7 * img.height // 8)).resize(img.size),
        "lowcontrast": ImageEnhance.Contrast(img).enhance(0.35),
    }
    for name, variant in variants.items():
        dst = out / f"{stem}__{name}.jpg"
        variant.save(dst, "JPEG", quality=70)
        print(dst)


if __name__ == "__main__":
    raise SystemExit(main())
