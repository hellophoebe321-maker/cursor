#!/bin/bash
# 启动 Chrome with remote debugging port
# 用于 Playwright/browser-use 连接已登录的浏览器

PORT=9222

# 检查是否已经在运行
if curl -s "http://localhost:$PORT/json/version" > /dev/null 2>&1; then
  echo "Chrome debug 端口已在运行 (port $PORT)"
  exit 0
fi

echo "启动 Chrome (debug port $PORT)..."
/Applications/Google\ Chrome.app/Contents/MacOS/Google\ Chrome --remote-debugging-port=$PORT &
