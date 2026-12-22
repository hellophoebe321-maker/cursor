#!/usr/bin/env python3
"""
Crypto Daily Arc-Bottom Breakout Monitor (BTC, ETH, HYPE, BNB, SOL, AAVE) + QQQ US ETF tracker
Checks daily candles for:
1. Consolidation / volatility squeeze (Bollinger Band Width & range compression)
2. Consecutive 3-5 day rising closes & rising lows ("arc step-up" / 圆弧抬步上升)
3. Price above EMA20 with EMA20 turning upward
4. Gentle volume expansion (not a single-day spike)
"""

import json
import math
import os
import ssl
import sys
import urllib.request
from datetime import datetime, timezone


def _build_ssl_context() -> ssl.SSLContext:
    paths = ssl.get_default_verify_paths()
    if paths.cafile or paths.capath:
        return ssl.create_default_context()
    for candidate in ("/etc/ssl/cert.pem", "/opt/homebrew/etc/openssl@3/cert.pem"):
        if os.path.exists(candidate):
            return ssl.create_default_context(cafile=candidate)
    return ssl.create_default_context()


SSL_CONTEXT = _build_ssl_context()

SYMBOLS = [
    {"name": "BTC", "okx": "BTC-USDT", "hl": "BTC"},
    {"name": "ETH", "okx": "ETH-USDT", "hl": "ETH"},
    {"name": "HYPE", "okx": "HYPE-USDT", "hl": "HYPE"},
    {"name": "BNB", "okx": "BNB-USDT", "hl": "BNB"},
    {"name": "SOL", "okx": "SOL-USDT", "hl": "SOL"},
    {"name": "AAVE", "okx": "AAVE-USDT", "hl": "AAVE"},
]


def fetch_okx_daily(inst_id: str, limit: int = 120):
    url = f"https://www.okx.com/api/v5/market/candles?instId={inst_id}&bar=1Dutc&limit={limit}"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=15, context=SSL_CONTEXT) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if data.get("code") != "0" or not data.get("data"):
        raise RuntimeError(f"OKX API error for {inst_id}: {data.get('msg')}")
    # OKX returns newest first: [ts, o, h, l, c, vol, volCcy, volCcyQuote, confirm]
    candles = []
    for row in reversed(data["data"]):
        candles.append({
            "ts": int(row[0]),
            "open": float(row[1]),
            "high": float(row[2]),
            "low": float(row[3]),
            "close": float(row[4]),
            "vol": float(row[7]),  # quote volume in USDT
            "confirm": row[8] == "1",
        })
    return candles


def ema(values, period: int):
    k = 2.0 / (period + 1)
    result = [values[0]]
    for v in values[1:]:
        result.append(v * k + result[-1] * (1 - k))
    return result


def bollinger_bandwidth(closes, period: int = 20):
    bbw = []
    for i in range(len(closes)):
        if i + 1 < period:
            bbw.append(None)
            continue
        window = closes[i + 1 - period : i + 1]
        mean = sum(window) / period
        var = sum((x - mean) ** 2 for x in window) / period
        std = math.sqrt(var)
        bbw.append((4 * std) / mean if mean > 0 else 0.0)
    return bbw


