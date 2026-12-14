#!/bin/bash
# Binance Square 热门帖分析 — cron wrapper
# 需要：公司内网 / VPN（访问 litellm 代理）
# 用法：bash run_trending.sh
# cron 配置：30 9,18 * * * /Users/panphoebe/Desktop/Cursor/projects/creator-os/scripts/run_trending.sh

export ANTHROPIC_BASE_URL="https://litellm.safuapi.prod.secfdg.net"
export LLM_MODEL="anthropic/claude-sonnet-4.6"
export PATH="/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin"

SCRIPT_DIR="/Users/panphoebe/Desktop/Cursor/projects/creator-os/scripts"
LOG_FILE="$SCRIPT_DIR/cron.log"

echo "===== $(date '+%Y-%m-%d %H:%M:%S') =====" >> "$LOG_FILE"
python3 "$SCRIPT_DIR/square_trending_digest.py" >> "$LOG_FILE" 2>&1
echo "exit: $?" >> "$LOG_FILE"
