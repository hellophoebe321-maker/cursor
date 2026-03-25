# Square 自动发帖系统 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 基于 Social Hype 数据和 Binance 期货异动，自动向 Binance Square 发布三种类型的市场内容帖子（A 日报 / B 叙事 / C 期货异动）。

**Architecture:** 两个独立脚本：`square_daily.py`（定时 09:30，处理 A+B 轨）和 `square_monitor.py`（每 30 分钟轮询，处理 C 轨）。共享逻辑抽取到 `square_utils.py`。状态用本地 JSON 文件持久化（冷却、日报快照、当日计数）。

**Tech Stack:** Python 3 stdlib（urllib, json, time, datetime, os）+ `anthropic` Python SDK（LLM 调用）。与现有 `topic_rush_*.py` 风格保持一致。

**Spec:** `docs/superpowers/specs/2026-03-25-square-auto-post-design.md`

---

## 文件结构

| 文件 | 职责 |
|------|------|
| `square_config.py` | 所有常量（API Key、URL、阈值、文件路径）|
| `square_utils.py` | Square 发帖、冷却管理、日计数、LLM 调用 |
| `square_data.py` | Social Hype 拉取、代币分级、期货数据拉取 |
| `square_content.py` | A/B/C 轨帖子内容生成（LLM prompt + 格式化）|
| `square_daily.py` | A+B 轨主脚本（每天 09:30 运行）|
| `square_monitor.py` | C 轨主脚本（每 30 分钟轮询运行）|
| `tests/test_square.py` | 所有单元测试 |

**状态文件（运行时生成）：**
- `~/.square_hype_snapshot.json` — 昨日 Top 10 快照
- `~/.square_social_hype_cache.json` — 今日 Social Hype 数据缓存（C 轨复用）
- `~/.square_cooldown.json` — 每个代币的冷却到期时间
- `~/.square_daily_count.json` — 当日已发帖数 + 日期

---

## Task 1: 安装依赖 + 创建 square_config.py

**Files:**
- Create: `~/Desktop/Cursor/square_config.py`

- [ ] **Step 1: 安装 anthropic SDK**

```bash
pip3 install anthropic
python3 -c "import anthropic; print('OK')"
```

Expected: `OK`

- [ ] **Step 2: 创建 square_config.py**

```python
# ~/Desktop/Cursor/square_config.py
import os

# ── Square API ────────────────────────────────────────
SQUARE_API_KEY = os.environ.get("SQUARE_API_KEY", "")
SQUARE_POST_URL = "https://www.binance.com/bapi/composite/v1/public/pgc/openApi/content/add"
SOCIAL_HYPE_LINK = os.environ.get("SOCIAL_HYPE_LINK", "https://web3.binance.com")  # 待产品确认

# ── Anthropic / LLM ──────────────────────────────────
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")
LLM_MODEL = "claude-sonnet-4-6"

# ── Social Hype ───────────────────────────────────────
SOCIAL_HYPE_URL = (
    "https://web3.binance.com/bapi/defi/v1/public/wallet-direct/buw/"
    "wallet/market/token/pulse/social/hype/rank/leaderboard"
)
SOCIAL_HYPE_CHAINS = ["56", "8453", "CT_501"]  # BSC, Base, Solana

# ── Unified Token Rank (Alpha check) ─────────────────
UNIFIED_RANK_URL = (
    "https://web3.binance.com/bapi/defi/v1/public/wallet-direct/buw/"
    "wallet/market/token/pulse/unified/rank/list"
)

# ── Futures API ──────────────────────────────────────
FAPI_BASE = "https://fapi.binance.com"
FUTURES_VOLUME_MULTIPLIER = 3.0   # 1h 成交量倍数阈值（超过触发 C 轨）
FUTURES_STRONG_MULTIPLIER = 5.0   # 超强异动阈值（豁免冷却）
FUTURES_PRICE_CHANGE_MIN = 5.0    # 24h 价格变动最低绝对值 %

# ── 冷却 & 限流 ───────────────────────────────────────
COOLDOWN_HOURS = 4
DAILY_POST_LIMIT = 10
FUTURES_POLL_INTERVAL_SECS = 1800  # 30 分钟

# ── 本地状态文件 ──────────────────────────────────────
import os as _os
_HOME = _os.path.expanduser("~")
SNAPSHOT_FILE = _os.path.join(_HOME, ".square_hype_snapshot.json")
CACHE_FILE     = _os.path.join(_HOME, ".square_social_hype_cache.json")
COOLDOWN_FILE  = _os.path.join(_HOME, ".square_cooldown.json")
DAILY_COUNT_FILE = _os.path.join(_HOME, ".square_daily_count.json")
OI_SNAPSHOT_FILE = _os.path.join(_HOME, ".square_oi_snapshot.json")
```

- [ ] **Step 3: Commit**

```bash
cd ~/Desktop/Cursor
git add square_config.py
git commit -m "feat: add square_config with all constants"
```

---

## Task 2: square_utils.py — Square 发帖 + 冷却 + 日计数

**Files:**
- Create: `~/Desktop/Cursor/square_utils.py`
- Create: `~/Desktop/Cursor/tests/test_square.py`

- [ ] **Step 1: 写失败测试**

```python
# tests/test_square.py
import sys, os
sys.path.insert(0, os.path.expanduser("~/Desktop/Cursor"))

import json, tempfile, datetime
from unittest.mock import patch, MagicMock

def test_is_on_cooldown_false_when_no_entry():
    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
        f.write(b"{}")
        path = f.name
    with patch("square_utils.COOLDOWN_FILE", path):
        from square_utils import is_on_cooldown
        assert is_on_cooldown("BTC") == False

def test_is_on_cooldown_true_when_recent():
    future = (datetime.datetime.now() + datetime.timedelta(hours=2)).isoformat()
    with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".json") as f:
        json.dump({"BTC": future}, f)
        path = f.name
    with patch("square_utils.COOLDOWN_FILE", path):
        from square_utils import is_on_cooldown
        assert is_on_cooldown("BTC") == True

def test_daily_count_increments():
    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
        f.write(b"{}")
        path = f.name
    with patch("square_utils.DAILY_COUNT_FILE", path):
        from square_utils import get_daily_count, increment_daily_count
        assert get_daily_count() == 0
        increment_daily_count()
        assert get_daily_count() == 1
```

