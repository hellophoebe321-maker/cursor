# 合约异动监控 Phase 1 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 构建一个本地运行的合约异动监控系统，每15分钟全市场扫描，自动识别庄控盘候选币，实时监控资金费率/OI变化，在关键信号节点触发 Mac 通知推送。

**Architecture:** 四个核心模块解耦设计：scanner（全市场扫描生成观察列表）、signals（信号检测逻辑，所有阈值从 config.py 读取）、monitor（轮询观察列表触发信号）、notifier（Mac 推送）。所有参数集中在 config.py，signal_log.jsonl 记录每次播报供后续复盘。

**Tech Stack:** Python 3.10+, requests, Binance Futures 公开 REST API（无需 API Key）, osascript（Mac 通知）, APScheduler（定时任务）

---

## 文件结构

```
quant/合约异动监控/
├── config.py          # 所有可调参数（唯一真相来源）
├── api.py             # Binance API 封装（所有 HTTP 调用在此）
├── scanner.py         # 全市场扫描 → 生成/更新观察列表
├── signals.py         # 信号检测逻辑（纯函数，方便单测）
├── notifier.py        # Mac 通知推送
├── logger.py          # 信号日志写入 signal_log.jsonl
├── monitor.py         # 主循环：调度 scanner + 监控观察列表
├── watchlist.json     # 当前观察列表（运行时自动维护）
├── signal_log.jsonl   # 历史信号日志（每行一条 JSON）
└── tests/
    ├── test_signals.py
    └── test_scanner.py
```

---

### Task 1: 项目骨架 + config.py

**Files:**
- Create: `quant/合约异动监控/config.py`
- Create: `quant/合约异动监控/watchlist.json`
- Create: `quant/合约异动监控/signal_log.jsonl`

- [ ] **Step 1: 创建目录结构**

```bash
cd /Users/panphoebe/Desktop/Cursor/quant/合约异动监控
mkdir -p tests
touch watchlist.json signal_log.jsonl
echo "[]" > watchlist.json
```

- [ ] **Step 2: 写 config.py**

```python
# config.py
# 所有可调参数集中在此，修改参数只需改这个文件

PARAMS = {
    # 扫描过滤条件
    "scan": {
        "volume_24h_min_usdt": 5_000_000,     # 24h成交额下限（流动性过滤）
        "volume_24h_max_usdt": 500_000_000,    # 24h成交额上限（排除主流大币）
        "price_change_24h_min_pct": 5.0,       # 24h涨幅下限（%）
        "price_change_24h_max_pct": 50.0,      # 24h涨幅上限（排除已拉太多）
        "oi_growth_1h_pct": 3.0,               # OI 1h增长触发阈值（%）
    },

    # 做多入场信号（L2）
    "long_entry": {
        "oi_growth_2h_pct": 6.0,               # OI 2h增长阈值（%）
        "oi_ahead_ratio": 1.2,                 # OI增速/价格增速 > 此值才触发
        "funding_rate_max": 0.0003,            # 入多时费率上限（/8h）
        "volume_vs_avg_ratio": 1.3,            # 成交量/7日均量 > 此值
    },

    # 做空入场信号（L3/L4）
    "short_entry": {
        "funding_extreme_negative": -0.0005,   # 极端负值阈值（/8h）
        "funding_recovery_delta": 0.00005,     # 从极端负值回升幅度触发
        "oi_change_pct": 5.0,                  # OI 大变化阈值（%）
        "price_from_peak_pct": 80.0,           # 价格从启动点涨幅需超过（%）
    },

    # 仓位止损止盈（仅用于播报提示，不自动交易）
    "exit": {
        "long_stop_loss_pct": 8.0,
        "long_tp1_pct": 20.0,
        "long_tp2_pct": 35.0,
        "short_stop_loss_pct": 8.0,
        "short_tp1_pct": 15.0,
        "short_tp2_pct": 30.0,
    },

    # 运行配置
    "runtime": {
        "scan_interval_minutes": 15,           # 全市场扫描间隔
        "monitor_interval_minutes": 5,         # 观察列表监控间隔
        "watchlist_max_size": 30,              # 观察列表最大容量
        "watchlist_ttl_hours": 48,             # 候选币最长保留时间
    }
}
```

