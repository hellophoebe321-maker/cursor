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
    """大户持仓多空比 — returns latest entry {ratio, long_pct, short_pct}."""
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
    k = klines[-2] if len(klines) >= 2 else klines[-1]  # prefer last completed; fall back if only 1 returned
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