- [ ] **Step 2: 运行测试确认失败**

```bash
cd ~/Desktop/Cursor && python3 -m pytest tests/test_square.py -v 2>&1 | head -20
```

Expected: `ImportError` 或 `ModuleNotFoundError`（square_utils 不存在）

- [ ] **Step 3: 实现 square_utils.py**

```python
# ~/Desktop/Cursor/square_utils.py
import json
import datetime
import os
import time
import urllib.request
import urllib.error

from square_config import (
    SQUARE_API_KEY, SQUARE_POST_URL,
    COOLDOWN_FILE, DAILY_COUNT_FILE,
    COOLDOWN_HOURS, DAILY_POST_LIMIT,
    ANTHROPIC_API_KEY, LLM_MODEL,
)


# ── 冷却管理 ──────────────────────────────────────────

def _load_json(path: str) -> dict:
    if os.path.exists(path):
        try:
            with open(path) as f:
                return json.load(f)
        except Exception:
            pass
    return {}


def _save_json(path: str, data: dict):
    with open(path, "w") as f:
        json.dump(data, f)


def is_on_cooldown(symbol: str) -> bool:
    data = _load_json(COOLDOWN_FILE)
    if symbol not in data:
        return False
    expiry = datetime.datetime.fromisoformat(data[symbol])
    return datetime.datetime.now() < expiry


def set_cooldown(symbol: str):
    data = _load_json(COOLDOWN_FILE)
    expiry = datetime.datetime.now() + datetime.timedelta(hours=COOLDOWN_HOURS)
    data[symbol] = expiry.isoformat()
    _save_json(COOLDOWN_FILE, data)


# ── 日计数 ────────────────────────────────────────────

def _today_str() -> str:
    return datetime.date.today().isoformat()


def get_daily_count() -> int:
    data = _load_json(DAILY_COUNT_FILE)
    if data.get("date") != _today_str():
        return 0
    return data.get("count", 0)


def increment_daily_count():
    data = _load_json(DAILY_COUNT_FILE)
    if data.get("date") != _today_str():
        data = {"date": _today_str(), "count": 0}
    data["count"] = data.get("count", 0) + 1
    _save_json(DAILY_COUNT_FILE, data)


def is_daily_limit_reached() -> bool:
    return get_daily_count() >= DAILY_POST_LIMIT


# ── Square 发帖 ───────────────────────────────────────

def post_to_square(content: str, dry_run: bool = False) -> dict:
    """发帖到 Square。dry_run=True 时只打印内容不实际发送。"""
    if dry_run:
        print(f"[DRY RUN] Would post:\n{content}\n{'─'*40}")
        return {"code": "000000", "data": {"id": "dry_run"}}

    if is_daily_limit_reached():
        print("[WARN] Daily post limit reached, skipping.")
        return {"code": "LIMIT", "data": {}}

    payload = json.dumps({"bodyTextOnly": content}).encode()
    req = urllib.request.Request(
        SQUARE_POST_URL,
        data=payload,
        headers={
            "X-Square-OpenAPI-Key": SQUARE_API_KEY,
            "Content-Type": "application/json",
            "clienttype": "binanceSkill",
        },
        method="POST",
    )

    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                result = json.loads(resp.read())
                if result.get("code") == "000000":
                    increment_daily_count()
                    post_id = result.get("data", {}).get("id", "")
                    print(f"[OK] Posted: https://www.binance.com/square/post/{post_id}")
                elif result.get("code") == "20002":
                    print(f"[WARN] Sensitive words detected. Content logged.")
                    _log_failed_post(content, result.get("code"))
                elif result.get("code") == "220009":
                    print("[ERROR] Daily limit hit on Square API side.")
                    _save_json(DAILY_COUNT_FILE, {"date": _today_str(), "count": DAILY_POST_LIMIT})
                return result
        except urllib.error.URLError as e:
            print(f"[WARN] Post attempt {attempt+1} failed: {e}")
            if attempt < 2:
                time.sleep(10)

    print("[ERROR] All post attempts failed.")
    return {"code": "NETWORK_ERROR", "data": {}}


def _log_failed_post(content: str, code: str):
    log_path = os.path.expanduser("~/square_failed_posts.log")
    with open(log_path, "a") as f:
        f.write(f"[{datetime.datetime.now().isoformat()}] code={code}\n{content}\n{'─'*40}\n")


# ── LLM 调用 ──────────────────────────────────────────

def call_llm(prompt: str, system: str = None) -> str:
    """调用 Claude API，返回文本内容。失败时返回空字符串。"""
    try:
        import anthropic
        client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
        messages = [{"role": "user", "content": prompt}]
        kwargs = {"model": LLM_MODEL, "max_tokens": 1024, "messages": messages}
        if system:
            kwargs["system"] = system
        resp = client.messages.create(**kwargs)
        return resp.content[0].text
    except Exception as e:
        print(f"[WARN] LLM call failed: {e}")
        return ""
```

- [ ] **Step 4: 运行测试确认通过**

```bash
cd ~/Desktop/Cursor && python3 -m pytest tests/test_square.py -v
```

Expected: 3 tests PASS

- [ ] **Step 5: Commit**

```bash
git add square_utils.py tests/test_square.py
git commit -m "feat: add square_utils with posting, cooldown, daily count, LLM"
```

---

## Task 3: square_data.py — 代币分级 + Social Hype 拉取

**Files:**
- Create: `~/Desktop/Cursor/square_data.py`
- Modify: `~/Desktop/Cursor/tests/test_square.py`

- [ ] **Step 1: 写失败测试（代币分级 + 数据合并）**

在 `tests/test_square.py` 末尾追加：

