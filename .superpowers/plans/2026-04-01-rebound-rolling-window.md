# 日内反弹监控重写（滚动窗口版）Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 将 rebound.py 从"24hr 日线数据"方案重写为"60 分钟滚动快照"方案，加入时间约束和边沿触发，避免频繁误报。

**Architecture:** rebound.py 自建 `_snapshots` 缓冲区（`window_minutes + 5` 分钟），每轮从中取窗口高低值判断跌幅；维护 `_was_below` set 实现边沿触发（只在 rebound_pct 首次穿越阈值时推送）；`_cooldown_map` 防重复。

**Tech Stack:** Python 3.x, collections.deque, Binance REST API (无 key), python-telegram-bot (via notifier.py)

---

## File Map

| 文件 | 操作 | 说明 |
|------|------|------|
| `quant/监控/价格监控/config.py` | 修改 | 更新 REBOUND 块：加 window_minutes，移除 require_below_open |
| `quant/监控/价格监控/rebound.py` | 重写 | 滚动缓冲 + 状态机逻辑 |
| `quant/监控/价格监控/api.py` | 小改 | 给 get_all_futures_24hr() 加 NOTE 注释标记为未使用 |
| `quant/监控/价格监控/tests/test_rebound.py` | 新建 | 单元测试：窗口极值、状态机各分支 |
| `quant/监控/价格监控/SPEC.md` | 更新 | 在文件结构中加入 rebound.py 和 tests/ 条目，追加变更日志 |

---

## Task 1：更新 config.py

**Files:**
- Modify: `quant/监控/价格监控/config.py`

- [ ] **Step 1：替换 REBOUND 配置块**

打开 `config.py`，将现有 `REBOUND` 块改为：

```python
# 日内反弹监控参数
REBOUND = {
    "window_minutes": 60,         # 滚动窗口时长（分钟）；缓冲保留 window_minutes+5 分钟
    "drop_threshold_pct": 15.0,   # 窗口内高低差须达到此跌幅
    "rebound_pct": 5.0,           # 从窗口低点反弹此幅度触发
    "cooldown_sec": 3600,         # 同币 1 小时内不重复推送
}
```

（删除旧的 `require_below_open` 字段）

- [ ] **Step 2：验证语法**

```bash
cd quant/监控/价格监控 && python3 -c "from config import REBOUND; print(REBOUND)"
```

Expected output:
```
{'window_minutes': 60, 'drop_threshold_pct': 15.0, 'rebound_pct': 5.0, 'cooldown_sec': 3600}
```

- [ ] **Step 3：commit**

```bash
git add quant/监控/价格监控/config.py
git commit -m "feat(rebound): 更新 REBOUND 配置块，加 window_minutes，移除 require_below_open"
```

---

## Task 2：写测试（TDD，先写失败的测试）

**Files:**
- Create: `quant/监控/价格监控/tests/__init__.py`
- Create: `quant/监控/价格监控/tests/test_rebound.py`

- [ ] **Step 1：创建 tests 目录和 `__init__.py`**

```bash
mkdir -p quant/监控/价格监控/tests
touch quant/监控/价格监控/tests/__init__.py
```

- [ ] **Step 2：写测试文件**

创建 `quant/监控/价格监控/tests/test_rebound.py`：

