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