```python
def test_tier_classification_futures():
    futures_symbols = {"BTCUSDT", "ETHUSDT", "SOLUSDT"}
    from square_data import classify_tier
    assert classify_tier("BTC", futures_symbols, set()) == 1

def test_tier_classification_alpha():
    futures_symbols = {"BTCUSDT"}
    alpha_symbols = {"PEPE", "WIF"}
    from square_data import classify_tier
    assert classify_tier("PEPE", futures_symbols, alpha_symbols) == 2

def test_tier_classification_meme():
    from square_data import classify_tier
    assert classify_tier("RANDOMCOIN", {"BTCUSDT"}, {"PEPE"}) == 3

def test_merge_and_sort():
    from square_data import merge_and_sort
    tokens = [
        {"symbol": "A", "socialHype": 100, "tier": 3},
        {"symbol": "B", "socialHype": 95, "tier": 1},   # Tier 1, close hype
        {"symbol": "C", "socialHype": 50, "tier": 2},
    ]
    result = merge_and_sort(tokens)
    # B (tier1, hype 95) should rank above A (tier3, hype 100) because gap < 10%
    assert result[0]["symbol"] == "B"
    assert result[2]["symbol"] == "C"
```

- [ ] **Step 2: 运行确认失败**

```bash
cd ~/Desktop/Cursor && python3 -m pytest tests/test_square.py::test_tier_classification_futures -v
```

Expected: `ImportError`

- [ ] **Step 3: 实现 square_data.py**

```python
# ~/Desktop/Cursor/square_data.py
import json
import urllib.request
import urllib.parse

from square_config import (
    SOCIAL_HYPE_URL, SOCIAL_HYPE_CHAINS,
    UNIFIED_RANK_URL, FAPI_BASE,
    CACHE_FILE,
)


# ── 代币分级 ──────────────────────────────────────────

def get_futures_symbols() -> set:
    """从 Binance Futures exchangeInfo 获取所有 USDT-M 合约 symbol。"""
    url = f"{FAPI_BASE}/fapi/v1/exchangeInfo"
    req = urllib.request.Request(url, headers={"Accept-Encoding": "identity"})
    with urllib.request.urlopen(req, timeout=10) as resp:
        data = json.loads(resp.read())
    return {s["symbol"] for s in data.get("symbols", []) if s.get("quoteAsset") == "USDT"}


def get_alpha_symbols() -> set:
    """从 Unified Token Rank (rankType=20) 获取 Alpha 代币 symbol 集合。"""
    payload = json.dumps({"rankType": 20, "page": 1, "size": 200}).encode()
    req = urllib.request.Request(
        UNIFIED_RANK_URL,
        data=payload,
        headers={"Content-Type": "application/json", "Accept-Encoding": "identity"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=10) as resp:
        data = json.loads(resp.read())
    return {t["symbol"].upper() for t in data.get("data", {}).get("tokens", [])}


def classify_tier(symbol: str, futures_symbols: set, alpha_symbols: set) -> int:
    """返回代币层级：1=期货, 2=Alpha, 3=meme"""
    if f"{symbol.upper()}USDT" in futures_symbols:
        return 1
    if symbol.upper() in alpha_symbols:
        return 2
    return 3


# ── Social Hype 数据拉取 ──────────────────────────────

def fetch_social_hype(chain_id: str) -> list:
    params = urllib.parse.urlencode({
        "chainId": chain_id,
        "sentiment": "All",
        "socialLanguage": "ALL",
        "targetLanguage": "zh",
        "timeRange": 1,
    })
    url = f"{SOCIAL_HYPE_URL}?{params}"
    req = urllib.request.Request(url, headers={"Accept-Encoding": "identity"})
    with urllib.request.urlopen(req, timeout=10) as resp:
        data = json.loads(resp.read())
    return data.get("data", {}).get("leaderBoardList", [])


def merge_and_sort(tokens: list) -> list:
    """
    合并多链代币，去重（同 symbol 保留 hype 最高的），
    按 socialHype 降序排列，Tier 1 在 <10% 热度差距时优先。
    """
    seen = {}
    for t in tokens:
        sym = t["symbol"]
        if sym not in seen or t["socialHype"] > seen[sym]["socialHype"]:
            seen[sym] = t

    sorted_tokens = sorted(seen.values(), key=lambda x: x["socialHype"], reverse=True)

    # Tier 1 优先：遍历，若 Tier 1 代币与前面代币 hype 差距 <10%，则提前
    result = []
    tier1_pending = []
    for t in sorted_tokens:
        if t["tier"] == 1:
            tier1_pending.append(t)
        else:
            # 检查是否有 pending tier1 可以插入
            while tier1_pending:
                t1 = tier1_pending[0]
                if result and (result[-1]["socialHype"] - t1["socialHype"]) / result[-1]["socialHype"] < 0.10:
                    result.append(tier1_pending.pop(0))
                else:
                    break
            result.append(t)
    result.extend(tier1_pending)
    return result


def fetch_all_social_hype(futures_symbols: set, alpha_symbols: set) -> list:
    """拉取三链 Social Hype，分级，合并排序，存缓存，返回列表。"""
    import os, datetime

    all_tokens = []
    for chain in SOCIAL_HYPE_CHAINS:
        try:
            raw = fetch_social_hype(chain)
            for item in raw:
                sym = item.get("metaInfo", {}).get("symbol", "")
                if not sym:
                    continue
                all_tokens.append({
                    "symbol": sym,
                    "chain": chain,
                    "socialHype": item.get("socialHypeInfo", {}).get("socialHype", 0),
                    "sentiment": item.get("socialHypeInfo", {}).get("sentiment", "Neutral"),
                    "summaryBrief": item.get("socialHypeInfo", {}).get("socialSummaryBriefTranslated", ""),
                    "summaryDetail": item.get("socialHypeInfo", {}).get("socialSummaryDetailTranslated", ""),
                    "priceChange": item.get("marketInfo", {}).get("priceChange", 0),
                    "tier": classify_tier(sym, futures_symbols, alpha_symbols),
                })
        except Exception as e:
            print(f"[WARN] Failed to fetch Social Hype for chain {chain}: {e}")

    merged = merge_and_sort(all_tokens)

    # 存缓存
    cache = {"date": datetime.date.today().isoformat(), "tokens": merged}
    with open(CACHE_FILE, "w") as f:
        json.dump(cache, f, ensure_ascii=False)

    return merged


def load_social_hype_cache() -> list:
    """读取今日 Social Hype 缓存（C 轨使用）。"""
    import datetime, os
    if not os.path.exists(CACHE_FILE):
        return []
    with open(CACHE_FILE) as f:
        data = json.load(f)
    if data.get("date") != datetime.date.today().isoformat():
        return []
    return data.get("tokens", [])


# ── 快照 Diff ─────────────────────────────────────────

def load_snapshot() -> dict:
    import os
    from square_config import SNAPSHOT_FILE
    if not os.path.exists(SNAPSHOT_FILE):
        return {}
    with open(SNAPSHOT_FILE) as f:
        return json.load(f)


def save_snapshot(top10: list):
    import datetime
    from square_config import SNAPSHOT_FILE
    data = {
        "date": datetime.date.today().isoformat(),
        "top10": [{"symbol": t["symbol"], "rank": i+1, "socialHype": t["socialHype"], "tier": t["tier"]}
                  for i, t in enumerate(top10[:10])],
    }
    with open(SNAPSHOT_FILE, "w") as f:
        json.dump(data, f, ensure_ascii=False)


def compute_diff(current_top10: list, snapshot: dict) -> tuple:
    """返回 (新上榜 symbols, 已下榜 symbols)"""
    import datetime
    yesterday = snapshot.get("top10", [])
    yesterday_symbols = {t["symbol"] for t in yesterday}
    current_symbols = {t["symbol"] for t in current_top10[:10]}
    new_entries = [s for s in current_symbols if s not in yesterday_symbols]
    dropped = [s for s in yesterday_symbols if s not in current_symbols]
    return new_entries, dropped


# ── 期货数据拉取 ──────────────────────────────────────

def fetch_futures_ticker(symbol: str) -> dict:
    url = f"{FAPI_BASE}/fapi/v1/ticker/24hr?symbol={symbol}"
    req = urllib.request.Request(url, headers={"Accept-Encoding": "identity"})
    with urllib.request.urlopen(req, timeout=10) as resp:
        return json.loads(resp.read())


def fetch_klines_1h_volume(symbol: str) -> float:
    """返回最近一根完整 1h K 线的成交量（USDT）。"""
    url = f"{FAPI_BASE}/fapi/v1/klines?symbol={symbol}&interval=1h&limit=2"
    req = urllib.request.Request(url, headers={"Accept-Encoding": "identity"})
    with urllib.request.urlopen(req, timeout=10) as resp:
        klines = json.loads(resp.read())
    # index 0 = 当前未完成 K 线，index 1 = 上一根完整 K 线（实际 limit=2 时 index 0 更早）
    # Binance 返回升序，所以 [-2] 是上一根完整 K 线（index 0），[-1] 是当前未完成
    if len(klines) < 2:
        return 0.0
    return float(klines[-2][7])  # index 7 = quote asset volume (USDT)


def fetch_open_interest(symbol: str) -> float:
    url = f"{FAPI_BASE}/fapi/v1/openInterest?symbol={symbol}"
    req = urllib.request.Request(url, headers={"Accept-Encoding": "identity"})
    with urllib.request.urlopen(req, timeout=10) as resp:
        data = json.loads(resp.read())
    return float(data.get("openInterest", 0))


def fetch_funding_rate(symbol: str) -> float:
    url = f"{FAPI_BASE}/fapi/v2/premiumIndex?symbol={symbol}"
    req = urllib.request.Request(url, headers={"Accept-Encoding": "identity"})
    with urllib.request.urlopen(req, timeout=10) as resp:
        data = json.loads(resp.read())
    return float(data.get("lastFundingRate", 0))


def fetch_long_short_ratio(symbol: str) -> float:
    url = f"{FAPI_BASE}/futures/data/globalLongShortAccountRatio?symbol={symbol}&period=1h&limit=1"
    req = urllib.request.Request(url, headers={"Accept-Encoding": "identity"})
    with urllib.request.urlopen(req, timeout=10) as resp:
        data = json.loads(resp.read())
    if data:
        return float(data[0].get("longShortRatio", 1.0))
    return 1.0
```

