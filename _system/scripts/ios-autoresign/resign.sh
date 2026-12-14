#!/bin/bash
# 通过 USB 连接 iPhone 后，按需重建并重装开发版 App，刷新 7 天免费签名。
# 由 launchd 每小时调用一次；同一 App 成功安装后 6 天内不会重复编译。
set -uo pipefail

export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin"

BASE_DIR="$(cd "$(dirname "$0")" && pwd)"
# shellcheck source=/dev/null
source "$BASE_DIR/config.sh"

STATE_DIR="$HOME/.local/state/ios-autoresign"
BUILD_DIR="$BASE_DIR/build"
LOG_DIR="$HOME/Library/Logs/ios-autoresign"
LOG="$LOG_DIR/autoresign.log"
mkdir -p "$STATE_DIR" "$BUILD_DIR" "$LOG_DIR"

log() { printf '%s %s\n' "$(date '+%Y-%m-%d %H:%M:%S')" "$*"; }

# 防止上一轮还没跑完又启动一轮
LOCK="$STATE_DIR/.lock"
if ! mkdir "$LOCK" 2>/dev/null; then
  # 超过 2 小时的锁视为残留
  if [ -d "$LOCK" ] && [ $(( $(date +%s) - $(stat -f %m "$LOCK" 2>/dev/null || echo 0) )) -gt 7200 ]; then
    rm -rf "$LOCK"
    mkdir "$LOCK" 2>/dev/null || exit 0
  else
    exit 0
  fi
fi
trap 'rm -rf "$LOCK"' EXIT

exec >> "$LOG" 2>&1
log "=== ios-autoresign start ==="

# 1. 找通过 USB 连接、已配对的 iPhone
TMP_DEVICES="$(mktemp -d)"
trap 'rm -rf "$TMP_DEVICES" "$LOCK"' EXIT
if ! xcrun devicectl list devices --json-output "$TMP_DEVICES/devices.json" >/dev/null 2>&1; then
  log "devicectl list devices failed; Xcode/CoreDevice 可能没就绪"
  exit 0
fi

UDID=""
DEVICE_NAME=""
read -r UDID DEVICE_NAME < <(/usr/bin/python3 -I - "$TMP_DEVICES/devices.json" <<'PY'
import json, sys
try:
    d = json.load(open(sys.argv[1]))
except Exception:
    sys.exit(1)
for dev in d.get("result", {}).get("devices", []):
    hw = dev.get("hardwareProperties", {})
    props = dev.get("deviceProperties", {})
    conn = dev.get("connectionProperties", {})
    if hw.get("platform") != "iOS" or not hw.get("udid"):
        continue
    if conn.get("pairingState") != "paired":
        continue
    if props.get("bootState") not in (None, "booted"):
        continue
    name = (props.get("name") or "iPhone").replace(" ", "_")
    print(hw["udid"], name)
    break
PY
)

if [ -z "${UDID:-}" ]; then
  log "没有已连接的 iPhone；本轮跳过"
  exit 0
fi
log "设备：${DEVICE_NAME}（${UDID}）"

# 2. 手机锁屏时装不了，等下一轮
if xcrun devicectl device info lockState --device "$UDID" 2>/dev/null | grep -q "passcodeRequired: true"; then
  log "手机处于锁屏状态；解锁后再插线，或等下一轮"
  exit 0
fi

# 3. 从 Xcode 账号里取 Personal Team
TEAM_ID="$(defaults export com.apple.dt.Xcode - 2>/dev/null | /usr/bin/python3 -I - <<'PY'
import plistlib, sys
try:
    d = plistlib.load(sys.stdin.buffer)
except Exception:
    sys.exit(0)
teams = [t for ts in d.get("IDEProvisioningTeamByIdentifier", {}).values() for t in ts]
teams.sort(key=lambda t: not t.get("isFreeProvisioningTeam", False))
print(teams[0]["teamID"] if teams else "")
PY
)"
if [ -z "$TEAM_ID" ]; then
  log "找不到 Xcode 开发团队：请打开 Xcode → Settings → Accounts 登录 Apple ID，确认出现 (Personal Team)"
  exit 1