- [ ] **Step 3: commit**

```bash
git add quant/合约异动监控/
git commit -m "feat(quant): scaffold 合约异动监控 project + config.py"
```

---

### Task 2: Binance API 封装 (api.py)

**Files:**
- Create: `quant/合约异动监控/api.py`
- Test: `quant/合约异动监控/tests/test_api_smoke.py`

- [ ] **Step 1: 安装依赖**

```bash
pip3 install requests apscheduler --break-system-packages
```

- [ ] **Step 2: 写 api.py**

```python
# api.py
import requests
import time

BASE = "https://fapi.binance.com"

def _get(path, params=None, retries=3):
    for i in range(retries):
        try:
            r = requests.get(BASE + path, params=params, timeout=10)
            r.raise_for_status()
            return r.json()
        except Exception as e:
            if i == retries - 1:
                raise
            time.sleep(2 ** i)

def get_all_tickers():
    """获取所有 USDT 永续合约的 24h 行情"""
    data = _get("/fapi/v1/ticker/24hr")
    return [d for d in data if d["symbol"].endswith("USDT")]

def get_open_interest(symbol):
    """获取当前 OI"""
    return _get("/fapi/v1/openInterest", {"symbol": symbol})

def get_oi_history(symbol, period="1h", limit=24):
    """获取 OI 历史（最细粒度 5m，常用 1h）"""
    return _get("/futures/data/openInterestHist", {
        "symbol": symbol, "period": period, "limit": limit
    })

def get_funding_rate(symbol):
    """获取当前资金费率及标记价格"""
    return _get("/fapi/v1/premiumIndex", {"symbol": symbol})

def get_funding_history(symbol, limit=10):
    """获取资金费率历史"""
    return _get("/fapi/v1/fundingRate", {"symbol": symbol, "limit": limit})

def get_klines(symbol, interval="4h", limit=10):
    """获取 K 线"""
    return _get("/fapi/v1/klines", {
        "symbol": symbol, "interval": interval, "limit": limit
    })
```

- [ ] **Step 3: 写 smoke test**

```python
# tests/test_api_smoke.py
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
import api

def test_get_all_tickers_returns_list():
    tickers = api.get_all_tickers()
    assert isinstance(tickers, list)
    assert len(tickers) > 100
    assert "symbol" in tickers[0]
    assert "quoteVolume" in tickers[0]

def test_get_funding_rate_btc():
    data = api.get_funding_rate("BTCUSDT")
    assert "lastFundingRate" in data
    rate = float(data["lastFundingRate"])
    assert -0.01 < rate < 0.01  # 正常范围

def test_get_oi_history_btc():
    data = api.get_oi_history("BTCUSDT", period="1h", limit=5)
    assert len(data) == 5
    assert "sumOpenInterest" in data[0]
```

- [ ] **Step 4: 跑 smoke test（需联网）**

```bash
cd /Users/panphoebe/Desktop/Cursor/quant/合约异动监控
python3 -m pytest tests/test_api_smoke.py -v
```

Expected: 3 tests PASS

- [ ] **Step 5: commit**

```bash
git add quant/合约异动监控/api.py quant/合约异动监控/tests/
git commit -m "feat(quant): add Binance Futures API wrapper with smoke tests"
```

---

### Task 3: 信号检测逻辑 (signals.py)

**Files:**
- Create: `quant/合约异动监控/signals.py`
- Test: `quant/合约异动监控/tests/test_signals.py`

- [ ] **Step 1: 写 test_signals.py（先写测试）**

