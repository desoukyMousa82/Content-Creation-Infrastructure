#!/usr/bin/env bash
# صورة ثابتة + ملف صوت = فيديو جاهز ١٩٢٠×١٠٨٠.
#
# الاستخدام:
#   bash Video_Automation/templates/audio_to_video.sh cover.jpg voice.wav
#   OUT=intro.mp4 bash Video_Automation/templates/audio_to_video.sh cover.jpg voice.wav
#
# مفيد للمقاطع اللي فيها تعليق صوتي وصور بس.

set -euo pipefail

IMG="${1:?اكتب مسار الصورة}"
AUDIO="${2:?اكتب مسار الصوت}"
OUT="${OUT:-${AUDIO%.*}_video.mp4}"

ffmpeg -y -loglevel error -loop 1 -i "$IMG" -i "$AUDIO" \
  -vf "scale=1920:1080:force_original_aspect_ratio=decrease,pad=1920:1080:(ow-iw)/2:(oh-ih)/2,format=yuv420p" \
  -c:v libx264 -preset veryfast -crf 20 -r 30 \
  -c:a aac -b:a 192k -shortest "$OUT"

echo "الفيديو جاهز: $OUT"
