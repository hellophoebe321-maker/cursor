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