```python
# tests/test_signals.py
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from signals import check_scan_filter, check_long_entry, check_short_entry

MOCK_PARAMS = {
    "scan": {
        "volume_24h_min_usdt": 5_000_000,
        "volume_24h_max_usdt": 500_000_000,
        "price_change_24h_min_pct": 5.0,
        "price_change_24h_max_pct": 50.0,
        "oi_growth_1h_pct": 3.0,
    },
    "long_entry": {
        "oi_growth_2h_pct": 6.0,
        "oi_ahead_ratio": 1.2,
        "funding_rate_max": 0.0003,
        "volume_vs_avg_ratio": 1.3,
    },
    "short_entry": {
        "funding_extreme_negative": -0.0005,
        "funding_recovery_delta": 0.00005,
        "oi_change_pct": 5.0,
        "price_from_peak_pct": 80.0,
    }
}

def test_scan_filter_pass():
    ticker = {
        "symbol": "SIRENUSDT",
        "quoteVolume": "50000000",     # $50M
        "priceChangePercent": "12.5",
    }
    oi_growth_1h = 4.0  # > 3%
    assert check_scan_filter(ticker, oi_growth_1h, MOCK_PARAMS) is True

def test_scan_filter_fail_volume_too_small():
    ticker = {
        "symbol": "TINYUSDT",
        "quoteVolume": "1000000",   # $1M, too small
        "priceChangePercent": "12.5",
    }
    assert check_scan_filter(ticker, 4.0, MOCK_PARAMS) is False

def test_scan_filter_fail_price_change_too_low():
    ticker = {
        "symbol": "XXUSDT",
        "quoteVolume": "50000000",
        "priceChangePercent": "2.0",  # < 5%
    }
    assert check_scan_filter(ticker, 4.0, MOCK_PARAMS) is False

def test_long_entry_signal():
    result = check_long_entry(
        oi_growth_2h_pct=8.0,      # > 6%
        price_change_2h_pct=5.0,   # OI/price ratio = 1.6 > 1.2
        funding_rate=0.0001,        # < 0.0003
        volume_vs_avg=1.5,          # > 1.3
        params=MOCK_PARAMS
    )
    assert result is True

def test_long_entry_fail_funding_too_high():
    result = check_long_entry(
        oi_growth_2h_pct=8.0,
        price_change_2h_pct=5.0,
        funding_rate=0.0005,        # > 0.0003, 费率已高，不追多
        volume_vs_avg=1.5,
        params=MOCK_PARAMS
    )
    assert result is False

def test_short_entry_signal():
    # 费率从极端负值 (-0.0008) 回升了 0.0001 > threshold(0.00005)
    result = check_short_entry(
        funding_now=-0.0007,
        funding_prev=-0.0008,       # 之前更负
        oi_change_pct=6.0,          # > 5%
        price_from_peak_pct=120.0,  # > 80%
        params=MOCK_PARAMS
    )
    assert result is True

def test_short_entry_fail_not_recovered_enough():
    result = check_short_entry(
        funding_now=-0.00079,
        funding_prev=-0.0008,       # 回升仅 0.00001 < 0.00005
        oi_change_pct=6.0,
        price_from_peak_pct=120.0,
        params=MOCK_PARAMS
    )
    assert result is False
```

- [ ] **Step 2: 跑测试，确认全部 FAIL**

```bash
python3 -m pytest tests/test_signals.py -v
```

Expected: ImportError / AttributeError（signals.py 还不存在）

- [ ] **Step 3: 写 signals.py**

