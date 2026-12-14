#!/usr/bin/env bash
# دمج الترجمة على الفيديو (بالعربي، من غير ما الحروف تتقطع).
#
# الاستخدام:
#   bash Video_Automation/templates/burn_subs.sh video.mp4 video.srt
#   OUT=final.mp4 bash Video_Automation/templates/burn_subs.sh video.mp4 video.srt
#
# ملاحظة: لو الخط مش متسطّب على جهازك، غيّر FontName لخط عربي موجود عندك
#         (زي Cairo أو Amiri أو Noto Naskh Arabic).

set -euo pipefail

VIDEO="${1:?اكتب مسار الفيديو}"
SRT="${2:?اكتب مسار ملف الترجمة .srt}"
OUT="${OUT:-${VIDEO%.*}_subtitled.mp4}"

STYLE="FontName=Arial,FontSize=22,PrimaryColour=&H00FFFFFF,OutlineColour=&H00000000,BorderStyle=1,Outline=2,Shadow=0,Alignment=2,MarginV=45"

ffmpeg -y -loglevel error -i "$VIDEO" \
  -vf "subtitles='${SRT}':force_style='${STYLE}'" \
  -c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p \
  -c:a copy "$OUT"

echo "الفيديو بالترجمة: $OUT"
