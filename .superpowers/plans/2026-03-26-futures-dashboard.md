# Futures Dashboard Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a local Flask web app at `localhost:5050` that displays near-real-time Binance USDT perp contract metrics (OI, L/S ratios, funding rate, basis, taker volume) for a searched symbol.

**Architecture:** Flask backend polls Binance public APIs on a per-endpoint schedule (3s / 30s / 60s), caches slow-updating fields, and streams all data to the browser via SSE. Frontend is a single HTML file using Chart.js for the OI combo chart and vanilla JS for DOM updates.

**Tech Stack:** Python 3, Flask, requests, Chart.js (CDN), vanilla JS, SSE (EventSource)

**Spec:** `.superpowers/specs/2026-03-26-futures-dashboard-design.md`
**Reference API:** `quant/合约异动监控/山寨主力追踪/api.py` (copy the `_get` pattern)

---

## File Map

| File | Role |
|------|------|
| `quant/futures-dashboard/api.py` | All Binance HTTP calls — pure functions, no state |
| `quant/futures-dashboard/server.py` | Flask app: `/api/symbols`, `/api/history/<s>`, `/stream/<s>` |
| `quant/futures-dashboard/dashboard.html` | Single-page frontend: layout + Chart.js + SSE wiring |
| `quant/futures-dashboard/requirements.txt` | `flask`, `requests` |
| `quant/futures-dashboard/run.sh` | `python server.py` |
| `quant/futures-dashboard/tests/__init__.py` | empty |
| `quant/futures-dashboard/tests/test_api.py` | Unit tests for api.py (mock requests) |
| `quant/futures-dashboard/tests/test_server.py` | Flask test client tests |

---

## Task 1: Scaffold

**Files:**
- Create: `quant/futures-dashboard/requirements.txt`
- Create: `quant/futures-dashboard/run.sh`
- Create: `quant/futures-dashboard/tests/__init__.py`

- [ ] **Create requirements.txt**

```
flask==3.0.3
requests==2.31.0
```

- [ ] **Create run.sh**

```bash
#!/bin/bash
cd "$(dirname "$0")"
python server.py
```

- [ ] **Make run.sh executable and create tests dir**

```bash
chmod +x quant/futures-dashboard/run.sh
touch quant/futures-dashboard/tests/__init__.py
```

- [ ] **Install dependencies**

```bash
pip install -r quant/futures-dashboard/requirements.txt
```

- [ ] **Commit**

```bash
git add quant/futures-dashboard/
git commit -m "feat(dashboard): scaffold futures-dashboard module"
```

---

## Task 2: api.py — HTTP client + OI + price endpoints

**Files:**
- Create: `quant/futures-dashboard/api.py`
- Create: `quant/futures-dashboard/tests/test_api.py`

- [ ] **Write the failing tests first**

Create `quant/futures-dashboard/tests/test_api.py`:

```python
import pytest
from unittest.mock import patch, MagicMock
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
import api

def mock_response(data):
    m = MagicMock()
    m.json.return_value = data
    m.raise_for_status.return_value = None
    return m

# --- get_symbols ---
def test_get_symbols_returns_usdt_perps():
    fake = {"symbols": [
        {"symbol": "BTCUSDT", "contractType": "PERPETUAL", "quoteAsset": "USDT"},
        {"symbol": "BTCUSDT_240329", "contractType": "DELIVERING", "quoteAsset": "USDT"},
        {"symbol": "BTCBTC", "contractType": "PERPETUAL", "quoteAsset": "BTC"},
    ]}
    with patch("requests.get", return_value=mock_response(fake)):
        result = api.get_symbols()
    assert result == ["BTCUSDT"]

# --- get_oi_realtime ---
def test_get_oi_realtime_returns_qty_and_usd():
    fake_oi = {"symbol": "BTCUSDT", "openInterest": "148920.5", "time": 1743000000000}
    fake_pi = {
        "symbol": "BTCUSDT", "markPrice": "83462.0", "indexPrice": "83438.0",
        "lastFundingRate": "0.00005", "nextFundingTime": 1743013642000,
        "time": 1743000000000
    }
    with patch("requests.get", side_effect=[
        mock_response(fake_oi), mock_response(fake_pi)
    ]):
        result = api.get_realtime_snapshot("BTCUSDT")

    assert result["oi_qty"] == pytest.approx(148920.5)
    assert result["oi_usd"] == pytest.approx(148920.5 * 83462.0)
    assert result["mark_price"] == pytest.approx(83462.0)
    assert result["basis"] == pytest.approx(83462.0 - 83438.0)
    assert result["funding_rate"] == pytest.approx(0.00005)
    assert "funding_countdown_s" in result
    assert result["ts"] == 1743000000000
```

- [ ] **Run to confirm failure**

```bash
cd quant/futures-dashboard
python -m pytest tests/test_api.py -v
```
Expected: `ImportError: No module named 'api'`

- [ ] **Create api.py with the implementation**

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
        except requests.exceptions.RequestException:
            if i == retries - 1:
                raise
            time.sleep(2 ** i)


def get_symbols():
    """Return sorted list of USDT perpetual contract symbols."""
    data = _get("/fapi/v1/exchangeInfo")
    return sorted(
        s["symbol"] for s in data["symbols"]
        if s["contractType"] == "PERPETUAL" and s["quoteAsset"] == "USDT"
    )


