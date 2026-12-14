#!/usr/bin/env python3
"""إزالة خلفية كل الصور في مجلد مرة واحدة.

الاستخدام:
    python Visuals/templates/remove_bg.py <مجلد_الصور> [مجلد_النتايج]

المطلوب:  pip install rembg pillow
"""

from __future__ import annotations

import sys
from pathlib import Path

EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp"}


def main() -> int:
    if len(sys.argv) < 2:
        print("الاستخدام: python remove_bg.py <مجلد_الصور> [مجلد_النتايج]")
        return 1

    src = Path(sys.argv[1])
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else src / "بدون_خلفية"

    if not src.is_dir():
        print(f"مش لاقي المجلد: {src}")
        return 1

    try:
        from rembg import remove
    except ImportError:
        print("نزّل المكتبة الأول: pip install rembg pillow")
        return 1

    images = sorted(p for p in src.iterdir() if p.suffix.lower() in EXTENSIONS)
    if not images:
        print(f"مفيش صور في: {src}")
        return 1

    out.mkdir(parents=True, exist_ok=True)
    done = 0

    for i, img in enumerate(images, start=1):
        target = out / f"{img.stem}.png"
        try:
            with img.open("rb") as f:
                result = remove(f.read())
            target.write_bytes(result)
            done += 1
            print(f"[{i}/{len(images)}] تمام: {img.name}")
        except Exception as exc:  # ملف تالف أو صيغة غير مدعومة
            print(f"[{i}/{len(images)}] فشل: {img.name} ({exc})")

    print(f"\nخلصنا: {done} صورة من {len(images)} — النتايج في: {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