- [ ] **Step 4: 运行测试确认通过**

```bash
cd ~/Desktop/Cursor && python3 -m pytest tests/test_square.py -v -k "tier or merge"
```

Expected: 4 tests PASS

- [ ] **Step 5: Commit**

```bash
git add square_data.py tests/test_square.py
git commit -m "feat: add square_data with tier classification, social hype fetcher, futures data"
```

---

## Task 4: A 轨内容生成 + 快照 Diff

**Files:**
- Create: `~/Desktop/Cursor/square_content.py`
- Modify: `~/Desktop/Cursor/tests/test_square.py`

- [ ] **Step 1: 写失败测试**

在 `tests/test_square.py` 末尾追加：

```python
def test_format_track_a():
    from square_content import format_track_a
    tokens = [
        {"symbol": "BTC", "sentiment": "Positive", "priceChange": 5.2, "tier": 1,
         "summaryBrief": "BTC突破关键阻力位，多头情绪高涨。"},
        {"symbol": "PEPE", "sentiment": "Negative", "priceChange": -3.1, "tier": 3,
         "summaryBrief": "社区对PEPE鲸鱼抛售感到担忧。"},
        {"symbol": "WIF", "sentiment": "Neutral", "priceChange": 1.0, "tier": 2,
         "summaryBrief": "WIF进入Alpha，社区关注度上升。"},
    ]
    result = format_track_a(tokens, "AI叙事热度回升", ["NEW1"], ["OLD1"])
    assert "$BTC" in result
    assert "新上榜" in result
    assert "已下榜" in result
    assert "Binance Alpha" in result

def test_format_track_a_no_diff():
    from square_content import format_track_a
    tokens = [{"symbol": "BTC", "sentiment": "Positive", "priceChange": 5.0, "tier": 1,
               "summaryBrief": "测试摘要"}]
    result = format_track_a(tokens, "主线主题", [], [])
    assert "新上榜" not in result
    assert "已下榜" not in result
```

- [ ] **Step 2: 运行确认失败**

```bash
cd ~/Desktop/Cursor && python3 -m pytest tests/test_square.py::test_format_track_a -v
```

Expected: `ImportError`

- [ ] **Step 3: 实现 square_content.py（A轨格式化 + B轨 LLM + C轨 LLM）**

