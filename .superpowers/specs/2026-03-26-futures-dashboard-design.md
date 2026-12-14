# Futures Dashboard — Design Spec
**Date:** 2026-03-26
**Status:** Approved

---

## Overview

A local web app for real-time monitoring of Binance USDT perpetual futures contract metrics for a single selected trading pair. Built as a new standalone module `quant/futures-dashboard/`, reusing the Binance API wrapper from `quant/合约异动监控/api.py`.

Primary user flow: open browser → type/search a symbol → all metrics update in near real-time on one screen.

---

## Architecture

### Directory Structure

```
quant/futures-dashboard/
├── server.py          # Flask app: API endpoints + SSE stream
├── api.py             # Binance data fetching (extend from 合约异动监控/api.py)
├── dashboard.html     # Single-page frontend
├── requirements.txt   # flask, requests
└── run.sh             # shortcut: python server.py
```

### Tech Stack

- **Backend:** Python + Flask
- **Frontend:** Single HTML file — vanilla JS + Chart.js (bar/line combo chart)
- **Data transport:** SSE (Server-Sent Events) via `EventSource`
- **Port:** `localhost:5050`

---

## Data Layer

### Refresh Strategy

| Metric | Binance Endpoint | Poll Interval | Notes |
|--------|-----------------|---------------|-------|
| OI quantity + OI USD | `GET /fapi/v1/openInterest` | **3s** | Real-time endpoint; core of near-second updates |
| Price / Mark / Index / Funding rate / Basis | `GET /fapi/v1/premiumIndex` | **3s** | Single request covers all five values |
| Top trader long/short position ratio | `GET /futures/data/topLongShortPositionRatio` | **30s** | Binance updates at 5m granularity |
| Top trader long/short account ratio | `GET /futures/data/topLongShortAccountRatio` | **30s** | Same |
| Global long/short account ratio | `GET /futures/data/globalLongShortAccountRatio` | **30s** | Same |
| Taker buy/sell volume ratio | `GET /fapi/v1/klines?interval=1m` | **60s** | Derived from `takerBuyBaseAssetVolume` field |

**OI chart initialization:** On symbol select, fetch `GET /futures/data/openInterestHist?period=5m&limit=60` to pre-populate the 60-bar history. Subsequent 3s polls append new points to the rolling buffer (max 60 points).

**单边/双边 toggle:** Client-side display multiplier only, no extra API call.
- 双边 (default): multiply API value × 2 — represents total market notional exposure
- 单边: display raw API value (one side only)
- Decision rationale: 双边 better represents the full market size

### SSE Payload (every 3s)

```json
{
  "oi_qty": 148920.5,
  "oi_usd": 12410000000,
  "price": 83450.0,
  "mark_price": 83462.0,
  "index_price": 83438.0,
  "basis": 12.4,
  "funding_rate": 0.00005,
  "funding_countdown_s": 13642,
  "ls_top_position": 1.42,
  "ls_top_account": 1.18,
  "ls_global": 0.97,
  "taker_buy_ratio": 0.62,
  "ts": 1743000000000
}
```

Fields that only update on their slower schedule (`ls_*`, `taker_buy_ratio`) are cached server-side and included in every SSE message at their last-known value.

---

## Backend Endpoints

```
GET /api/symbols?q=<query>     Search USDT perp symbols (case-insensitive prefix match)
GET /api/history/<symbol>      Initial data load: OI hist (60×5m bars) + L/S ratio hist
GET /stream/<symbol>           SSE stream, Content-Type: text/event-stream
```

`/api/symbols` returns the full symbol list (fetched once at server start from `/fapi/v1/exchangeInfo`, cached in memory).

`/api/history` returns:
- OI history: `openInterestHist?period=5m&limit=60` (60 bars, ~5h window)
- L/S ratio history: `topLongShortPositionRatio?period=5m&limit=24` + `topLongShortAccountRatio?period=5m&limit=24` (24 bars, ~2h window; used to populate sparkbars in sub-cards)

```json
{
  "oi_hist": [{"t": 1743000000000, "qty": 148000, "usd": 12300000000}, ...],
  "ls_position_hist": [{"t": ..., "v": 1.38}, ...],
  "ls_account_hist":  [{"t": ..., "v": 1.15}, ...]
}
```

---

## Frontend

### Layout

```
┌──────────────────────────────────────────────────────────────┐
│  [Search: BTCUSDT]   BTC/USDT Perp   $83,450   ▲+1.24%      │
├──────────────────────────────────────────────────────────────┤
│                                                              │
│  合约持仓量  [5分][15分][1h▼][4h]  [单边▼]                   │
│  148,920 BTC  /  $12.41B   ▲+2.1%                           │
│                                                              │
│  ████ bar chart (qty, left Y) + ●—●—● line (USD, right Y)   │
│                                                              │
├──────────┬──────────┬──────────┬──────────┬─────────┬───────┤
│大户持仓  │大户账户  │多空账户  │资金费率  │  基差   │主动买 │
│多空比    │多空比    │数比      │          │         │卖量   │
│  1.42    │  1.18    │  0.97    │ 0.0050%  │ +$12.4  │买 62% │
│▓▓▓▓▓░░░░ │▓▓▓▓░░░░░ │▓▓▓▓░░░░░ │⏱03:47:22 │ mini▓  │▓▓░░░░ │
└──────────┴──────────┴──────────┴──────────┴─────────┴───────┘
```

- **OI hero card:** Chart.js combo chart — bar series (qty, yellow `#F0B90B`) + line series with dots (USD value, white `#E0E0E0`), dual Y-axis, rolling 60 points
- **Time granularity selector:** 5m / 15m / 1h / 4h — switching reloads `/api/history` with new period; period also controls the x-axis of the OI chart
- **单边/双边 toggle:** display multiplier only (see Data Layer section)
- **6 sub-cards** (3×2 grid): L/S position ratio, L/S account ratio, global L/S ratio, funding rate, basis, taker buy/sell ratio
- Each sub-card shows: current value + color-coded L/S progress bar + mini sparkbar (where applicable)
- **主动买卖量 card:** shows `taker_buy_ratio` as a long/short bar (buy% vs sell%), updated every 60s
- **Search:** `<datalist>` populated from `/api/symbols`; selecting a symbol reconnects the SSE stream

### Color Tokens (Binance Design System)

```
Background:  #181A20
Card bg:     #1E2026
Border:      #2B2F36
Text:        #EAECEF
Secondary:   #848E9C
Gain:        #0ECB81
Loss:        #F6465D
Accent/CTA:  #F0B90B
OI line:     #E0E0E0
```

### Real-time Update Behavior

- SSE `onmessage` → parse JSON → update DOM values + push to Chart.js dataset
- Chart.js dataset capped at 60 points; oldest point shifted out on each 3s tick
- Funding countdown: derived client-side from `funding_countdown_s`, ticks every second via `setInterval`
- On SSE error/disconnect: display "重连中..." badge, auto-reconnect after 3s

---

## Error Handling

- Invalid symbol → `/stream/<symbol>` returns SSE event `{"error": "symbol_not_found"}`; frontend shows inline error
- Binance API timeout → server retries up to 3× with exponential backoff (already in `合约异动监控/api.py`); if all fail, SSE sends last cached data with `stale: true`
- Rate limit: all 3s polls share one `requests.Session`; no auth required for public endpoints

---

## Future Extensions (Phase 2)

- Add OKX + Bybit OI data overlay (endpoints documented in `/Desktop/crypto/get_btc_oi.py`)
- Multi-symbol watchlist mode (Layout B variant)
- Alert integration with existing `quant/合约异动监控/notifier.py`