def get_realtime_snapshot(symbol):
    """Single call pair → OI + price/mark/index/funding/basis. Called every 3s."""
    oi = _get("/fapi/v1/openInterest", {"symbol": symbol})
    pi = _get("/fapi/v1/premiumIndex", {"symbol": symbol})

    oi_qty = float(oi["openInterest"])
    mark = float(pi["markPrice"])
    index = float(pi["indexPrice"])
    funding = float(pi["lastFundingRate"])
    next_funding_ms = int(pi["nextFundingTime"])
    now_ms = int(time.time() * 1000)

    return {
        "oi_qty": oi_qty,
        "oi_usd": oi_qty * mark,
        "price": mark,          # use mark price as display price
        "mark_price": mark,
        "index_price": index,
        "basis": round(mark - index, 4),
        "funding_rate": funding,
        "funding_countdown_s": max(0, (next_funding_ms - now_ms) // 1000),
        "ts": int(oi["time"]),
    }
```

- [ ] **Run tests — expect PASS**

```bash
python -m pytest tests/test_api.py::test_get_symbols_returns_usdt_perps tests/test_api.py::test_get_oi_realtime_returns_qty_and_usd -v
```

- [ ] **Commit**

```bash
git add quant/futures-dashboard/api.py quant/futures-dashboard/tests/test_api.py
git commit -m "feat(dashboard): api.py — symbols + realtime snapshot"
```

---

## Task 3: api.py — L/S ratios, taker volume, OI history

**Files:**
- Modify: `quant/futures-dashboard/api.py`
- Modify: `quant/futures-dashboard/tests/test_api.py`

- [ ] **Add failing tests**

Append to `tests/test_api.py`:

```python
# --- get_ls_ratios ---
def test_get_ls_ratios_returns_three_values():
    row = [{"longShortRatio": "1.42", "longAccount": "0.59", "shortAccount": "0.41", "timestamp": "1743000000000"}]
    with patch("requests.get", return_value=mock_response(row)):
        result = api.get_ls_top_position("BTCUSDT")
    assert result["ratio"] == pytest.approx(1.42)
    assert result["long_pct"] == pytest.approx(0.59)

def test_get_ls_top_account_returns_ratio():
    row = [{"longShortRatio": "1.18", "longAccount": "0.54", "shortAccount": "0.46", "timestamp": "1743000000000"}]
    with patch("requests.get", return_value=mock_response(row)):
        result = api.get_ls_top_account("BTCUSDT")
    assert result["ratio"] == pytest.approx(1.18)
    assert result["long_pct"] == pytest.approx(0.54)

def test_get_ls_global_returns_ratio():
    row = [{"longShortRatio": "0.97", "longAccount": "0.49", "shortAccount": "0.51", "timestamp": "1743000000000"}]
    with patch("requests.get", return_value=mock_response(row)):
        result = api.get_ls_global("BTCUSDT")
    assert result["ratio"] == pytest.approx(0.97)

def test_get_ls_history_returns_both_series():
    pos_row = [{"longShortRatio": "1.42", "longAccount": "0.59", "shortAccount": "0.41", "timestamp": "1743000000000"}]
    acc_row = [{"longShortRatio": "1.18", "longAccount": "0.54", "shortAccount": "0.46", "timestamp": "1743000000000"}]
    with patch("requests.get", side_effect=[mock_response(pos_row), mock_response(acc_row)]):
        result = api.get_ls_history("BTCUSDT")
    assert "ls_position_hist" in result
    assert "ls_account_hist" in result
    assert result["ls_position_hist"][0]["v"] == pytest.approx(1.42)

# --- get_ticker_24h ---
def test_get_ticker_24h_returns_change_pct():
    fake = {"priceChangePercent": "1.24", "lastPrice": "83450"}
    with patch("requests.get", return_value=mock_response(fake)):
        result = api.get_ticker_24h("BTCUSDT")
    assert result == pytest.approx(1.24)

# --- get_taker_buy_ratio ---
def test_get_taker_buy_ratio():
    kline = [
        [1743000000000, "83000", "84000", "82000", "83450",
         "1200", 1743059999999, "99840000",
         500, "744", "61951200", "0"]   # takerBuyBase=744, totalBase=1200 → ratio=0.62
    ]
    with patch("requests.get", return_value=mock_response(kline)):
        result = api.get_taker_buy_ratio("BTCUSDT")
    assert result == pytest.approx(744 / 1200, rel=1e-3)

# --- get_oi_history ---
def test_get_oi_history_shape():
    rows = [
        {"symbol": "BTCUSDT", "sumOpenInterest": "148000", "sumOpenInterestValue": "12300000000", "timestamp": "1743000000000"},
        {"symbol": "BTCUSDT", "sumOpenInterest": "149000", "sumOpenInterestValue": "12400000000", "timestamp": "1743018000000"},
    ]
    with patch("requests.get", return_value=mock_response(rows)):
        result = api.get_oi_history("BTCUSDT", period="5m", limit=2)
    assert len(result) == 2
    assert result[0] == {"t": 1743000000000, "qty": 148000.0, "usd": 12300000000.0}
```

- [ ] **Run to confirm failures**

```bash
python -m pytest tests/test_api.py -k "ls_ratios or ls_account or ls_global or ls_history or ticker_24h or taker or oi_history" -v
```
Expected: 7× `AttributeError: module 'api' has no attribute ...`

- [ ] **Add implementations to api.py**

Append to `quant/futures-dashboard/api.py`:

```python
def _get_data(path, params=None, retries=3):
    """futures/data subdomain helper."""
    for i in range(retries):
        try:
            r = requests.get("https://fapi.binance.com" + path, params=params, timeout=10)
            r.raise_for_status()
            return r.json()
        except requests.exceptions.RequestException:
            if i == retries - 1:
                raise
            time.sleep(2 ** i)


def get_ls_top_position(symbol, period="5m", limit=1):
    """大户持仓多空比 — returns latest entry {ratio, long_pct, short_pct, hist}."""
    rows = _get_data("/futures/data/topLongShortPositionRatio",
                     {"symbol": symbol, "period": period, "limit": limit})
    latest = rows[-1]
    return {
        "ratio": float(latest["longShortRatio"]),
        "long_pct": float(latest["longAccount"]),
        "short_pct": float(latest["shortAccount"]),
    }


def get_ls_top_account(symbol, period="5m", limit=1):
    """大户账户多空比."""
    rows = _get_data("/futures/data/topLongShortAccountRatio",
                     {"symbol": symbol, "period": period, "limit": limit})
    latest = rows[-1]
    return {
        "ratio": float(latest["longShortRatio"]),
        "long_pct": float(latest["longAccount"]),
        "short_pct": float(latest["shortAccount"]),
    }


def get_ls_global(symbol, period="5m", limit=1):
    """全市场多空账户数比."""
    rows = _get_data("/futures/data/globalLongShortAccountRatio",
                     {"symbol": symbol, "period": period, "limit": limit})
    latest = rows[-1]
    return {
        "ratio": float(latest["longShortRatio"]),
        "long_pct": float(latest["longAccount"]),
        "short_pct": float(latest["shortAccount"]),
    }


def get_ticker_24h(symbol):
    """24h 涨跌幅 (%) — used for top-bar price change display."""
    data = _get("/fapi/v1/ticker/24hr", {"symbol": symbol})
    return float(data["priceChangePercent"])


def get_taker_buy_ratio(symbol):
    """主动买卖量比 — last completed 1m kline."""
    klines = _get("/fapi/v1/klines",
                  {"symbol": symbol, "interval": "1m", "limit": 2})
    k = klines[-2]   # -1 is still forming, use the last completed candle
    total = float(k[5])
    taker_buy = float(k[9])
    if total == 0:
        return 0.5
    return round(taker_buy / total, 4)


def get_oi_history(symbol, period="5m", limit=60):
    """OI 历史，用于图表初始化."""
    rows = _get_data("/futures/data/openInterestHist",
                     {"symbol": symbol, "period": period, "limit": limit})
    return [
        {"t": int(r["timestamp"]), "qty": float(r["sumOpenInterest"]),
         "usd": float(r["sumOpenInterestValue"])}
        for r in rows
    ]


def get_ls_history(symbol, period="5m", limit=24):
    """返回大户持仓比 + 大户账户比历史列表，用于子卡片 sparkbar."""
    pos_rows = _get_data("/futures/data/topLongShortPositionRatio",
                         {"symbol": symbol, "period": period, "limit": limit})
    acc_rows = _get_data("/futures/data/topLongShortAccountRatio",
                         {"symbol": symbol, "period": period, "limit": limit})
    return {
        "ls_position_hist": [{"t": int(r["timestamp"]), "v": float(r["longShortRatio"])} for r in pos_rows],
        "ls_account_hist":  [{"t": int(r["timestamp"]), "v": float(r["longShortRatio"])} for r in acc_rows],
    }
```

- [ ] **Run tests — expect PASS**

```bash
python -m pytest tests/test_api.py -v
```
Expected: all green

- [ ] **Commit**

```bash
git add quant/futures-dashboard/api.py quant/futures-dashboard/tests/test_api.py
git commit -m "feat(dashboard): api.py — L/S ratios, taker volume, OI history, 24h change"
```

---

## Task 4: server.py — /api/symbols endpoint

**Files:**
- Create: `quant/futures-dashboard/server.py`
- Create: `quant/futures-dashboard/tests/test_server.py`

- [ ] **Write failing test**

Create `quant/futures-dashboard/tests/test_server.py`:

```python
import pytest
from unittest.mock import patch
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

@pytest.fixture
def client():
    with patch("api.get_symbols", return_value=["BTCUSDT", "ETHUSDT", "SOLUSDT"]):
        import server
        server.app.config["TESTING"] = True
        with server.app.test_client() as c:
            yield c

def test_symbols_returns_list(client):
    r = client.get("/api/symbols")
    assert r.status_code == 200
    data = r.get_json()
    assert "BTCUSDT" in data

def test_symbols_filters_by_query(client):
    r = client.get("/api/symbols?q=ETH")
    data = r.get_json()
    assert data == ["ETHUSDT"]

def test_symbols_query_case_insensitive(client):
    r = client.get("/api/symbols?q=eth")
    data = r.get_json()
    assert "ETHUSDT" in data
```

- [ ] **Run — expect failure**

```bash
python -m pytest tests/test_server.py -v
```
Expected: `ModuleNotFoundError: No module named 'server'`

- [ ] **Create server.py with /api/symbols**

```python
# server.py
import json
import time
import threading
from flask import Flask, Response, jsonify, request
import api

app = Flask(__name__, static_folder=".", static_url_path="")

# ── Symbol cache ──────────────────────────────────────────────
_symbols = []          # list of USDT perp symbol strings
_symbols_lock = threading.Lock()

def _load_symbols():
    global _symbols
    try:
        syms = api.get_symbols()
        with _symbols_lock:
            _symbols = syms
    except Exception as e:
        print(f"[warn] failed to load symbols: {e}")

# Load at startup (non-blocking)
threading.Thread(target=_load_symbols, daemon=True).start()


@app.route("/api/symbols")
def symbols():
    q = request.args.get("q", "").upper()
    with _symbols_lock:
        result = [s for s in _symbols if s.startswith(q)] if q else list(_symbols)
    return jsonify(result)


@app.route("/")
def index():
    return app.send_static_file("dashboard.html")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5050, debug=False, threaded=True)
