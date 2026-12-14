"""Local file operation tools for Claude tool_use."""

import os
import stat
from datetime import datetime, timezone
from pathlib import Path

from config import ALLOWED_FILE_ROOT, BLOCKED_PATHS

# ---------------------------------------------------------------------------
# Path validation
# ---------------------------------------------------------------------------

def _validate_path(path: str) -> str:
    """Resolve and validate a path. Returns the resolved absolute path."""
    resolved = os.path.realpath(os.path.expanduser(path))
    root = os.path.realpath(ALLOWED_FILE_ROOT)

    if not resolved.startswith(root + os.sep) and resolved != root:
        raise PermissionError(
            f"Access denied: path must be under {ALLOWED_FILE_ROOT}"
        )

    for blocked in BLOCKED_PATHS:
        if blocked in resolved:
            raise PermissionError(f"Access denied: blocked path component '{blocked}'")

    return resolved


# ---------------------------------------------------------------------------
# Tool implementations
# ---------------------------------------------------------------------------

def read_file(path: str) -> str:
    """Read a file and return its content."""
    resolved = _validate_path(path)
    if not os.path.isfile(resolved):
        return f"Error: '{path}' is not a file or does not exist."
    size = os.path.getsize(resolved)
    if size > 1_000_000:
        return f"Error: file too large ({size:,} bytes). Max 1 MB for reading."
    with open(resolved, "r", encoding="utf-8", errors="replace") as f:
        return f.read()


def write_file(path: str, content: str) -> str:
    """Write content to a file. Creates parent directories if needed."""
    resolved = _validate_path(path)
    os.makedirs(os.path.dirname(resolved), exist_ok=True)
    with open(resolved, "w", encoding="utf-8") as f:
        f.write(content)
    return f"Successfully wrote {len(content)} characters to {path}"


def list_directory(path: str) -> str:
    """List contents of a directory."""
    resolved = _validate_path(path)
    if not os.path.isdir(resolved):
        return f"Error: '{path}' is not a directory or does not exist."
    entries = sorted(os.listdir(resolved))
    lines = []
    for name in entries:
        full = os.path.join(resolved, name)
        if os.path.isdir(full):
            lines.append(f"📁 {name}/")
        else:
            size = os.path.getsize(full)
            lines.append(f"📄 {name}  ({_human_size(size)})")
    if not lines:
        return "(empty directory)"
    return "\n".join(lines)


def create_directory(path: str) -> str:
    """Create a directory (including parents)."""
    resolved = _validate_path(path)
    os.makedirs(resolved, exist_ok=True)
    return f"Directory created: {path}"


def send_file_to_user(path: str) -> str:
    """Mark a file to be sent to the user via Telegram. Returns a special marker."""
    resolved = _validate_path(path)
    if not os.path.isfile(resolved):
        return f"Error: '{path}' is not a file or does not exist."
    size = os.path.getsize(resolved)
    if size > 50_000_000:
        return f"Error: file too large ({size:,} bytes). Telegram limit is 50 MB."
    # Return special marker that bot.py will detect and send as file
    return f"__SEND_FILE__:{resolved}"


def file_info(path: str) -> str:
    """Get metadata about a file or directory."""
    resolved = _validate_path(path)
    if not os.path.exists(resolved):
        return f"Error: '{path}' does not exist."
    st = os.stat(resolved)
    is_dir = stat.S_ISDIR(st.st_mode)
    mtime = datetime.fromtimestamp(st.st_mtime, tz=timezone.utc)
    info = {
        "path": resolved,
        "type": "directory" if is_dir else "file",
        "size": _human_size(st.st_size),
        "modified": mtime.strftime("%Y-%m-%d %H:%M:%S UTC"),
        "permissions": stat.filemode(st.st_mode),
    }
    return "\n".join(f"{k}: {v}" for k, v in info.items())


# ---------------------------------------------------------------------------
# Tool definitions for Claude API
# ---------------------------------------------------------------------------

TOOL_DEFINITIONS = [
    {
        "name": "read_file",
        "description": "Read the contents of a file. Path must be under the allowed root directory.",
        "input_schema": {
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": "Absolute or relative path to the file",
                }
            },
            "required": ["path"],
        },
    },
    {
        "name": "write_file",
        "description": "Write content to a file. Creates parent directories if needed. Path must be under the allowed root directory.",
        "input_schema": {
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": "Absolute or relative path to the file",
                },
                "content": {
                    "type": "string",
                    "description": "Content to write to the file",
                },
            },
            "required": ["path", "content"],
        },
    },
    {
        "name": "list_directory",
        "description": "List the contents of a directory, showing files and subdirectories.",
        "input_schema": {
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": "Absolute or relative path to the directory",
                }
            },
            "required": ["path"],
        },
    },
    {
        "name": "create_directory",
        "description": "Create a new directory (including parent directories if needed).",
        "input_schema": {
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": "Absolute or relative path for the new directory",
                }
            },
            "required": ["path"],
        },
    },
    {
        "name": "send_file_to_user",
        "description": "Send a file from the local computer to the user via Telegram. Use this when the user asks to receive, download, or get a file. Path must be under the allowed root directory.",
        "input_schema": {
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": "Absolute or relative path to the file to send",
                }
            },
            "required": ["path"],
        },
    },
    {
        "name": "file_info",
        "description": "Get metadata about a file or directory (size, modified time, permissions).",
        "input_schema": {
            "type": "object",
            "properties": {
                "path": {
                    "type": "string",
                    "description": "Absolute or relative path to the file or directory",
                }
            },
            "required": ["path"],
        },
    },
]

# Map tool name → function
TOOL_HANDLERS = {
    "read_file": read_file,
    "write_file": write_file,
    "list_directory": list_directory,
    "create_directory": create_directory,
    "send_file_to_user": send_file_to_user,
    "file_info": file_info,
}

# Special marker prefix for file sending
SEND_FILE_MARKER = "__SEND_FILE__:"


def _human_size(size: int) -> str:
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024:
            return f"{size:.1f} {unit}" if unit != "B" else f"{size} B"
        size /= 1024
    return f"{size:.1f} TB"