```python
"""rebound.py 单元测试

测试策略：直接操作模块级状态（_snapshots / _was_below / _cooldown_map），
模拟 notifier.send，验证状态机各分支行为。
"""

import sys
import time
from collections import deque
from pathlib import Path
from unittest.mock import patch, call

import pytest

# 将价格监控目录加入 sys.path
sys.path.insert(0, str(Path(__file__).parent.parent))

import rebound


# ── 辅助函数 ──────────────────────────────────────────────────────────────────

def _make_snapshots(prices_with_offset: list[tuple[float, float]]) -> deque:
    """
    按 (price, seconds_ago) 列表构造 deque。
    seconds_ago > 0 表示该快照是多少秒前的。
    """
    now = time.time()
    buf = deque()
    for price, secs_ago in prices_with_offset:
        buf.append((now - secs_ago, price))
    return buf


def _reset_state():
    """每个测试前清空模块状态"""
    rebound._snapshots.clear()
    rebound._was_below.clear()
    rebound._cooldown_map.clear()


# ── _get_window_extremes ──────────────────────────────────────────────────────

class TestGetWindowExtremes:

    def setup_method(self):
        _reset_state()

    def test_returns_none_when_no_snapshots(self):
        assert rebound._get_window_extremes("BTCUSDT") is None

    def test_returns_none_when_buffer_insufficient(self):
        # 只有 30 秒的数据，窗口需要 60 分钟
        rebound._snapshots["BTCUSDT"] = _make_snapshots([(100.0, 30)])
        assert rebound._get_window_extremes("BTCUSDT") is None

    def test_returns_high_low_within_window(self):
        # 60min 窗口内有三个快照：10min前=100, 30min前=80, 50min前=90
        rebound._snapshots["BTCUSDT"] = _make_snapshots([
            (100.0, 10 * 60),
            (80.0,  30 * 60),
            (90.0,  50 * 60),
        ])
        result = rebound._get_window_extremes("BTCUSDT")
        assert result is not None
        high, low = result
        assert high == 100.0
        assert low == 80.0

    def test_excludes_snapshots_older_than_window(self):
        # 65min 前的快照超出窗口（60min），应被忽略
        rebound._snapshots["BTCUSDT"] = _make_snapshots([
            (100.0, 10 * 60),   # 在窗口内
            (50.0,  65 * 60),   # 超出窗口，应忽略
        ])
        result = rebound._get_window_extremes("BTCUSDT")
        assert result is not None
        high, low = result
        # 窗口内只有 100.0 一个点，high == low
        assert high == 100.0
        assert low == 100.0


# ── 状态机：_was_below 写入 ────────────────────────────────────────────────────

class TestWasBelow:

    def setup_method(self):
        _reset_state()

    def test_adds_to_was_below_when_drop_met_rebound_not_met(self):
        # drop=20%（满足15%阈值），rebound=2%（不满足5%阈值）
        # window_high=100, window_low=80 → drop=20%
        # current=81.6 → rebound=(81.6-80)/80*100=2%
        rebound._snapshots["XYZUSDT"] = _make_snapshots([
            (100.0, 10 * 60),
            (80.0,  30 * 60),
            (85.0,  50 * 60),
        ])
        with patch("rebound.api.get_all_futures_prices", return_value={"XYZUSDT": 81.6}), \
             patch("rebound.notifier.send") as mock_send:
            rebound.run_once()
        assert "XYZUSDT" in rebound._was_below
        mock_send.assert_not_called()

    def test_does_not_add_when_drop_not_met(self):
        # drop=10%（不满足15%阈值）
        rebound._snapshots["XYZUSDT"] = _make_snapshots([
            (100.0, 10 * 60),
            (90.0,  30 * 60),
        ])
        with patch("rebound.api.get_all_futures_prices", return_value={"XYZUSDT": 92.0}), \
             patch("rebound.notifier.send"):
            rebound.run_once()
        assert "XYZUSDT" not in rebound._was_below

    def test_discards_from_was_below_when_drop_condition_stops(self):
        # 先加入 _was_below，然后跌幅恢复（<15%），应被 discard
        rebound._was_below.add("XYZUSDT")
        rebound._snapshots["XYZUSDT"] = _make_snapshots([
            (100.0, 10 * 60),
            (92.0,  30 * 60),   # drop=8%，不满足15%
        ])
        with patch("rebound.api.get_all_futures_prices", return_value={"XYZUSDT": 93.0}), \
             patch("rebound.notifier.send"):
            rebound.run_once()
        assert "XYZUSDT" not in rebound._was_below


# ── 状态机：边沿触发 ──────────────────────────────────────────────────────────

class TestEdgeTrigger:

    def setup_method(self):
        _reset_state()

    def test_triggers_when_crossing_rebound_threshold(self):
        # sym 在 _was_below 中，rebound_pct 首次 ≥ 5%
        # window_high=100, window_low=80 → drop=20%
        # current=84.1 → rebound=(84.1-80)/80*100=5.125%
        rebound._was_below.add("XYZUSDT")
        rebound._snapshots["XYZUSDT"] = _make_snapshots([
            (100.0, 10 * 60),
            (80.0,  30 * 60),
        ])
        with patch("rebound.api.get_all_futures_prices", return_value={"XYZUSDT": 84.1}), \
             patch("rebound.notifier.send") as mock_send:
            rebound.run_once()
        mock_send.assert_called_once()
        assert "XYZUSDT" not in rebound._was_below
        assert "XYZUSDT" in rebound._cooldown_map

    def test_does_not_trigger_without_was_below(self):
        # rebound_pct ≥ 5% 但 sym 不在 _was_below 中（启动后第一轮就已经反弹）
        rebound._snapshots["XYZUSDT"] = _make_snapshots([
            (100.0, 10 * 60),
            (80.0,  30 * 60),
        ])
        with patch("rebound.api.get_all_futures_prices", return_value={"XYZUSDT": 84.1}), \
             patch("rebound.notifier.send") as mock_send:
            rebound.run_once()
        mock_send.assert_not_called()

    def test_does_not_trigger_when_price_exceeds_window_high(self):
        # current > window_high，条件③不满足
        rebound._was_below.add("XYZUSDT")
        rebound._snapshots["XYZUSDT"] = _make_snapshots([
            (100.0, 10 * 60),
            (80.0,  30 * 60),
        ])
        with patch("rebound.api.get_all_futures_prices", return_value={"XYZUSDT": 101.0}), \
             patch("rebound.notifier.send") as mock_send:
            rebound.run_once()
        mock_send.assert_not_called()
        assert "XYZUSDT" not in rebound._was_below  # 被 discard


# ── 状态机：冷却 ──────────────────────────────────────────────────────────────

class TestCooldown:

    def setup_method(self):
        _reset_state()

    def test_does_not_add_to_was_below_during_cooldown(self):
        # 冷却中，即使 drop 满足也不往 _was_below 写入
        rebound._cooldown_map["XYZUSDT"] = time.time()  # 刚刚触发过
        rebound._snapshots["XYZUSDT"] = _make_snapshots([
            (100.0, 10 * 60),
            (80.0,  30 * 60),
        ])
        with patch("rebound.api.get_all_futures_prices", return_value={"XYZUSDT": 81.0}), \
             patch("rebound.notifier.send") as mock_send:
            rebound.run_once()
        assert "XYZUSDT" not in rebound._was_below
        mock_send.assert_not_called()

    def test_can_trigger_again_after_cooldown_expires(self):
        # 冷却过期后，sym 可以重新进入 _was_below
        rebound._cooldown_map["XYZUSDT"] = time.time() - 3601  # 冷却已过期
        rebound._snapshots["XYZUSDT"] = _make_snapshots([
            (100.0, 10 * 60),
            (80.0,  30 * 60),
        ])
        with patch("rebound.api.get_all_futures_prices", return_value={"XYZUSDT": 81.0}), \
             patch("rebound.notifier.send"):
            rebound.run_once()
        # drop 满足，rebound < 5%，应进入 _was_below
        assert "XYZUSDT" in rebound._was_below
```

