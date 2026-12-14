#!/usr/bin/env bash
# تحويل فيديو أو صوت إلى نص + ملف ترجمة SRT.
#
# الاستخدام:
#   bash Audio/templates/transcribe.sh input.mp4
#   MODEL=/path/to/ggml-medium.bin bash Audio/templates/transcribe.sh input.mp4
#
# محتاج: ffmpeg + whisper.cpp (الأمر whisper-cli)

set -euo pipefail

IN="${1:?اكتب مسار ملف الفيديو أو الصوت}"
BASE="${IN%.*}"
WAV="${BASE}.16k.wav"
MODEL="${MODEL:-models/ggml-medium.bin}"

# ١) نستخرج الصوت بصيغة واحدة ثابتة (مونو ١٦ كيلو) — دي الصيغة اللي كل نماذج Whisper بتحبها
ffmpeg -y -loglevel error -i "$IN" -vn -ac 1 -ar 16000 -c:a pcm_s16le "$WAV"

# ٢) نختار اسم الأمر: whisper-cli في النسخ الجديدة، main في القديمة
BIN="whisper-cli"
if ! command -v "$BIN" >/dev/null 2>&1; then
  BIN="main"
fi

if ! command -v "$BIN" >/dev/null 2>&1; then
  echo "مش لاقي whisper.cpp. نزّله من https://github.com/ggml-org/whisper.cpp"
  echo "الصوت جاهز هنا: $WAV"
  exit 1
fi

if [ ! -f "$MODEL" ]; then
  echo "مش لاقي الموديل في: $MODEL"
  echo "نزّل موديل من صفحة whisper.cpp وحطه في مجلد models/ أو حدد المسار بـ MODEL=..."
  echo "الصوت جاهز هنا: $WAV"
  exit 1
fi

# ٣) التفريغ: نص + ترجمة
"$BIN" -m "$MODEL" -f "$WAV" -l ar -otxt -osrt -of "$BASE"

# ٤) نمسح الملف الوسيط (ترشيد للمساحة)
rm -f "$WAV"

echo "خلصنا: ${BASE}.txt و ${BASE}.srt"
