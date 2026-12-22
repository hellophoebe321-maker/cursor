"""
一键测试 Telegram Bot 群聊/私聊推送。

用法示例：
    python3 test_send.py                          # 向默认群聊发送结构化测试提醒
    python3 test_send.py --target personal        # 向个人私聊发送测试消息
    python3 test_send.py --text "Hello"           # 发送纯文本
    python3 test_send.py --markdown "*Bold* test" # 发送 Markdown 格式
"""

from __future__ import annotations

import argparse
from datetime import datetime

from notifier import TelegramNotifier


def main() -> None:
    parser = argparse.ArgumentParser(description="Telegram Bot 推送测试脚本")
    parser.add_argument(
        "--target",
        default=None,
        help="推送目标：频道别名（main / personal）或具体 chat_id，默认发送到主群聊",
    )
    parser.add_argument("--text", default=None, help="发送自定义纯文本消息")
    parser.add_argument("--markdown", default=None, help="发送自定义 Markdown 消息")
    args = parser.parse_args()

    notifier = TelegramNotifier()

    # 1. 验证 Bot 连通性
    me = notifier.get_me()
    print(f"[OK] Bot 连接成功: {me.get('first_name')} (@{me.get('username')})")

    # 2. 发送测试消息
    if args.text:
        notifier.send_message(args.text, target=args.target)
    elif args.markdown:
        notifier.send_message(args.markdown, target=args.target, parse_mode="Markdown")
    else:
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        notifier.send_alert(
            title="Trading Alert MVP 连通测试",
            level="signal",
            fields={
                "Bot": f"@{me.get('username')}",
                "目标": notifier.resolve_chat_id(args.target),
                "时间": now,
                "状态": "推送链路正常",
            },
            note="后续将接入价格、技术指标（RSI/MACD/MA）与市场异动提醒。",
            target=args.target,
        )

    print("[OK] 测试消息已发出，请检查 Telegram 群聊/私聊。")


if __name__ == "__main__":
    main()
