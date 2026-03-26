# signals.py

def check_scan_filter(ticker: dict, oi_growth_1h_pct: float, params: dict) -> bool:
    """L1 扫描过滤：初步筛选候选币"""
    p = params["scan"]
    volume = float(ticker["quoteVolume"])
    price_change = float(ticker["priceChangePercent"])

    if not (p["volume_24h_min_usdt"] <= volume <= p["volume_24h_max_usdt"]):
        return False
    if not (p["price_change_24h_min_pct"] <= price_change <= p["price_change_24h_max_pct"]):
        return False
    if oi_growth_1h_pct < p["oi_growth_1h_pct"]:
        return False
    return True


def check_long_entry(
    oi_growth_2h_pct: float,
    price_change_2h_pct: float,
    funding_rate: float,
    volume_vs_avg: float,
    params: dict
) -> bool:
    """L2 做多入场信号：OI 先于价格涨，费率正常，量放大"""
    p = params["long_entry"]

    if oi_growth_2h_pct < p["oi_growth_2h_pct"]:
        return False
    # 价格未上涨时跳过 OI/价格 领先比率检验：OI涨但价格未动，可能是早期吸筹（看涨）
    if price_change_2h_pct > 0:
        ratio = oi_growth_2h_pct / price_change_2h_pct
        if ratio < p["oi_ahead_ratio"]:
            return False
    if funding_rate > p["funding_rate_max"]:
        return False
    if volume_vs_avg < p["volume_vs_avg_ratio"]:
        return False
    return True


def check_short_entry(
    funding_now: float,
    funding_prev: float,
    oi_change_pct: float,
    price_rise_from_launch_pct: float,
    params: dict
) -> bool:
    """L3/L4 做空入场信号：费率从极端负值回升 + OI 大变化 + 涨幅够大"""
    p = params["short_entry"]

    if funding_prev > p["funding_extreme_negative"]:
        return False  # 之前没到极端负值
    recovery = funding_now - funding_prev
    if recovery < p["funding_recovery_delta"]:
        return False  # 回升幅度不够
    if oi_change_pct < p["oi_big_change_pct"]:
        return False
    if price_rise_from_launch_pct < p["price_rise_from_launch_pct"]:
        return False
    return True


def format_alert(symbol: str, level: str, price: float,
                 funding_rate: float, oi_usdt: float,
                 extra: dict = None) -> str:
    """格式化播报消息"""
    level_emoji = {"L1": "⚪", "L2": "🟢", "L3": "🟡", "L4": "🔴"}
    emoji = level_emoji.get(level, "⚪")
    lines = [
        f"{emoji} {symbol} [{level}]",
        f"价格: ${price:.4f}  |  资金费率: {funding_rate*100:.4f}%/8h",
        f"OI: ${oi_usdt/1e6:.1f}M",
    ]
    if extra:
        for k, v in extra.items():
            lines.append(f"{k}: {v}")
    return "\n".join(lines)
