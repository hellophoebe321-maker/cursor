import pytest
import json
from unittest.mock import patch
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

@pytest.fixture
def client():
    with patch("api.get_symbols", return_value=["BTCUSDT", "ETHUSDT", "SOLUSDT"]):
        import server
        server.app.config["TESTING"] = True
        with server.app.test_client() as c:
            yield c

def test_symbols_returns_list(client):
    r = client.get("/api/symbols")
    assert r.status_code == 200
    data = r.get_json()
    assert "BTCUSDT" in data

def test_symbols_filters_by_query(client):
    r = client.get("/api/symbols?q=ETH")
    data = r.get_json()
    assert data == ["ETHUSDT"]

def test_symbols_query_case_insensitive(client):
    r = client.get("/api/symbols?q=eth")
    data = r.get_json()
    assert "ETHUSDT" in data

def test_history_returns_oi_and_ls(client):
    oi_hist = [{"t": 1743000000000, "qty": 148000.0, "usd": 12300000000.0}]
    ls_hist = {
        "ls_position_hist": [{"t": 1743000000000, "v": 1.42}],
        "ls_account_hist":  [{"t": 1743000000000, "v": 1.18}],
    }
    with patch("api.get_oi_history", return_value=oi_hist), \
         patch("api.get_ls_history", return_value=ls_hist):
        r = client.get("/api/history/BTCUSDT")
    assert r.status_code == 200
    data = r.get_json()
    assert "oi_hist" in data
    assert "ls_position_hist" in data
    assert "ls_account_hist" in data
    assert data["oi_hist"][0]["qty"] == 148000.0

def test_history_accepts_period_param(client):
    with patch("api.get_oi_history", return_value=[]) as mock_oi, \
         patch("api.get_ls_history", return_value={"ls_position_hist": [], "ls_account_hist": []}):
        client.get("/api/history/BTCUSDT?period=1h")
        mock_oi.assert_called_with("BTCUSDT", period="1h", limit=48)


def _sse_patches(snapshot=None):
    """Helper: return common patch dict for SSE tests."""
    if snapshot is None:
        snapshot = {
            "oi_qty": 148920.5, "oi_usd": 12410000000.0,
            "price": 83462.0, "mark_price": 83462.0, "index_price": 83438.0,
            "basis": 24.0, "funding_rate": 0.00005,
            "funding_countdown_s": 13642, "ts": 1743000000000,
        }
    return {
        "api.get_realtime_snapshot": snapshot,
        "api.get_ls_top_position":   {"ratio": 1.42, "long_pct": 0.59, "short_pct": 0.41},
        "api.get_ls_top_account":    {"ratio": 1.18, "long_pct": 0.54, "short_pct": 0.46},
        "api.get_ls_global":         {"ratio": 0.97, "long_pct": 0.49, "short_pct": 0.51},
        "api.get_taker_buy_ratio":   0.62,
        "api.get_ticker_24h":        1.24,
    }

def test_stream_returns_sse_content_type(client):
    p = _sse_patches()
    with patch("api.get_realtime_snapshot", return_value=p["api.get_realtime_snapshot"]), \
         patch("api.get_ls_top_position",   return_value=p["api.get_ls_top_position"]), \
         patch("api.get_ls_top_account",    return_value=p["api.get_ls_top_account"]), \
         patch("api.get_ls_global",         return_value=p["api.get_ls_global"]), \
         patch("api.get_taker_buy_ratio",   return_value=p["api.get_taker_buy_ratio"]), \
         patch("api.get_ticker_24h",        return_value=p["api.get_ticker_24h"]), \
         patch("time.sleep"):
        r = client.get("/stream/BTCUSDT")
    assert "text/event-stream" in r.content_type

def test_stream_first_event_is_valid_json(client):
    p = _sse_patches()
    with patch("api.get_realtime_snapshot", return_value=p["api.get_realtime_snapshot"]), \
         patch("api.get_ls_top_position",   return_value=p["api.get_ls_top_position"]), \
         patch("api.get_ls_top_account",    return_value=p["api.get_ls_top_account"]), \
         patch("api.get_ls_global",         return_value=p["api.get_ls_global"]), \
         patch("api.get_taker_buy_ratio",   return_value=p["api.get_taker_buy_ratio"]), \
         patch("api.get_ticker_24h",        return_value=p["api.get_ticker_24h"]), \
         patch("time.sleep"):
        r = client.get("/stream/BTCUSDT")
    # Read first event line (guard with iteration limit to prevent hang)
    raw = b""
    for i, chunk in enumerate(r.response):
        raw += chunk
        if b"\n\n" in raw:
            break
        if i > 20:
            break
    line = raw.decode().split("\n")[0]
    assert line.startswith("data: ")
    payload = json.loads(line[6:])
    assert payload["oi_qty"] == 148920.5
    assert "ls_top_position" in payload
    assert "taker_buy_ratio" in payload
    assert "chg_pct" in payload

def test_stream_stale_flag_on_api_error(client):
    """When get_realtime_snapshot raises, SSE event must contain stale=True."""
    p = _sse_patches()
    with patch("api.get_realtime_snapshot", side_effect=Exception("timeout")), \
         patch("api.get_ls_top_position",   return_value=p["api.get_ls_top_position"]), \
         patch("api.get_ls_top_account",    return_value=p["api.get_ls_top_account"]), \
         patch("api.get_ls_global",         return_value=p["api.get_ls_global"]), \
         patch("api.get_taker_buy_ratio",   return_value=p["api.get_taker_buy_ratio"]), \
         patch("api.get_ticker_24h",        return_value=p["api.get_ticker_24h"]), \
         patch("time.sleep"):
        r = client.get("/stream/BTCUSDT")
    raw = b""
    for i, chunk in enumerate(r.response):
        raw += chunk
        if b"\n\n" in raw:
            break
        if i > 20:
            break
    payload = json.loads(raw.decode().split("\n")[0][6:])
    assert payload["stale"] is True

def test_stream_invalid_symbol_returns_error_event(client):
    """Symbols list pre-loaded; unknown symbol must emit error event."""
    import server as srv
    with srv._symbols_lock:
        srv._symbols = ["BTCUSDT", "ETHUSDT"]
    r = client.get("/stream/FAKEUSDT")
    raw = b"".join(r.response)
    payload = json.loads(raw.decode().split("\n")[0][6:])
    assert payload.get("error") == "symbol_not_found"
