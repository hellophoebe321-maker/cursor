# Telegram Notifier (Trading Alert MVP)

基于 Telegram Bot API 的轻量消息推送模块，与具体交易监控逻辑解耦，可被其他 Python 监控脚本直接引用。

## 1. Bot & 目标配置

| 配置项 | 值 |
|---|---|
| Bot Name | PhoebePP01 (`@phoebepp01bot`) |
| Bot ID | `9057664586` |
| 主群聊 (`main`) | Phoebe & PhoebePP01 (`-5576275112`) |
| 个人私聊 (`personal`) | `@PhoebePan` (`5280575449`) |

## 2. 快速开始

纯 Python 标准库实现，**零第三方依赖**，无需 `pip install`，Mac 与 VPS 开箱即用。

编辑 `.env`，将 `YOUR_BOT_TOKEN_HERE` 替换为真实 Token（本地直连不通时可填写 `TG_PROXY`），然后运行测试：

```bash
cd /Users/phoebe/Desktop/cursor/side-projects/trading/tg-notifier
python3 test_send.py
```

## 3. 在其他监控脚本中调用

```python
from notifier import TelegramNotifier

tg = TelegramNotifier()

# 1) 结构化交易提醒（推荐，HTML 格式不易转义报错）
tg.send_alert(
    title="BTC 突破关键阻力位",
    level="signal",
    fields={"Price": "$98,500", "24h": "+4.2%", "RSI(14)": "68.5"},
    note="触发自 15m 突破规则",
)

# 2) 普通文本或 Markdown
tg.send_message("纯文本消息")
tg.send_message("*BTC* 价格突破", parse_mode="Markdown")

# 3) 发送到不同群/频道
tg.send_message("仅自己可见的测试", target="personal")
```
