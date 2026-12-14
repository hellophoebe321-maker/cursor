"""Volatility Sniper — 全市场价格暴动监控 + 自动开仓

连接 Binance Futures WebSocket，监控所有 USDT-M 永续合约价格。
当某币种在滚动窗口内涨跌幅超过阈值时，自动开仓。
"""

import json
import time
import datetime
from collections import deque

import requests
import websocket

import trader
import risk
from config import (
    WS_URL, WINDOW_SECONDS, THRESHOLD_PCT, DIRECTION,
    POSITION_SIZE_USDT, RECONNECT_DELAY_SEC,
    TG_BOT_TOKEN, TG_CHAT_ID, DRY_RUN, BLACKLIST,
)

_prices: dict[str, deque] = {}
_volumes: dict[str, float] = {}
_tick_count = 0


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

    if DIRECTION == "follow":
        side = "BUY" if change_pct > 0 else "SELL"
    else:
        side = "SELL" if change_pct > 0 else "BUY"

    side_zh = "做多" if side == "BUY" else "做空"
    ts = datetime.datetime.now().strftime("%H:%M:%S")
    print(f"[{ts}] TRIGGER {symbol} {change_pct:+.2f}% → {side_zh}")

    result = trader.open_position(symbol, side, POSITION_SIZE_USDT, price)
    if result:
        risk.record_trade(symbol)

        positions = trader.get_open_positions() if not DRY_RUN else []
        risk.update_position_count(len(positions))

        emoji = "📈" if side == "BUY" else "📉"
        mode = "[DRY RUN] " if DRY_RUN else ""
        _send_tg(
            f"{emoji} <b>{mode}Volatility Sniper</b>\n"
            f"币种：{symbol}\n"
            f"方向：{side_zh}\n"
            f"波动：<b>{change_pct:+.2f}%</b>（{WINDOW_SECONDS}s）\n"
            f"价格：{price}\n"
            f"仓位：{POSITION_SIZE_USDT} USDT"
        )


def on_message(ws, message):
    global _tick_count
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

            _volumes[symbol] = quote_volume
            _check_trigger(symbol, price, quote_volume)

        _tick_count += 1
        if _tick_count % 60 == 0:
            ts = datetime.datetime.now().strftime("%H:%M:%S")
            print(f"[{ts}] heartbeat — tracking {len(_prices)} symbols")

    except Exception as e:
        print(f"[error] on_message: {e}")


def on_error(ws, error):
    print(f"[ws] error: {error}")


def on_close(ws, status_code, msg):
    print(f"[ws] closed: {status_code} {msg}")


def on_open(ws):
    ts = datetime.datetime.now().strftime("%H:%M:%S")
    print(f"[{ts}] [ws] connected to miniTicker stream")


def main():
    mode = "DRY RUN" if DRY_RUN else "LIVE"
    direction = "顺势" if DIRECTION == "follow" else "逆势"
    print(
        f"Volatility Sniper [{mode}]\n"
        f"  阈值: {THRESHOLD_PCT}% / {WINDOW_SECONDS}s\n"
        f"  方向: {direction}\n"
        f"  仓位: {POSITION_SIZE_USDT} USDT\n"
        f"  黑名单: {BLACKLIST}"
    )

    trader.load_exchange_info()

    if not DRY_RUN:
        positions = trader.get_open_positions()
        risk.update_position_count(len(positions))
        print(f"  当前持仓: {len(positions)}")

    _send_tg(
        f"🚀 <b>Volatility Sniper 启动</b> [{mode}]\n"
        f"阈值: {THRESHOLD_PCT}% / {WINDOW_SECONDS}s\n"
        f"方向: {direction}"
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
            break
        except Exception as e:
            print(f"[error] {e}")
        print(f"[ws] reconnecting in {RECONNECT_DELAY_SEC}s...")
        time.sleep(RECONNECT_DELAY_SEC)


if __name__ == "__main__":
    main()