```python
# signals.py

def check_scan_filter(ticker: dict, oi_growth_1h_pct: float, params: dict) -> bool:
    """L1 扫描过滤：初步筛选候选币"""
    p = params["scan"]
    volume = float(ticker["quoteVolume"])
    price_change = float(ticker["priceChangePercent"])

    if not (p["volume_24h_min_usdt"] <= volume <= p["volume_24h_max_usdt"]):
        return False
    if not (p["price_change_24h_min_pct"] <= price_change <= p["price_change_24h_max_pct"]):
        return False
    if oi_growth_1h_pct < p["oi_growth_1h_pct"]:
        return False
    return True


def check_long_entry(
    oi_growth_2h_pct: float,
    price_change_2h_pct: float,
    funding_rate: float,
    volume_vs_avg: float,
    params: dict
) -> bool:
    """L2 做多入场信号：OI 先于价格涨，费率正常，量放大"""
    p = params["long_entry"]

    if oi_growth_2h_pct < p["oi_growth_2h_pct"]:
        return False
    if price_change_2h_pct > 0:
        ratio = oi_growth_2h_pct / price_change_2h_pct
        if ratio < p["oi_ahead_ratio"]:
            return False
    if funding_rate > p["funding_rate_max"]:
        return False
    if volume_vs_avg < p["volume_vs_avg_ratio"]:
        return False
    return True


def check_short_entry(
    funding_now: float,
    funding_prev: float,
    oi_change_pct: float,
    price_from_peak_pct: float,
    params: dict
) -> bool:
    """L3/L4 做空入场信号：费率从极端负值回升 + OI 大变化 + 涨幅够大"""
    p = params["short_entry"]

    if funding_prev > p["funding_extreme_negative"]:
        return False  # 之前没到极端负值
    recovery = funding_now - funding_prev
    if recovery < p["funding_recovery_delta"]:
        return False  # 回升幅度不够
    if oi_change_pct < p["oi_change_pct"]:
        return False
    if price_from_peak_pct < p["price_from_peak_pct"]:
        return False
    return True


def format_alert(symbol: str, level: str, price: float,
                 funding_rate: float, oi_usdt: float,
                 extra: dict = None) -> str:
    """格式化播报消息"""
    level_emoji = {"L1": "⚪", "L2": "🟢", "L3": "🟡", "L4": "🔴"}
    emoji = level_emoji.get(level, "⚪")
    lines = [
        f"{emoji} {symbol} [{level}]",
        f"价格: ${price:.4f}  |  资金费率: {funding_rate*100:.4f}%/8h",
        f"OI: ${oi_usdt/1e6:.1f}M",
    ]
    if extra:
        for k, v in extra.items():
            lines.append(f"{k}: {v}")
    return "\n".join(lines)
```

- [ ] **Step 4: 跑测试，确认全部 PASS**

```bash
python3 -m pytest tests/test_signals.py -v
```

Expected: 6 tests PASS

- [ ] **Step 5: commit**

```bash
git add quant/合约异动监控/signals.py quant/合约异动监控/tests/test_signals.py
git commit -m "feat(quant): add signal detection logic with unit tests"
```

---

### Task 4: Mac 通知 + 日志 (notifier.py + logger.py)

**Files:**
- Create: `quant/合约异动监控/notifier.py`
- Create: `quant/合约异动监控/logger.py`

- [ ] **Step 1: 写 notifier.py**

```python
# notifier.py
import subprocess

def send_mac_notification(title: str, message: str, subtitle: str = "合约异动监控"):
    """通过 osascript 发送 Mac 通知"""
    script = f'''display notification "{message}" with title "{title}" subtitle "{subtitle}"'''
    subprocess.run(["osascript", "-e", script], capture_output=True)

def notify_signal(symbol: str, level: str, message: str):
    level_titles = {
        "L1": f"入池: {symbol}",
        "L2": f"⚡ 做多信号: {symbol}",
        "L3": f"⚠️ 做空预警: {symbol}",
        "L4": f"🔴 做空入场: {symbol}",
    }
    title = level_titles.get(level, symbol)
    send_mac_notification(title=title, message=message)
```

- [ ] **Step 2: 手动测试通知**

```bash
python3 -c "
from notifier import send_mac_notification
send_mac_notification('测试', '合约异动监控启动成功 ✅')
"
```

Expected: Mac 右上角弹出通知

- [ ] **Step 3: 写 logger.py**

```python
# logger.py
import json
import os
from datetime import datetime, timezone

LOG_FILE = os.path.join(os.path.dirname(__file__), "signal_log.jsonl")

def log_signal(symbol: str, level: str, price: float,
               funding_rate: float, oi_usdt: float,
               params_snapshot: dict, extra: dict = None):
    """记录每次信号播报，用于后续复盘"""
    entry = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "symbol": symbol,
        "level": level,
        "price": price,
        "funding_rate": funding_rate,
        "oi_usdt": oi_usdt,
        "params": params_snapshot,
        "extra": extra or {},
        # 以下字段后续手动/自动回填
        "outcome_24h_pct": None,
        "outcome_72h_pct": None,
        "hit_tp1": None,
        "hit_tp2": None,
        "hit_sl": None,
    }
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")

def read_recent_signals(n=20):
    """读取最近 n 条信号"""
    if not os.path.exists(LOG_FILE):
        return []
    with open(LOG_FILE, "r", encoding="utf-8") as f:
        lines = f.readlines()
    return [json.loads(l) for l in lines[-n:]]
```

