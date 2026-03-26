# monitor.py
import time
from datetime import datetime, timezone
import api
from config import PARAMS
from scanner import run_scan, load_watchlist, compute_oi_growth
from signals import check_long_entry, check_short_entry, format_alert
from notifier import notify_signal
from logger import log_signal

# 记录已播报过的信号，避免重复推送（同一币 4h 冷却）
_notified = {}  # key: "symbol:level" -> datetime (UTC); tracks 4h cooldown per symbol+level

def _cooldown_ok(symbol: str, level: str, hours: int = 4) -> bool:
    key = f"{symbol}:{level}"
    if key not in _notified:
        return True
    elapsed = (datetime.now(timezone.utc) - _notified[key]).total_seconds() / 3600
    return elapsed > hours

def _mark_notified(symbol: str, level: str):
    _notified[f"{symbol}:{level}"] = datetime.now(timezone.utc)

def monitor_watchlist():
    """监控观察列表中的每个币，检测 L2/L3/L4 信号"""
    watchlist = load_watchlist()
    if not watchlist:
        print("[monitor] 观察列表为空，跳过")
        return

    print(f"[monitor] 监控 {len(watchlist)} 个候选币 {datetime.now().strftime('%H:%M:%S')}")

    for entry in watchlist:
        symbol = entry["symbol"]
        try:
            # 获取实时数据
            funding_data = api.get_funding_rate(symbol)
            funding_now = float(funding_data["lastFundingRate"])
            price = float(funding_data["markPrice"])

            oi_data = api.get_open_interest(symbol)
            oi_usdt = float(oi_data["openInterest"]) * price

            oi_hist_2h = api.get_oi_history(symbol, period="1h", limit=3)
            oi_growth_2h = compute_oi_growth(oi_hist_2h)

            funding_hist = api.get_funding_history(symbol, limit=3)
            funding_prev = float(funding_hist[-2]["fundingRate"]) if len(funding_hist) >= 2 else funding_now

            price_at_add = entry.get("price_at_add", price)
            price_rise_from_launch = (price - price_at_add) / price_at_add * 100 if price_at_add > 0 else 0

            # 检测 L2 做多信号
            if _cooldown_ok(symbol, "L2"):
                klines = api.get_klines(symbol, interval="4h", limit=12)
                recent_vols = [float(k[5]) for k in klines[-3:]]
                avg_vols = [float(k[5]) for k in klines]
                volume_vs_avg = (sum(recent_vols) / len(recent_vols)) / (sum(avg_vols) / len(avg_vols)) if avg_vols else 1.0
                if check_long_entry(oi_growth_2h, price_rise_from_launch or 1,
                                    funding_now, volume_vs_avg, PARAMS):
                    msg = format_alert(symbol, "L2", price, funding_now, oi_usdt,
                                       {"OI 2h增长": f"{oi_growth_2h:.1f}%"})
                    notify_signal(symbol, "L2", msg)
                    log_signal(symbol, "L2", price, funding_now, oi_usdt, PARAMS)
                    _mark_notified(symbol, "L2")
                    print(f"  [L2] {symbol} 做多信号触发")

            # 检测 L3/L4 做空信号
            if _cooldown_ok(symbol, "L3"):
                if check_short_entry(funding_now, funding_prev,
                                     abs(oi_growth_2h), price_rise_from_launch, PARAMS):
                    level = "L4" if abs(oi_growth_2h) > PARAMS["short_entry"]["oi_big_change_pct"] * 1.5 else "L3"
                    msg = format_alert(symbol, level, price, funding_now, oi_usdt, {
                        "费率回升": f"{(funding_now - funding_prev)*100:.4f}%",
                        "从启动点涨幅": f"{price_rise_from_launch:.1f}%",
                    })
                    notify_signal(symbol, level, msg)
                    log_signal(symbol, level, price, funding_now, oi_usdt, PARAMS)
                    _mark_notified(symbol, "L3")  # L3 key covers both L3 and L4: once any short signal fires, suppress all short signals for 4h
                    print(f"  [{level}] {symbol} 做空信号触发")

            time.sleep(0.2)

        except Exception as e:
            print(f"  [!] {symbol} 监控出错: {e}")
            continue

def main():
    from apscheduler.schedulers.blocking import BlockingScheduler

    scan_interval = PARAMS["runtime"]["scan_interval_minutes"]
    monitor_interval = PARAMS["runtime"]["monitor_interval_minutes"]

    scheduler = BlockingScheduler()
    scheduler.add_job(run_scan, "interval", minutes=scan_interval, id="scanner")
    scheduler.add_job(monitor_watchlist, "interval", minutes=monitor_interval, id="monitor")

    print(f"🚀 合约异动监控启动")
    print(f"   全市场扫描：每 {scan_interval} 分钟")
    print(f"   观察列表监控：每 {monitor_interval} 分钟")

    # 立即跑一次
    run_scan()
    monitor_watchlist()

    try:
        scheduler.start()
    except KeyboardInterrupt:
        print("\n监控已停止")

if __name__ == "__main__":
    main()