```python
# ~/Desktop/Cursor/square_content.py
import json
from square_config import SOCIAL_HYPE_LINK, LLM_MODEL
from square_utils import call_llm

SYSTEM_PROMPT = (
    "你是一个加密货币市场内容分析师，负责撰写 Binance Square 帖子内容。"
    "风格：KOL 分析师，有观点，不喊单，不预测价格，不建议买卖。"
    "语言：简体中文。禁止使用「链上」「DEX」。"
)


def _sentiment_label(sentiment: str) -> str:
    return {"Positive": "正面情绪", "Negative": "负面情绪"}.get(sentiment, "中性情绪")


def _price_str(change) -> str:
    v = float(change)
    return f"+{v:.1f}%" if v >= 0 else f"{v:.1f}%"


def llm_extract_narrative(top5: list) -> str:
    """让 LLM 从 Top 5 代币的 summaryDetail 中提炼今日叙事主线（≤20字）。"""
    summaries = "\n".join(
        [f"${t['symbol']}: {t.get('summaryDetail', t.get('summaryBrief', ''))}"
         for t in top5[:5]]
    )
    prompt = (
        f"以下是今日社媒热度最高的5个加密代币的社区摘要：\n{summaries}\n\n"
        "请用不超过20个汉字，提炼出今日整体叙事主线（一句话，不要列举代币名）。"
        "直接输出那句话，不要有任何其他内容。"
    )
    result = call_llm(prompt, system=SYSTEM_PROMPT)
    return result.strip() if result else "市场情绪分化，多方向热点并存"


def format_track_a(top3: list, narrative: str, new_entries: list, dropped: list) -> str:
    lines = ["📅 今日社媒热度日报\n", "热度 Top 3：\n"]

    for t in top3[:3]:
        sym = t["symbol"]
        sentiment = _sentiment_label(t["sentiment"])
        price = _price_str(t["priceChange"])
        brief = t.get("summaryBrief", "")
        tier_tag = " · Binance Alpha" if t["tier"] == 2 else ""
        lines.append(f"${sym}{tier_tag} · {sentiment} · 24h {price}")
        lines.append(f"{brief}\n")

    lines.append(f"今日叙事主线：{narrative}\n")
    lines.append("─" * 20)

    if new_entries:
        lines.append(f"🆕 新上榜：{'、'.join('$' + s for s in new_entries)}")
    if dropped:
        lines.append(f"📉 已下榜：{'、'.join('$' + s for s in dropped)}")

    if new_entries or dropped:
        lines.append("─" * 20)

    lines.append(f"\n查看完整社媒热度排行 👉 {SOCIAL_HYPE_LINK}")
    lines.append("#加密市场热点")

    return "\n".join(lines)


def llm_evaluate_track_b(top5: list) -> dict:
    """LLM 评估是否发 B 轨帖。返回 {should_post, token, reason, content}"""
    tokens_json = json.dumps(
        [{"symbol": t["symbol"], "tier": t["tier"], "sentiment": t["sentiment"],
          "priceChange": t["priceChange"], "summaryDetail": t.get("summaryDetail", ""),
          "summaryBrief": t.get("summaryBrief", "")}
         for t in top5[:5]],
        ensure_ascii=False
    )
    prompt = (
        f"以下是今日社媒热度 Top 5 代币数据（JSON）：\n{tokens_json}\n\n"
        "请判断是否有一个代币值得单独发一篇 Binance Square 分析帖。"
        "判断标准：socialSummaryDetail 有具体事件/KOL观点/项目进展（强正信号）；"
        "情绪明确 Positive 或 Negative（强正信号）；Tier 1/2 代币（正信号）；"
        "价格变动绝对值>15%且情绪一致（正信号）；内容平淡无具体事件（否决）。"
        "硬规则：Tier 3 代币若正信号不足3个，should_post 必须为 false。\n\n"
        "如果值得发，帖子风格：第一人称，'我发现...'开头，好奇语气，不喊单，不预测价格，"
        f"结尾加：查看完整社媒热度排行 👉 {SOCIAL_HYPE_LINK}\n\n"
        "严格按此 JSON 格式输出（不要有其他内容）：\n"
        '{"should_post": true/false, "token": "$XXX", "reason": "一句话理由", "content": "完整帖子正文"}'
    )
    raw = call_llm(prompt, system=SYSTEM_PROMPT)
    if not raw:
        return {"should_post": False}
    try:
        # 提取 JSON（LLM 有时会加 markdown 代码块）
        raw = raw.strip()
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        return json.loads(raw.strip())
    except Exception:
        return {"should_post": False}


def llm_generate_track_c(symbol: str, vol_multiplier: float, oi_change_pct: float,
                          funding_rate: float, ls_ratio: float,
                          price_change_pct: float, hype_token: dict = None) -> str:
    """生成 C 轨期货异动帖子。hype_token 为 Social Hype 缓存数据（可为 None）。"""
    hype_ctx = ""
    if hype_token:
        hype_ctx = (
            f"社媒数据：情绪={hype_token.get('sentiment')}，"
            f"摘要={hype_token.get('summaryBrief', '')}"
        )

    oi_dir = "上涨" if oi_change_pct >= 0 else "下降"
    prompt = (
        f"代币 ${symbol} 期货市场数据：\n"
        f"- 过去 1 小时成交量是日均的 {vol_multiplier:.1f} 倍\n"
        f"- 持仓量变化：{oi_dir} {abs(oi_change_pct):.1f}%\n"
        f"- 资金费率：{funding_rate*100:.4f}%\n"
        f"- 多空比：{ls_ratio:.2f}\n"
        f"- 24h 价格变动：{price_change_pct:+.1f}%\n"
        f"{hype_ctx}\n\n"
        "请写一篇 Binance Square 帖子分析这个异动。"
        "格式：直接描述异动数据（数据融入叙事，不要列清单），"
        "给出多空双方各自的逻辑（2-3句），不喊单，不预测价格方向。"
        f"结尾加：查看完整社媒热度排行 👉 {SOCIAL_HYPE_LINK}\n#{symbol}"
    )
    result = call_llm(prompt, system=SYSTEM_PROMPT)
    if not result:
        # 降级模板
        return (
            f"${symbol} 刚出现了比较明显的异动。\n\n"
            f"过去一小时成交量是日均的 {vol_multiplier:.1f} 倍，"
            f"持仓量{oi_dir} {abs(oi_change_pct):.1f}%，"
            f"资金费率 {funding_rate*100:.4f}%。\n\n"
            f"查看完整社媒热度排行 👉 {SOCIAL_HYPE_LINK}\n#{symbol}"
        )
    return result


def llm_generate_track_bc_merged(symbol: str, b_content: str,
                                  vol_multiplier: float, oi_change_pct: float,
                                  funding_rate: float) -> str:
    """生成 B+C 合并帖子。"""
    oi_dir = "↑" if oi_change_pct >= 0 else "↓"
    prompt = (
        f"${symbol} 今天社媒和盘面都出现了异动。\n\n"
        f"社媒面背景：{b_content[:200]}\n\n"
        f"盘面数据：过去1小时成交量是日均的{vol_multiplier:.1f}倍，"
        f"持仓量{oi_dir}{abs(oi_change_pct):.1f}%，资金费率{funding_rate*100:.4f}%。\n\n"
        "请将以上信息整合成一篇自然流畅的 Binance Square 帖子，"
        "两个信号都要提到，不喊单，不预测价格。"
        f"结尾加：查看完整社媒热度排行 👉 {SOCIAL_HYPE_LINK}\n#{symbol}"
    )
    result = call_llm(prompt, system=SYSTEM_PROMPT)
    if not result:
        return (
            f"${symbol} 今天社媒和盘面都出现了异动。\n\n"
            f"社媒面：{b_content[:150]}\n\n"
            f"盘面：过去一小时成交量是日均的{vol_multiplier:.1f}倍，"
            f"持仓量{oi_dir}，资金费率{funding_rate*100:.4f}%。\n\n"
            f"两个信号同时出现，值得关注。\n\n"
            f"查看完整社媒热度排行 👉 {SOCIAL_HYPE_LINK}\n#{symbol}"
        )
    return result
```

