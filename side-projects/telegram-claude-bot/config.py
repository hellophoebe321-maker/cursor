from __future__ import annotations

import os
from typing import Set

from dotenv import load_dotenv

load_dotenv()

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
API_KEY = os.getenv("API_KEY", "")
API_BASE_URL = os.getenv("API_BASE_URL", "")
CLAUDE_MODEL = os.getenv("CLAUDE_MODEL", "anthropic/claude-sonnet-4.6")

# Comma-separated Telegram user IDs. Empty = allow all (not recommended).
_ids = os.getenv("ALLOWED_USER_IDS", "")
ALLOWED_USER_IDS: Set[int] = (
    {int(uid.strip()) for uid in _ids.split(",") if uid.strip()}
    if _ids
    else set()
)

# Root directory for file operations. Claude can only access paths under this.
ALLOWED_FILE_ROOT = os.path.expanduser(
    os.getenv("ALLOWED_FILE_ROOT", "~/Desktop")
)

# Sensitive paths that are always blocked
BLOCKED_PATHS = {".env", ".ssh", ".gnupg", ".aws", ".config/gcloud"}

# Max conversation history per user (message pairs)
MAX_HISTORY = 20

# Max file size for Telegram uploads (10 MB)
MAX_FILE_SIZE = 10 * 1024 * 1024
