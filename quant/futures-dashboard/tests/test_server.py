import pytest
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