def analyze_symbol(sym):
    candles = fetch_okx_daily(sym["okx"], limit=120)
    # Use only confirmed daily candles for clean daily-close signals, keep live candle for reference
    live = candles[-1]
    closed = [c for c in candles if c["confirm"]]
    if len(closed) < 60:
        return {"name": sym["name"], "error": "Insufficient candle history"}

    closes = [c["close"] for c in closed]
    lows = [c["low"] for c in closed]
    highs = [c["high"] for c in closed]
    vols = [c["vol"] for c in closed]

    ema20 = ema(closes, 20)
    ema60 = ema(closes, 60)
    bbw = bollinger_bandwidth(closes, 20)

    last_close = closes[-1]
    last_ema20 = ema20[-1]
    prev_ema20 = ema20[-4]
    ema20_slope_pct = (last_ema20 - prev_ema20) / prev_ema20 * 100

    # 1. Consecutive rising closes & rising lows (arc step-up)
    rising_close_days = 0
    for i in range(len(closed) - 1, 0, -1):
        if closes[i] > closes[i - 1]:
            rising_close_days += 1
        else:
            break

    rising_low_days = 0
    for i in range(len(closed) - 1, 0, -1):
        if lows[i] >= lows[i - 1] * 0.995:  # allow tiny 0.5% tolerance
            rising_low_days += 1
        else:
            break

    # Check if recent 3-day moves are gentle (no single-day >12% blow-off spike)
    recent_3_returns = [
        (closes[i] - closes[i - 1]) / closes[i - 1] * 100
        for i in range(len(closed) - 3, len(closed))
    ]
    is_gentle = all(-2.0 <= r <= 12.0 for r in recent_3_returns)

    # 2. Volatility squeeze / consolidation over recent 30-90 days
    valid_bbw = [b for b in bbw[-90:] if b is not None]
    curr_bbw = bbw[-1]
    min_bbw_90 = min(valid_bbw)
    max_bbw_90 = max(valid_bbw)
    bbw_percentile = (
        (curr_bbw - min_bbw_90) / (max_bbw_90 - min_bbw_90) * 100
        if max_bbw_90 > min_bbw_90
        else 50.0
    )

    # 30-day & 60-day range
    low_60 = min(lows[-60:])
    high_60 = max(highs[-60:])
    pos_in_60d_range = (
        (last_close - low_60) / (high_60 - low_60) * 100
        if high_60 > low_60
        else 50.0
    )

    # 3. Volume expansion (recent 3d avg vs prior 20d avg)
    avg_vol_3 = sum(vols[-3:]) / 3
    avg_vol_20 = sum(vols[-23:-3]) / 20
    vol_ratio = avg_vol_3 / avg_vol_20 if avg_vol_20 > 0 else 1.0

    # Signal scoring
    cond_arc = rising_close_days >= 3 and rising_low_days >= 2 and is_gentle
    cond_ema = last_close > last_ema20 and ema20_slope_pct > 0
    cond_squeeze = bbw_percentile <= 45.0
    cond_vol = 1.05 <= vol_ratio <= 2.5

    score = sum([cond_arc, cond_ema, cond_squeeze, cond_vol])
    if cond_arc and cond_ema and (cond_squeeze or cond_vol):
        status = "TRIGGERED"
    elif score >= 2 and (rising_close_days >= 2 or (last_close > last_ema20 and cond_squeeze)):
        status = "WATCH"
    else:
        status = "WAIT"

    last_date = datetime.fromtimestamp(closed[-1]["ts"] / 1000, tz=timezone.utc).strftime("%Y-%m-%d")

    return {
        "name": sym["name"],
        "date": last_date,
        "close": last_close,
        "live_price": live["close"],
        "ema20": last_ema20,
        "ema60": ema60[-1],
        "ema20_slope_pct": ema20_slope_pct,
        "rising_close_days": rising_close_days,
        "rising_low_days": rising_low_days,
        "bbw_pct": curr_bbw * 100,
        "bbw_percentile": bbw_percentile,
        "low_60": low_60,
        "high_60": high_60,
        "pos_in_60d_range": pos_in_60d_range,
        "vol_ratio": vol_ratio,
        "cond_arc": cond_arc,
        "cond_ema": cond_ema,
        "cond_squeeze": cond_squeeze,
        "cond_vol": cond_vol,
        "status": status,
    }


def fetch_yahoo_daily(ticker: str, range_str: str = "6mo"):
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{ticker}?range={range_str}&interval=1d"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=15, context=SSL_CONTEXT) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    result = data.get("chart", {}).get("result")
    if not result:
        raise RuntimeError(f"Yahoo Finance API error for {ticker}")
    meta = result[0].get("meta", {})
    timestamps = result[0].get("timestamp", [])
    quote = result[0].get("indicators", {}).get("quote", [{}])[0]
    closes_raw = quote.get("close", [])
    highs_raw = quote.get("high", [])
    lows_raw = quote.get("low", [])
    candles = []
    for ts, h, l, c in zip(timestamps, highs_raw, lows_raw, closes_raw):
        if c is None or h is None or l is None:
            continue
        candles.append({"ts": int(ts), "high": float(h), "low": float(l), "close": float(c)})
    return candles, meta


