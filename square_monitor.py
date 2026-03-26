#!/usr/bin/env python3
"""
Binance Square C 轨：期货短时异动监控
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

DRY_RUN = "--dry-run" in sys.argv

from square_config import (
    FUTURES_POLL_INTERVAL_SECS,
    FUTURES_VOLUME_MULTIPLIER, FUTURES_STRONG_MULTIPLIER,
    FUTURES_PRICE_CHANGE_MIN, OI_SNAPSHOT_FILE,
)
from square_data import (
    get_futures_symbols,
    fetch_futures_ticker, fetch_klines_1h_volume,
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
)

PID_FILE = os.path.expanduser("~/square_monitor.pid")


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


def detect_anomaly(vol_1h: float, vol_24h: float, price_change_pct: float) -> bool:
    avg_1h = vol_24h / 24 if vol_24h > 0 else 0
    if avg_1h == 0:
        return False
    vol_multiplier = vol_1h / avg_1h
    return vol_multiplier >= FUTURES_VOLUME_MULTIPLIER and abs(price_change_pct) >= FUTURES_PRICE_CHANGE_MIN


def get_vol_multiplier(vol_1h: float, vol_24h: float) -> float:
    avg_1h = vol_24h / 24 if vol_24h > 0 else 1
    return vol_1h / avg_1h


def run_once(futures_symbols: set):
    """执行一次 C 轨扫描。"""
    hype_cache = load_social_hype_cache()
    hype_by_symbol = {t["symbol"].upper(): t for t in hype_cache}

    if is_daily_limit_reached():
        print(f"[{datetime.datetime.now().strftime('%H:%M')}] Daily limit reached, skipping scan.")
        return

    anomalies = []

    for symbol in futures_symbols:
        base = symbol.replace("USDT", "")
        try:
            ticker = fetch_futures_ticker(symbol)
            vol_24h = float(ticker.get("volume", 0))
            price_change = float(ticker.get("priceChangePercent", 0))
            vol_1h = fetch_klines_1h_volume(symbol)

            if detect_anomaly(vol_1h, vol_24h, price_change):
                multiplier = get_vol_multiplier(vol_1h, vol_24h)
                anomalies.append({
                    "symbol": base,
                    "futures_symbol": symbol,
                    "vol_multiplier": multiplier,
                    "price_change": price_change,
                    "vol_24h": vol_24h,
                })
        except Exception as e:
            print(f"[WARN] {symbol} fetch failed: {e}")
            continue

    if not anomalies:
        print(f"[{datetime.datetime.now().strftime('%H:%M')}] No anomalies detected.")
        return

    # 按 vol_multiplier 降序，只处理最强的
    anomalies.sort(key=lambda x: x["vol_multiplier"], reverse=True)

    for anomaly in anomalies[:2]:  # 最多处理 2 个
        if is_daily_limit_reached():
            break

        sym = anomaly["symbol"]
        futures_sym = anomaly["futures_symbol"]
        vol_mult = anomaly["vol_multiplier"]

        is_strong = vol_mult >= FUTURES_STRONG_MULTIPLIER
        if is_on_cooldown(sym) and not is_strong:
            continue

        try:
            oi_now = fetch_open_interest(futures_sym)
            funding = fetch_funding_rate(futures_sym)
            ls_ratio = fetch_long_short_ratio(futures_sym)
            # OI 变化：与上次扫描值比较，存入快照
            oi_change_pct = _compute_oi_change(futures_sym, oi_now)
        except Exception as e:
            print(f"[WARN] Failed to fetch detailed data for {sym}: {e}")
            continue

        hype_token = hype_by_symbol.get(sym.upper())

        # 检查是否同时触发 B 轨（用完整 Top 5 评估，保证跨代币信号可用）
        b_content = None
        if not is_daily_limit_reached():
            top5_for_b = hype_cache[:5]  # 完整 Top 5，而非只传单个代币
            if top5_for_b:
                b_decision = llm_evaluate_track_b(top5_for_b)
                if b_decision.get("should_post"):
                    b_content = b_decision.get("content", "")

        if b_content:
            content = llm_generate_track_bc_merged(
                sym, b_content, vol_mult, oi_change_pct, funding
            )
        else:
            content = llm_generate_track_c(
                sym, vol_mult, oi_change_pct, funding, ls_ratio,
                anomaly["price_change"], hype_token
            )

        result = post_to_square(content, dry_run=DRY_RUN)
        if result.get("code") == "000000" and not DRY_RUN:
            set_cooldown(sym)
        track_label = "BC" if b_content else "C"
        print(f"[{datetime.datetime.now().strftime('%H:%M')}] {track_label} track posted for {sym} (x{vol_mult:.1f}).")


def main():
    # 写 PID
    with open(PID_FILE, "w") as f:
        f.write(str(os.getpid()))

    print("[INFO] square_monitor.py starting...")
    futures_symbols = set()
    futures_refresh_at = 0

    while True:
        now = time.time()
        # 每 6 小时刷新一次期货 symbol 列表
        if now - futures_refresh_at > 21600:
            try:
                futures_symbols = get_futures_symbols()
                futures_refresh_at = now
                print(f"[INFO] Refreshed futures symbols: {len(futures_symbols)} pairs")
            except Exception as e:
                print(f"[WARN] Failed to refresh futures symbols: {e}")

        run_once(futures_symbols)
        time.sleep(FUTURES_POLL_INTERVAL_SECS)


if __name__ == "__main__":
    main()
