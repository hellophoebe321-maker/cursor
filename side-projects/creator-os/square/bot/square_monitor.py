#!/usr/bin/env python3
"""
Binance Square C 轨：期货短时异动监控（快照缓冲版）

触发逻辑：
  1. 每 30 秒拉全市场合约价格（单次 API）
  2. 与 60 秒前快照对比，价格变动 ≥ 4% 的进入候选
  3. 候选代币拉 15m 成交量，若 ≥ 日均 15m 的 10 倍则触发发帖
  4. 超强信号（15m 成交量 ≥ 15x）豁免冷却

用法：python3 square_monitor.py
后台：nohup python3 square_monitor.py > ~/square_monitor.log 2>&1 &
停止：kill $(cat ~/square_monitor.pid)
Dry run：python3 square_monitor.py --dry-run
"""
import sys
import time
import os
import json
import datetime
from collections import deque

DRY_RUN = "--dry-run" in sys.argv

from square_config import (
    FUTURES_POLL_INTERVAL_SECS,
    FUTURES_PRICE_CHANGE_1M,
    FUTURES_VOLUME_15M_MULT,
    FUTURES_STRONG_MULTIPLIER,
    SNAPSHOT_BUFFER_MINUTES,
    OI_SNAPSHOT_FILE,
)
from square_data import (
    get_all_futures_prices,
    fetch_klines_15m_volume,
    fetch_recent_1h_klines,
    fetch_open_interest, fetch_funding_rate, fetch_long_short_ratio,
    load_social_hype_cache,
)
from square_content import (
    llm_generate_track_c, llm_generate_track_bc_merged,
    llm_evaluate_track_b,
)
from square_utils import (
    post_to_square, is_on_cooldown, set_cooldown,
    is_daily_limit_reached,
    is_track_on_interval, set_track_posted,
)

PID_FILE = os.path.expanduser("~/square_monitor.pid")

# { symbol: deque([(timestamp, price), ...]) }
_snapshots: dict = {}
_BUFFER_SEC = SNAPSHOT_BUFFER_MINUTES * 60


def _price_n_seconds_ago(sym: str, seconds: int):
    """从缓冲区取 N 秒前最近的价格快照，没有则返回 None。"""
    buf = _snapshots.get(sym)
    if not buf:
        return None
    target_ts = time.time() - seconds
    best = None
    for ts, price in buf:
        if ts <= target_ts:
            best = price
        else:
            break
    return best


def _compute_oi_change(futures_symbol: str, oi_now: float) -> float:
    """返回相较上次扫描的 OI 变化百分比，并更新快照。"""
    snap = {}
    if os.path.exists(OI_SNAPSHOT_FILE):
        try:
            with open(OI_SNAPSHOT_FILE) as f:
                snap = json.load(f)
        except Exception:
            pass
    prev = snap.get(futures_symbol)
    snap[futures_symbol] = oi_now
    with open(OI_SNAPSHOT_FILE, "w") as f:
        json.dump(snap, f)
    try:
        prev_float = float(prev)
        if prev_float > 0:
            return (oi_now - prev_float) / prev_float * 100
    except (TypeError, ValueError):
        pass
    return 0.0


