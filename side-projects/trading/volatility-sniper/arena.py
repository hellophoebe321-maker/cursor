"""Volatility Sniper Arena — 6 策略并跑竞技场

单 WebSocket 连接，每次触发时同时模拟 6 个策略虚拟开仓。
F1/F2/F3 顺势，R1/R2/R3 逆势，各自独立追踪 TP/SL 和盈亏。
定时 Telegram 推送对比汇总。
"""

import json
import time
import datetime
from collections import deque

import requests
import websocket

import risk
from config import (
    WS_URL, WINDOW_SECONDS, THRESHOLD_PCT,
    POSITION_SIZE_USDT, RECONNECT_DELAY_SEC,
    TG_BOT_TOKEN, TG_CHAT_ID, BLACKLIST,
    SUMMARY_INTERVAL_SEC,
)
from simulator import Simulator
from strategies import STRATEGIES

_prices: dict[str, deque] = {}
_sim = Simulator(size_usdt=POSITION_SIZE_USDT)
_last_summary_time = time.time()


# ── Telegram ──────────────────────────────────────────────────────────────

def _send_tg(text: str):
    if not TG_BOT_TOKEN or not TG_CHAT_ID:
        return
    try:
        requests.post(
            f"https://api.telegram.org/bot{TG_BOT_TOKEN}/sendMessage",
            json={"chat_id": TG_CHAT_ID, "text": text, "parse_mode": "HTML"},
            timeout=10,
        )
    except Exception as e:
        print(f"[tg] send failed: {e}")


def _fmt_trigger(symbol: str, price: float, change_pct: float, trades: list) -> str:
    direction = "📈" if change_pct > 0 else "📉"
    lines = [
        f"⚡ <b>暴动触发</b> {symbol} {change_pct:+.2f}% ({WINDOW_SECONDS}s)",
        f"价格: {price}",
        "",
        "开仓:",
    ]
    for t in trades:
        s = next(x for x in STRATEGIES if x["id"] == t.strategy_id)
        side_zh = "做多" if t.side == "BUY" else "做空"
        lines.append(
            f"  {t.strategy_id} {s['label']} {side_zh}  "
            f"TP {t.tp_price:.4g}  SL {t.sl_price:.4g}"
        )
    return "\n".join(lines)


def _fmt_close(trade) -> str:
    s = next(x for x in STRATEGIES if x["id"] == trade.strategy_id)
    side_zh = "做多" if trade.side == "BUY" else "做空"
    hold_sec = int(trade.exit_time - trade.entry_time)
    m, sec = divmod(hold_sec, 60)
    hold_str = f"{m}m{sec:02d}s"

    if trade.status == "tp":
        emoji = "✅"
        result = f"TP +{trade.pnl_pct:.2f}%"
    else:
        emoji = "❌"
        result = f"SL {trade.pnl_pct:.2f}%"

    return (
        f"{emoji} <b>{trade.strategy_id} {s['label']}</b>  "
        f"{trade.symbol} {side_zh}  {result}\n"
        f"⏱ {hold_str}  |  {trade.entry_price:.4g} → {trade.exit_price:.4g}"
    )


def _fmt_summary(stats: dict, period: str) -> str:
    lines = [f"📊 <b>策略竞技场 — {period} 汇总</b>", ""]
    lines.append(f"{'ID':<4} {'胜率':<8} {'盈亏':<8} {'交易'}")
    lines.append("─" * 30)

    best_sid = max(stats, key=lambda k: stats[k]["total_pnl_pct"])
    for sid, st in stats.items():
        label = st["label"]
        wins = st["wins"]
        total = st["total"]
        pnl = st["total_pnl_pct"]
        pnl_str = f"{pnl:+.1f}%"
        lines.append(f"{sid:<4} {wins}/{total:<6} {pnl_str:<8} {total}笔")

    lines.append("")
    best = stats[best_sid]
    lines.append(f"累计最佳: {best_sid} {best['label']} ({best['total_pnl_pct']:+.1f}%)")
    return "\n".join(lines)


# ── 触发检测 ──────────────────────────────────────────────────────────────

