#!/usr/bin/env python3
"""
KevinZ 风格威科夫量价周报 — 数据采集、量化计算与三张诊断图生成器。
数据源：
- 现货量价：Coinbase Exchange 公开 API (BTC-USD / ETH-USD / SOL-USD)，与 KevinZ 同源
- 永续滤镜：OKX 公开 API (BTC-USDT-SWAP 资金费率历史 & 合约 OI) + Hyperliquid 资金费率/OI
"""

from __future__ import annotations

import json
import os
import ssl
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

# 配置中文字体（macOS 优先 PingFang SC / Heiti SC / Arial Unicode MS）
plt.rcParams["font.sans-serif"] = ["PingFang SC", "Hiragino Sans GB", "Heiti SC", "Arial Unicode MS", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


def _ssl_ctx() -> ssl.SSLContext:
    paths = ssl.get_default_verify_paths()
    if paths.cafile or paths.capath:
        return ssl.create_default_context()
    for p in ("/etc/ssl/cert.pem", "/opt/homebrew/etc/openssl@3/cert.pem"):
        if os.path.exists(p):
            return ssl.create_default_context(cafile=p)
    return ssl.create_default_context()


SSL_CTX = _ssl_ctx()


def fetch_json(url: str, data: bytes | None = None, headers: dict[str, str] | None = None) -> Any:
    hdrs = {"User-Agent": "Mozilla/5.0"}
    if headers:
        hdrs.update(headers)
    req = urllib.request.Request(url, data=data, headers=hdrs, method="POST" if data else "GET")
    with urllib.request.urlopen(req, timeout=15, context=SSL_CTX) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_coinbase_daily(product: str) -> list[dict[str, Any]]:
    # [time, low, high, open, close, volume] newest first
    raw = fetch_json(f"https://api.exchange.coinbase.com/products/{product}/candles?granularity=86400")
    rows = []
    for r in reversed(raw):
        dt = datetime.fromtimestamp(int(r[0]), tz=timezone.utc)
        rows.append({
            "ts": int(r[0]),
            "date": dt.strftime("%Y-%m-%d"),
            "dt": dt,
            "weekday": dt.weekday(),  # 5=Sat, 6=Sun
            "open": float(r[3]),
            "high": float(r[2]),
            "low": float(r[1]),
            "close": float(r[4]),
            "vol": float(r[5]),
        })
    return rows


def aggregate_weekly(daily: list[dict[str, Any]]) -> list[dict[str, Any]]:
    weeks: dict[str, list[dict[str, Any]]] = {}
    for c in daily:
        iso_year, iso_week, _ = c["dt"].isocalendar()
        key = f"{iso_year}-W{iso_week:02d}"
        weeks.setdefault(key, []).append(c)
    out = []
    for k, items in weeks.items():
        out.append({
            "week": k,
            "start": items[0]["date"],
            "end": items[-1]["date"],
            "days": len(items),
            "open": items[0]["open"],
            "high": max(x["high"] for x in items),
            "low": min(x["low"] for x in items),
            "close": items[-1]["close"],
            "vol": sum(x["vol"] for x in items),
        })
    return out


def fetch_okx_perp_metrics() -> dict[str, Any]:
    out: dict[str, Any] = {}
    try:
        fr_hist = fetch_json(
            "https://www.okx.com/api/v5/public/funding-rate-history?instId=BTC-USDT-SWAP&limit=63"
        )
        rates = []
        for x in reversed(fr_hist.get("data", [])):
            rate = float(x["fundingRate"])
            ts = int(x["fundingTime"])
            rates.append({
                "ts": ts,
                "dt": datetime.fromtimestamp(ts / 1000, tz=timezone.utc),
                "rate_8h": rate,
                "apr_pct": rate * 3 * 365 * 100,
            })
        out["funding_hist"] = rates
    except Exception as e:
        out["funding_error"] = str(e)

    try:
        oi_raw = fetch_json(
            "https://www.okx.com/api/v5/rubik/stat/contracts/open-interest-volume?ccy=BTC&period=1D"
        )
        # [ts, oi_usd, vol_usd] newest first
        oi_list = []
        for x in reversed(oi_raw.get("data", [])[:30]):
            oi_list.append({
                "ts": int(x[0]),
                "dt": datetime.fromtimestamp(int(x[0]) / 1000, tz=timezone.utc),
                "date": datetime.fromtimestamp(int(x[0]) / 1000, tz=timezone.utc).strftime("%Y-%m-%d"),
                "oi_usd": float(x[1]),
                "vol_usd": float(x[2]),
            })
        out["oi_hist"] = oi_list
    except Exception as e:
        out["oi_error"] = str(e)

    # Hyperliquid live funding & OI snapshot
    try:
        hl_body = json.dumps({"type": "metaAndAssetCtxs"}).encode("utf-8")
        hl = fetch_json("https://api.hyperliquid.xyz/info", data=hl_body, headers={"Content-Type": "application/json"})
        universe = hl[0]["universe"]
        ctxs = hl[1]
        for u, c in zip(universe, ctxs):
            if u.get("name") == "BTC":
                hr_rate = float(c["funding"])
                out["hl_btc"] = {
                    "funding_1h": hr_rate,
                    "apr_pct": hr_rate * 24 * 365 * 100,
                    "oi_btc": float(c["openInterest"]),
                    "mark_px": float(c["markPx"]),
                    "oi_usd": float(c["openInterest"]) * float(c["markPx"]),
                }
                break
    except Exception as e:
        out["hl_error"] = str(e)

    return out


def avg_vol(candles: list[dict[str, Any]], start_date: str, end_date: str) -> tuple[float, int]:
    sub = [c["vol"] for c in candles if start_date <= c["date"] <= end_date]
    return (sum(sub) / len(sub), len(sub)) if sub else (0.0, 0)


def main() -> None:
    btc = fetch_coinbase_daily("BTC-USD")
    eth = fetch_coinbase_daily("ETH-USD")
    sol = fetch_coinbase_daily("SOL-USD")
    perp = fetch_okx_perp_metrics()

    # 打印最近 35 天 BTC 精确日线（用于严格校对威科夫事件与分段均量）
    print("=== BTC-USD 最近 30 天日线 (Coinbase) ===")
    ma20_vols = []
    for i in range(len(btc)):
        w = [x["vol"] for x in btc[max(0, i - 19) : i + 1]]
        ma20_vols.append(sum(w) / len(w))
    for i in range(len(btc) - 30, len(btc)):
        c = btc[i]
        chg = (c["close"] - c["open"]) / c["open"] * 100
        vr = c["vol"] / ma20_vols[i] if ma20_vols[i] else 0
        wk = "WKND" if c["weekday"] >= 5 else "    "
        print(
            f"{c['date']} {wk} | O:{c['open']:8.1f} H:{c['high']:8.1f} L:{c['low']:8.1f} C:{c['close']:8.1f} "
            f"({chg:+5.2f}%) | Vol:{c['vol']:8.0f} ({vr:4.2f}x)"
        )

    print("\n=== BTC-USD 最近 8 周周线 (Coinbase) ===")
    btc_w = aggregate_weekly(btc)
    for w in btc_w[-8:]:
        chg = (w["close"] - w["open"]) / w["open"] * 100
        print(
            f"{w['week']} ({w['start']}~{w['end']}, {w['days']}d) | O:{w['open']:8.1f} H:{w['high']:8.1f} "
            f"L:{w['low']:8.1f} C:{w['close']:8.1f} ({chg:+5.2f}%) | Vol:{w['vol']:9.0f}"
        )

    # 跨币种强弱对比（本周 / 近7日 / 11-30暴跌前至今 / 12-05低点至今）
    print("\n=== 跨币种相对强弱 (Coinbase 现货) ===")
    for name, arr in [("BTC", btc), ("ETH", eth), ("SOL", sol)]:
        by_date = {c["date"]: c for c in arr}
        latest = arr[-1]
        d_7 = arr[-8]
        d_crash = by_date.get("2026-11-29") or arr[-24]
        d_sc = by_date.get("2026-12-05") or arr[-18]
        print(
            f"{name:4s} | 现价 {latest['close']:8.2f} ({latest['date']}) | "
            f"近7日 {(latest['close']/d_7['close']-1)*100:+6.2f}% | "
            f"11-29至今 {(latest['close']/d_crash['close']-1)*100:+6.2f}% | "
            f"12-05低点至今 {(latest['close']/d_sc['low']-1)*100:+6.2f}%"
        )

    # 永续指标摘要
    print("\n=== 永续防伪滤镜指标 ===")
    if perp.get("funding_hist"):
        frs = perp["funding_hist"]
        avg_7d_apr = sum(x["apr_pct"] for x in frs[-21:]) / min(21, len(frs))
        print(f"OKX BTC-USDT-SWAP 最新年化费率: {frs[-1]['apr_pct']:+.2f}% | 近7日均值: {avg_7d_apr:+.2f}%")
    if perp.get("oi_hist"):
        ois = perp["oi_hist"]
        oi_now = ois[-1]["oi_usd"]
        oi_7d = ois[-8]["oi_usd"] if len(ois) >= 8 else ois[0]["oi_usd"]
        print(f"OKX BTC 全市场合约 OI ({ois[-1]['date']}): ${oi_now/1e9:.2f}B | 7日变化: {(oi_now/oi_7d-1)*100:+.2f}%")
    if perp.get("hl_btc"):
        hl = perp["hl_btc"]
        print(f"Hyperliquid BTC 年化费率: {hl['apr_pct']:+.2f}% | OI: ${hl['oi_usd']/1e9:.2f}B")

    # 保存原始 JSON 供绘图脚本复用
    out_dir = Path(__file__).resolve().parent / "data"
    out_dir.mkdir(parents=True, exist_ok=True)
    def _clean(arr):
        return [{k: v for k, v in x.items() if k != "dt"} for x in arr]
    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "btc_daily": _clean(btc[-120:]),
        "eth_daily": _clean(eth[-120:]),
        "sol_daily": _clean(sol[-120:]),
        "btc_weekly": btc_w[-20:],
        "okx_funding": _clean(perp.get("funding_hist", [])),
        "okx_oi": _clean(perp.get("oi_hist", [])),
        "hl_btc": perp.get("hl_btc"),
    }
    today_str = datetime.now().strftime("%Y-%m-%d")
    dated_path = out_dir / f"{today_str}-snapshot.json"
    latest_path = out_dir / "latest-snapshot.json"
    text = json.dumps(payload, indent=2)
    dated_path.write_text(text, encoding="utf-8")
    latest_path.write_text(text, encoding="utf-8")
    print(f"\n[OK] 数据快照已保存至 {dated_path} & {latest_path}")


if __name__ == "__main__":
    main()
