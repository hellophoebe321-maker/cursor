#!/usr/bin/env bash
set -euo pipefail

# Sync Antigravity conversation history via iCloud Drive using rsync
# Usage:
#   bash ~/Desktop/Cursor/antigravity-config/sync-history.sh push [--force]
#   bash ~/Desktop/Cursor/antigravity-config/sync-history.sh pull [--force]
#   bash ~/Desktop/Cursor/antigravity-config/sync-history.sh status

LOCAL_DIR="$HOME/.gemini/antigravity"
ICLOUD_ROOT="$HOME/Library/Mobile Documents/com~apple~CloudDocs"
CLOUD_DIR="$ICLOUD_ROOT/AntigravityHistory"

ACTION="${1:-}"
FORCE="${2:-}"

if [ -z "$ACTION" ] || [[ ! "$ACTION" =~ ^(push|pull|status)$ ]]; then
  echo "Usage: $0 {push|pull|status} [--force]"
  echo "  push   - Upload local conversation history to iCloud Drive"
  echo "  pull   - Download conversation history from iCloud Drive to local"
  echo "  status - Show last sync info and folder sizes"
  exit 1
fi

if [ ! -d "$ICLOUD_ROOT" ]; then
  echo "Error: iCloud Drive folder not found at $ICLOUD_ROOT"
  echo "Please enable iCloud Drive in System Settings first."
  exit 1
fi

if [ "$ACTION" = "status" ]; then
  echo "=== Local ($LOCAL_DIR) ==="
  du -sh "$LOCAL_DIR/conversations" "$LOCAL_DIR/brain" "$LOCAL_DIR/conversation_summaries.db"* 2>/dev/null || true
  echo ""
  echo "=== iCloud ($CLOUD_DIR) ==="
  if [ -f "$CLOUD_DIR/LAST_SYNC.txt" ]; then
    cat "$CLOUD_DIR/LAST_SYNC.txt"
  else
    echo "(No sync record yet)"
  fi
  du -sh "$CLOUD_DIR" 2>/dev/null || true
  exit 0
fi

# Safety check: warn if Antigravity desktop app is still running
if [ "$FORCE" != "--force" ]; then
  if pgrep -x "Antigravity" >/dev/null 2>&1 || pgrep -f "/Antigravity.app/" >/dev/null 2>&1; then
    echo "Warning: Antigravity app appears to be running!"
    echo "Please quit Antigravity (Cmd+Q) first to avoid corrupting conversation_summaries.db."
    echo "Or re-run with --force if you know what you are doing."
    exit 1
  fi
fi

mkdir -p "$CLOUD_DIR" "$LOCAL_DIR"

RSYNC_ITEMS=(
  "conversations"
  "brain"
  "annotations"
  "conversation_summaries.db"
  "conversation_summaries.db-wal"
  "conversation_summaries.db-shm"
  "agyhub_summaries_proto.pb"
)

if [ "$ACTION" = "push" ]; then
  echo "Pushing Antigravity history to iCloud Drive..."
  for item in "${RSYNC_ITEMS[@]}"; do
    if [ -e "$LOCAL_DIR/$item" ]; then
      if [ -d "$LOCAL_DIR/$item" ]; then
        rsync -a --delete "$LOCAL_DIR/$item/" "$CLOUD_DIR/$item/"
      else
        rsync -a "$LOCAL_DIR/$item" "$CLOUD_DIR/$item"
      fi
    fi
  done
  {
    echo "Last Push: $(date '+%Y-%m-%d %H:%M:%S %Z')"
    echo "Host: $(hostname)"
    echo "User: $(whoami)"
  } > "$CLOUD_DIR/LAST_SYNC.txt"
  echo "Done! Synced to: $CLOUD_DIR"
  du -sh "$CLOUD_DIR"

elif [ "$ACTION" = "pull" ]; then
  if [ ! -d "$CLOUD_DIR/conversations" ]; then
    echo "Error: No conversation history found in $CLOUD_DIR"
    exit 1
  fi

  # Backup existing local history before overwriting
  BACKUP_DIR="$LOCAL_DIR/.backup-history-$(date +%Y%m%d-%H%M%S)"
  mkdir -p "$BACKUP_DIR"
  for item in "${RSYNC_ITEMS[@]}"; do
    if [ -e "$LOCAL_DIR/$item" ]; then
      cp -R "$LOCAL_DIR/$item" "$BACKUP_DIR/"
    fi
  done
  echo "• Backed up current local history to: $BACKUP_DIR"

  echo "Pulling Antigravity history from iCloud Drive..."
  for item in "${RSYNC_ITEMS[@]}"; do
    if [ -e "$CLOUD_DIR/$item" ]; then
      if [ -d "$CLOUD_DIR/$item" ]; then
        rsync -a --delete "$CLOUD_DIR/$item/" "$LOCAL_DIR/$item/"
      else
        rsync -a "$CLOUD_DIR/$item" "$LOCAL_DIR/$item"
      fi
    fi
  done
  echo "Done! Restored from: $CLOUD_DIR"
  if [ -f "$CLOUD_DIR/LAST_SYNC.txt" ]; then
    cat "$CLOUD_DIR/LAST_SYNC.txt"
  fi
fi
