#!/bin/zsh
set -euo pipefail

ROOT="/Users/paperlover/Documents/ChatGPT/带我学解几"
PDF="/Users/paperlover/Downloads/101教材 几何学 杨翎 彩色600dpi(不要外传)(1).pdf"
PYTHON="/Users/paperlover/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3"

if [[ -z "${DEEPSEEK_API_KEY:-}" ]]; then
  print -u2 "DEEPSEEK_API_KEY 未设置。请在同一个终端先执行：export DEEPSEEK_API_KEY='你的新Key'"
  exit 2
fi

cd "$ROOT"
mkdir -p work data

if [[ ! -s work/ocr.jsonl ]]; then
  print "[1/2] OCR 扫描教材"
  swiftc scripts/ocr_pdf.swift -o work/ocr_pdf
  work/ocr_pdf "$PDF" work/ocr.jsonl
else
  print "[1/2] 已发现现有 OCR 结果，跳过"
fi

print "[2/2] 调用 DeepSeek 整理第二、三章"
"$PYTHON" -u scripts/deepseek_pipeline.py work/ocr.jsonl data
print "完成。网页可运行：./serve.sh"
