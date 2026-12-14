import time
import hmac
import hashlib
import math
from typing import Optional
from urllib.parse import urlencode

import requests

from config import API_KEY, API_SECRET, BASE_URL, LEVERAGE, TP_PCT, SL_PCT, DRY_RUN

_session = requests.Session()
_session.headers.update({"X-MBX-APIKEY": API_KEY})

_symbol_info = {}  # type: dict


def _sign(params: dict) -> dict:
    params["timestamp"] = int(time.time() * 1000)
    query = urlencode(params)
    params["signature"] = hmac.new(
        API_SECRET.encode(), query.encode(), hashlib.sha256
    ).hexdigest()
    return params


def _post(path: str, params: dict) -> dict:
    resp = _session.post(BASE_URL + path, params=_sign(params), timeout=10)
    resp.raise_for_status()
    return resp.json()


def _get(path: str, params: dict) -> dict:
    resp = _session.get(BASE_URL + path, params=_sign(params), timeout=10)
    resp.raise_for_status()
    return resp.json()


def _get_public(path, params=None):
    resp = _session.get(BASE_URL + path, params=params, timeout=10)
    resp.raise_for_status()
    return resp.json()


def load_exchange_info():
    """Load symbol precision info. Call once at startup."""
    data = _get_public("/fapi/v1/exchangeInfo")
    for s in data["symbols"]:
        if s["contractType"] == "PERPETUAL" and s["quoteAsset"] == "USDT":
            min_notional = 5.0
            for f in s["filters"]:
                if f["filterType"] == "MIN_NOTIONAL":
                    min_notional = float(f.get("notional", 5))
            _symbol_info[s["symbol"]] = {
                "qty_precision": s["quantityPrecision"],
                "price_precision": s["pricePrecision"],
                "min_notional": min_notional,
            }
    print(f"[trader] loaded {len(_symbol_info)} symbols")


def get_symbol_info(symbol):
    return _symbol_info.get(symbol)


def set_leverage(symbol: str):
    try:
        _post("/fapi/v1/leverage", {"symbol": symbol, "leverage": LEVERAGE})
    except requests.exceptions.HTTPError as e:
        if "No need to change" not in str(e.response.text):
            raise


def calc_quantity(symbol, price, usdt_amount):
    info = _symbol_info.get(symbol)
    if not info:
        return None
    raw_qty = usdt_amount / price
    precision = info["qty_precision"]
    factor = 10 ** precision
    qty = math.floor(raw_qty * factor) / factor
    if qty <= 0:
        return None
    return qty


def get_open_positions():
    data = _get("/fapi/v2/positionRisk", {})
    return [
        p for p in data
        if float(p.get("positionAmt", 0)) != 0
    ]


def open_position(symbol, side, usdt_amount, price):
    qty = calc_quantity(symbol, price, usdt_amount)
    if qty is None:
        print(f"[trader] {symbol}: cannot calc quantity (price={price}, amount={usdt_amount})")
        return None

    if DRY_RUN:
        result = {
            "dry_run": True,
            "symbol": symbol,
            "side": side,
            "quantity": qty,
            "price": price,
        }
        print(f"[DRY RUN] {side} {qty} {symbol} @ {price}")
        return result

    set_leverage(symbol)

    result = _post("/fapi/v1/order", {
        "symbol": symbol,
        "side": side,
        "type": "MARKET",
        "quantity": qty,
    })
    print(f"[trader] opened {side} {qty} {symbol}, orderId={result.get('orderId')}")

    _set_tp_sl(symbol, side, price)
    return result


def _set_tp_sl(symbol: str, side: str, entry_price: float):
    close_side = "SELL" if side == "BUY" else "BUY"

    if side == "BUY":
        tp_price = entry_price * (1 + TP_PCT / 100)
        sl_price = entry_price * (1 - SL_PCT / 100)
    else:
        tp_price = entry_price * (1 - TP_PCT / 100)
        sl_price = entry_price * (1 + SL_PCT / 100)

    info = _symbol_info.get(symbol, {})
    precision = info.get("price_precision", 2)

    try:
        _post("/fapi/v1/order", {
            "symbol": symbol,
            "side": close_side,
            "type": "TAKE_PROFIT_MARKET",
            "stopPrice": f"{tp_price:.{precision}f}",
            "closePosition": "true",
            "workingType": "MARK_PRICE",
        })
        print(f"[trader] TP set @ {tp_price:.{precision}f}")
    except Exception as e:
        print(f"[trader] TP failed: {e}")

    try:
        _post("/fapi/v1/order", {
            "symbol": symbol,
            "side": close_side,
            "type": "STOP_MARKET",
            "stopPrice": f"{sl_price:.{precision}f}",
            "closePosition": "true",
            "workingType": "MARK_PRICE",
        })
        print(f"[trader] SL set @ {sl_price:.{precision}f}")
    except Exception as e:
        print(f"[trader] SL failed: {e}")
