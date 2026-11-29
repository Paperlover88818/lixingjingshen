#!/bin/zsh
set -u

ROOT="/Users/paperlover/Documents/ChatGPT/带我学解几"
cd "$ROOT"
mkdir -p work

if [[ -z "${DEEPSEEK_API_KEY:-}" ]]; then
  print -u2 "DEEPSEEK_API_KEY 未设置；请在同一个终端设置后再启动。"
  exit 2
fi

print "任务将在后台持续运行；日志：$ROOT/work/pipeline.log"
print "停止任务：kill $(cat work/pipeline.pid 2>/dev/null || echo '<pid>')"
nohup zsh -c '
  while true; do
    if ./run_pipeline.sh >> work/pipeline.log 2>&1; then
      print -r -- "[$(date)] pipeline completed"
      break
    fi
    print -r -- "[$(date)] pipeline failed; retrying in 60 seconds"
    sleep 60
  done
' > work/pipeline-launch.log 2>&1 &
print $! > work/pipeline.pid
disown $! 2>/dev/null || true