- [ ] **Step 4: commit**

```bash
git add quant/合约异动监控/notifier.py quant/合约异动监控/logger.py
git commit -m "feat(quant): add Mac notifier and signal logger"
```

---

### Task 5: 全市场扫描 (scanner.py)

**Files:**
- Create: `quant/合约异动监控/scanner.py`
- Test: `quant/合约异动监控/tests/test_scanner.py`

- [ ] **Step 1: 写 test_scanner.py**

```python
# tests/test_scanner.py
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from scanner import compute_oi_growth, load_watchlist, save_watchlist
import json, tempfile

def test_compute_oi_growth_positive():
    oi_history = [
        {"sumOpenInterest": "1000000"},
        {"sumOpenInterest": "1050000"},  # +5%
    ]
    growth = compute_oi_growth(oi_history)
    assert abs(growth - 5.0) < 0.01

def test_compute_oi_growth_insufficient_data():
    assert compute_oi_growth([]) == 0.0
    assert compute_oi_growth([{"sumOpenInterest": "1000000"}]) == 0.0

def test_watchlist_roundtrip(tmp_path):
    path = str(tmp_path / "watchlist.json")
    wl = [{"symbol": "SIRENUSDT", "added_ts": "2026-01-01T00:00:00+00:00"}]
    save_watchlist(wl, path)
    loaded = load_watchlist(path)
    assert loaded[0]["symbol"] == "SIRENUSDT"
```

- [ ] **Step 2: 跑测试，确认 FAIL**

```bash
python3 -m pytest tests/test_scanner.py -v
```

- [ ] **Step 3: 写 scanner.py**

```python
# scanner.py
import json
import os
import time
from datetime import datetime, timezone, timedelta
import api
from signals import check_scan_filter
from config import PARAMS

WATCHLIST_FILE = os.path.join(os.path.dirname(__file__), "watchlist.json")

def compute_oi_growth(oi_history: list) -> float:
    """计算 OI 增长率（最新 vs 最早，%）"""
    if len(oi_history) < 2:
        return 0.0
    old = float(oi_history[0]["sumOpenInterest"])
    new = float(oi_history[-1]["sumOpenInterest"])
    if old == 0:
        return 0.0
    return (new - old) / old * 100

def load_watchlist(path=WATCHLIST_FILE) -> list:
    if not os.path.exists(path):
        return []
    with open(path, "r") as f:
        return json.load(f)

def save_watchlist(watchlist: list, path=WATCHLIST_FILE):
    with open(path, "w") as f:
        json.dump(watchlist, f, ensure_ascii=False, indent=2)

def prune_watchlist(watchlist: list) -> list:
    """移除超过 TTL 的候选币"""
    ttl_hours = PARAMS["runtime"]["watchlist_ttl_hours"]
    cutoff = datetime.now(timezone.utc) - timedelta(hours=ttl_hours)
    return [
        w for w in watchlist
        if datetime.fromisoformat(w["added_ts"]) > cutoff
    ]

def run_scan() -> list:
    """全市场扫描，返回新增进观察列表的币"""
    print(f"[scanner] 开始全市场扫描 {datetime.now().strftime('%H:%M:%S')}")
    tickers = api.get_all_tickers()
    watchlist = prune_watchlist(load_watchlist())
    existing_symbols = {w["symbol"] for w in watchlist}
    new_entries = []

    # 按成交量降序，只扫描前200个（节省API调用）
    tickers_sorted = sorted(tickers, key=lambda x: float(x["quoteVolume"]), reverse=True)
    candidates = [t for t in tickers_sorted if t["symbol"] not in existing_symbols][:200]

    for ticker in candidates:
        symbol = ticker["symbol"]
        try:
            oi_hist = api.get_oi_history(symbol, period="1h", limit=2)
            oi_growth_1h = compute_oi_growth(oi_hist)

            if check_scan_filter(ticker, oi_growth_1h, PARAMS):
                entry = {
                    "symbol": symbol,
                    "added_ts": datetime.now(timezone.utc).isoformat(),
                    "price_at_add": float(ticker["lastPrice"]),
                    "oi_growth_1h": oi_growth_1h,
                    "price_change_24h": float(ticker["priceChangePercent"]),
                }
                watchlist.append(entry)
                new_entries.append(entry)
                print(f"  [+] {symbol} 入池 | OI+{oi_growth_1h:.1f}% | 价格+{ticker['priceChangePercent']}%")
            time.sleep(0.1)  # 避免触发频率限制
        except Exception as e:
            print(f"  [!] {symbol} 扫描出错: {e}")
            continue

    # 限制观察列表大小
    max_size = PARAMS["runtime"]["watchlist_max_size"]
    watchlist = watchlist[-max_size:]
    save_watchlist(watchlist)
    print(f"[scanner] 完成，观察列表 {len(watchlist)} 个，新增 {len(new_entries)} 个")
    return new_entries
```