- [ ] **Step 3：运行测试，确认全部失败（预期）**

```bash
cd quant/监控/价格监控 && python3 -m pytest tests/test_rebound.py -v 2>&1 | head -40
```

预期：全部 FAIL / ImportError（rebound.py 还是旧版本，没有 `_get_window_extremes`）

- [ ] **Step 4：commit 测试文件**

```bash
git add quant/监控/价格监控/tests/
git commit -m "test(rebound): 添加滚动窗口版单元测试（TDD，当前全红）"
```

---

## Task 3：重写 rebound.py

**Files:**
- Modify: `quant/监控/价格监控/rebound.py`

- [ ] **Step 1：完整替换 rebound.py**

```python
"""日内反弹监控 — 60 分钟滚动窗口版

触发条件（全部满足）：
  ① 窗口内跌幅 (window_high - window_low) / window_high × 100 ≥ drop_threshold_pct
  ② 当前价从窗口低点反弹 (current - window_low) / window_low × 100 ≥ rebound_pct
  ③ current < window_high（未超越窗口最高价）
  ④ 边沿触发：sym 在 _was_below 中（上轮 rebound_pct < 阈值），本轮首次穿越

设计文档：SPEC-rebound.md
"""

import time
from collections import deque
from datetime import datetime

import api
import notifier
from config import REBOUND

_WIN_MIN      = REBOUND["window_minutes"]
_BUFFER_SEC   = (_WIN_MIN + 5) * 60        # 多保留 5 分钟防边界缺数据
_DROP_THR     = REBOUND["drop_threshold_pct"]
_REBOUND_PCT  = REBOUND["rebound_pct"]
_COOLDOWN_SEC = REBOUND["cooldown_sec"]

# { symbol: deque([(timestamp, price), ...]) }
_snapshots: dict[str, deque] = {}

# 等待"首次穿越反弹阈值"的币（drop 条件已满足，rebound 尚未到）
_was_below: set[str] = set()

# { symbol: last_triggered_timestamp }
_cooldown_map: dict[str, float] = {}


def _in_cooldown(sym: str) -> bool:
    return (time.time() - _cooldown_map.get(sym, 0)) < _COOLDOWN_SEC


def _set_cooldown(sym: str):
    _cooldown_map[sym] = time.time()


def _get_window_extremes(sym: str) -> tuple[float, float] | None:
    """返回 (window_high, window_low)；缓冲不足时返回 None"""
    buf = _snapshots.get(sym)
    if not buf:
        return None
    cutoff = time.time() - _WIN_MIN * 60
    window = [price for ts, price in buf if ts >= cutoff]
    if not window:
        return None
    # 需要至少覆盖到 window_minutes 分钟前（缓冲最早快照须早于 cutoff）
    if buf[0][0] > cutoff:
        return None   # 缓冲不够旧，数据不足
    return max(window), min(window)


def run_once():
    """采集快照 + 检测反弹，供主循环调用"""
    now = time.time()
    prices = api.get_all_futures_prices()
    if not prices:
        print(f"[{datetime.now():%H:%M:%S}] [rebound] 未获取到价格数据，跳过")
        return

    triggered_count = 0

    for sym, price in prices.items():
        # 1. 更新缓冲区
        if sym not in _snapshots:
            _snapshots[sym] = deque()
        buf = _snapshots[sym]
        buf.append((now, price))
        while buf and (now - buf[0][0]) > _BUFFER_SEC:
            buf.popleft()

        # 2. 缓冲不足，跳过
        extremes = _get_window_extremes(sym)
        if extremes is None:
            continue
        window_high, window_low = extremes
        if window_low == 0:
            continue

        # 3. 计算指标
        drop_pct    = (window_high - window_low) / window_high * 100
        rebound_pct = (price - window_low) / window_low * 100

        # 4. 状态机
        if _in_cooldown(sym):
            pass  # 冷却中：跳过，不更新 _was_below

        elif drop_pct >= _DROP_THR and price < window_high and rebound_pct < _REBOUND_PCT:
            _was_below.add(sym)

        elif drop_pct >= _DROP_THR and price < window_high and rebound_pct >= _REBOUND_PCT and sym in _was_below:
            # 边沿触发
            w = _WIN_MIN
            msg = (
                f"🟢 <b>日内反弹</b>\n"
                f"币种：{sym}\n"
                f"当前价：{price:.6g}\n"
                f"{w}min 低点：{window_low:.6g}（已反弹 <b>{rebound_pct:+.2f}%</b>）\n"
                f"{w}min 跌幅：<b>-{drop_pct:.2f}%</b>（{w}min 高点 {window_high:.6g}）"
            )
            print(f"[{datetime.now():%H:%M:%S}] 日内反弹 {sym}  "
                  f"跌{drop_pct:.1f}% 反弹{rebound_pct:.1f}%")
            notifier.send(msg)
            _was_below.discard(sym)
            _set_cooldown(sym)
            triggered_count += 1

        else:
            # drop 条件不满足，或价格超越窗口高点：清除监听
            _was_below.discard(sym)

    print(
        f"[{datetime.now():%H:%M:%S}] [rebound] 扫描 {len(prices)} 个合约"
        f"  监听 {len(_was_below)} 币  触发 {triggered_count} 条告警"
    )
```

