#!/usr/bin/env python3
"""Zero-dependency CLI to fetch public crypto metrics from DefiLlama, DexScreener, and Hyperliquid."""

import argparse
import json
import sys
import urllib.parse
import urllib.request
from datetime import datetime, timezone


def fetch_json(url: str, method: str = "GET", payload: dict | None = None, timeout: int = 20):
    headers = {
        "User-Agent": "crypto-data-fetcher/1.0",
        "Accept": "application/json",
    }
    data = None
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, headers=headers, method=method)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fmt_usd(val) -> str:
    if val is None:
        return "-"
    try:
        v = float(val)
    except (TypeError, ValueError):
        return "-"
    abs_v = abs(v)
    if abs_v >= 1e9:
        return f"${v / 1e9:.2f}B"
    if abs_v >= 1e6:
        return f"${v / 1e6:.2f}M"
    if abs_v >= 1e3:
        return f"${v / 1e3:.2f}K"
    return f"${v:.4f}" if abs_v < 1 else f"${v:.2f}"


def cmd_defillama_dexs(args):
    url = "https://api.llama.fi/overview/dexs?excludeTotalDataChart=true&excludeTotalDataChartBreakdown=true"
    data = fetch_json(url)
    protocols = data.get("protocols", [])
    protocols.sort(key=lambda x: x.get("total24h") or 0, reverse=True)
    rows = []
    for p in protocols[: args.limit]:
        rows.append({
            "name": p.get("displayName") or p.get("name"),
            "vol_24h": fmt_usd(p.get("total24h")),
            "vol_7d": fmt_usd(p.get("total7d")),
            "change_1d": f"{p.get('change_1d'):+.2f}%" if p.get("change_1d") is not None else "-",
            "chains": ", ".join((p.get("chains") or [])[:3]),
        })
    print(json.dumps({
        "source": "DefiLlama DEX Overview",
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "total_24h_all_dexs": fmt_usd(data.get("total24h")),
        "top_dexs": rows,
    }, indent=2, ensure_ascii=False))


def cmd_defillama_fees(args):
    url = "https://api.llama.fi/overview/fees?excludeTotalDataChart=true&excludeTotalDataChartBreakdown=true"
    data = fetch_json(url)
    protocols = data.get("protocols", [])
    protocols.sort(key=lambda x: x.get("total24h") or 0, reverse=True)
    rows = []
    for p in protocols[: args.limit]:
        rows.append({
            "name": p.get("displayName") or p.get("name"),
            "fees_24h": fmt_usd(p.get("total24h")),
            "fees_7d": fmt_usd(p.get("total7d")),
            "change_1d": f"{p.get('change_1d'):+.2f}%" if p.get("change_1d") is not None else "-",
            "category": p.get("category") or "-",
        })
    print(json.dumps({
        "source": "DefiLlama Fees Overview",
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "top_fees": rows,
    }, indent=2, ensure_ascii=False))


def cmd_defillama_protocol(args):
    slug = urllib.parse.quote(args.slug.strip().lower())
    url = f"https://api.llama.fi/protocol/{slug}"
    data = fetch_json(url)
    chain_tvls = data.get("currentChainTvls", {})
    clean_chains = {
        k: fmt_usd(v)
        for k, v in sorted(chain_tvls.items(), key=lambda kv: kv[1] or 0, reverse=True)
        if not any(suffix in k for suffix in ("-borrowed", "-staking", "-pool2", "borrowed", "staking", "pool2"))
    }
    tvl_list = data.get("tvl") or []
    latest_tvl = tvl_list[-1].get("totalLiquidityUSD") if tvl_list else None
    print(json.dumps({
        "source": "DefiLlama Protocol",
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "name": data.get("name"),
        "category": data.get("category"),
        "symbol": data.get("symbol"),
        "tvl": fmt_usd(latest_tvl),
        "mcap": fmt_usd(data.get("mcap")),
        "chain_tvls": clean_chains,
        "url": data.get("url"),
    }, indent=2, ensure_ascii=False))


