# tests/test_square.py
import sys, os
sys.path.insert(0, os.path.expanduser("~/Desktop/Cursor"))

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