def analyze_qqq():
    candles, _ = fetch_yahoo_daily("QQQ", range_str="6mo")
    if len(candles) < 60:
        return {"name": "QQQ", "error": "Insufficient candle history"}
    closes = [c["close"] for c in candles]
    highs = [c["high"] for c in candles]
    lows = [c["low"] for c in candles]
    ema20 = ema(closes, 20)
    ema60 = ema(closes, 60)
    last_close = closes[-1]
    last_ema20 = ema20[-1]
    prev_ema20 = ema20[-4]
    ema20_slope_pct = (last_ema20 - prev_ema20) / prev_ema20 * 100
    last_ema60 = ema60[-1]
    high_60 = max(highs[-60:])
    low_60 = min(lows[-60:])
    drawdown_60_pct = (last_close - high_60) / high_60 * 100
    if drawdown_60_pct <= -8.0 or last_close < last_ema60:
        status = "DIP_BUY"
    elif last_close < last_ema20:
        status = "MILD_DIP"
    else:
        status = "DCA"
    last_date = datetime.fromtimestamp(candles[-1]["ts"], tz=timezone.utc).strftime("%Y-%m-%d")
    return {
        "name": "QQQ",
        "type": "us_etf",
        "date": last_date,
        "close": last_close,
        "ema20": last_ema20,
        "ema20_slope_pct": ema20_slope_pct,
        "ema60": last_ema60,
        "high_60": high_60,
        "low_60": low_60,
        "drawdown_60_pct": drawdown_60_pct,
        "status": status,
    }


def fmt_price(val: float) -> str:
    if val >= 1000:
        return f"${val:,.0f}"
    if val >= 10:
        return f"${val:,.2f}"
    return f"${val:,.4f}"


def main():
    results = []
    for sym in SYMBOLS:
        try:
            results.append(analyze_symbol(sym))
        except Exception as e:
            results.append({"name": sym["name"], "error": str(e)})

    try:
        qqq = analyze_qqq()
    except Exception as e:
        qqq = {"name": "QQQ", "type": "us_etf", "error": str(e)}

    if "--json" in sys.argv:
        print(json.dumps({"crypto": results, "us_etf": [qqq]}, indent=2, ensure_ascii=False))
        return

    print("=== 日线圆弧抬步上升监控简报 ===")
    for r in results:
        if "error" in r:
            print(f"\n[{r['name']}] 获取失败: {r['error']}")
            continue
        badge = {"TRIGGERED": "🟢 触发信号", "WATCH": "🟡 重点观察", "WAIT": "⚪ 观望"}[r["status"]]
        print(f"\n[{r['name']}] {badge} (最新日线: {r['date']})")
        print(f"  收盘价: {fmt_price(r['close'])} | 当前价: {fmt_price(r['live_price'])} | EMA20: {fmt_price(r['ema20'])} (3日斜率: {r['ema20_slope_pct']:+.2f}%)")
        print(f"  连续收阳/抬高: {r['rising_close_days']}天 | 低点抬高: {r['rising_low_days']}天")
        print(f"  布林带宽度: {r['bbw_pct']:.1f}% (90日分位: {r['bbw_percentile']:.0f}%) | 60日区间: {fmt_price(r['low_60'])} ~ {fmt_price(r['high_60'])} (当前位于 {r['pos_in_60d_range']:.0f}%)")
        print(f"  近3日量能/20日均量: {r['vol_ratio']:.2f}x")
        checks = [
            f"圆弧抬步({'✓' if r['cond_arc'] else '✗'})",
            f"站上EMA20且拐头({'✓' if r['cond_ema'] else '✗'})",
            f"波动收敛({'✓' if r['cond_squeeze'] else '✗'})",
            f"温和放量({'✓' if r['cond_vol'] else '✗'})",
        ]
        print(f"  条件检查: {' | '.join(checks)}")

    print("\n=== 美股底仓观察 (QQQ) ===")
    if "error" in qqq:
        print(f"\n[QQQ] 获取失败: {qqq['error']}")
    else:
        q_badge = {"DIP_BUY": "🟢 回调加仓区", "MILD_DIP": "🟡 轻度回调", "DCA": "⚪ 正常定投"}[qqq["status"]]
        print(f"\n[QQQ] {q_badge} (最新日线: {qqq['date']})")
        print(f"  收盘价: {fmt_price(qqq['close'])} | EMA20: {fmt_price(qqq['ema20'])} (3日斜率: {qqq['ema20_slope_pct']:+.2f}%) | EMA60: {fmt_price(qqq['ema60'])}")
        print(f"  60日区间: {fmt_price(qqq['low_60'])} ~ {fmt_price(qqq['high_60'])} | 距60日高点回撤: {qqq['drawdown_60_pct']:+.2f}%")


if __name__ == "__main__":
    main()