def cmd_dexscreener(args):
    q = urllib.parse.quote(args.query.strip())
    url = f"https://api.dexscreener.com/latest/dex/search?q={q}"
    data = fetch_json(url)
    pairs = data.get("pairs") or []
    pairs.sort(key=lambda x: (x.get("volume") or {}).get("h24") or 0, reverse=True)
    rows = []
    for p in pairs[: args.limit]:
        base = p.get("baseToken") or {}
        quote = p.get("quoteToken") or {}
        vol = p.get("volume") or {}
        liq = p.get("liquidity") or {}
        chg = p.get("priceChange") or {}
        rows.append({
            "pair": f"{base.get('symbol')}/{quote.get('symbol')}",
            "chain": p.get("chainId"),
            "dex": p.get("dexId"),
            "price_usd": p.get("priceUsd"),
            "vol_24h": fmt_usd(vol.get("h24")),
            "liquidity_usd": fmt_usd(liq.get("usd")),
            "fdv": fmt_usd(p.get("fdv")),
            "change_24h": f"{chg.get('h24'):+.2f}%" if chg.get("h24") is not None else "-",
            "pair_address": p.get("pairAddress"),
        })
    print(json.dumps({
        "source": "DexScreener",
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "query": args.query,
        "results": rows,
    }, indent=2, ensure_ascii=False))


def cmd_hyperliquid_perps(args):
    url = "https://api.hyperliquid.xyz/info"
    data = fetch_json(url, method="POST", payload={"type": "metaAndAssetCtxs"})
    meta, ctxs = data[0], data[1]
    universe = meta.get("universe", [])
    rows = []
    for asset, ctx in zip(universe, ctxs):
        mark_px = float(ctx.get("markPx") or 0)
        oi_coins = float(ctx.get("openInterest") or 0)
        oi_usd = oi_coins * mark_px
        vol_24h = float(ctx.get("dayNtlVlm") or 0)
        funding = float(ctx.get("funding") or 0)
        rows.append({
            "symbol": asset.get("name"),
            "mark_px": mark_px,
            "oi_usd_raw": oi_usd,
            "vol_24h_raw": vol_24h,
            "funding_raw": funding,
            "oi_usd": fmt_usd(oi_usd),
            "vol_24h": fmt_usd(vol_24h),
            "funding_1h": f"{funding * 100:+.4f}%",
            "funding_apr": f"{funding * 24 * 365 * 100:+.2f}%",
            "max_leverage": asset.get("maxLeverage"),
        })
    sort_map = {
        "oi": lambda x: x["oi_usd_raw"],
        "volume": lambda x: x["vol_24h_raw"],
        "funding": lambda x: abs(x["funding_raw"]),
    }
    rows.sort(key=sort_map[args.sort], reverse=True)
    clean_rows = [
        {k: v for k, v in r.items() if not k.endswith("_raw")}
        for r in rows[: args.limit]
    ]
    print(json.dumps({
        "source": "Hyperliquid Perps",
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "sorted_by": args.sort,
        "markets": clean_rows,
    }, indent=2, ensure_ascii=False))


def cmd_binance_spot(args):
    if args.symbol:
        sym = args.symbol.strip().upper()
        if not sym.endswith("USDT"):
            sym += "USDT"
        url = f"https://api.binance.com/api/v3/ticker/24hr?symbol={urllib.parse.quote(sym)}"
        item = fetch_json(url)
        items = [item]
    else:
        url = "https://api.binance.com/api/v3/ticker/24hr"
        data = fetch_json(url)
        items = [x for x in data if str(x.get("symbol", "")).endswith("USDT")]
        items.sort(key=lambda x: float(x.get("quoteVolume") or 0), reverse=True)
        items = items[: args.limit]
    rows = []
    for x in items:
        rows.append({
            "symbol": x.get("symbol"),
            "last_price": x.get("lastPrice"),
            "change_24h": f"{float(x.get('priceChangePercent') or 0):+.2f}%",
            "vol_24h_usdt": fmt_usd(x.get("quoteVolume")),
            "high_24h": x.get("highPrice"),
            "low_24h": x.get("lowPrice"),
        })
    print(json.dumps({
        "source": "Binance Spot (Public API)",
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "markets": rows,
    }, indent=2, ensure_ascii=False))


