#!/usr/bin/env bash
set -euo pipefail

# One-click setup script for syncing Antigravity global GEMINI.md and custom skills
# Usage: bash ./antigravity-config/setup-new-mac.sh

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TARGET_CONFIG_DIR="$HOME/.gemini/config"
TARGET_SKILLS_DIR="$TARGET_CONFIG_DIR/skills"
BACKUP_DIR="$TARGET_CONFIG_DIR/.backup-$(date +%Y%m%d-%H%M%S)"
BACKUP_CREATED=0

mkdir -p "$TARGET_SKILLS_DIR"

link_item() {
  local src="$1"
  local dst="$2"

  if [ -L "$dst" ]; then
    local current_target
    current_target="$(readlink "$dst")"
    if [ "$current_target" = "$src" ]; then
      echo "✓ Already linked: $dst -> $src"
      return
    fi
    rm "$dst"
  elif [ -e "$dst" ]; then
    if [ "$BACKUP_CREATED" -eq 0 ]; then
      mkdir -p "$BACKUP_DIR"
      BACKUP_CREATED=1
    fi
    mv "$dst" "$BACKUP_DIR/"
    echo "• Backed up existing $dst to $BACKUP_DIR/"
  fi

  ln -s "$src" "$dst"
  echo "✓ Linked: $dst -> $src"
}

# 1. Link global GEMINI.md
if [ -f "$SCRIPT_DIR/GEMINI.md" ]; then
  link_item "$SCRIPT_DIR/GEMINI.md" "$TARGET_CONFIG_DIR/GEMINI.md"
fi

# 2. Link each custom skill directory individually (keeps local-only skills like ego-browser untouched)
if [ -d "$SCRIPT_DIR/skills" ]; then
  for skill_path in "$SCRIPT_DIR/skills"/*; do
    [ -d "$skill_path" ] || continue
    skill_name="$(basename "$skill_path")"
    link_item "$skill_path" "$TARGET_SKILLS_DIR/$skill_name"
  done
fi

echo ""
echo "Done! Antigravity global config is now synced with: $SCRIPT_DIR"
if [ "$BACKUP_CREATED" -eq 1 ]; then
  echo "Original files were safely backed up to: $BACKUP_DIR"
fi