```

- [ ] **Run tests — expect PASS**

```bash
python -m pytest tests/test_server.py::test_symbols_returns_list tests/test_server.py::test_symbols_filters_by_query tests/test_server.py::test_symbols_query_case_insensitive -v
```

- [ ] **Commit**

```bash
git add quant/futures-dashboard/server.py quant/futures-dashboard/tests/test_server.py
git commit -m "feat(dashboard): server.py — /api/symbols endpoint"
```

---

## Task 5: server.py — /api/history endpoint

**Files:**
- Modify: `quant/futures-dashboard/server.py`
- Modify: `quant/futures-dashboard/tests/test_server.py`

- [ ] **Add failing test**

Append to `tests/test_server.py`:

```python
def test_history_returns_oi_and_ls(client):
    oi_hist = [{"t": 1743000000000, "qty": 148000.0, "usd": 12300000000.0}]
    ls_hist = {
        "ls_position_hist": [{"t": 1743000000000, "v": 1.42}],
        "ls_account_hist":  [{"t": 1743000000000, "v": 1.18}],
    }
    with patch("api.get_oi_history", return_value=oi_hist), \
         patch("api.get_ls_history", return_value=ls_hist):
        r = client.get("/api/history/BTCUSDT")
    assert r.status_code == 200
    data = r.get_json()
    assert "oi_hist" in data
    assert "ls_position_hist" in data
    assert "ls_account_hist" in data
    assert data["oi_hist"][0]["qty"] == 148000.0

def test_history_accepts_period_param(client):
    with patch("api.get_oi_history", return_value=[]) as mock_oi, \
         patch("api.get_ls_history", return_value={"ls_position_hist": [], "ls_account_hist": []}):
        client.get("/api/history/BTCUSDT?period=1h")
        mock_oi.assert_called_with("BTCUSDT", period="1h", limit=60)
```

- [ ] **Run — expect failure**

```bash
python -m pytest tests/test_server.py::test_history_returns_oi_and_ls -v
```
Expected: 404

- [ ] **Add /api/history to server.py**

```python
PERIOD_LIMIT_MAP = {"5m": 60, "15m": 60, "1h": 48, "4h": 30}

@app.route("/api/history/<symbol>")
def history(symbol):
    period = request.args.get("period", "5m")
    limit = PERIOD_LIMIT_MAP.get(period, 60)
    try:
        oi = api.get_oi_history(symbol, period=period, limit=limit)
        ls = api.get_ls_history(symbol, period=period, limit=24)
    except Exception as e:
        return jsonify({"error": str(e)}), 502
    return jsonify({"oi_hist": oi, **ls})
```

- [ ] **Run tests — expect PASS**

```bash
python -m pytest tests/test_server.py -v
```

- [ ] **Commit**

```bash
git add quant/futures-dashboard/server.py quant/futures-dashboard/tests/test_server.py
git commit -m "feat(dashboard): server.py — /api/history endpoint"
```

---

## Task 6: server.py — /stream SSE endpoint

**Files:**
- Modify: `quant/futures-dashboard/server.py`
- Modify: `quant/futures-dashboard/tests/test_server.py`

- [ ] **Add failing test**

Append to `tests/test_server.py`:

```python
def _sse_patches(snapshot=None):
    """Helper: return common patch dict for SSE tests."""
    if snapshot is None:
        snapshot = {
            "oi_qty": 148920.5, "oi_usd": 12410000000.0,
            "price": 83462.0, "mark_price": 83462.0, "index_price": 83438.0,
            "basis": 24.0, "funding_rate": 0.00005,
            "funding_countdown_s": 13642, "ts": 1743000000000,
        }
    return {
        "api.get_realtime_snapshot": snapshot,
        "api.get_ls_top_position":   {"ratio": 1.42, "long_pct": 0.59, "short_pct": 0.41},
        "api.get_ls_top_account":    {"ratio": 1.18, "long_pct": 0.54, "short_pct": 0.46},
        "api.get_ls_global":         {"ratio": 0.97, "long_pct": 0.49, "short_pct": 0.51},
        "api.get_taker_buy_ratio":   0.62,
        "api.get_ticker_24h":        1.24,
    }

