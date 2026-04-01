# 价格监控

**项目路径：** `quant/监控/价格监控/`
**Owner：** Phoebe
**TG Bot：** @Price_Alert_2025_bot
**数据源：** Binance REST API（合约优先，回退现货，无需 API Key）
**最后更新：** 2026-04-01

---

## 功能

- 监控任意 Binance 合约/现货价格，触发条件时发 Telegram 告警
- 支持「突破」（above）和「跌破」（below）两种方向
- 每个告警独立冷却（默认 1 小时），防止连续轰炸
- 热更新：每轮轮询重新读取 `alerts.json`，改完文件无需重启

---

## 快速开始

### 1. 配置 .env

打开 `.env`，填入 `TELEGRAM_CHAT_ID`：

```
TELEGRAM_BOT_TOKEN=7434821283:AAGrh4QHn2qkgXzNrnecYl6HUzh981lleIk
TELEGRAM_CHAT_ID=你的 chat_id
```

**获取 chat_id**：先给 @Price_Alert_2025_bot 发任意消息，然后运行：

```bash
python3 setup_chat_id.py
```

### 2. 配置告警

编辑 `alerts.json`：

```json
[
  {
    "id": "btc-above-90k",
    "symbol": "BTCUSDT",
    "direction": "above",
    "threshold": 90000,
    "note": "BTC 突破 9 万"
  },
  {
    "id": "eth-below-2000",
    "symbol": "ETHUSDT",
    "direction": "below",
    "threshold": 2000,
    "note": "ETH 跌破 2000"
  }
]
```

| 字段 | 说明 |
|------|------|
| `id` | 唯一标识，用于冷却去重（同 id 触发后 1h 内不重复推送） |
| `symbol` | Binance 代码（合约/现货均可，如 `BTCUSDT`） |
| `direction` | `"above"` 突破 / `"below"` 跌破 |
| `threshold` | 目标价格（数字） |
| `note` | 可选备注，出现在通知消息里 |

### 3. 启动 / 停止

```bash
chmod +x run.sh stop.sh
./run.sh    # 后台启动，日志写 monitor.log
./stop.sh   # 停止
```

或前台调试：

```bash
python3 monitor.py
```

---

## Telegram Bot 指令

监控启动后自动开启 Bot 指令处理器（long-polling），直接在 Telegram 发指令即可。

| 指令 | 示例 | 说明 |
|------|------|------|
| `/price <symbol>` | `/price ETH` | 即时查价（自动补 USDT） |
| `/pause [编号]` | `/pause` 或 `/pause 1` | 暂停告警；不带编号会列出让你选 |

**安全**：Bot 只响应 `.env` 中 `TELEGRAM_CHAT_ID` 对应的对话，其他人发指令无效。

---

## 参数调整

修改 `config.py`：

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `POLL_INTERVAL_SEC` | 30 | 轮询间隔（秒） |
| `COOLDOWN_SEC` | 3600 | 同一告警触发后冷却时长（秒） |

---

## 文件结构

```
价格监控/
├── SPEC.md             # 本文档
├── SPEC-rebound.md     # 日内反弹监控设计文档
├── SPEC-volatility.md  # 波动监控设计文档
├── config.py           # 全局参数（POLL_INTERVAL / REBOUND / VOLATILITY）
├── api.py              # Binance REST 封装（get_price / get_klines / get_all_futures_prices）
├── notifier.py         # Telegram 推送（send / send_photo）
├── monitor.py          # 主循环（静态阈值 + rebound.run_once + volatility.run_once）
├── rebound.py          # 日内反弹监控（60min 滚动窗口 + 边沿触发 + 图表推送）
├── volatility.py       # 短时波动监控（1min ±3% / 5min ±7.5% consecutive）
├── bot_handler.py      # Telegram Bot 指令处理器（/price /pause）
├── alerts.json         # 静态阈值告警定义（可热更新）
├── tests/
│   └── test_rebound.py # rebound.py 单元测试（13 个用例）
├── setup_chat_id.py    # 首次获取 chat_id 的辅助脚本
├── run.sh              # 后台启动
├── stop.sh             # 停止
└── .env                # Bot token + Chat ID（不上传 git）
```

## 参数（config.py）

### 日内反弹（REBOUND）

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `window_minutes` | 60 | 检测窗口时长（分钟）；高低点在此范围内计算 |
| `chart_minutes` | 120 | 走势图 K 线根数（1min bar × N 条） |
| `drop_threshold_pct` | 15.0 | 窗口内高低差须达到此跌幅（%） |
| `rebound_pct` | 5.0 | 从窗口低点反弹此幅度触发（%） |
| `cooldown_sec` | 3600 | 同币触发后不重复推送时长（秒） |

### 波动监控（VOLATILITY）

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `poll_interval_sec` | 30 | 快照采集间隔（秒） |
| `buffer_minutes` | 15 | 内存缓冲保留时长（分钟） |
| `windows[0].minutes` | 1 | 1min 极端波动窗口 |
| `windows[0].threshold_pct` | 3.0 | 1min 触发阈值（%） |
| `windows[1].minutes` | 5 | 5min 剧烈波动窗口 |
| `windows[1].threshold_pct` | 7.5 | 5min 触发阈值（总幅度，consecutive=True）（%） |
| `cooldown_sec` | 600 | 同币同窗口 10 分钟内不重复推送（秒） |