fi
log "团队：$TEAM_ID"

# Typefree 的 XcodeGen 工程需要这个变量
export TYPEFREE_TEAM_ID="$TEAM_ID"

# 4. 逐个 App 续签
for entry in "${APPS[@]}"; do
  IFS='|' read -r name project scheme bundle <<< "$entry"
  [ -n "$name" ] || continue

  if [ ! -d "$project" ]; then
    log "跳过 $name：工程目录不存在（$project）"
    continue
  fi

  LAST="$STATE_DIR/$bundle.last"
  if [ -f "$LAST" ]; then
    LAST_TS="$(cat "$LAST" 2>/dev/null || echo 0)"
    case "$LAST_TS" in ''|*[!0-9]*) LAST_TS=0 ;; esac
    AGE=$(( $(date +%s) - LAST_TS ))
    if [ "$AGE" -ge 0 ] && [ "$AGE" -lt "$RENEW_AFTER_SECONDS" ]; then
      log "跳过 $name：$(( AGE / 3600 )) 小时前刚续过，未满 6 天"
      continue
    fi
  fi

  # 有 project.yml 但没有 .xcodeproj 时，先 XcodeGen
  PROJECT_FILE="$(find "$project" -maxdepth 1 -name '*.xcodeproj' -print -quit)"
  if [ -z "$PROJECT_FILE" ] && [ -f "$project/project.yml" ]; then
    if ! command -v xcodegen >/dev/null 2>&1; then
      log "跳过 $name：需要 xcodegen 生成工程，但 xcodegen 未安装"
      continue
    fi
    log "$name：xcodegen generate"
    if ! ( cd "$project" && xcodegen generate --quiet ); then
      log "$name：xcodegen 失败"
      continue
    fi
    PROJECT_FILE="$(find "$project" -maxdepth 1 -name '*.xcodeproj' -print -quit)"
  fi

  if [ -z "$PROJECT_FILE" ]; then
    log "跳过 $name：没有找到 .xcodeproj"
    continue
  fi

  APP_BUILD_DIR="$BUILD_DIR/$name"
  BUILD_LOG="$BUILD_DIR/$name-build.log"
  rm -rf "$APP_BUILD_DIR"
  log "$name：开始编译（$(basename "$PROJECT_FILE") / $scheme）"
  if ! xcodebuild \
      -project "$PROJECT_FILE" \
      -scheme "$scheme" \
      -configuration Release \
      -destination "id=$UDID" \
      -derivedDataPath "$APP_BUILD_DIR" \
      -allowProvisioningUpdates \
      -allowProvisioningDeviceRegistration \
      DEVELOPMENT_TEAM="$TEAM_ID" \
      build > "$BUILD_LOG" 2>&1; then
    log "$name：编译失败，最后 30 行："
    tail -30 "$BUILD_LOG" | sed 's/^/  /'
    continue
  fi

  APP_PATH=""
  for candidate in "$APP_BUILD_DIR"/Build/Products/Release-iphoneos/*.app; do
    [ -d "$candidate" ] || continue
    candidate_id="$(plutil -extract CFBundleIdentifier raw "$candidate/Info.plist" 2>/dev/null || true)"
    if [ "$candidate_id" = "$bundle" ]; then
      APP_PATH="$candidate"
      break
    fi
    [ -z "$APP_PATH" ] && APP_PATH="$candidate"
  done

  if [ -z "$APP_PATH" ] || [ ! -d "$APP_PATH" ]; then
    log "$name：编译成功但没找到 .app"
    continue
  fi

  log "$name：安装 $APP_PATH"
  if xcrun devicectl device install app --device "$UDID" "$APP_PATH" >/dev/null 2>&1; then
    date +%s > "$LAST"
    log "$name：安装成功，已记录续签时间"
  else
    log "$name：安装失败（手机是否解锁/信任？）"
  fi
done

log "=== ios-autoresign done ==="
