#!/bin/bash
# 安装/更新每小时的自动续签 LaunchAgent。
# 运行前请确认：
#   1. Xcode 已登录 Apple ID（Personal Team）
#   2. config.sh 里的 APPS 路径已改成真实工程目录
#   3. 手机已 USB 连接并信任此 Mac
set -euo pipefail

BASE_DIR="$(cd "$(dirname "$0")" && pwd)"
LABEL="com.phoebe.ios-autoresign"
PLIST="$HOME/Library/LaunchAgents/$LABEL.plist"
LOG_DIR="$HOME/Library/Logs/ios-autoresign"
mkdir -p "$HOME/Library/LaunchAgents" "$LOG_DIR"

cat > "$PLIST" <<PLIST
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>$LABEL</string>
    <key>ProgramArguments</key>
    <array>
        <string>/bin/bash</string>
        <string>$BASE_DIR/resign.sh</string>
    </array>
    <key>EnvironmentVariables</key>
    <dict>
        <key>PATH</key>
        <string>$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin</string>
        <key>HOME</key>
        <string>$HOME</string>
    </dict>
    <key>StartInterval</key>
    <integer>3600</integer>
    <key>RunAtLoad</key>
    <false/>
    <key>StandardOutPath</key>
    <string>$LOG_DIR/launchd.out.log</string>
    <key>StandardErrorPath</key>
    <string>$LOG_DIR/launchd.err.log</string>
</dict>
</plist>
PLIST

plutil -lint "$PLIST"

launchctl bootout "gui/$(id -u)/$LABEL" 2>/dev/null || true
launchctl bootstrap "gui/$(id -u)" "$PLIST"
launchctl enable "gui/$(id -u)/$LABEL" 2>/dev/null || true

echo "已安装 $LABEL"
echo "日志：$LOG_DIR/autoresign.log"
echo "手动跑一次：bash $BASE_DIR/resign.sh"
echo "卸载：launchctl bootout gui/$(id -u)/$LABEL && rm $PLIST"
