#!/usr/bin/env python3
"""خط إنتاج كامل بأمر واحد: فيديو خام → صوت نضيف → ترجمة → فيديو نهائي + نسخة ٩:١٦.

الاستخدام:
    python Video_Automation/templates/pipeline.py video.mp4
    python Video_Automation/templates/pipeline.py video.mp4 --model models/ggml-medium.bin --vertical

اللي بيعمله بالترتيب:
    ١) يسحب الصوت وينضّفه ويوحّد مستواه
    ٢) يفرّغ الكلام لترجمة SRT (لو whisper.cpp والموديل موجودين)
    ٣) يرجع الصوت النضيف على الفيديو ويدمج الترجمة
    ٤) يطلع نسخة ٩:١٦ للشورتس
    ٥) يمسح الملفات الوسيطة

كل خطوة لوحدها بتشتغل، ولو خطوة مش متاحة بيكمل الباقي ويقولك السبب.
"""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

CLEAN_AUDIO = (
    "highpass=f=80,"
    "afftdn=nr=12:nf=-30,"
    "acompressor=threshold=-18dB:ratio=3:attack=10:release=200,"
    "loudnorm=I=-14:TP=-1.5:LRA=11"
)

SUB_STYLE = (
    "FontName=Arial,FontSize=22,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,"
    "BorderStyle=1,Outline=2,Shadow=0,Alignment=2,MarginV=45"
)

SUB_STYLE_VERTICAL = (
    "FontName=Arial,FontSize=20,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,"
    "BorderStyle=1,Outline=2,Shadow=0,Alignment=2,MarginV=180"
)


def step(msg: str) -> None:
    print(f"\n== {msg}")


def run(cmd: list[str]) -> bool:
    """ينفّذ أمر ويرجّع True لو نجح."""
    print("$", " ".join(cmd))
    try:
        subprocess.run(cmd, check=True)
        return True
    except FileNotFoundError:
        print("  الأمر مش موجود على الجهاز.")
        return False
    except subprocess.CalledProcessError as exc:
        print(f"  الأمر فشل (كود {exc.returncode}).")
        return False


def subtitle_path(srt: Path) -> str:
    """يهيّئ مسار الترجمة لفلتر ffmpeg (ويندوز محتاج هروب للنقطتين)."""
    text = str(srt).replace("\\", "/")
    if sys.platform.startswith("win"):
        text = text.replace(":", "\\:")
    return text


def find_whisper() -> str | None:
    for name in ("whisper-cli", "whisper", "main"):
        found = shutil.which(name)
        if found:
            return found
    return None


def main() -> int:
    ap = argparse.ArgumentParser(description="خط إنتاج فيديو كامل")
    ap.add_argument("video", help="مسار الفيديو الخام")
    ap.add_argument("--outdir", default="out", help="مجلد النتايج (افتراضي: out)")
    ap.add_argument("--model", help="مسار موديل whisper.cpp (للتفرّغ)")
    ap.add_argument("--lang", default="ar", help="لغة الكلام (افتراضي: ar)")
    ap.add_argument("--vertical", action="store_true", help="اطلع كمان نسخة ٩:١٦")
    ap.add_argument("--keep-temp", action="store_true", help="سيب الملفات الوسيطة")
    args = ap.parse_args()

    if not shutil.which("ffmpeg"):
        print("مش لاقي ffmpeg. نزّله الأول: https://github.com/FFmpeg/FFmpeg")
        return 1

    video = Path(args.video)
    if not video.is_file():
        print(f"مش لاقي الفيديو: {video}")
        return 1

    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)

    audio = outdir / "audio_clean.wav"
    srt = outdir / "subtitles.srt"
    final = outdir / f"{video.stem}_final.mp4"

    # ١) الصوت: سحب + تنضيف + توحيد المستوى في أمر واحد
    step("١) تنضيف الصوت")
    audio_ok = run([
        "ffmpeg", "-y", "-loglevel", "error", "-i", str(video),
        "-vn", "-af", CLEAN_AUDIO, "-ar", "48000", "-ac", "1",
        "-c:a", "pcm_s16le", str(audio),
    ])
    if not audio_ok:
        print("  مفيش صوت في الفيديو؟ هنكمل من غير تنضيف.")

    # ٢) التفريغ (اختياري)
    step("٢) التفريغ لترجمة")
    has_srt = False
    whisper = find_whisper()
    if whisper and args.model and Path(args.model).is_file() and audio_ok:
        has_srt = run([
            whisper, "-m", args.model, "-f", str(audio),
            "-l", args.lang, "-osrt", "-of", str(outdir / "subtitles"),
        ])
    else:
        print("  تخطينا التفريغ: محتاج whisper.cpp + موديل (--model).")
        print("  تفاصيل: Audio/README.md")

    # ٣) الفيديو النهائي: صوت نضيف + ترجمة مدموجة
    step("٣) إنتاج الفيديو النهائي")
    vf = []
    if has_srt and srt.is_file():
        vf.append(f"subtitles='{subtitle_path(srt)}':force_style='{SUB_STYLE}'")
    vf.append("format=yuv420p")

    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-i", str(video)]
    if audio_ok:
        cmd += ["-i", str(audio), "-map", "0:v:0", "-map", "1:a:0"]
    cmd += ["-vf", ",".join(vf), "-c:v", "libx264", "-preset", "veryfast", "-crf", "20"]
    cmd += ["-c:a", "aac", "-b:a", "192k", str(final)]
    run(cmd)

    # ٤) نسخة ٩:١٦
    if args.vertical:
        step("٤) نسخة ٩:١٦")
        short = outdir / f"{video.stem}_short.mp4"
        vfilter = ["crop=ih*9/16:ih", "scale=1080:1920"]
        if has_srt and srt.is_file():
            vfilter.append(
                f"subtitles='{subtitle_path(srt)}':force_style='{SUB_STYLE_VERTICAL}'"
            )
        run([
            "ffmpeg", "-y", "-loglevel", "error", "-i", str(final),
            "-vf", ",".join(vfilter), "-c:v", "libx264", "-preset", "veryfast",
            "-crf", "21", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
            str(short),
        ])

    # ٥) تنضيف
    if not args.keep_temp:
        step("٥) تنضيف الملفات الوسيطة")
        if audio.exists():
            audio.unlink()
        print("  اتمسح الصوت الوسيط.")

    step("خلصنا")
    print(f"  الفيديو: {final}")
    if args.vertical:
        print(f"  النسخة الطولية: {outdir / (video.stem + '_short.mp4')}")
    if has_srt and srt.is_file():
        print(f"  الترجمة: {srt}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