- [ ] **Step 4: 跑测试**

```bash
python3 -m pytest tests/test_scanner.py -v
```

Expected: 3 tests PASS

- [ ] **Step 5: 手动跑一次扫描验证**

```bash
python3 -c "from scanner import run_scan; run_scan()"
```

Expected: 控制台输出扫描进度，watchlist.json 有数据

- [ ] **Step 6: commit**

```bash
git add quant/合约异动监控/scanner.py quant/合约异动监控/tests/test_scanner.py
git commit -m "feat(quant): add market scanner with OI growth detection"
```

---

### Task 6: 主监控循环 (monitor.py)

**Files:**
- Create: `quant/合约异动监控/monitor.py`

- [ ] **Step 1: 写 monitor.py**

```python
# monitor.py
import time
from datetime import datetime, timezone
import api
from config import PARAMS
from scanner import run_scan, load_watchlist, compute_oi_growth
from signals import check_long_entry, check_short_entry, format_alert
from notifier import notify_signal
from logger import log_signal

# 记录已播报过的信号，避免重复推送（同一币 4h 冷却）
_notified = {}  # symbol -> (level, timestamp)

def _cooldown_ok(symbol: str, level: str, hours: int = 4) -> bool:
    key = f"{symbol}:{level}"
    if key not in _notified:
        return True
    elapsed = (datetime.now(timezone.utc) - _notified[key]).total_seconds() / 3600
    return elapsed > hours

def _mark_notified(symbol: str, level: str):
    _notified[f"{symbol}:{level}"] = datetime.now(timezone.utc)

def monitor_watchlist():
    """监控观察列表中的每个币，检测 L2/L3/L4 信号"""
    watchlist = load_watchlist()
    if not watchlist:
        print("[monitor] 观察列表为空，跳过")
        return

    print(f"[monitor] 监控 {len(watchlist)} 个候选币 {datetime.now().strftime('%H:%M:%S')}")

    for entry in watchlist:
        symbol = entry["symbol"]
        try:
            # 获取实时数据
            funding_data = api.get_funding_rate(symbol)
            funding_now = float(funding_data["lastFundingRate"])
            price = float(funding_data["markPrice"])

            oi_data = api.get_open_interest(symbol)
            oi_usdt = float(oi_data["openInterest"]) * price

            oi_hist_2h = api.get_oi_history(symbol, period="1h", limit=3)
            oi_growth_2h = compute_oi_growth(oi_hist_2h)

            funding_hist = api.get_funding_history(symbol, limit=3)
            funding_prev = float(funding_hist[-2]["fundingRate"]) if len(funding_hist) >= 2 else funding_now

            price_at_add = entry.get("price_at_add", price)
            price_from_peak_pct = (price - price_at_add) / price_at_add * 100 if price_at_add > 0 else 0

            # 检测 L2 做多信号
            if _cooldown_ok(symbol, "L2"):
                # 计算近期成交量 vs 均量比值（用最近3根4h K线的成交量均值 vs 最近12根均值）
                klines = api.get_klines(symbol, interval="4h", limit=12)
                recent_vols = [float(k[5]) for k in klines[-3:]]   # 最近3根
                avg_vols = [float(k[5]) for k in klines]            # 全部12根
                volume_vs_avg = (sum(recent_vols) / len(recent_vols)) / (sum(avg_vols) / len(avg_vols)) if avg_vols else 1.0
                if check_long_entry(oi_growth_2h, price_from_peak_pct or 1,
                                    funding_now, volume_vs_avg, PARAMS):
                    msg = format_alert(symbol, "L2", price, funding_now, oi_usdt,
                                       {"OI 2h增长": f"{oi_growth_2h:.1f}%"})
                    notify_signal(symbol, "L2", msg)
                    log_signal(symbol, "L2", price, funding_now, oi_usdt, PARAMS)
                    _mark_notified(symbol, "L2")
                    print(f"  [L2] {symbol} 做多信号触发")

            # 检测 L3/L4 做空信号
            if _cooldown_ok(symbol, "L3"):
                if check_short_entry(funding_now, funding_prev,
                                     abs(oi_growth_2h), price_from_peak_pct, PARAMS):
                    level = "L4" if abs(oi_growth_2h) > PARAMS["short_entry"]["oi_change_pct"] * 1.5 else "L3"
                    msg = format_alert(symbol, level, price, funding_now, oi_usdt, {
                        "费率回升": f"{(funding_now - funding_prev)*100:.4f}%",
                        "从启动点涨幅": f"{price_from_peak_pct:.1f}%",
                    })
                    notify_signal(symbol, level, msg)
                    log_signal(symbol, level, price, funding_now, oi_usdt, PARAMS)
                    _mark_notified(symbol, "L3")
                    print(f"  [{level}] {symbol} 做空信号触发")

            time.sleep(0.2)

        except Exception as e:
            print(f"  [!] {symbol} 监控出错: {e}")
            continue

def main():
    from apscheduler.schedulers.blocking import BlockingScheduler

    scan_interval = PARAMS["runtime"]["scan_interval_minutes"]
    monitor_interval = PARAMS["runtime"]["monitor_interval_minutes"]

    scheduler = BlockingScheduler()
    scheduler.add_job(run_scan, "interval", minutes=scan_interval, id="scanner")
    scheduler.add_job(monitor_watchlist, "interval", minutes=monitor_interval, id="monitor")

    print(f"🚀 合约异动监控启动")
    print(f"   全市场扫描：每 {scan_interval} 分钟")
    print(f"   观察列表监控：每 {monitor_interval} 分钟")

    # 立即跑一次
    run_scan()
    monitor_watchlist()

    try:
        scheduler.start()
    except KeyboardInterrupt:
        print("\n监控已停止")

if __name__ == "__main__":
    main()
```

