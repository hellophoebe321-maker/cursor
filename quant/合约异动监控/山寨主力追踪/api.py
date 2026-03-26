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
        except requests.exceptions.RequestException as e:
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