- [ ] **Step 4: 运行测试确认通过**

```bash
cd ~/Desktop/Cursor && python3 -m pytest tests/test_square.py -v -k "format_track"
```

Expected: 2 tests PASS

- [ ] **Step 5: Commit**

```bash
git add square_content.py tests/test_square.py
git commit -m "feat: add square_content with A/B/C track formatters and LLM prompts"
```

---

## Task 5: square_daily.py — A + B 轨主脚本

**Files:**
- Create: `~/Desktop/Cursor/square_daily.py`

- [ ] **Step 1: 实现 square_daily.py**

```python
#!/usr/bin/env python3
"""
Binance Square 每日自动发帖（A 轨 + B 轨）
用法：python3 square_daily.py
Dry run：python3 square_daily.py --dry-run
定时：crontab -e → 30 1 * * * python3 ~/Desktop/Cursor/square_daily.py  (01:30 UTC = 09:30 UTC+8)
"""
import sys
import time

DRY_RUN = "--dry-run" in sys.argv

from square_data import (
    get_futures_symbols, get_alpha_symbols,
    fetch_all_social_hype, load_snapshot,
    save_snapshot, compute_diff,
)
from square_content import (
    llm_extract_narrative, format_track_a,
    llm_evaluate_track_b,
)
from square_utils import (
    post_to_square, is_on_cooldown, set_cooldown,
    is_daily_limit_reached,
)


def run():
    print("[INFO] square_daily.py starting...")

    # 1. 拉取代币分级基础数据
    print("[INFO] Fetching futures symbols...")
    try:
        futures_symbols = get_futures_symbols()
    except Exception as e:
        print(f"[WARN] Failed to get futures symbols: {e}. Using empty set.")
        futures_symbols = set()

    print("[INFO] Fetching alpha symbols...")
    try:
        alpha_symbols = get_alpha_symbols()
    except Exception as e:
        print(f"[WARN] Failed to get alpha symbols: {e}. Using empty set.")
        alpha_symbols = set()

    # 2. 拉取 Social Hype（带重试）
    print("[INFO] Fetching Social Hype data...")
    tokens = []
    for attempt in range(3):
        try:
            tokens = fetch_all_social_hype(futures_symbols, alpha_symbols)
            break
        except Exception as e:
            print(f"[WARN] Social Hype fetch attempt {attempt+1} failed: {e}")
            if attempt < 2:
                time.sleep(30)

    if not tokens:
        print("[ERROR] Failed to fetch Social Hype data after 3 attempts. Skipping A track.")
        return

    # 3. A 轨：快照 diff（save_snapshot 在发帖成功后才调用，避免失败时丢失昨日快照）
    snapshot = load_snapshot()
    new_entries, dropped = compute_diff(tokens, snapshot)

    # 4. A 轨：LLM 提炼叙事主线
    narrative = llm_extract_narrative(tokens[:5])

    # 5. A 轨：生成 + 发帖
    if not is_daily_limit_reached():
        content_a = format_track_a(tokens[:3], narrative, new_entries, dropped)
        result = post_to_square(content_a, dry_run=DRY_RUN)
        if result.get("code") == "000000" and not DRY_RUN:
            for t in tokens[:3]:
                set_cooldown(t["symbol"])
            save_snapshot(tokens)   # 发帖成功后才存快照
        print(f"[INFO] A track done.")
    else:
        print("[WARN] Daily limit reached before A track. Skipping.")

    # 6. B 轨：LLM 评估
    print("[INFO] Evaluating B track...")
    b_decision = llm_evaluate_track_b(tokens[:5])

    if b_decision.get("should_post") and not is_daily_limit_reached():
        token_sym = b_decision.get("token", "").lstrip("$")
        if not is_on_cooldown(token_sym):
            content_b = b_decision.get("content", "")
            if content_b:
                result = post_to_square(content_b, dry_run=DRY_RUN)
                if result.get("code") == "000000" and not DRY_RUN:
                    set_cooldown(token_sym)
                print(f"[INFO] B track posted for {token_sym}.")
        else:
            print(f"[INFO] B track skipped: {token_sym} on cooldown.")
    else:
        print("[INFO] B track: LLM decided not to post, or daily limit reached.")

    print("[INFO] square_daily.py done.")


if __name__ == "__main__":
    run()
```