def test_stream_returns_sse_content_type(client):
    p = _sse_patches()
    with patch("api.get_realtime_snapshot", return_value=p["api.get_realtime_snapshot"]), \
         patch("api.get_ls_top_position",   return_value=p["api.get_ls_top_position"]), \
         patch("api.get_ls_top_account",    return_value=p["api.get_ls_top_account"]), \
         patch("api.get_ls_global",         return_value=p["api.get_ls_global"]), \
         patch("api.get_taker_buy_ratio",   return_value=p["api.get_taker_buy_ratio"]), \
         patch("api.get_ticker_24h",        return_value=p["api.get_ticker_24h"]), \
         patch("time.sleep"):
        r = client.get("/stream/BTCUSDT")
    assert "text/event-stream" in r.content_type

def test_stream_first_event_is_valid_json(client):
    p = _sse_patches()
    with patch("api.get_realtime_snapshot", return_value=p["api.get_realtime_snapshot"]), \
         patch("api.get_ls_top_position",   return_value=p["api.get_ls_top_position"]), \
         patch("api.get_ls_top_account",    return_value=p["api.get_ls_top_account"]), \
         patch("api.get_ls_global",         return_value=p["api.get_ls_global"]), \
         patch("api.get_taker_buy_ratio",   return_value=p["api.get_taker_buy_ratio"]), \
         patch("api.get_ticker_24h",        return_value=p["api.get_ticker_24h"]), \
         patch("time.sleep"):
        r = client.get("/stream/BTCUSDT")
    # Read first event line (guard with iteration limit to prevent hang)
    raw = b""
    for i, chunk in enumerate(r.response):
        raw += chunk
        if b"\n\n" in raw:
            break
        if i > 20:
            break
    line = raw.decode().split("\n")[0]
    assert line.startswith("data: ")
    payload = json.loads(line[6:])
    assert payload["oi_qty"] == 148920.5
    assert "ls_top_position" in payload
    assert "taker_buy_ratio" in payload
    assert "chg_pct" in payload

def test_stream_stale_flag_on_api_error(client):
    """When get_realtime_snapshot raises, SSE event must contain stale=True."""
    p = _sse_patches()
    with patch("api.get_realtime_snapshot", side_effect=Exception("timeout")), \
         patch("api.get_ls_top_position",   return_value=p["api.get_ls_top_position"]), \
         patch("api.get_ls_top_account",    return_value=p["api.get_ls_top_account"]), \
         patch("api.get_ls_global",         return_value=p["api.get_ls_global"]), \
         patch("api.get_taker_buy_ratio",   return_value=p["api.get_taker_buy_ratio"]), \
         patch("api.get_ticker_24h",        return_value=p["api.get_ticker_24h"]), \
         patch("time.sleep"):
        r = client.get("/stream/BTCUSDT")
    raw = b""
    for i, chunk in enumerate(r.response):
        raw += chunk
        if b"\n\n" in raw:
            break
        if i > 20:
            break
    payload = json.loads(raw.decode().split("\n")[0][6:])
    assert payload["stale"] is True

def test_stream_invalid_symbol_returns_error_event(client):
    """Symbols list pre-loaded; unknown symbol must emit error event."""
    import server as srv
    with srv._symbols_lock:
        srv._symbols = ["BTCUSDT", "ETHUSDT"]
    r = client.get("/stream/FAKEUSDT")
    raw = b"".join(r.response)
    payload = json.loads(raw.decode().split("\n")[0][6:])
    assert payload.get("error") == "symbol_not_found"
```

- [ ] **Run — expect failure**

```bash
python -m pytest tests/test_server.py::test_stream_returns_sse_content_type -v
```
Expected: 404

- [ ] **Add /stream to server.py**

```python
def _sse_generator(symbol):
    """Poll loop: yields SSE events. Runs inside a streaming response."""
    # Per-symbol cache for slow-updating fields
    cache = {
        "ls_top_position": {"ratio": None, "long_pct": None, "short_pct": None},
        "ls_top_account":  {"ratio": None, "long_pct": None, "short_pct": None},
        "ls_global":       {"ratio": None, "long_pct": None, "short_pct": None},
        "taker_buy_ratio": None,
        "chg_pct": None,   # 24h price change percent — refreshed every 30s
    }
    last_ls = 0.0
    last_taker = 0.0

    # Validate symbol exists
    with _symbols_lock:
        known = symbol in _symbols
    if not known and _symbols:   # only reject when list is populated
        yield f"data: {json.dumps({'error': 'symbol_not_found'})}\n\n"
        return

    while True:
        now = time.time()
        stale = False

        # --- 3s: OI + price/funding/basis ---
        try:
            snap = api.get_realtime_snapshot(symbol)
        except Exception:
            stale = True
            snap = {}

        # --- 30s: L/S ratios + 24h change ---
        if now - last_ls >= 30:
            try:
                cache["ls_top_position"] = api.get_ls_top_position(symbol)
                cache["ls_top_account"]  = api.get_ls_top_account(symbol)
                cache["ls_global"]       = api.get_ls_global(symbol)
                cache["chg_pct"]         = api.get_ticker_24h(symbol)
                last_ls = now
            except Exception:
                pass

        # --- 60s: taker volume ---
        if now - last_taker >= 60:
            try:
                cache["taker_buy_ratio"] = api.get_taker_buy_ratio(symbol)
                last_taker = now
            except Exception:
                pass

        payload = {**snap, **cache, "stale": stale}
        yield f"data: {json.dumps(payload)}\n\n"
        time.sleep(3)


@app.route("/stream/<symbol>")
def stream(symbol):
    return Response(
        _sse_generator(symbol.upper()),
        content_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )
