# Binance Square Auto-Post — 部署说明

## 架构概览

| 轨道 | 触发方式 | 进程 | 说明 |
|------|---------|------|------|
| A 轨 | 定时（每天 09:30 CST）| crontab | 社媒热点日报，调 LLM 生成文案 |
| B 轨 | 随 C 轨触发 | 同 C 轨进程 | 社媒爆款二次分析，附在 C 轨帖内 |
| C 轨 | 30 秒价格快照，1m 涨跌 ≥ 4% + 15m 成交量 ≥ 10x | `square_monitor.py` | 期货短时异动，调 LLM 生成文案 |
| D 轨 | WebSocket 实时（`!forceOrder@arr`）| `清算监控/monitor.py` | 大额清算 ≥ $500K，纯模板帖，零延迟 |

C+D 轨共享 `~/.square_daily_count.json`，全天合计发帖上限 5 条。

---

## 1. 环境变量配置

在 `~/.zshrc`（或 `~/.bash_profile`）中添加：

```bash
export ANTHROPIC_API_KEY="your_anthropic_api_key"
export SQUARE_API_KEY="your_square_openapi_key"
export SOCIAL_HYPE_LINK="https://web3.binance.com/..."
```

然后 `source ~/.zshrc`。

D 轨（清算监控）通过 `quant/监控/.env` 注入 `SQUARE_API_KEY`，无需额外配置。

---

## 2. A 轨定时任务（crontab）

```bash
crontab -e
```

添加（09:30 CST = 01:30 UTC）：
```
30 1 * * * . ~/.zshrc; cd /Users/panphoebe/Desktop/Cursor/creator-os/square/bot && python3 square_daily.py >> ~/square_daily.log 2>&1
```

验证：`crontab -l`

---

## 3. C 轨期货监控（后台常驻）

```bash
cd /Users/panphoebe/Desktop/Cursor/creator-os/square/bot
bash run_monitor.sh
```

停止：
```bash
kill $(cat ~/square_monitor.pid)
```

查看日志：
```bash
tail -f ~/square_monitor.log
```

**触发逻辑：** 每 30 秒拉全市场合约价格 → 与 60 秒前快照对比 → 价格变动 ≥ 4% 进入候选 → 检查 15m 成交量是否 ≥ 日均 10 倍 → 触发 LLM 生成帖子。

---

## 4. D 轨大额清算（由清算监控负责）

D 轨已从 `square_monitor.py` 中分离，由专门的清算监控进程处理：

```bash
cd /Users/panphoebe/Desktop/Cursor/quant/监控/清算监控
bash run.sh
```

**机制：** 订阅 Binance WebSocket `!forceOrder@arr` → 实时过滤 ≥ $500K 清算 → 直接发帖，无轮询延迟。

---

## 5. Dry Run 验证

```bash
# A 轨 dry run
cd creator-os/square/bot && python3 square_daily.py --dry-run

# C 轨 dry run（运行 3 分钟后 Ctrl+C）
cd creator-os/square/bot && python3 square_monitor.py --dry-run

# D 轨 dry run
cd quant/监控/清算监控 && python3 monitor.py --dry-run
```

---

## 6. 文件结构

```
creator-os/square/bot/
├── square_config.py    # 全局参数（API URL、冷却、限流）
├── square_data.py      # 数据拉取（期货价格、K线、OI、资金费率）
├── square_content.py   # 文案生成（LLM 调用，C/BC 轨模板）
├── square_utils.py     # 工具函数（发帖、冷却、日计数）
├── square_monitor.py   # C 轨主程序（快照缓冲 + LLM）
├── square_daily.py     # A 轨主程序（定时日报）
├── run_monitor.sh      # C 轨后台启动脚本
└── run_daily.sh        # A 轨手动触发脚本
```
