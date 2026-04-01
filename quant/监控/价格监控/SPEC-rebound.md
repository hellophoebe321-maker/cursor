# 日内反弹监控 — 设计文档

**项目路径：** `quant/监控/价格监控/`
**日期：** 2026-04-01

---

## 背景

原始需求：极速下跌之后反弹上来的那一段，及时捕捉。

24hr ticker 方案（当前 rebound.py v1）的问题：日线数据不区分"早上跌的"和"刚才跌的"，导致日内随时都可能误触发。需要加时间约束。

---

## 目标

满足**两个约束同时成立**才触发告警：

1. **跌的时间约束**：15% 跌幅必须发生在最近 60 分钟内
2. **边沿触发**：反弹幅度刚刚穿越 5% 阈值的那一刻推送，而不是只要价格在 5% 以上就持续推

---

## 核心逻辑

### 数据来源

rebound.py 自建滚动快照缓冲区（独立于 volatility.py）。

- 随主循环每 30 秒（`POLL_INTERVAL_SEC`）采集一次全市场合约价格
- 每币保留最近 `window_minutes + 5` = 65 分钟的快照作为缓冲，格式：`deque([(timestamp, price), ...])`
- 多保留 5 分钟是为了防止快照稀疏时窗口边界刚好缺数据
- 检测（高低点计算）只看最近 `window_minutes`（60min）；图表展示用 `api.get_klines()` 独立拉取

> 不复用 volatility.py 的 `_snapshots`，避免耦合。两个模块各自关心不同语义（短时波动 vs 60min 窗口极值）。

### 触发条件（全部满足）

```
window_high = 过去 window_minutes 内最高价
window_low  = 过去 window_minutes 内最低价

① drop_pct    = (window_high - window_low) / window_high × 100  ≥ 15%
② rebound_pct = (current - window_low) / window_low × 100       ≥ 5%
③ current < window_high   （当前仍低于窗口最高价，未超越前高）
④ 边沿触发：上一轮 sym 在 `_was_below` 中，本轮 rebound_pct 首次 ≥ 5%
```

### 边沿触发状态机

维护 `_was_below: set[str]`，完整生命周期：

```
每轮对每个 sym：

if 冷却中:
    跳过（不更新 _was_below）
elif 条件①③满足 AND rebound_pct < 5%:
    _was_below.add(sym)
elif 条件①③满足 AND rebound_pct ≥ 5% AND sym in _was_below:
    → 触发推送
    _was_below.discard(sym)
    设置冷却
else:
    # 条件①③不满足（跌幅不够，或价格已超越窗口高点）
    _was_below.discard(sym)   ← 主动清除，避免残留
```

**关键规则：**
- 冷却期间不往 `_was_below` 写入，防止冷却一结束就立即再次触发
- 条件①失效（跌幅恢复）时主动从 `_was_below` 移除，避免"过期监听"

### 缓冲不足时的处理

启动后前 `window_minutes` 分钟内，历史快照不足，对应 sym 直接跳过，不触发。

---

## 文件改动

| 文件 | 改动 |
|------|------|
| `rebound.py` | **重写**：从 24hr ticker 方案改为 60min 滚动缓冲方案；`get_all_futures_24hr()` 不再调用 |
| `api.py` | `get_all_futures_24hr()` 标记为未使用，可在确认无其他调用后删除 |
| `config.py` | `REBOUND` 配置块新增 `window_minutes: 60`，移除 `require_below_open`（条件③硬编码） |
| `monitor.py` | 不改（已调 `rebound.run_once()`） |

### 关于 `require_below_high`

原设计将"当前价须低于窗口最高价"做成可配置项，但关闭该约束会使告警在价格已完全收复失地时触发，违背本功能初衷。因此**硬编码为必须满足**，不暴露为配置项。

---

## 参数（config.py）

```python
REBOUND = {
    "window_minutes": 60,         # 检测窗口时长（分钟）；高低点在此范围内计算
    "chart_minutes": 120,         # 走势图显示时长（分钟）；缓冲区保留 chart_minutes+5 分钟
    "drop_threshold_pct": 15.0,   # 窗口内高低差须达到此跌幅
    "rebound_pct": 5.0,           # 从窗口低点反弹此幅度触发
    "cooldown_sec": 3600,         # 同币 1 小时内不重复推送
}
```

---

## 告警格式

触发时发送一条带图的 Telegram 消息（`sendPhoto` + caption）：

```
🟢 日内反弹
币种：SIRENUSDT
当前价：0.3180
60min 低点：0.2980（已反弹 +6.71%）
低点出现于：23 分钟前
60min 跌幅：-18.3%（高点 0.3650）
```

附图为 **2 小时价格走势图**，数据来自 `api.get_klines(sym, "1m", 120)` 拉取的 Binance K 线（1min bar × 120条），独立于快照缓冲区（触发时实时请求）：

- X 轴：过去 2 小时，1 分钟 K 线收盘价
- 黄色半透明区域：60min 检测窗口范围
- 绿点：窗口低点
- 红点：窗口高点
- 黄色虚线：当前价

### 缓冲区大小

快照缓冲区仅用于检测（60min 窗口），保留 `window_minutes + 5` = 65 分钟。图表数据独立由 `api.get_klines()` 拉取，不从缓冲区读取。

---

## 关键边界情况

| 情况 | 处理 |
|------|------|
| 快照不足 window_minutes（刚启动）| 缓冲不足时跳过该币，不触发 |
| 跌幅满足但价格一直未反弹 | 在 `_was_below` 中等待，不推送 |
| 跌幅恢复（<15%），仍在 `_was_below` | 主动 discard，取消监听 |
| 反弹后再次回落又反弹 | 冷却结束后重新进入 `_was_below`，可再次触发 |
| 价格超越窗口最高价（强反转）| 条件③不满足，discard，不触发 |
| 冷却中跌幅再次满足 | 跳过 `_was_below` 写入，冷却结束才重新监听 |