```

- [ ] **Run tests — expect PASS**

```bash
python -m pytest tests/test_server.py -v
```

- [ ] **Commit**

```bash
git add quant/futures-dashboard/server.py quant/futures-dashboard/tests/test_server.py
git commit -m "feat(dashboard): server.py — SSE /stream endpoint"
```

---

## Task 7: dashboard.html — Layout + search bar

**Files:**
- Create: `quant/futures-dashboard/dashboard.html`

No unit tests for HTML/CSS. Manual verification step at end.

- [ ] **Create dashboard.html with full layout shell**

```html
<!DOCTYPE html>
<html lang="zh">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>合约看板</title>
<script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.3/dist/chart.umd.min.js"></script>
<style>
*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
:root {
  --bg:      #181A20;
  --card:    #1E2026;
  --border:  #2B2F36;
  --text:    #EAECEF;
  --sub:     #848E9C;
  --gain:    #0ECB81;
  --loss:    #F6465D;
  --accent:  #F0B90B;
  --oi-line: #E0E0E0;
}
body { background: var(--bg); color: var(--text); font-family: -apple-system, 'PingFang SC', 'Helvetica Neue', sans-serif; padding: 16px 20px; min-height: 100vh; }

/* ── Top bar ─────────────────────────────────────────────── */
.topbar { display: flex; align-items: center; gap: 14px; margin-bottom: 12px; flex-wrap: wrap; }
#search { background: var(--card); border: 1px solid var(--border); border-radius: 6px; padding: 7px 14px; color: var(--text); font-size: 13px; width: 200px; outline: none; }
#search:focus { border-color: var(--accent); }
.sym-label { font-size: 17px; font-weight: 700; }
.price-label { font-size: 22px; font-weight: 700; color: var(--accent); }
.chg-label { font-size: 12px; }
.status-badge { font-size: 11px; padding: 2px 8px; border-radius: 4px; background: var(--border); color: var(--sub); margin-left: auto; }
.status-badge.live { background: #0ECB8122; color: var(--gain); }
.status-badge.stale { background: #F6465D22; color: var(--loss); }
.status-badge.reconnecting { background: #F0B90B22; color: var(--accent); }

/* ── OI Hero card ────────────────────────────────────────── */
.oi-card { background: var(--card); border: 1px solid var(--border); border-radius: 8px; padding: 14px 16px 12px; margin-bottom: 10px; }
.oi-card-header { display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 10px; }
.oi-title { font-size: 14px; font-weight: 600; margin-bottom: 6px; }
.oi-vals { display: flex; gap: 24px; }
.oi-kv-label { font-size: 11px; color: var(--sub); margin-bottom: 2px; }
.oi-kv-val { font-size: 18px; font-weight: 700; }
.oi-chg { font-size: 11px; margin-top: 2px; }
.chart-legend { display: flex; gap: 16px; margin-top: 8px; }
.leg { display: flex; align-items: center; gap: 6px; font-size: 11px; color: var(--sub); }
.leg-bar { width: 12px; height: 10px; background: var(--accent); border-radius: 2px; }
.leg-dot { width: 10px; height: 2px; background: var(--oi-line); border-radius: 1px; position: relative; }
.leg-dot::after { content: ''; position: absolute; width: 6px; height: 6px; background: var(--oi-line); border-radius: 50%; border: 1.5px solid var(--card); top: -2px; left: 2px; }

/* ── Controls ────────────────────────────────────────────── */
.ctrl-group { display: flex; gap: 5px; align-items: center; flex-wrap: wrap; }
.ctrl-btn { background: var(--border); border: none; color: var(--sub); font-size: 11px; padding: 4px 10px; border-radius: 4px; cursor: pointer; }
.ctrl-btn.active { background: #F0B90B22; color: var(--accent); }
.ctrl-btn:hover { color: var(--text); }

/* ── Sub-cards grid ──────────────────────────────────────── */
.cards-grid { display: grid; grid-template-columns: repeat(6, 1fr); gap: 8px; }
@media (max-width: 1100px) { .cards-grid { grid-template-columns: repeat(3, 1fr); } }
@media (max-width: 700px)  { .cards-grid { grid-template-columns: repeat(2, 1fr); } }
.card { background: var(--card); border: 1px solid var(--border); border-radius: 6px; padding: 11px 12px; }
.card-label { font-size: 10px; color: var(--sub); margin-bottom: 5px; letter-spacing: 0.3px; }
.card-val { font-size: 17px; font-weight: 700; }
.card-sub { font-size: 11px; color: var(--sub); margin-top: 3px; }
.ls-bar-wrap { margin-top: 7px; }
.ls-bar { height: 4px; border-radius: 2px; overflow: hidden; display: flex; }
.ls-long { background: var(--gain); transition: width 0.4s; }
.ls-short { background: var(--loss); transition: width 0.4s; }
.ls-labels { display: flex; justify-content: space-between; margin-top: 3px; font-size: 10px; }
.mini-bars { display: flex; align-items: flex-end; gap: 1.5px; height: 22px; margin-top: 6px; }
.mini-bars span { flex: 1; border-radius: 1px 1px 0 0; background: #0ECB8155; }
.countdown { font-size: 13px; color: var(--accent); font-variant-numeric: tabular-nums; margin-top: 4px; }
</style>
</head>
<body>

<!-- Top bar -->
<div class="topbar">
  <input id="search" type="text" list="sym-list" placeholder="🔍 搜索币对，如 BTCUSDT" autocomplete="off">
  <datalist id="sym-list"></datalist>
  <span class="sym-label" id="sym-label">—</span>
  <span class="price-label" id="price-label">—</span>
  <span class="chg-label" id="chg-label"></span>
  <span class="status-badge" id="status-badge">未连接</span>
</div>

<!-- OI Hero card -->
<div class="oi-card">
  <div class="oi-card-header">
    <div>
      <div class="oi-title">合约持仓量</div>
      <div class="oi-vals">
        <div>
          <div class="oi-kv-label">持仓数量</div>
          <div class="oi-kv-val" id="oi-qty" style="color:var(--accent)">—</div>
          <div class="oi-chg" id="oi-qty-chg"></div>
        </div>
        <div>
          <div class="oi-kv-label">持仓金额</div>
          <div class="oi-kv-val" id="oi-usd" style="color:var(--oi-line)">—</div>
          <div class="oi-chg" id="oi-usd-chg"></div>
        </div>
      </div>
    </div>
    <div>
      <div class="ctrl-group" id="period-btns">
        <button class="ctrl-btn" data-period="5m">5分</button>
        <button class="ctrl-btn active" data-period="15m">15分</button>
        <button class="ctrl-btn" data-period="1h">1小时</button>
        <button class="ctrl-btn" data-period="4h">4小时</button>
        <button class="ctrl-btn active" id="side-btn" data-side="双边">双边</button>
      </div>
    </div>
  </div>
  <div style="position:relative;height:160px">
    <canvas id="oi-chart"></canvas>
  </div>
  <div class="chart-legend">
    <div class="leg"><div class="leg-bar"></div>持仓总数量</div>
    <div class="leg"><div class="leg-dot"></div>持仓总价值 (USDT)</div>
  </div>
</div>

<!-- Sub-cards -->
<div class="cards-grid">
  <!-- 大户持仓多空比 -->
  <div class="card">
    <div class="card-label">大户持仓多空比</div>
    <div class="card-val" id="ls-pos-val">—</div>
    <div class="ls-bar-wrap">
      <div class="ls-bar"><div class="ls-long" id="ls-pos-long" style="width:50%"></div><div class="ls-short" style="flex:1"></div></div>
      <div class="ls-labels"><span class="gain" id="ls-pos-lpct" style="color:var(--gain)">多—</span><span id="ls-pos-spct" style="color:var(--loss)">空—</span></div>
    </div>
    <div class="mini-bars" id="ls-pos-hist"></div>
  </div>
  <!-- 大户账户多空比 -->
  <div class="card">
    <div class="card-label">大户账户多空比</div>
    <div class="card-val" id="ls-acc-val">—</div>
    <div class="ls-bar-wrap">
      <div class="ls-bar"><div class="ls-long" id="ls-acc-long" style="width:50%"></div><div class="ls-short" style="flex:1"></div></div>
      <div class="ls-labels"><span id="ls-acc-lpct" style="color:var(--gain)">多—</span><span id="ls-acc-spct" style="color:var(--loss)">空—</span></div>
    </div>
    <div class="mini-bars" id="ls-acc-hist"></div>
  </div>
  <!-- 多空账户数比 -->
  <div class="card">
    <div class="card-label">多空账户数比</div>
    <div class="card-val" id="ls-global-val">—</div>
    <div class="ls-bar-wrap">
      <div class="ls-bar"><div class="ls-long" id="ls-global-long" style="width:50%"></div><div class="ls-short" style="flex:1"></div></div>
      <div class="ls-labels"><span id="ls-global-lpct" style="color:var(--gain)">多—</span><span id="ls-global-spct" style="color:var(--loss)">空—</span></div>
    </div>
  </div>
  <!-- 资金费率 -->
  <div class="card">
    <div class="card-label">资金费率 / 8h</div>
    <div class="card-val" id="funding-val">—</div>
    <div class="countdown" id="funding-countdown">—</div>
    <div class="card-sub" id="funding-sub"></div>
  </div>
  <!-- 基差 -->
  <div class="card">
    <div class="card-label">基差 (合约 − 现货)</div>
    <div class="card-val" id="basis-val">—</div>
    <div class="card-sub" id="basis-sub"></div>
  </div>
  <!-- 主动买卖量 -->
  <div class="card">
    <div class="card-label">主动买卖量</div>
    <div class="card-val" id="taker-val">—</div>
    <div class="ls-bar-wrap">
      <div class="ls-bar"><div class="ls-long" id="taker-long" style="width:50%"></div><div class="ls-short" style="flex:1"></div></div>
      <div class="ls-labels"><span id="taker-buy-pct" style="color:var(--gain)">买—</span><span id="taker-sell-pct" style="color:var(--loss)">卖—</span></div>
    </div>
  </div>
</div>

<script>
// ── Placeholder JS — wired in Task 8 & 9 ──
// Symbols datalist
fetch('/api/symbols').then(r => r.json()).then(syms => {
  const dl = document.getElementById('sym-list');
  syms.forEach(s => { const o = document.createElement('option'); o.value = s; dl.appendChild(o); });
});
</script>
</body>
</html>
```

- [ ] **Manual check: start server and open browser**

```bash
cd quant/futures-dashboard && python server.py &
open http://localhost:5050
```
Expected: page loads, search datalist populated with symbol names (after symbols load ~2s)

- [ ] **Stop server and commit**

```bash
kill %1  # or Ctrl+C
git add quant/futures-dashboard/dashboard.html
git commit -m "feat(dashboard): dashboard.html — layout shell + search"
```

---

## Task 8: dashboard.html — Chart.js OI hero chart

**Files:**
- Modify: `quant/futures-dashboard/dashboard.html` — replace `<script>` block

- [ ] **Replace the `<script>` block with chart initialization code**

Replace everything after `</div><!-- cards-grid -->` with:

```html
<script>
// ════════════════════════════════════════════════════════════
// Config
// ════════════════════════════════════════════════════════════
const CHART_MAX_POINTS = 60;
let currentSymbol = null;
let currentPeriod  = '15m';
let sideMultiplier = 2;   // 双边 default
let evtSource      = null;
let countdownTimer = null;
let countdownSecs  = 0;

// Snapshot of first OI value per session (for % change display)
let baseOiQty = null, baseOiUsd = null;

// ════════════════════════════════════════════════════════════
// Chart setup
// ════════════════════════════════════════════════════════════
const ctx = document.getElementById('oi-chart').getContext('2d');
const oiChart = new Chart(ctx, {
  data: {
    labels: [],
    datasets: [
      {
        type: 'bar',
        label: '持仓数量',
        data: [],
        backgroundColor: 'rgba(240,185,11,0.75)',
        borderColor: 'rgba(240,185,11,0)',
        borderWidth: 0,
        yAxisID: 'yQty',
        order: 2,
      },
      {
        type: 'line',
        label: '持仓金额 USDT',
        data: [],
        borderColor: '#E0E0E0',
        borderWidth: 1.8,
        pointBackgroundColor: '#E0E0E0',
        pointBorderColor: '#1E2026',
        pointBorderWidth: 1.5,
        pointRadius: 3,
        tension: 0,
        yAxisID: 'yUsd',
        order: 1,
      }
    ]
  },
  options: {
    responsive: true,
    maintainAspectRatio: false,
    animation: false,
    interaction: { mode: 'index', intersect: false },
    plugins: {
      legend: { display: false },
      tooltip: {
        backgroundColor: '#2B2F36',
        titleColor: '#848E9C',
        bodyColor: '#EAECEF',
        callbacks: {
          label: ctx => {
            const v = ctx.parsed.y;
            if (ctx.datasetIndex === 0) return ` 数量: ${fmtQty(v / sideMultiplier)} (×${sideMultiplier})`;
            return ` 金额: ${fmtUsd(v / sideMultiplier)}`;
          }
        }
      }
    },
    scales: {
      x: {
        ticks: { color: '#848E9C', font: { size: 10 }, maxRotation: 0, autoSkip: true, maxTicksLimit: 8 },
        grid: { color: '#2B2F36' },
      },
      yQty: {
        position: 'left',
        ticks: { color: '#848E9C', font: { size: 10 }, callback: v => fmtQtyShort(v) },
        grid: { color: '#2B2F36' },
      },
      yUsd: {
        position: 'right',
        ticks: { color: '#848E9C', font: { size: 10 }, callback: v => fmtUsdShort(v) },
        grid: { drawOnChartArea: false },
      }
    }
  }
});

// ════════════════════════════════════════════════════════════
// Formatters
// ════════════════════════════════════════════════════════════
function fmtQty(n)      { return n >= 1e6 ? (n/1e6).toFixed(2)+'M' : n >= 1e3 ? (n/1e3).toFixed(1)+'K' : n.toFixed(2); }
function fmtQtyShort(n) { return n >= 1e6 ? (n/1e6).toFixed(1)+'M' : (n/1e3).toFixed(0)+'K'; }
function fmtUsd(n)      { return n >= 1e9 ? '$'+(n/1e9).toFixed(3)+'B' : '$'+(n/1e6).toFixed(1)+'M'; }
function fmtUsdShort(n) { return n >= 1e9 ? '$'+(n/1e9).toFixed(1)+'B' : '$'+(n/1e6).toFixed(0)+'M'; }
function fmtTs(ts)      { const d = new Date(ts); return `${d.getHours().toString().padStart(2,'0')}:${d.getMinutes().toString().padStart(2,'0')}`; }
function fmtChg(now, base) {
  if (!base || base === 0) return '';
  const pct = ((now - base) / base * 100);
  const color = pct >= 0 ? 'var(--gain)' : 'var(--loss)';
  return `<span style="color:${color}">${pct >= 0 ? '▲' : '▼'} ${Math.abs(pct).toFixed(2)}%</span>`;
}

// ════════════════════════════════════════════════════════════
// Load history → populate chart
// ════════════════════════════════════════════════════════════
function loadHistory(symbol, period) {
  fetch(`/api/history/${symbol}?period=${period}`)
    .then(r => r.json())
    .then(data => {
      const labels = data.oi_hist.map(p => fmtTs(p.t));
      const qtys   = data.oi_hist.map(p => p.qty * sideMultiplier);
      const usds   = data.oi_hist.map(p => p.usd * sideMultiplier);

      oiChart.data.labels          = labels;
      oiChart.data.datasets[0].data = qtys;
      oiChart.data.datasets[1].data = usds;
      oiChart.update();

      // Populate L/S sparkbars from history
      renderSparkbar('ls-pos-hist', data.ls_position_hist, '--gain');
      renderSparkbar('ls-acc-hist', data.ls_account_hist,  '--gain');
    })
    .catch(e => console.error('history load failed:', e));
}

function renderSparkbar(elId, hist, colorVar) {
  const el = document.getElementById(elId);
  if (!el || !hist || !hist.length) return;
  const vals = hist.map(p => p.v);
  const min = Math.min(...vals), max = Math.max(...vals);
  const range = max - min || 1;
  el.innerHTML = vals.map(v => {
    const h = Math.round(((v - min) / range) * 100);
    return `<span style="height:${Math.max(h,8)}%;background:var(${colorVar},#0ECB8155)"></span>`;
  }).join('');
}

// ════════════════════════════════════════════════════════════
// Period & side controls
// ════════════════════════════════════════════════════════════
document.getElementById('period-btns').addEventListener('click', e => {
  const btn = e.target.closest('[data-period]');
  const sideBtn = e.target.closest('[data-side]');

  if (btn) {
    document.querySelectorAll('[data-period]').forEach(b => b.classList.remove('active'));
    btn.classList.add('active');
    currentPeriod = btn.dataset.period;
    if (currentSymbol) loadHistory(currentSymbol, currentPeriod);
  }
  if (sideBtn) {
    sideMultiplier = sideMultiplier === 2 ? 1 : 2;
    sideBtn.textContent = sideMultiplier === 2 ? '双边' : '单边';
    // Re-scale chart data in place
    const factor = sideMultiplier === 2 ? 2 : 0.5;
    oiChart.data.datasets[0].data = oiChart.data.datasets[0].data.map(v => v * factor);
    oiChart.data.datasets[1].data = oiChart.data.datasets[1].data.map(v => v * factor);
    oiChart.update();
  }
});

// ════════════════════════════════════════════════════════════
// Symbols datalist
// ════════════════════════════════════════════════════════════
fetch('/api/symbols').then(r => r.json()).then(syms => {
  const dl = document.getElementById('sym-list');
  syms.forEach(s => { const o = document.createElement('option'); o.value = s; dl.appendChild(o); });
});

document.getElementById('search').addEventListener('change', e => {
  const sym = e.target.value.trim().toUpperCase();
  if (sym) connectSymbol(sym);
});
</script>
```

- [ ] **Smoke test — verify chart renders with no errors**

```bash
cd quant/futures-dashboard && python server.py &
open http://localhost:5050
```
Type BTCUSDT in search → page shouldn't throw JS errors (check DevTools console). Chart area should be visible.

- [ ] **Stop server and commit**

```bash
kill %1
git add quant/futures-dashboard/dashboard.html
git commit -m "feat(dashboard): OI Chart.js combo chart with dual Y-axis"
```

---

## Task 9: dashboard.html — SSE wiring + sub-cards live updates

**Files:**
- Modify: `quant/futures-dashboard/dashboard.html` — add to `<script>` block

- [ ] **Append SSE + DOM update code to the script block (before closing `</script>`)**

```javascript
// ════════════════════════════════════════════════════════════
// SSE connection
// ════════════════════════════════════════════════════════════
function connectSymbol(symbol) {
  if (evtSource) evtSource.close();
  if (countdownTimer) clearInterval(countdownTimer);
  currentSymbol = symbol;
  baseOiQty = null; baseOiUsd = null;

  document.getElementById('sym-label').textContent = symbol;
  setStatus('reconnecting', '连接中...');

  // Load history for chart
  loadHistory(symbol, currentPeriod);

  // Open SSE stream
  evtSource = new EventSource(`/stream/${symbol}`);

  evtSource.onopen = () => setStatus('live', '实时');

  evtSource.onmessage = e => {
    const d = JSON.parse(e.data);
    if (d.error) { setStatus('stale', d.error); return; }
    if (d.stale)  setStatus('stale', '数据延迟');
    else          setStatus('live', '实时');
    updateAll(d);
  };

  evtSource.onerror = () => {
    setStatus('reconnecting', '重连中...');
    evtSource.close();
    setTimeout(() => connectSymbol(symbol), 3000);
  };
}

function setStatus(cls, text) {
  const el = document.getElementById('status-badge');
  el.className = 'status-badge ' + cls;
  el.textContent = text;
}

// ════════════════════════════════════════════════════════════
// DOM update — called on every SSE event
// ════════════════════════════════════════════════════════════
function updateAll(d) {
  const m = sideMultiplier;

  // ── Top bar ──
  const price = d.price || d.mark_price;
  document.getElementById('price-label').textContent = price ? '$' + price.toLocaleString(undefined, {minimumFractionDigits: 2, maximumFractionDigits: 2}) : '—';
  if (d.chg_pct != null) {
    const chgEl = document.getElementById('chg-label');
    const color = d.chg_pct >= 0 ? 'var(--gain)' : 'var(--loss)';
    chgEl.innerHTML = `<span style="color:${color}">${d.chg_pct >= 0 ? '▲' : '▼'} ${Math.abs(d.chg_pct).toFixed(2)}%</span>`;
  }

  // ── OI headline values ──
  if (d.oi_qty != null) {
    if (baseOiQty === null) baseOiQty = d.oi_qty;
    if (baseOiUsd === null) baseOiUsd = d.oi_usd;
    document.getElementById('oi-qty').textContent = fmtQty(d.oi_qty * m);
    document.getElementById('oi-usd').textContent = fmtUsd(d.oi_usd * m);
    document.getElementById('oi-qty-chg').innerHTML = fmtChg(d.oi_qty, baseOiQty);
    document.getElementById('oi-usd-chg').innerHTML = fmtChg(d.oi_usd, baseOiUsd);

    // Append to rolling chart (push + shift)
    const labels = oiChart.data.labels;
    const ds0 = oiChart.data.datasets[0].data;
    const ds1 = oiChart.data.datasets[1].data;
    labels.push(fmtTs(d.ts));
    ds0.push(d.oi_qty * m);
    ds1.push(d.oi_usd * m);
    if (labels.length > CHART_MAX_POINTS) { labels.shift(); ds0.shift(); ds1.shift(); }
    oiChart.update('none');   // 'none' = no animation for smooth real-time feel
  }

  // ── L/S sub-cards helper ──
  function updateLsCard(prefix, data) {
    if (!data || data.ratio == null) return;
    const longPct  = data.long_pct  * 100;
    const shortPct = data.short_pct * 100;
    document.getElementById(`${prefix}-val`).textContent  = data.ratio.toFixed(2);
    document.getElementById(`${prefix}-long`).style.width = longPct.toFixed(1) + '%';
    document.getElementById(`${prefix}-lpct`).textContent = `多 ${longPct.toFixed(1)}%`;
    document.getElementById(`${prefix}-spct`).textContent = `空 ${shortPct.toFixed(1)}%`;
    const valEl = document.getElementById(`${prefix}-val`);
    valEl.style.color = data.ratio >= 1 ? 'var(--gain)' : 'var(--loss)';
  }

  if (d.ls_top_position) updateLsCard('ls-pos',    d.ls_top_position);
  if (d.ls_top_account)  updateLsCard('ls-acc',    d.ls_top_account);
  if (d.ls_global)       updateLsCard('ls-global', d.ls_global);

  // ── Funding rate ──
  if (d.funding_rate != null) {
    const fr = d.funding_rate * 100;
    const frEl = document.getElementById('funding-val');
    frEl.textContent = fr.toFixed(4) + '%';
    frEl.style.color = fr >= 0 ? 'var(--gain)' : 'var(--loss)';
    countdownSecs = d.funding_countdown_s || 0;
    if (countdownTimer) clearInterval(countdownTimer);
    countdownTimer = setInterval(() => {
      if (countdownSecs <= 0) { clearInterval(countdownTimer); return; }
      countdownSecs--;
      const h = Math.floor(countdownSecs / 3600).toString().padStart(2,'0');
      const min = Math.floor((countdownSecs % 3600) / 60).toString().padStart(2,'0');
      const s = (countdownSecs % 60).toString().padStart(2,'0');
      document.getElementById('funding-countdown').textContent = `⏱ ${h}:${min}:${s}`;
    }, 1000);
  }

  // ── Basis ──
  if (d.basis != null) {
    const bEl = document.getElementById('basis-val');
    bEl.textContent = (d.basis >= 0 ? '+' : '') + d.basis.toFixed(2);
    bEl.style.color = d.basis >= 0 ? 'var(--gain)' : 'var(--loss)';
    document.getElementById('basis-sub').textContent =
      d.basis >= 0 ? '合约溢价现货' : '合约折价现货';
  }

  // ── Taker buy/sell ──
  if (d.taker_buy_ratio != null) {
    const buyPct  = d.taker_buy_ratio * 100;
    const sellPct = 100 - buyPct;
    const tEl = document.getElementById('taker-val');
    tEl.textContent = buyPct.toFixed(1) + '% 买入';
    tEl.style.color = buyPct >= 50 ? 'var(--gain)' : 'var(--loss)';
    document.getElementById('taker-long').style.width = buyPct.toFixed(1) + '%';
    document.getElementById('taker-buy-pct').textContent  = `买 ${buyPct.toFixed(1)}%`;
    document.getElementById('taker-sell-pct').textContent = `卖 ${sellPct.toFixed(1)}%`;
  }
}
```

- [ ] **End-to-end smoke test**

```bash
cd quant/futures-dashboard && python server.py &
open http://localhost:5050
```

Verify:
1. Type BTCUSDT → symbol label updates, OI chart populates with history bars
2. OI headline values appear (qty + USD)
3. All 6 sub-cards show values within 10s
4. Funding countdown ticks down every second
5. Status badge shows "实时"
6. Click 单边 → OI values halve; click 双边 → values double back

- [ ] **Stop server and commit**

```bash
kill %1
git add quant/futures-dashboard/dashboard.html
git commit -m "feat(dashboard): SSE wiring + all sub-cards live updates"
```

---

## Task 10: Final wiring + run.sh smoke test

**Files:**
- Finalize: `quant/futures-dashboard/run.sh`

- [ ] **Run all tests one final time**

```bash
cd quant/futures-dashboard
python -m pytest tests/ -v
```
Expected: all green

- [ ] **Full end-to-end test checklist**

Start server:
```bash
./run.sh
```

Open `http://localhost:5050` and verify each item:

- [ ] Symbol search autocomplete works (type "BTC" → suggestions appear)
- [ ] Selecting BTCUSDT loads OI chart with ~60 historical bars
- [ ] OI bar chart (yellow) and line chart (white dots) both visible
- [ ] Left Y-axis shows OI quantity, right Y-axis shows USD value
- [ ] 5分/15分/1小时/4小时 buttons reload chart with different granularity
- [ ] 双边 default — values are 2× API values; click 单边 → halved
- [ ] All 6 sub-cards update (may take up to 60s for taker ratio)
- [ ] Funding countdown ticks every second
- [ ] Status badge shows "实时"
- [ ] Try an invalid symbol (e.g. "XXXUSDT") → error shown

- [ ] **Final commit**

```bash
git add quant/futures-dashboard/
git commit -m "feat(dashboard): futures dashboard v1 complete"
```
