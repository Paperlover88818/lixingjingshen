#!/bin/zsh
set -u
ROOT="/Users/paperlover/Documents/ChatGPT/带我学解几"
cd "$ROOT"
if [[ -f work/pipeline.pid ]]; then
  pid=$(tr -d '[:space:]' < work/pipeline.pid)
  if ps -p "$pid" >/dev/null 2>&1; then
    echo "运行中：PID $pid"
  else
    echo "后台任务已停止；查看 work/pipeline.log 获取原因"
  fi
else
  echo "尚未启动后台任务"
fi
echo "已生成的小节文件：$(find data -name 'section-*.json' | wc -l | tr -d ' ')"
echo "已生成的章节总览：$(find data -name summary.json | wc -l | tr -d ' ')"
if [[ -f data/exercise-bank.json ]]; then echo "习题库：已生成"; else echo "习题库：生成中或尚未开始"; fi
echo "最近日志："
tail -12 work/pipeline.log 2>/dev/null || true
