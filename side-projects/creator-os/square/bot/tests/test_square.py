# tests/test_square.py
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import json, tempfile, datetime, importlib
from unittest.mock import patch, MagicMock

import square_utils  # ensure imported once before any test runs


def test_is_on_cooldown_false_when_no_entry():
    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
        f.write(b"{}")
        path = f.name
    importlib.reload(square_utils)
    with patch("square_utils.COOLDOWN_FILE", path):
        assert square_utils.is_on_cooldown("BTC") == False


def test_is_on_cooldown_true_when_recent():
    future = (datetime.datetime.now() + datetime.timedelta(hours=2)).isoformat()
    with tempfile.NamedTemporaryFile(mode="w", delete=False, suffix=".json") as f:
        json.dump({"BTC": future}, f)
        path = f.name
    importlib.reload(square_utils)
    with patch("square_utils.COOLDOWN_FILE", path):
        assert square_utils.is_on_cooldown("BTC") == True


def test_daily_count_increments():
    with tempfile.NamedTemporaryFile(suffix=".json", delete=False) as f:
        f.write(b"{}")
        path = f.name
    importlib.reload(square_utils)
    with patch("square_utils.DAILY_COUNT_FILE", path):
        assert square_utils.get_daily_count() == 0
        square_utils.increment_daily_count()
        assert square_utils.get_daily_count() == 1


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