- [ ] **Step 2：运行测试，确认全绿**

```bash
cd quant/监控/价格监控 && python3 -m pytest tests/test_rebound.py -v
```

预期：所有测试 PASS

- [ ] **Step 3：验证模块可正常 import**

```bash
cd quant/监控/价格监控 && python3 -c "import rebound; print('OK')"
```

Expected: `OK`

- [ ] **Step 4：commit**

```bash
git add quant/监控/价格监控/rebound.py
git commit -m "feat(rebound): 重写为 60min 滚动窗口 + 边沿触发状态机"
```

---

## Task 4：标记 api.py 中的 dead code

**Files:**
- Modify: `quant/监控/价格监控/api.py`

- [ ] **Step 1：在 `get_all_futures_24hr()` 上方加注释**

在函数定义前加一行注释：

```python
# NOTE: rebound.py v2 起不再调用此函数。确认无其他调用后可删除。
def get_all_futures_24hr() -> dict[str, dict]:
```

- [ ] **Step 2：commit**

```bash
git add quant/监控/价格监控/api.py
git commit -m "chore(api): 标记 get_all_futures_24hr 为未使用（rebound v2 已改用滚动快照）"
```

---

## Task 5：重启进程并验证线上行为

- [ ] **Step 1：kill 旧进程，重启**

