"""Binance REST 价格封装（无需 API Key）"""

import requests
from config import BINANCE_BASE, BINANCE_FUTURES_BASE

SESSION = requests.Session()
SESSION.headers["User-Agent"] = "price-monitor/1.0"


def get_price(symbol: str) -> float | None:
    """获取单个合约/现货当前价格，失败返回 None"""
    symbol = symbol.upper()
    # 优先尝试合约，回退现货
    for endpoint in [
        f"{BINANCE_FUTURES_BASE}/fapi/v1/ticker/price?symbol={symbol}",  # 合约
        f"{BINANCE_BASE}/api/v3/ticker/price?symbol={symbol}",           # 现货
    ]:
        try:
            r = SESSION.get(endpoint, timeout=8)
            if r.status_code == 200:
                return float(r.json()["price"])
        except Exception:
            continue
    return None


def get_prices(symbols: list[str]) -> dict[str, float]:
    """批量获取价格，返回 {symbol: price}（获取失败的不含在结果中）"""
    result = {}
    for sym in symbols:
        price = get_price(sym)
        if price is not None:
            result[sym.upper()] = price
    return result


def get_all_futures_prices() -> dict[str, float]:
    """一次拉取全市场 U 本位合约价格，返回 {symbol: price}"""
    url = f"{BINANCE_FUTURES_BASE}/fapi/v1/ticker/price"
    try:
        r = SESSION.get(url, timeout=10)
        r.raise_for_status()
        return {item["symbol"]: float(item["price"]) for item in r.json()}
    except Exception as e:
        print(f"[api] get_all_futures_prices 失败: {e}")
        return {}


def get_klines(symbol: str, interval: str = "1m", limit: int = 120) -> list[tuple[float, float]]:
    """拉取合约 K 线，返回 [(timestamp_sec, close_price), ...]"""
    url = f"{BINANCE_FUTURES_BASE}/fapi/v1/klines"
    try:
        r = SESSION.get(url, params={"symbol": symbol, "interval": interval, "limit": limit}, timeout=10)
        r.raise_for_status()
        return [(item[0] / 1000, float(item[4])) for item in r.json()]  # openTime/1000, close
    except Exception as e:
        print(f"[api] get_klines {symbol} 失败: {e}")
        return []


def get_all_futures_24hr() -> dict[str, dict]:
    """一次拉取全市场 U 本位合约 24hr 统计，返回 {symbol: {open, high, low, last}}

    NOTE: rebound.py v2 起不再调用此函数。确认无其他调用后可删除。
    """
    url = f"{BINANCE_FUTURES_BASE}/fapi/v1/ticker/24hr"
    try:
        r = SESSION.get(url, timeout=10)
        r.raise_for_status()
        return {
            item["symbol"]: {
                "open":  float(item["openPrice"]),
                "high":  float(item["highPrice"]),
                "low":   float(item["lowPrice"]),
                "last":  float(item["lastPrice"]),
            }
            for item in r.json()
        }
    except Exception as e:
        print(f"[api] get_all_futures_24hr 失败: {e}")
        return {}
