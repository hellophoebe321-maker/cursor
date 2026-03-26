import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from scanner import compute_oi_growth, load_watchlist, save_watchlist
import json, tempfile

def test_compute_oi_growth_positive():
    oi_history = [
        {"sumOpenInterest": "1000000"},
        {"sumOpenInterest": "1050000"},  # +5%
    ]
    growth = compute_oi_growth(oi_history)
    assert abs(growth - 5.0) < 0.01

def test_compute_oi_growth_insufficient_data():
    assert compute_oi_growth([]) == 0.0
    assert compute_oi_growth([{"sumOpenInterest": "1000000"}]) == 0.0

def test_watchlist_roundtrip(tmp_path):
    path = str(tmp_path / "watchlist.json")
    wl = [{"symbol": "SIRENUSDT", "added_ts": "2026-01-01T00:00:00+00:00"}]
    save_watchlist(wl, path)
    loaded = load_watchlist(path)
    assert loaded[0]["symbol"] == "SIRENUSDT"