```bash
kill $(cat /Users/panphoebe/Desktop/Cursor/quant/监控/价格监控/monitor.pid) 2>/dev/null || true
sleep 1
cd /Users/panphoebe/Desktop/Cursor/quant/监控/价格监控
nohup python3 -u monitor.py > monitor.log 2>&1 & echo $! > monitor.pid
echo "PID: $(cat monitor.pid)"
```

- [ ] **Step 2：观察启动日志**

```bash
sleep 5 && tail -10 /Users/panphoebe/Desktop/Cursor/quant/监控/价格监控/monitor.log
```

预期：看到 `[rebound] 扫描 XXX 个合约  监听 X 币  触发 0 条告警`（启动初期缓冲不足，触发为 0 是正常的）

- [ ] **Step 3：等待 ~2 分钟后再次确认**

```bash
sleep 120 && tail -15 /Users/panphoebe/Desktop/Cursor/quant/监控/价格监控/monitor.log
```

预期：rebound 扫描行正常出现，无 Python 报错

---

## Task 6：更新 SPEC.md

**Files:**
- Modify: `quant/监控/价格监控/SPEC.md`

- [ ] **Step 1：在文件结构中补充新文件**

在 SPEC.md 的"文件结构"部分，将：

```
└── .env
```

改为：

```
├── volatility.py     # 短时波动监控（1min/5min）
├── rebound.py        # 日内反弹监控（60min 滚动窗口）
├── tests/
│   └── test_rebound.py
└── .env
```

- [ ] **Step 2：追加"波动 & 反弹监控"参数表**

在"参数调整"章节末尾追加：

```markdown
### 波动监控（config.py VOLATILITY）

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `buffer_minutes` | 15 | 快照缓冲时长（≥ consecutive 窗口的 2 倍）|
| `cooldown_sec` | 600 | 同币同窗口冷却（秒）|

### 日内反弹监控（config.py REBOUND）

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `window_minutes` | 60 | 滚动窗口时长（分钟）|
| `drop_threshold_pct` | 15.0 | 窗口内跌幅须达到此值才监听 |
| `rebound_pct` | 5.0 | 从窗口低点反弹此幅度触发 |
| `cooldown_sec` | 3600 | 同币冷却（秒）|
```

- [ ] **Step 3：commit**

```bash
git add quant/监控/价格监控/SPEC.md
git commit -m "docs(价格监控): 更新 SPEC.md，补充 rebound/tests 文件结构和参数表"
```
