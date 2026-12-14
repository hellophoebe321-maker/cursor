"""Claude API client via OpenAI-compatible proxy (LiteLLM) with tool_use.
Also supports routing through local Claude Code CLI for skill access."""

from __future__ import annotations

import asyncio
import json
import logging
import os
import subprocess
from collections import defaultdict
from typing import Optional, List, Dict, Any

from openai import OpenAI

from config import API_KEY, API_BASE_URL, CLAUDE_MODEL, MAX_HISTORY, ALLOWED_FILE_ROOT
from tools import TOOL_DEFINITIONS, TOOL_HANDLERS, SEND_FILE_MARKER

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = f"""You are a helpful AI assistant running inside a Telegram bot.
You can chat, answer questions, analyze images and files the user sends.
You also have tools to read/write files on the user's local computer under: {ALLOWED_FILE_ROOT}

Guidelines:
- Reply concisely. Telegram messages should be readable on mobile.
- Use Markdown formatting (bold, italic, code blocks, tables).
- For tabular data, always use Markdown table format (| col | syntax) for clean rendering.
- When using file tools, always confirm what you did.
- If a file operation fails, explain why clearly.
- Be proactive: if the user asks about files, use the tools rather than guessing.
"""

MAX_TOOL_ROUNDS = 10


def _convert_tools_to_openai_format(tools: list) -> list:
    """Convert Anthropic-style tool defs to OpenAI function calling format."""
    result = []
    for tool in tools:
        result.append({
            "type": "function",
            "function": {
                "name": tool["name"],
                "description": tool["description"],
                "parameters": tool["input_schema"],
            },
        })
    return result


OPENAI_TOOLS = _convert_tools_to_openai_format(TOOL_DEFINITIONS)


CLAUDE_CODE_CWD = "/Users/panphoebe/Desktop/Cursor"
CLAUDE_CODE_TIMEOUT = 120  # seconds


class ClaudeClient:
    def __init__(self):
        self.client = OpenAI(api_key=API_KEY, base_url=API_BASE_URL)
        self.histories: Dict[int, List[Dict]] = defaultdict(list)
        # Per-user mode: "api" (default) or "cli" (Claude Code)
        self.modes: Dict[int, str] = defaultdict(lambda: "api")

    def clear_history(self, user_id: int) -> None:
        self.histories[user_id] = []

    def set_mode(self, user_id: int, mode: str) -> str:
        if mode not in ("api", "cli"):
            return "Unknown mode. Use 'api' or 'cli'."
        self.modes[user_id] = mode
        if mode == "cli":
            return "Switched to CLI mode (Claude Code with skills)"
        return "Switched to API mode (direct LLM)"

    def get_mode(self, user_id: int) -> str:
        return self.modes[user_id]

    async def claude_code_chat(self, text: str) -> Dict[str, Any]:
        """Route message through local Claude Code CLI for full skill access."""
        try:
            env = os.environ.copy()
            # Remove nested-session blockers
            env.pop("CLAUDECODE", None)
            env.pop("CLAUDE_CODE", None)
            # Ensure HOME is set (launchd may not set it)
            env.setdefault("HOME", "/Users/panphoebe")
            # Claude Code auth: inject API credentials for LiteLLM proxy
            env["ANTHROPIC_AUTH_TOKEN"] = API_KEY
            env["ANTHROPIC_BASE_URL"] = API_BASE_URL
            # Ensure node/npm are on PATH for launchd environment
            path = env.get("PATH", "")
            for p in ["/usr/local/bin", "/opt/homebrew/bin"]:
                if p not in path:
                    path = p + ":" + path
            env["PATH"] = path

            proc = await asyncio.create_subprocess_exec(
                "/usr/local/bin/claude", "-p", text,
                "--output-format", "text",
                cwd=CLAUDE_CODE_CWD,
                env=env,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            stdout, stderr = await asyncio.wait_for(
                proc.communicate(), timeout=CLAUDE_CODE_TIMEOUT
            )
            output = stdout.decode("utf-8", errors="replace").strip()
            if not output and stderr:
                output = "Error: " + stderr.decode("utf-8", errors="replace").strip()
            return {"text": output or "(No response)", "files": []}
        except asyncio.TimeoutError:
            return {"text": "Claude Code timed out (120s). Try a simpler request.", "files": []}
        except Exception as e:
            logger.error("Claude Code error: %s", e)
            return {"text": f"Claude Code error: {e}", "files": []}

    async def chat(
        self,
        user_id: int,
        text: Optional[str] = None,
        image_data: Optional[bytes] = None,
        image_media_type: str = "image/jpeg",
        file_content: Optional[str] = None,
        file_name: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Send a message to Claude. Returns {"text": str, "files": [path, ...]}."""
        files_to_send: List[str] = []

        # Build user message content
        content_parts = []

        if image_data:
            import base64
            b64 = base64.b64encode(image_data).decode()
            content_parts.append({
                "type": "image_url",
                "image_url": {"url": f"data:{image_media_type};base64,{b64}"},
            })

        msg_text = ""
        if file_content:
            prefix = f"[File: {file_name}]\n" if file_name else "[File content]\n"
            msg_text += prefix + file_content + "\n\n"
        if text:
            msg_text += text

        if not msg_text and not content_parts:
            msg_text = "(empty message)"

        if msg_text:
            content_parts.append({"type": "text", "text": msg_text})

        # For simple text-only, use string content; otherwise use parts
        if len(content_parts) == 1 and content_parts[0].get("type") == "text":
            user_content = content_parts[0]["text"]
        else:
            user_content = content_parts

        history = self.histories[user_id]
        history.append({"role": "user", "content": user_content})

        # Trim history
        if len(history) > MAX_HISTORY * 2:
            history[:] = history[-(MAX_HISTORY * 2):]

        # Build messages with system prompt
        messages = [{"role": "system", "content": SYSTEM_PROMPT}] + history

        # Tool use loop
        for _ in range(MAX_TOOL_ROUNDS):
            try:
                response = self.client.chat.completions.create(
                    model=CLAUDE_MODEL,
                    max_tokens=4096,
                    messages=messages,
                    tools=OPENAI_TOOLS,
                )
            except Exception as e:
                logger.error("API error: %s", e)
                history.pop()
                return {"text": f"API Error: {e}", "files": []}

            choice = response.choices[0]
            assistant_msg = choice.message

            # Add assistant message to history
            history.append(assistant_msg.model_dump(exclude_none=True))
            messages.append(assistant_msg.model_dump(exclude_none=True))

            # If no tool calls, we're done
            if not assistant_msg.tool_calls:
                break

            # Execute tool calls
            for tool_call in assistant_msg.tool_calls:
                fn_name = tool_call.function.name
                try:
                    fn_args = json.loads(tool_call.function.arguments)
                except json.JSONDecodeError:
                    fn_args = {}

                handler = TOOL_HANDLERS.get(fn_name)
                if handler:
                    try:
                        result = handler(**fn_args)
                    except Exception as e:
                        result = f"Error: {e}"
                else:
                    result = f"Unknown tool: {fn_name}"

                logger.info("Tool %s(%s) → %s", fn_name, fn_args, result[:200])

                # Detect file send markers
                if result.startswith(SEND_FILE_MARKER):
                    file_path = result[len(SEND_FILE_MARKER):]
                    files_to_send.append(file_path)
                    result = f"File queued for sending: {file_path}"

                tool_msg = {
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": result,
                }
                history.append(tool_msg)
                messages.append(tool_msg)

        return {
            "text": assistant_msg.content or "(No response)",
            "files": files_to_send,
        }
