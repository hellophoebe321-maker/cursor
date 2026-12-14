#!/bin/bash
DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$DIR"
PID_FILE="arena.pid"
LOG_FILE="arena.log"
if [ -f "$PID_FILE" ]; then
    PID=$(cat "$PID_FILE")
    if kill -0 "$PID" 2>/dev/null; then
        echo "Arena 已在运行 (PID=$PID)"
        exit 0
    fi
fi
nohup python3 -u arena.py >> "$LOG_FILE" 2>&1 &
echo $! > "$PID_FILE"
echo "Arena 已启动 (PID=$(cat $PID_FILE))，日志: $LOG_FILE"
