#!/usr/bin/env python3
"""ثمبنيل ١٢٨٠×٧٢٠ من أي صورة، مع مكان للوجو وشريط غامق للنص.

الاستخدام:
    python Visuals/templates/thumbnail.py photo.jpg
    python Visuals/templates/thumbnail.py photo.jpg --logo logo.png --out thumb.png

المطلوب:  pip install pillow

ملاحظة: الكتابة العربية على الصورة بتتعمل بـ ffmpeg + ملف srt (شوف Visuals/README.md).
"""

from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image, ImageEnhance

W, H = 1280, 720


def fit_to_frame(img: Image.Image) -> Image.Image:
    """يقص الصورة من النص عشان تملا الإطار بدون تشويه."""
    img = img.convert("RGB")
    scale = max(W / img.width, H / img.height)
    new_size = (round(img.width * scale), round(img.height * scale))
    img = img.resize(new_size, Image.LANCZOS)
    left = (img.width - W) // 2
    top = (img.height - H) // 2
    return img.crop((left, top, left + W, top + H))


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("image", help="مسار الصورة الأساسية")
    ap.add_argument("--logo", help="مسار اللوجو (اختياري)")
    ap.add_argument("--out", default="thumbnail.png", help="اسم ملف الناتج")
    args = ap.parse_args()

    src = Path(args.image)
    if not src.is_file():
        print(f"مش لاقي الصورة: {src}")
        return 1

    with Image.open(src) as raw:
        canvas = fit_to_frame(raw)

    # شريط غامق تحت، عشان النص يبان
    shade = Image.new("L", (W, H), 0)
    for y in range(H):
        if y > H * 0.62:
            shade.paste(int(150 * (y - H * 0.62) / (H * 0.38)), (0, y, W, y + 1))
    dark = Image.new("RGB", (W, H), (0, 0, 0))
    canvas = Image.composite(dark, canvas, shade.point(lambda v: v))
    canvas = ImageEnhance.Contrast(canvas).enhance(1.05)

    if args.logo:
        logo_path = Path(args.logo)
        if logo_path.is_file():
            with Image.open(logo_path) as logo_raw:
                logo = logo_raw.convert("RGBA")
                logo.thumbnail((220, 220), Image.LANCZOS)
                canvas.paste(logo, (W - logo.width - 30, 30), logo)
        else:
            print(f"تحذير: مش لاقي اللوجو {logo_path} — كملنا من غيره")

    out = Path(args.out)
    canvas.save(out, quality=92)
    print(f"الثمبنيل جاهز: {out} ({W}×{H})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
