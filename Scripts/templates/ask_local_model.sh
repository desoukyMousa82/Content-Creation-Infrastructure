#!/usr/bin/env bash
# يشغّل أي ملف برومبت على موديل محلي (Ollama) — بدون إنترنت وبدون مفتاح.
#
# الاستخدام:
#   bash Scripts/templates/ask_local_model.sh Scripts/templates/prompts_ar.md
#   MODEL=<اسم الموديل> bash Scripts/templates/ask_local_model.sh prompt.txt
#
# لو مش محدد موديل، بياخد أول موديل متسطّب عندك.

set -euo pipefail

PROMPT_FILE="${1:?اكتب مسار ملف البرومبت}"

if ! command -v ollama >/dev/null 2>&1; then
  echo "مش لاقي Ollama. نزّله الأول من https://github.com/ollama/ollama"
  exit 1
fi

MODEL="${MODEL:-$(ollama list | awk 'NR==2{print $1}')}"

if [ -z "${MODEL:-}" ]; then
  echo "مفيش موديل متسطّب. نزّل واحد الأول: ollama pull <اسم الموديل>"
  exit 1
fi

echo "بنشغّل الموديل: $MODEL"
echo "---"
ollama run "$MODEL" < "$PROMPT_FILE"