- [ ] **Step 2: 测试 dry run**

```bash
cd ~/Desktop/Cursor
ANTHROPIC_API_KEY=your_key_here python3 square_daily.py --dry-run
```

Expected: 看到 `[DRY RUN] Would post:` 输出，帖子内容合理。检查没有报错。

- [ ] **Step 3: Commit**

```bash
git add square_daily.py
git commit -m "feat: add square_daily.py for A+B track execution"
```

---

## Task 6: square_monitor.py — C 轨期货监控

**Files:**
- Create: `~/Desktop/Cursor/square_monitor.py`
- Modify: `~/Desktop/Cursor/tests/test_square.py`

- [ ] **Step 1: 写失败测试（异动检测逻辑）**

在 `tests/test_square.py` 末尾追加：

```python
def test_detect_anomaly_triggered():
    from square_monitor import detect_anomaly
    # 1h volume 是 24h avg 的 4 倍，price change 8%
    assert detect_anomaly(vol_1h=4000, vol_24h=24000, price_change_pct=8.0) == True

def test_detect_anomaly_not_triggered_low_vol():
    from square_monitor import detect_anomaly
    assert detect_anomaly(vol_1h=1000, vol_24h=24000, price_change_pct=8.0) == False

def test_detect_anomaly_not_triggered_low_price():
    from square_monitor import detect_anomaly
    assert detect_anomaly(vol_1h=4000, vol_24h=24000, price_change_pct=2.0) == False
```

- [ ] **Step 2: 运行确认失败**

```bash
cd ~/Desktop/Cursor && python3 -m pytest tests/test_square.py::test_detect_anomaly_triggered -v
```

Expected: `ImportError`

- [ ] **Step 3: 实现 square_monitor.py**

```python
#!/usr/bin/env python3
"""
Binance Square C 轨：期货短时异动监控
用法：python3 square_monitor.py
后台：nohup python3 square_monitor.py > ~/square_monitor.log 2>&1 &
停止：kill $(cat ~/square_monitor.pid)
Dry run：python3 square_monitor.py --dry-run
"""
import sys
import time
import os
import json
import datetime

DRY_RUN = "--dry-run" in sys.argv

from square_config import (
    FUTURES_POLL_INTERVAL_SECS,
    FUTURES_VOLUME_MULTIPLIER, FUTURES_STRONG_MULTIPLIER,
    FUTURES_PRICE_CHANGE_MIN, OI_SNAPSHOT_FILE,
)
from square_data import (
    get_futures_symbols,
    fetch_futures_ticker, fetch_klines_1h_volume,
    fetch_open_interest, fetch_funding_rate, fetch_long_short_ratio,
    load_social_hype_cache,
)
from square_content import (
    llm_generate_track_c, llm_generate_track_bc_merged,
    llm_evaluate_track_b,
)
from square_utils import (
    post_to_square, is_on_cooldown, set_cooldown,
    is_daily_limit_reached,
)

PID_FILE = os.path.expanduser("~/square_monitor.pid")


def _compute_oi_change(futures_symbol: str, oi_now: float) -> float:
    """返回相较上次扫描的 OI 变化百分比，并更新快照。"""
    snap = {}
    if os.path.exists(OI_SNAPSHOT_FILE):
        try:
            with open(OI_SNAPSHOT_FILE) as f:
                snap = json.load(f)
        except Exception:
            pass
    prev = snap.get(futures_symbol)
    snap[futures_symbol] = oi_now
    with open(OI_SNAPSHOT_FILE, "w") as f:
        json.dump(snap, f)
    if prev and prev > 0:
        return (oi_now - prev) / prev * 100
    return 0.0


def detect_anomaly(vol_1h: float, vol_24h: float, price_change_pct: float) -> bool:
    avg_1h = vol_24h / 24 if vol_24h > 0 else 0
    if avg_1h == 0:
        return False
    vol_multiplier = vol_1h / avg_1h
    return vol_multiplier >= FUTURES_VOLUME_MULTIPLIER and abs(price_change_pct) >= FUTURES_PRICE_CHANGE_MIN


def get_vol_multiplier(vol_1h: float, vol_24h: float) -> float:
    avg_1h = vol_24h / 24 if vol_24h > 0 else 1
    return vol_1h / avg_1h


def run_once(futures_symbols: set):
    """执行一次 C 轨扫描。"""
    hype_cache = load_social_hype_cache()
    hype_by_symbol = {t["symbol"].upper(): t for t in hype_cache}

    if is_daily_limit_reached():
        print(f"[{datetime.datetime.now().strftime('%H:%M')}] Daily limit reached, skipping scan.")
        return

    anomalies = []

    for symbol in futures_symbols:
        base = symbol.replace("USDT", "")
        if is_on_cooldown(base):
            continue
        try:
            ticker = fetch_futures_ticker(symbol)
            vol_24h = float(ticker.get("volume", 0))
            price_change = float(ticker.get("priceChangePercent", 0))
            vol_1h = fetch_klines_1h_volume(symbol)

            if detect_anomaly(vol_1h, vol_24h, price_change):
                multiplier = get_vol_multiplier(vol_1h, vol_24h)
                anomalies.append({
                    "symbol": base,
                    "futures_symbol": symbol,
                    "vol_multiplier": multiplier,
                    "price_change": price_change,
                    "vol_24h": vol_24h,
                })
        except Exception:
            continue

    if not anomalies:
        print(f"[{datetime.datetime.now().strftime('%H:%M')}] No anomalies detected.")
        return

    # 按 vol_multiplier 降序，只处理最强的
    anomalies.sort(key=lambda x: x["vol_multiplier"], reverse=True)

    for anomaly in anomalies[:2]:  # 最多处理 2 个
        if is_daily_limit_reached():
            break

        sym = anomaly["symbol"]
        futures_sym = anomaly["futures_symbol"]
        vol_mult = anomaly["vol_multiplier"]

        is_strong = vol_mult >= FUTURES_STRONG_MULTIPLIER
        if is_on_cooldown(sym) and not is_strong:
            continue

        try:
            oi_now = fetch_open_interest(futures_sym)
            funding = fetch_funding_rate(futures_sym)
            ls_ratio = fetch_long_short_ratio(futures_sym)
            # OI 变化：与上次扫描值比较，存入快照
            oi_change_pct = _compute_oi_change(futures_sym, oi_now)
        except Exception as e:
            print(f"[WARN] Failed to fetch detailed data for {sym}: {e}")
            continue

        hype_token = hype_by_symbol.get(sym.upper())

        # 检查是否同时触发 B 轨（用完整 Top 5 评估，保证跨代币信号可用）
        b_content = None
        if not is_daily_limit_reached():
            top5_for_b = hype_cache[:5]  # 完整 Top 5，而非只传单个代币
            if top5_for_b:
                b_decision = llm_evaluate_track_b(top5_for_b)
                if b_decision.get("should_post"):
                    b_content = b_decision.get("content", "")

        if b_content:
            content = llm_generate_track_bc_merged(
                sym, b_content, vol_mult, oi_change_pct, funding
            )
        else:
            content = llm_generate_track_c(
                sym, vol_mult, oi_change_pct, funding, ls_ratio,
                anomaly["price_change"], hype_token
            )

        result = post_to_square(content, dry_run=DRY_RUN)
        if result.get("code") == "000000" and not DRY_RUN:
            set_cooldown(sym)
        print(f"[{datetime.datetime.now().strftime('%H:%M')}] C track posted for {sym} (x{vol_mult:.1f}).")


def main():
    # 写 PID
    with open(PID_FILE, "w") as f:
        f.write(str(os.getpid()))

    print("[INFO] square_monitor.py starting...")
    futures_symbols = set()
    futures_refresh_at = 0

    while True:
        now = time.time()
        # 每 6 小时刷新一次期货 symbol 列表
        if now - futures_refresh_at > 21600:
            try:
                futures_symbols = get_futures_symbols()
                futures_refresh_at = now
                print(f"[INFO] Refreshed futures symbols: {len(futures_symbols)} pairs")
            except Exception as e:
                print(f"[WARN] Failed to refresh futures symbols: {e}")

        run_once(futures_symbols)
        time.sleep(FUTURES_POLL_INTERVAL_SECS)


if __name__ == "__main__":
    main()
```

