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
