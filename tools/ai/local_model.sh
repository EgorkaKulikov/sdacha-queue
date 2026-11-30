#!/bin/sh
# Бесплатный провайдер без ключа: Ollama прямо в раннере GitHub Actions (или у себя на ноутбуке).
# Ставит Ollama, поднимает сервер, скачивает модель и печатает переменные для llm_step.py:
#   OPENAI_BASE_URL=http://localhost:11434/v1  OPENAI_API_KEY=ollama  AI_MODEL=<модель>  AI_STRUCTURED=1
# В workflow вывод добавляется в $GITHUB_ENV. Модель — переменная репозитория AI_LOCAL_MODEL
# (по умолчанию qwen2.5:7b-instruct: ~4.7 ГБ, ~1–2 минуты на ответ на CPU раннера).
set -eu
MODEL="${1:-${AI_LOCAL_MODEL:-qwen2.5:7b-instruct}}"
if ! command -v ollama >/dev/null 2>&1; then
  curl -fsSL https://ollama.com/install.sh | sh >/dev/null
fi
if ! curl -sf http://localhost:11434/api/version >/dev/null 2>&1; then
  (OLLAMA_CONTEXT_LENGTH="${OLLAMA_CONTEXT_LENGTH:-16384}" nohup ollama serve >/tmp/ollama.log 2>&1 &)
  for _ in $(seq 1 30); do curl -sf http://localhost:11434/api/version >/dev/null 2>&1 && break; sleep 1; done
fi
ollama pull "$MODEL" >/dev/null
echo "OPENAI_BASE_URL=http://localhost:11434/v1"
echo "OPENAI_API_KEY=ollama"
echo "AI_MODEL=$MODEL"
echo "AI_STRUCTURED=1"
echo "AI_TIMEOUT=600"
echo "AI_MAX_CONTEXT_CHARS=${AI_MAX_CONTEXT_CHARS:-40000}"
