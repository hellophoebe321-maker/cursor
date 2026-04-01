"""rebound.py 单元测试

测试策略：直接操作模块级状态（_snapshots / _was_below / _cooldown_map），
模拟 notifier.send，验证状态机各分支行为。
"""

import sys
import time
from collections import deque
from pathlib import Path
from unittest.mock import patch, call

import pytest

# 将价格监控目录加入 sys.path
sys.path.insert(0, str(Path(__file__).parent.parent))

import rebound


# ── 辅助函数 ──────────────────────────────────────────────────────────────────

def _make_snapshots(prices_with_offset: list[tuple[float, float]]) -> deque:
    """
    按 (price, seconds_ago) 列表构造 deque。
    seconds_ago > 0 表示该快照是多少秒前的。
    """
    now = time.time()
    buf = deque()
    for price, secs_ago in prices_with_offset:
        buf.append((now - secs_ago, price))
    return buf


def _reset_state():
    """每个测试前清空模块状态"""
    rebound._snapshots.clear()
    rebound._was_below.clear()
    rebound._cooldown_map.clear()


# ── _get_window_stats ─────────────────────────────────────────────────────────

class TestGetWindowStats:

    def setup_method(self):
        _reset_state()

    def test_returns_none_when_no_snapshots(self):
        assert rebound._get_window_stats("BTCUSDT") is None

    def test_returns_none_when_buffer_insufficient(self):
        # 只有 30 秒的数据，窗口需要 60 分钟
        rebound._snapshots["BTCUSDT"] = _make_snapshots([(100.0, 30)])
        assert rebound._get_window_stats("BTCUSDT") is None

    def test_returns_none_when_history_too_shallow(self):
        # 有 2 个快照，但都是 5 分钟内的 — 缓冲历史深度不足 60 分钟
        rebound._snapshots["BTCUSDT"] = _make_snapshots([
            (100.0, 2 * 60),   # 2 分钟前
            (99.0,  4 * 60),   # 4 分钟前
        ])
        assert rebound._get_window_stats("BTCUSDT") is None

    def test_returns_high_low_within_window(self):
        # 60min 窗口内有三个快照：10min前=100, 30min前=80, 50min前=90
        # 加一个 70min 前的锚点满足历史深度要求（该点在窗口外，不影响结果）
        rebound._snapshots["BTCUSDT"] = _make_snapshots([
            (90.0,  62 * 60),   # 锚点：窗口外，满足历史深度校验
            (100.0, 10 * 60),
            (80.0,  30 * 60),
            (90.0,  50 * 60),
        ])
        result = rebound._get_window_stats("BTCUSDT")
        assert result is not None
        high, low, low_ts = result
        assert high == 100.0
        assert low == 80.0

    def test_excludes_snapshots_older_than_window(self):
        # 65min 前的快照超出窗口（60min），应被忽略
        rebound._snapshots["BTCUSDT"] = _make_snapshots([
            (50.0,  65 * 60),   # 超出窗口，应忽略（同时也是历史深度锚点）
            (100.0, 10 * 60),   # 在窗口内
        ])
        result = rebound._get_window_stats("BTCUSDT")
        assert result is not None
        high, low, low_ts = result
        # 窗口内只有 100.0 一个点，high == low
        assert high == 100.0
        assert low == 100.0


# ── 状态机：_was_below 写入 ────────────────────────────────────────────────────

class TestWasBelow:

    def setup_method(self):
        _reset_state()

    def test_adds_to_was_below_when_drop_met_rebound_not_met(self):
        # drop=20%（满足15%阈值），rebound=2%（不满足5%阈值）
        # window_high=100, window_low=80 → drop=20%
        # current=81.6 → rebound=(81.6-80)/80*100=2%
        # 65min 前锚点满足历史深度要求，不进入 60min 窗口
        rebound._snapshots["XYZUSDT"] = _make_snapshots([
            (85.0,  62 * 60),   # 锚点
            (100.0, 10 * 60),
            (80.0,  30 * 60),
            (85.0,  50 * 60),
        ])
        with patch("rebound.api.get_all_futures_prices", return_value={"XYZUSDT": 81.6}), \
             patch("rebound.notifier.send") as mock_send:
            rebound.run_once()
        assert "XYZUSDT" in rebound._was_below
        mock_send.assert_not_called()

    def test_does_not_add_when_drop_not_met(self):
        # drop=10%（不满足15%阈值）
        rebound._snapshots["XYZUSDT"] = _make_snapshots([
            (90.0,  62 * 60),   # 锚点
            (100.0, 10 * 60),
            (90.0,  30 * 60),
        ])
        with patch("rebound.api.get_all_futures_prices", return_value={"XYZUSDT": 92.0}), \
             patch("rebound.notifier.send"):
            rebound.run_once()
        assert "XYZUSDT" not in rebound._was_below

    def test_discards_from_was_below_when_drop_condition_stops(self):
        # 先加入 _was_below，然后跌幅恢复（<15%），应被 discard
        rebound._was_below.add("XYZUSDT")
        rebound._snapshots["XYZUSDT"] = _make_snapshots([
            (92.0,  62 * 60),   # 锚点
            (100.0, 10 * 60),
            (92.0,  30 * 60),   # drop=8%，不满足15%
        ])
        with patch("rebound.api.get_all_futures_prices", return_value={"XYZUSDT": 93.0}), \
             patch("rebound.notifier.send"):
            rebound.run_once()
        assert "XYZUSDT" not in rebound._was_below


