# tests/test_signals.py
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))
from signals import check_scan_filter, check_long_entry, check_short_entry, format_alert

MOCK_PARAMS = {
    "scan": {
        "volume_24h_min_usdt": 5_000_000,
        "volume_24h_max_usdt": 500_000_000,
        "price_change_24h_min_pct": 5.0,
        "price_change_24h_max_pct": 50.0,
        "oi_growth_1h_pct": 3.0,
    },
    "long_entry": {
        "oi_growth_2h_pct": 6.0,
        "oi_ahead_ratio": 1.2,
        "funding_rate_max": 0.0003,
        "volume_vs_avg_ratio": 1.3,
    },
    "short_entry": {
        "funding_extreme_negative": -0.0005,
        "funding_recovery_delta": 0.00005,
        "oi_big_change_pct": 5.0,
        "price_rise_from_launch_pct": 80.0,
    }
}

def test_scan_filter_pass():
    ticker = {
        "symbol": "SIRENUSDT",
        "quoteVolume": "50000000",     # $50M
        "priceChangePercent": "12.5",
    }
    oi_growth_1h = 4.0  # > 3%
    assert check_scan_filter(ticker, oi_growth_1h, MOCK_PARAMS) is True

def test_scan_filter_fail_volume_too_small():
    ticker = {
        "symbol": "TINYUSDT",
        "quoteVolume": "1000000",   # $1M, too small
        "priceChangePercent": "12.5",
    }
    assert check_scan_filter(ticker, 4.0, MOCK_PARAMS) is False

def test_scan_filter_fail_price_change_too_low():
    ticker = {
        "symbol": "XXUSDT",
        "quoteVolume": "50000000",
        "priceChangePercent": "2.0",  # < 5%
    }
    assert check_scan_filter(ticker, 4.0, MOCK_PARAMS) is False

def test_long_entry_signal():
    result = check_long_entry(
        oi_growth_2h_pct=8.0,      # > 6%
        price_change_2h_pct=5.0,   # OI/price ratio = 1.6 > 1.2
        funding_rate=0.0001,        # < 0.0003
        volume_vs_avg=1.5,          # > 1.3
        params=MOCK_PARAMS
    )
    assert result is True

def test_long_entry_fail_funding_too_high():
    result = check_long_entry(
        oi_growth_2h_pct=8.0,
        price_change_2h_pct=5.0,
        funding_rate=0.0005,        # > 0.0003, 费率已高，不追多
        volume_vs_avg=1.5,
        params=MOCK_PARAMS
    )
    assert result is False

def test_short_entry_signal():
    # 费率从极端负值 (-0.0008) 回升了 0.0001 > threshold(0.00005)
    result = check_short_entry(
        funding_now=-0.0007,
        funding_prev=-0.0008,       # 之前更负
        oi_change_pct=6.0,          # > 5%
        price_rise_from_launch_pct=120.0,  # > 80%
        params=MOCK_PARAMS
    )
    assert result is True

def test_short_entry_fail_not_recovered_enough():
    result = check_short_entry(
        funding_now=-0.00079,
        funding_prev=-0.0008,       # 回升仅 0.00001 < 0.00005
        oi_change_pct=6.0,
        price_rise_from_launch_pct=120.0,
        params=MOCK_PARAMS
    )
    assert result is False

def test_long_entry_pass_when_price_flat():
    # OI is growing but price hasn't moved yet — this is the accumulation phase
    result = check_long_entry(
        oi_growth_2h_pct=8.0,
        price_change_2h_pct=0.0,   # flat price
        funding_rate=0.0001,
        volume_vs_avg=1.5,
        params=MOCK_PARAMS
    )
    assert result is True

def test_format_alert_l2():
    msg = format_alert("SIRENUSDT", "L2", price=0.1234, funding_rate=0.0001, oi_usdt=5_000_000)
    assert "SIRENUSDT" in msg
    assert "[L2]" in msg
    assert "0.1234" in msg
    assert "5.0M" in msg
    assert "🟢" in msg

def test_format_alert_extra():
    msg = format_alert("XYZUSDT", "L4", price=1.0, funding_rate=-0.0005, oi_usdt=10_000_000,
                       extra={"OI变化": "+8%"})
    assert "OI变化" in msg
    assert "+8%" in msg

def test_scan_filter_fail_oi_growth_too_low():
    ticker = {
        "symbol": "XXUSDT",
        "quoteVolume": "50000000",
        "priceChangePercent": "12.5",
    }
    assert check_scan_filter(ticker, 1.0, MOCK_PARAMS) is False  # OI growth 1% < threshold 3%
