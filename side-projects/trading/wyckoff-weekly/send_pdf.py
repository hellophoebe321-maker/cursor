#!/usr/bin/env python3
"""
将生成的威科夫周报 PDF 及 3 行精简摘要推送到 Telegram 群。

用法：
    python3 send_pdf.py --pdf /path/to/report.pdf --stdin <<'EOF'
    📄 <b>BTC 威科夫量价周报｜2026-12-28</b>
    • 结论：...
    EOF
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, "/Users/phoebe/Desktop/cursor/side-projects/trading/tg-notifier")
from notifier import TelegramNotifier  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description="推送 PDF 周报到 Telegram 群")
    parser.add_argument("--pdf", required=True, help="PDF 文件绝对路径")
    parser.add_argument("--caption", default=None, help="附带摘要文本（HTML 格式）")
    parser.add_argument("--stdin", action="store_true", help="从标准输入读取摘要文本")
    parser.add_argument("--target", default=None, help="目标频道别名或 chat_id，默认主群聊")
    args = parser.parse_args()

    caption = sys.stdin.read().strip() if args.stdin else args.caption
    tg = TelegramNotifier()
    tg.send_document(args.pdf, caption=caption, target=args.target, parse_mode="HTML")
    print("[OK] PDF 周报已推送至 Telegram 群")


if __name__ == "__main__":
    main()
