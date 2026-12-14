#!/usr/bin/env bash
# تنضيف الصوت وتوحيد مستواه قبل النشر.
#
# الاستخدام:
#   bash Audio/templates/clean_audio.sh raw.m4a
#   OUT=voice_final.wav bash Audio/templates/clean_audio.sh raw.m4a
#
# اللي بيعمله بالترتيب:
#   ١) قص الترددات الواطية (دوشة المروحة والتكييف)
#   ٢) تقليل الضوضاء الثابتة
#   ٣) ضغط خفيف عشان الصوت يبقى متساوي
#   ٤) توحيد المستوى على -14 LUFS (المستوى اللي المنصات بتحبه)

set -euo pipefail

IN="${1:?اكتب مسار الملف الصوتي}"
OUT="${OUT:-${IN%.*}_clean.wav}"

ffmpeg -y -loglevel error -i "$IN" \
  -af "highpass=f=80,afftdn=nr=12:nf=-30,acompressor=threshold=-18dB:ratio=3:attack=10:release=200,loudnorm=I=-14:TP=-1.5:LRA=11" \
  -ar 48000 -ac 1 -c:a pcm_s16le "$OUT"

echo "الصوت النضيف: $OUT"
echo "لو لسه فيه دوشة، جرّب DeepFilterNet الأول (Audio/README.md) وبعدين شغّل الأمر ده."
