#!/usr/bin/env bash
# 启动「mitmproxy 抓包 + 走代理的 coding agent」会话
# 用法: bash scripts/session.sh <两位会话编号> [端口]
# 示例: bash scripts/session.sh 01
set -euo pipefail

SESSION="${1:-01}"
PORT="${2:-8080}"

# 工具路径（Windows）
MITMDUMP="D:/game/tools/mitmproxy/extracted/mitmdump.exe"
CERT="C:/Users/Lenovo/.mitmproxy/mitmproxy-ca-cert.pem"

# 定位到项目根目录
cd "$(dirname "$0")/.."
OUT="traces/session-${SESSION}.mitm"

# 清理旧文件，避免 mitmdump -w 追加
rm -f "$OUT"

echo "[capture] 启动 mitmdump -> $OUT  (port $PORT)"
"$MITMDUMP" --listen-port "$PORT" -w "$OUT" --set flow_detail=2 &
MITM_PID=$!
trap 'kill "$MITM_PID" 2>/dev/null' EXIT
sleep 2

# 走代理启动 coding agent
export HTTPS_PROXY="http://127.0.0.1:${PORT}"
export HTTP_PROXY="http://127.0.0.1:${PORT}"
export NODE_EXTRA_CA_CERTS="$CERT"
# 本地回环不抓（游戏本地服务器等），只抓 agent 的外部 API 调用
export NO_PROXY="localhost,127.0.0.1"

echo "[agent] 启动 claude（本轮目标见 traces/rerun-runbook.md）"
echo "  本轮结束后退出 claude 即自动停止抓包。"
claude
