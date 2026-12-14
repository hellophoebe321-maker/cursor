#!/usr/bin/env bash
# local-install.sh — Build 截屏工具 from source on this Mac and install it.
#
# Usage:
#   ./scripts/local-install.sh              # build + install + relaunch
#   ./scripts/local-install.sh --no-launch  # build + install only
#
# Handles the three quirks this machine needs:
#   1. GitHub is slow/flaky here → dependency fetches go through a mirror
#      (override with SNAPSHOT_GIT_MIRROR, or set SNAPSHOT_NO_MIRROR=1).
#   2. Swift 6.3.3 crashes in the EarlyPerfInliner pass → that pass is disabled.
#   3. Signing with a stable self-signed identity so Screen Recording /
#      Microphone grants survive rebuilds (falls back to ad-hoc).

set -euo pipefail

cd "$(cd "$(dirname "$0")/.." && pwd)"

SCHEME="Snapzy"
DERIVED="build"
APP_NAME="截屏工具"
APP_PATH="/Applications/${APP_NAME}.app"
CERT_NAME="${CERT_NAME:-ScreenshotTool Self-Signed}"
MIRROR="${SNAPSHOT_GIT_MIRROR:-https://ghfast.top/https://github.com/}"
LAUNCH=1
[[ "${1:-}" == "--no-launch" ]] && LAUNCH=0

info() { printf "\n▸ %s\n" "$*"; }
ok()   { printf "✔ %s\n" "$*"; }
warn() { printf "⚠ %s\n" "$*" >&2; }

# ---------------------------------------------------------------------------
# Temporary git config (environment only — never touches ~/.gitconfig)
# ---------------------------------------------------------------------------
if [[ -z "${SNAPSHOT_NO_MIRROR:-}" ]]; then
  export GIT_CONFIG_COUNT=5
  export GIT_CONFIG_KEY_0="url.${MIRROR}.insteadOf"
  export GIT_CONFIG_VALUE_0="https://github.com/"
  export GIT_CONFIG_KEY_1="http.version"
  export GIT_CONFIG_VALUE_1="HTTP/1.1"
  export GIT_CONFIG_KEY_2="http.postBuffer"
  export GIT_CONFIG_VALUE_2="524288000"
  export GIT_CONFIG_KEY_3="http.lowSpeedLimit"
  export GIT_CONFIG_VALUE_3="0"
  export GIT_CONFIG_KEY_4="http.lowSpeedTime"
  export GIT_CONFIG_VALUE_4="999999"
  info "Using git mirror: $MIRROR"
fi

# ---------------------------------------------------------------------------
# Build
# ---------------------------------------------------------------------------
info "Building $SCHEME (Release)…"
xcodebuild build \
  -project "${SCHEME}.xcodeproj" \
  -scheme "$SCHEME" \
  -configuration Release \
  -destination 'platform=macOS,arch=arm64' \
  -derivedDataPath "$DERIVED" \
  CODE_SIGN_IDENTITY="-" \
  CODE_SIGN_STYLE=Manual \
  DEVELOPMENT_TEAM="" \
  CODE_SIGNING_REQUIRED=YES \
  CODE_SIGNING_ALLOWED=YES \
  OTHER_SWIFT_FLAGS='$(inherited) -Xfrontend -disable-sil-perf-optzns' \
  > "$DERIVED/build.log" 2>&1 \
  || { tr '\r' '\n' < "$DERIVED/build.log" | grep -E "error:|BUILD FAILED" | tail -20; exit 1; }

BUILT_APP="$DERIVED/Build/Products/Release/${SCHEME}.app"
[[ -d "$BUILT_APP" ]] || { warn "Build product not found: $BUILT_APP"; exit 1; }
ok "Build succeeded"

# ---------------------------------------------------------------------------
# Install
# ---------------------------------------------------------------------------
info "Installing to ${APP_PATH}…"
pkill -f "${APP_PATH}/Contents/MacOS/${SCHEME}" 2>/dev/null || true
sleep 1
rm -rf "$APP_PATH"
ditto "$BUILT_APP" "$APP_PATH"

if security find-identity -v -p codesigning 2>/dev/null | grep -qF "$CERT_NAME"; then
  info "Signing with \"$CERT_NAME\" (permissions persist across rebuilds)"
  codesign --force --deep --preserve-metadata=entitlements --sign "$CERT_NAME" "$APP_PATH"
else
  warn "No \"$CERT_NAME\" identity found — falling back to ad-hoc."
  warn "Run ./scripts/local-signing-cert.sh once, then permissions stop resetting."
  codesign --force --deep --preserve-metadata=entitlements --sign - "$APP_PATH"
fi

xattr -cr "$APP_PATH"
ok "Installed $APP_PATH"

# ---------------------------------------------------------------------------
# Launch
# ---------------------------------------------------------------------------
if [[ "$LAUNCH" == "1" ]]; then
  info "Launching…"
  open -a "$APP_PATH"
  sleep 2
  ok "Done"
else
  ok "Done (not launched)"
fi