- [ ] **Step 2: 手动启动测试**

```bash
cd /Users/panphoebe/Desktop/Cursor/quant/合约异动监控
python3 monitor.py
```

Expected:
- 控制台输出扫描进度
- watchlist.json 有数据
- 如果有信号触发，Mac 弹出通知

按 Ctrl+C 停止

- [ ] **Step 3: commit**

```bash
git add quant/合约异动监控/monitor.py
git commit -m "feat(quant): add main monitor loop with APScheduler"
```

---

### Task 7: 收尾 + 启动脚本

**Files:**
- Create: `quant/合约异动监控/run.sh`
- Modify: `quant/合约异动监控/watchlist.json`（确保格式正确）

- [ ] **Step 1: 创建启动脚本**

```bash
cat > /Users/panphoebe/Desktop/Cursor/quant/合约异动监控/run.sh << 'EOF'
#!/bin/bash
cd "$(dirname "$0")"
echo "启动合约异动监控..."
python3 monitor.py
EOF
chmod +x /Users/panphoebe/Desktop/Cursor/quant/合约异动监控/run.sh
```

- [ ] **Step 2: 全量跑一遍测试**

```bash
cd /Users/panphoebe/Desktop/Cursor/quant/合约异动监控
python3 -m pytest tests/ -v
```

Expected: 所有测试 PASS

- [ ] **Step 3: 最终 commit**

```bash
git add quant/合约异动监控/
git commit -m "feat(quant): Phase 1 complete — contract anomaly monitor with Mac notifications"
```

---

## 参数调优说明

所有阈值在 `config.py` 的 `PARAMS` 字典中，修改后无需改代码直接生效。

复盘时参考 `signal_log.jsonl`，每条记录包含触发时的完整参数快照，可对比不同参数版本的效果。
