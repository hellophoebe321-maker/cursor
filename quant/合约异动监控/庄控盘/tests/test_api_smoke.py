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
    assert "markPrice" in data
    assert float(data["lastFundingRate"]) == float(data["lastFundingRate"])  # parseable as float

def test_get_oi_history_btc():
    data = api.get_oi_history("BTCUSDT", period="1h", limit=5)
    assert len(data) == 5
    assert "sumOpenInterest" in data[0]

def test_get_klines_btc():
    data = api.get_klines("BTCUSDT", interval="1h", limit=3)
    assert isinstance(data, list)
    assert len(data) == 3
    assert isinstance(data[0], list)  # klines are list of lists, not dicts
    assert len(data[0]) >= 6  # at least: open_time, open, high, low, close, volume