def cmd_binance_perp(args):
    tickers = fetch_json("https://fapi.binance.com/fapi/v1/ticker/24hr")
    premiums = fetch_json("https://fapi.binance.com/fapi/v1/premiumIndex")
    prem_map = {p.get("symbol"): p for p in premiums}
    usdt_tickers = [x for x in tickers if str(x.get("symbol", "")).endswith("USDT")]
    if args.symbol:
        sym = args.symbol.strip().upper()
        if not sym.endswith("USDT"):
            sym += "USDT"
        usdt_tickers = [x for x in usdt_tickers if x.get("symbol") == sym]
    rows = []
    for t in usdt_tickers:
        sym = t.get("symbol")
        p = prem_map.get(sym, {})
        vol = float(t.get("quoteVolume") or 0)
        funding = float(p.get("lastFundingRate") or 0)
        rows.append({
            "symbol": sym,
            "mark_px": p.get("markPrice") or t.get("lastPrice"),
            "change_24h": f"{float(t.get('priceChangePercent') or 0):+.2f}%",
            "vol_24h_usdt": fmt_usd(vol),
            "vol_24h_raw": vol,
            "funding_8h": f"{funding * 100:+.4f}%",
            "funding_apr": f"{funding * 3 * 365 * 100:+.2f}%",
            "funding_raw": funding,
        })
    sort_key = (
        (lambda x: abs(x["funding_raw"])) if args.sort == "funding" else (lambda x: x["vol_24h_raw"])
    )
    rows.sort(key=sort_key, reverse=True)
    clean_rows = [
        {k: v for k, v in r.items() if not k.endswith("_raw")}
        for r in rows[: args.limit]
    ]
    print(json.dumps({
        "source": "Binance USD-M Perps (Public API)",
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "sorted_by": args.sort,
        "markets": clean_rows,
    }, indent=2, ensure_ascii=False))


def main():
    parser = argparse.ArgumentParser(description="Fetch live crypto metrics.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_dex = sub.add_parser("defillama-dexs")
    p_dex.add_argument("--limit", type=int, default=15)
    p_dex.set_defaults(func=cmd_defillama_dexs)

    p_fees = sub.add_parser("defillama-fees")
    p_fees.add_argument("--limit", type=int, default=15)
    p_fees.set_defaults(func=cmd_defillama_fees)

    p_proto = sub.add_parser("defillama-protocol")
    p_proto.add_argument("--slug", required=True)
    p_proto.set_defaults(func=cmd_defillama_protocol)

    p_ds = sub.add_parser("dexscreener")
    p_ds.add_argument("--query", required=True)
    p_ds.add_argument("--limit", type=int, default=10)
    p_ds.set_defaults(func=cmd_dexscreener)

    p_hl = sub.add_parser("hyperliquid-perps")
    p_hl.add_argument("--sort", choices=["oi", "volume", "funding"], default="oi")
    p_hl.add_argument("--limit", type=int, default=15)
    p_hl.set_defaults(func=cmd_hyperliquid_perps)

    p_bs = sub.add_parser("binance-spot")
    p_bs.add_argument("--symbol", default=None, help="Optional ticker e.g. BTC or SOLUSDT")
    p_bs.add_argument("--limit", type=int, default=15)
    p_bs.set_defaults(func=cmd_binance_spot)

    p_bp = sub.add_parser("binance-perp")
    p_bp.add_argument("--symbol", default=None, help="Optional ticker e.g. BTC or ETHUSDT")
    p_bp.add_argument("--sort", choices=["volume", "funding"], default="volume")
    p_bp.add_argument("--limit", type=int, default=15)
    p_bp.set_defaults(func=cmd_binance_perp)

    args = parser.parse_args()
    try:
        args.func(args)
    except Exception as exc:
        print(json.dumps({"error": str(exc)}), file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
