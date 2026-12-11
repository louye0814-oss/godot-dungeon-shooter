#!/usr/bin/env bash
# 编排一个 session：启动 mitmdump 抓包 -> headless claude 走代理完成本轮 -> 自动停抓包
# 用法: bash scripts/_run_headless.sh <session-num>
set -euo pipefail

SESSION="${1:?用法: _run_headless.sh <session-num>}"
PORT="${2:-8080}"

MITMDUMP="D:/game/tools/mitmproxy/extracted/mitmdump.exe"
CERT="C:/Users/Lenovo/.mitmproxy/mitmproxy-ca-cert.pem"

cd "$(dirname "$0")/.."
OUT="traces/session-${SESSION}.mitm"
PROMPT_FILE="traces/prompts/session-${SESSION}.md"
[ -f "$PROMPT_FILE" ] || { echo "[x] 缺少 prompt: $PROMPT_FILE"; exit 1; }

rm -f "$OUT"
"$MITMDUMP" --listen-port "$PORT" -w "$OUT" --set flow_detail=2 &
MITM_PID=$!
trap 'kill "$MITM_PID" 2>/dev/null' EXIT
sleep 2

export HTTPS_PROXY="http://127.0.0.1:${PORT}"
export HTTP_PROXY="http://127.0.0.1:${PORT}"
export NODE_EXTRA_CA_CERTS="$CERT"
export NO_PROXY="localhost,127.0.0.1"

echo "[run] session-${SESSION} 开始（抓包 -> $OUT）"
claude -p "$(cat "$PROMPT_FILE")" --permission-mode bypassPermissions --allowedTools "Bash,Read,Write,Edit,Glob,Grep"
echo "[run] session-${SESSION} 结束"
