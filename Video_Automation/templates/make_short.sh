#!/usr/bin/env bash
# نسخة ٩:١٦ (شورتس / ريلز / تيك توك) من فيديو أفقي.
#
# الاستخدام:
#   bash Video_Automation/templates/make_short.sh video.mp4
#   SRT=video.srt bash Video_Automation/templates/make_short.sh video.mp4
#
# بيعمل إيه: يقص من النص لشكل طولي، يحوّله ١٠٨٠×١٩٢٠، ويضيف الترجمة لو موجودة.

set -euo pipefail

IN="${1:?اكتب مسار الفيديو}"
OUT="${OUT:-${IN%.*}_short.mp4}"
SRT="${SRT:-}"

STYLE="FontName=Arial,FontSize=20,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BorderStyle=1,Outline=2,Alignment=2,MarginV=180"

FILTER="crop=ih*9/16:ih,scale=1080:1920"
if [ -n "$SRT" ] && [ -f "$SRT" ]; then
  FILTER="${FILTER},subtitles='${SRT}':force_style='${STYLE}'"
fi

ffmpeg -y -loglevel error -i "$IN" \
  -vf "$FILTER" \
  -c:v libx264 -preset veryfast -crf 21 -pix_fmt yuv420p \
  -c:a aac -b:a 192k "$OUT"

echo "النسخة الطولية جاهزة: $OUT"
