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