def run_once(hype_cache: list):
    """执行一次 C 轨扫描（快照缓冲版）。"""
    now = time.time()
    ts_label = datetime.datetime.now().strftime("%H:%M:%S")

    if is_daily_limit_reached():
        print(f"[{ts_label}] Daily limit reached, skipping scan.")
        return

    if is_track_on_interval("C"):
        print(f"[{ts_label}] C track interval not met (1h), skipping scan.")
        return

    # Step 1: 拉全市场价格，更新快照缓冲
    prices = get_all_futures_prices()
    if not prices:
        print(f"[{ts_label}] Failed to fetch prices, skipping.")
        return

    for sym, price in prices.items():
        if sym not in _snapshots:
            _snapshots[sym] = deque()
        buf = _snapshots[sym]
        buf.append((now, price))
        while buf and (now - buf[0][0]) > _BUFFER_SEC:
            buf.popleft()

    # Step 2: 找出 1 分钟内变动 ≥ 4% 的候选
    candidates = []
    for sym, price_now in prices.items():
        if not sym.endswith("USDT"):
            continue
        price_1m_ago = _price_n_seconds_ago(sym, 60)
        if price_1m_ago is None or price_1m_ago == 0:
            continue
        pct = (price_now - price_1m_ago) / price_1m_ago * 100
        if abs(pct) >= FUTURES_PRICE_CHANGE_1M:
            candidates.append((sym, price_now, pct))

    if not candidates:
        print(f"[{ts_label}] No candidates (1m ≥ {FUTURES_PRICE_CHANGE_1M}%).")
        return

    print(f"[{ts_label}] {len(candidates)} candidate(s) with 1m ≥ {FUTURES_PRICE_CHANGE_1M}%")

    # Step 3: 对候选代币逐一检查 15m 成交量
    hype_by_symbol = {t["symbol"].upper(): t for t in hype_cache}

    for futures_sym, price_now, price_change_1m in sorted(candidates, key=lambda x: abs(x[2]), reverse=True):
        if is_daily_limit_reached():
            break

        base = futures_sym.replace("USDT", "")

        try:
            vol_15m, avg_15m, vol_mult = fetch_klines_15m_volume(futures_sym)
        except Exception:
            continue

        if vol_mult < FUTURES_VOLUME_15M_MULT:
            print(f"[{ts_label}] {base}: 1m={price_change_1m:+.2f}% vol={vol_mult:.1f}x — skip (need {FUTURES_VOLUME_15M_MULT}x)")
            continue

        is_strong = vol_mult >= FUTURES_STRONG_MULTIPLIER
        if is_on_cooldown(base) and not is_strong:
            print(f"[{ts_label}] {base}: on cooldown, skip")
            continue

        print(f"[{ts_label}] {base}: TRIGGERED 1m={price_change_1m:+.2f}% vol={vol_mult:.1f}x")

        try:
            oi_now = fetch_open_interest(futures_sym)
            funding = fetch_funding_rate(futures_sym)
            ls_ratio = fetch_long_short_ratio(futures_sym)
            oi_change_pct = _compute_oi_change(futures_sym, oi_now)
            recent_klines = fetch_recent_1h_klines(futures_sym, limit=6)
        except Exception as e:
            print(f"[{ts_label}] {base}: failed to fetch detail: {e}")
            continue

        hype_token = hype_by_symbol.get(base.upper())

        # 检查是否同时触发 B 轨
        b_content = None
        if not is_daily_limit_reached() and hype_cache[:5]:
            b_decision = llm_evaluate_track_b(hype_cache[:5])
            if b_decision.get("should_post"):
                b_content = b_decision.get("content", "")

        if b_content:
            content = llm_generate_track_bc_merged(
                base, b_content, vol_mult, oi_change_pct, funding
            )
        else:
            content = llm_generate_track_c(
                base,
                price_change_1m=price_change_1m,
                oi_change_pct=oi_change_pct,
                funding_rate=funding,
                ls_ratio=ls_ratio,
                current_price=price_now,
                recent_1h_klines=recent_klines,
                hype_token=hype_token,
            )

        result = post_to_square(content, dry_run=DRY_RUN)
        if result.get("code") == "000000" and not DRY_RUN:
            set_cooldown(base)
            set_track_posted("C")
        track_label = "BC" if b_content else "C"
        print(f"[{ts_label}] {track_label} posted for {base} (1m={price_change_1m:+.2f}% vol={vol_mult:.1f}x).")


def main():
    with open(PID_FILE, "w") as f:
        f.write(str(os.getpid()))

    print("[INFO] square_monitor.py starting (snapshot-buffer mode)...")
    print(f"[INFO] Thresholds: 1m ≥ {FUTURES_PRICE_CHANGE_1M}%  15m_vol ≥ {FUTURES_VOLUME_15M_MULT}x  strong ≥ {FUTURES_STRONG_MULTIPLIER}x")

    hype_cache = []
    hype_refresh_at = 0

    while True:
        now = time.time()
        if now - hype_refresh_at > 1800:
            try:
                hype_cache = load_social_hype_cache()
                hype_refresh_at = now
                print(f"[INFO] Refreshed social hype cache: {len(hype_cache)} tokens")
            except Exception as e:
                print(f"[WARN] Failed to refresh hype cache: {e}")

        run_once(hype_cache)
        time.sleep(FUTURES_POLL_INTERVAL_SECS)


if __name__ == "__main__":
    main()
