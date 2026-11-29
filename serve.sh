#!/bin/zsh
set -euo pipefail
ROOT="/Users/paperlover/Documents/ChatGPT/带我学解几"
cd "$ROOT"
mkdir -p work

if command -v lsof >/dev/null 2>&1; then
  existing=$(lsof -tiTCP:8000 -sTCP:LISTEN 2>/dev/null || true)
  if [[ -n "$existing" ]]; then
    print "网站服务器已在运行：PID ${existing//$'\n'/, }"
  else
    nohup python3 -m http.server 8000 --directory . > work/server.log 2>&1 &
    print $! > work/server.pid
    disown $! 2>/dev/null || true
    print "网站服务器已启动：PID $(cat work/server.pid)"
  fi
else
  nohup python3 -m http.server 8000 --directory . > work/server.log 2>&1 &
  print $! > work/server.pid
  disown $! 2>/dev/null || true
  print "网站服务器已启动：PID $(cat work/server.pid)"
fi

open "http://localhost:8000/web/" 2>/dev/null || true