# ── 状态机：边沿触发 ──────────────────────────────────────────────────────────

class TestEdgeTrigger:

    def setup_method(self):
        _reset_state()

    def test_triggers_when_crossing_rebound_threshold(self):
        # sym 在 _was_below 中，rebound_pct 首次 ≥ 5%
        # window_high=100, window_low=80 → drop=20%
        # current=84.1 → rebound=(84.1-80)/80*100=5.125%
        # get_klines 返回空列表 → _make_chart 返回 b"" → 走 notifier.send
        rebound._was_below.add("XYZUSDT")
        rebound._snapshots["XYZUSDT"] = _make_snapshots([
            (80.0,  62 * 60),   # 锚点
            (100.0, 10 * 60),
            (80.0,  30 * 60),
        ])
        with patch("rebound.api.get_all_futures_prices", return_value={"XYZUSDT": 84.1}), \
             patch("rebound.api.get_klines", return_value=[]), \
             patch("rebound.notifier.send") as mock_send:
            rebound.run_once()
        mock_send.assert_called_once()
        assert "XYZUSDT" not in rebound._was_below
        assert "XYZUSDT" in rebound._cooldown_map

    def test_does_not_trigger_without_was_below(self):
        # rebound_pct ≥ 5% 但 sym 不在 _was_below 中（启动后第一轮就已经反弹）
        rebound._snapshots["XYZUSDT"] = _make_snapshots([
            (80.0,  62 * 60),   # 锚点
            (100.0, 10 * 60),
            (80.0,  30 * 60),
        ])
        with patch("rebound.api.get_all_futures_prices", return_value={"XYZUSDT": 84.1}), \
             patch("rebound.notifier.send") as mock_send:
            rebound.run_once()
        mock_send.assert_not_called()

    def test_does_not_trigger_when_price_exceeds_window_high(self):
        # current > window_high，条件③不满足
        rebound._was_below.add("XYZUSDT")
        rebound._snapshots["XYZUSDT"] = _make_snapshots([
            (80.0,  62 * 60),   # 锚点
            (100.0, 10 * 60),
            (80.0,  30 * 60),
        ])
        with patch("rebound.api.get_all_futures_prices", return_value={"XYZUSDT": 101.0}), \
             patch("rebound.notifier.send") as mock_send:
            rebound.run_once()
        mock_send.assert_not_called()
        assert "XYZUSDT" not in rebound._was_below  # 被 discard


# ── 状态机：冷却 ──────────────────────────────────────────────────────────────

class TestCooldown:

    def setup_method(self):
        _reset_state()

    def test_does_not_add_to_was_below_during_cooldown(self):
        # 冷却中，即使 drop 满足也不往 _was_below 写入
        rebound._cooldown_map["XYZUSDT"] = time.time()  # 刚刚触发过
        rebound._snapshots["XYZUSDT"] = _make_snapshots([
            (80.0,  62 * 60),   # 锚点
            (100.0, 10 * 60),
            (80.0,  30 * 60),
        ])
        with patch("rebound.api.get_all_futures_prices", return_value={"XYZUSDT": 81.0}), \
             patch("rebound.notifier.send") as mock_send:
            rebound.run_once()
        assert "XYZUSDT" not in rebound._was_below
        mock_send.assert_not_called()

    def test_can_trigger_again_after_cooldown_expires(self):
        # 冷却过期后，sym 可以重新进入 _was_below
        rebound._cooldown_map["XYZUSDT"] = time.time() - 3601  # 冷却已过期
        rebound._snapshots["XYZUSDT"] = _make_snapshots([
            (80.0,  62 * 60),   # 锚点
            (100.0, 10 * 60),
            (80.0,  30 * 60),
        ])
        with patch("rebound.api.get_all_futures_prices", return_value={"XYZUSDT": 81.0}), \
             patch("rebound.notifier.send"):
            rebound.run_once()
        # drop 满足，rebound < 5%，应进入 _was_below
        assert "XYZUSDT" in rebound._was_below