def _check_trigger(symbol: str, price: float, quote_volume: float):
    now = time.time()

    if symbol not in _prices:
        _prices[symbol] = deque()
    window = _prices[symbol]
    window.append((now, price))

    while window and (now - window[0][0]) > WINDOW_SECONDS:
        window.popleft()

    if len(window) < 2:
        return

    oldest_price = window[0][1]
    change_pct = (price - oldest_price) / oldest_price * 100

    if abs(change_pct) < THRESHOLD_PCT:
        return

    ok, reason = risk.can_trade(symbol, quote_volume)
    if not ok:
        print(f"[skip] {symbol} {change_pct:+.2f}% — {reason}")
        return

    ts = datetime.datetime.now().strftime("%H:%M:%S")
    print(f"[{ts}] TRIGGER {symbol} {change_pct:+.2f}%")

    trades = _sim.open_trades(symbol, price, change_pct)
    risk.record_trade(symbol)

    msg = _fmt_trigger(symbol, price, change_pct, trades)
    print(msg)
    _send_tg(msg)


# ── WebSocket 回调 ─────────────────────────────────────────────────────────

def on_message(ws, message):
    global _last_summary_time
    try:
        tickers = json.loads(message)
        if not isinstance(tickers, list):
            return

        for t in tickers:
            symbol = t.get("s", "")
            if not symbol.endswith("USDT"):
                continue
            if symbol in BLACKLIST:
                continue

            price = float(t.get("c", 0))
            quote_volume = float(t.get("q", 0))
            if price <= 0:
                continue

            # tick 检查所有 open 持仓
            closed = _sim.tick(symbol, price)
            for trade in closed:
                msg = _fmt_close(trade)
                print(msg)
                _send_tg(msg)

            # 触发检测
            _check_trigger(symbol, price, quote_volume)

        # 定时汇总
        now = time.time()
        if now - _last_summary_time >= SUMMARY_INTERVAL_SEC:
            _last_summary_time = now
            stats = _sim.get_stats()
            hours = SUMMARY_INTERVAL_SEC // 3600
            period = f"{hours}h" if hours >= 1 else f"{SUMMARY_INTERVAL_SEC // 60}min"
            msg = _fmt_summary(stats, period)
            print(msg)
            _send_tg(msg)

    except Exception as e:
        print(f"[error] on_message: {e}")


def on_error(ws, error):
    print(f"[ws] error: {error}")


def on_close(ws, status_code, msg):
    print(f"[ws] closed: {status_code} {msg}")


def on_open(ws):
    ts = datetime.datetime.now().strftime("%H:%M:%S")
    print(f"[{ts}] [ws] connected to miniTicker stream")


# ── 启动 ──────────────────────────────────────────────────────────────────

def main():
    print(
        f"🏟  Volatility Sniper Arena\n"
        f"  阈值: {THRESHOLD_PCT}% / {WINDOW_SECONDS}s\n"
        f"  仓位: {POSITION_SIZE_USDT} USDT\n"
        f"  汇总间隔: {SUMMARY_INTERVAL_SEC}s\n"
        f"  策略: {[s['id'] for s in STRATEGIES]}"
    )

    _send_tg(
        f"🏟 <b>Volatility Sniper Arena 启动</b>\n"
        f"阈值: {THRESHOLD_PCT}% / {WINDOW_SECONDS}s\n"
        f"策略: F1 F2 F3（顺势）+ R1 R2 R3（逆势）"
    )

    while True:
        try:
            ws = websocket.WebSocketApp(
                WS_URL,
                on_open=on_open,
                on_message=on_message,
                on_error=on_error,
                on_close=on_close,
            )
            ws.run_forever(ping_interval=30, ping_timeout=10)
        except KeyboardInterrupt:
            print("\nstopped")
            # 退出前推送最终汇总
            stats = _sim.get_stats()
            msg = _fmt_summary(stats, "最终")
            print(msg)
            _send_tg(msg)
            break
        except Exception as e:
            print(f"[error] {e}")
        print(f"[ws] reconnecting in {RECONNECT_DELAY_SEC}s...")
        time.sleep(RECONNECT_DELAY_SEC)


if __name__ == "__main__":
    main()