- [ ] **Step 4: 运行失败测试确认通过**

```bash
cd ~/Desktop/Cursor && python3 -m pytest tests/test_square.py -v -k "detect_anomaly"
```

Expected: 3 tests PASS

- [ ] **Step 5: Dry run 测试**

```bash
cd ~/Desktop/Cursor
ANTHROPIC_API_KEY=your_key_here python3 square_monitor.py --dry-run &
sleep 5 && kill %1
```

Expected: 看到扫描日志，若有异动则输出 `[DRY RUN] Would post:` 内容。

- [ ] **Step 6: Commit**

```bash
git add square_monitor.py tests/test_square.py
git commit -m "feat: add square_monitor.py for C track futures anomaly detection"
```

---

## Task 7: 配置 crontab + 环境变量

**Files:**
- Modify: `~/.zshrc` 或 `~/.bash_profile`（添加环境变量）

- [ ] **Step 1: 配置环境变量**

在 `~/.zshrc` 中追加：

```bash
export ANTHROPIC_API_KEY="your_anthropic_api_key"
export SQUARE_API_KEY="your_square_openapi_key"
export SOCIAL_HYPE_LINK="https://web3.binance.com/..."  # 待产品确认后填入
```

```bash
source ~/.zshrc
```

- [ ] **Step 2: 配置 crontab（A 轨定时，09:30 UTC+8 = 01:30 UTC）**

```bash
crontab -e
```

添加：

```
30 1 * * * ANTHROPIC_API_KEY=xxx SQUARE_API_KEY=xxx SOCIAL_HYPE_LINK=xxx /usr/bin/python3 /Users/panphoebe/Desktop/Cursor/square_daily.py >> ~/square_daily.log 2>&1
```

- [ ] **Step 3: 启动 C 轨监控进程**

```bash
nohup python3 ~/Desktop/Cursor/square_monitor.py > ~/square_monitor.log 2>&1 &
echo "Monitor PID: $!"
```

- [ ] **Step 4: 验证 crontab 配置**

```bash
crontab -l
```

Expected: 看到 `30 1 * * *` 那行。

- [ ] **Step 5: Commit**

```bash
cd ~/Desktop/Cursor
git add .
git commit -m "docs: add setup instructions for crontab and env vars"
```

---

## Task 8: 全流程验证

- [ ] **Step 1: 运行全部单元测试**

```bash
cd ~/Desktop/Cursor && python3 -m pytest tests/test_square.py -v
```

Expected: 所有测试 PASS（12 tests）

- [ ] **Step 2: A+B dry run 完整验证**

```bash
python3 ~/Desktop/Cursor/square_daily.py --dry-run
```

检查：
- 输出三个代币 + 情绪标签 + 价格变动
- 有今日叙事主线
- 新上榜/已下榜（首次运行可能为空，正常）
- B 轨帖子以「我发现」开头

- [ ] **Step 3: C 轨 dry run 3 分钟**

```bash
timeout 180 python3 ~/Desktop/Cursor/square_monitor.py --dry-run
```

预期：看到扫描日志，无报错，若有异动输出帖子内容。

- [ ] **Step 4: 待确认项检查**

在实际发帖前，确认：
- `SOCIAL_HYPE_LINK` 已填入真实 URL 并测试不触发 Square 20041
- `SQUARE_API_KEY` 已配置
- Square API 每日限额已向 Square 侧确认

---

## 待确认项（来自 spec 第十四节）

| 项目 | 状态 |
|------|------|
| Social Hype 功能页 URL | ⬜ 待产品确认 |
| Square OpenAPI Key | ⬜ 待配置 |
| 快照文件路径 | ✅ `~/.square_hype_snapshot.json` |
| Square API 每日发帖上限 | ⬜ 假设 10，待 Square 侧确认 |
| C 轨进程架构 | ✅ 独立进程 `square_monitor.py` |
