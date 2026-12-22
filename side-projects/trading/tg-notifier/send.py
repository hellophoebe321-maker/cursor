"""
Telegram 群推送统一 CLI（供定时自动化任务与各类监控脚本调用）。

推荐用法（heredoc 单引号 'EOF' 可完全避免 $、反引号、引号被 shell 误解析）：
    python3 /Users/phoebe/Desktop/cursor/side-projects/trading/tg-notifier/send.py --stdin <<'EOF'
    📅 2026-12-22 简报标题
    **重点**：价格 $155.07
    EOF

其他用法：
    python3 send.py --text "简短消息"
    python3 send.py --file /path/to/report.md --target main
    python3 send.py --plain --stdin <<'EOF' ... EOF
"""

from __future__ import annotations

import argparse
import html
import re
import sys
from pathlib import Path

from notifier import TelegramNotifier


def _markdown_to_tg_html(text: str) -> str:
    """
    将常见 Markdown 简报轻量转换为安全的 Telegram HTML：
    - 先对所有文本做 HTML 转义，杜绝 < > & 导致 400 错误
    - 转换 ### 标题、**加粗**、`行内代码`
    - 保留换行、列表与 emoji，适配手机端阅读
    """
    escaped = html.escape(text.strip())
    lines: list[str] = []
    for line in escaped.splitlines():
        # 跳过纯 Markdown 表格分隔线（如 |---|---|）
        if re.match(r"^\s*\|?(\s*:?-+:?\s*\|)+\s*:?-+:?\s*\|?\s*$", line):
            continue
        # 标题 # / ## / ### -> 加粗
        header_match = re.match(r"^#{1,6}\s+(.+)$", line)
        if header_match:
            line = f"<b>{header_match.group(1).strip()}</b>"
        else:
            # 行内代码 `code`
            line = re.sub(r"`([^`]+)`", r"<code>\1</code>", line)
            # 加粗 **text**
            line = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", line)
        lines.append(line)
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="推送消息到 Telegram 群聊/私聊")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--stdin", action="store_true", help="从标准输入读取消息内容")
    group.add_argument("--text", help="直接传入消息文本")
    group.add_argument("--file", help="从文件读取消息内容")

    parser.add_argument(
        "--target",
        default=None,
        help="推送目标别名（main / personal）或 chat_id，默认发到主群聊",
    )
    parser.add_argument(
        "--plain",
        action="store_true",
        help="使用纯文本发送（不做 Markdown->HTML 转换）",
    )
    parser.add_argument(
        "--silent",
        action="store_true",
        help="静默推送（不响铃）",
    )
    args = parser.parse_args()

    if args.stdin:
        raw_text = sys.stdin.read()
    elif args.file:
        raw_text = Path(args.file).read_text(encoding="utf-8")
    else:
        raw_text = args.text or ""

    raw_text = raw_text.strip()
    if not raw_text:
        print("[ERROR] 消息内容为空，未发送。", file=sys.stderr)
        sys.exit(1)

    notifier = TelegramNotifier()
    if args.plain:
        notifier.send_message(
            text=raw_text,
            target=args.target,
            parse_mode=None,
            disable_notification=args.silent,
        )
    else:
        formatted = _markdown_to_tg_html(raw_text)
        notifier.send_message(
            text=formatted,
            target=args.target,
            parse_mode="HTML",
            disable_notification=args.silent,
            fallback_plain=True,
        )

    print("[OK] Telegram 推送成功")


if __name__ == "__main__":
    main()
