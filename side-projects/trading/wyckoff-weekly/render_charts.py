#!/usr/bin/env python3
"""
生成 KevinZ 风格三张高密度深色专业诊断图：
1. 01_btc_daily_wyckoff.png   — BTC 日线威科夫量价结构 + 关键箱体边界 + 成交量/20日均量
2. 02_segment_vol_and_rs.png  — 上：分段日均量对比（占暴跌段%）；下：BTC/ETH/SOL 相对强弱曲线
3. 03_filter_dashboard.png    — 外部防伪滤镜体检（ETF 流向 + 永续年化费率 + 合约 OI）
"""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

plt.rcParams["font.sans-serif"] = ["PingFang SC", "Hiragino Sans GB", "Heiti SC", "Arial Unicode MS", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

BG = "#0D1117"
PANEL = "#161B22"
GRID = "#262C36"
TEXT = "#E6EDF3"
MUTED = "#8B949E"
GREEN = "#2ECC71"
RED = "#F85149"
AMBER = "#F2B84B"
BLUE = "#58A6FF"
PURPLE = "#BC8CFF"

BASE_DIR = Path(__file__).resolve().parent
SNAP_PATH = BASE_DIR / "data" / "2026-12-23-snapshot.json"
OUT_DIR = BASE_DIR / "charts" / "2026-12-23"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def style_ax(ax) -> None:
    ax.set_facecolor(PANEL)
    ax.tick_params(colors=MUTED, labelsize=9)
    ax.grid(True, color=GRID, linestyle="--", linewidth=0.6, alpha=0.7)
    for spine in ax.spines.values():
        spine.set_color(GRID)


def plot_chart1_wyckoff(data: dict) -> Path:
    btc = data["btc_daily"][-38:]  # 最近 38 天（涵盖 11/16 ~ 12/22）
    dates = [datetime.strptime(c["date"], "%Y-%m-%d") for c in btc]
    nums = mdates.date2num(dates)
    closes = [c["close"] for c in btc]
    vols = [c["vol"] for c in btc]

    # 20日均量（从全量算）
    full_vols = [c["vol"] for c in data["btc_daily"]]
    ma20_full = [
        sum(full_vols[max(0, i - 19) : i + 1]) / len(full_vols[max(0, i - 19) : i + 1])
        for i in range(len(full_vols))
    ]
    ma20 = ma20_full[-38:]

    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(12, 7.2), gridspec_kw={"height_ratios": [3.2, 1.2]}, sharex=True
    )
    fig.patch.set_facecolor(BG)
    style_ax(ax1)
    style_ax(ax2)

    # 中间区阴影（$42,450 - $48,002）
    ax1.axhspan(42450, 48002, color=AMBER, alpha=0.07, zorder=0)

    # K 线
    w = 0.58
    for x, c in zip(nums, btc):
        up = c["close"] >= c["open"]
        col = GREEN if up else RED
        ax1.plot([x, x], [c["low"], c["high"]], color=col, linewidth=1.2, zorder=2)
        low_b = min(c["open"], c["close"])
        h_b = max(abs(c["close"] - c["open"]), 80)
        ax1.add_patch(Rectangle((x - w / 2, low_b), w, h_b, facecolor=col, edgecolor=col, zorder=3))

    # 关键水平线
    levels = [
        (60000, RED, "--", "前箱体破位线 $60,000"),
        (51134, BLUE, "--", "AR上沿 / 50%半位 $51,134 (Plan B)"),
        (48002, AMBER, ":", "上周高点阻力 $48,002 (Plan A)"),
        (42450, PURPLE, ":", "ST二次测试低点 $42,450 (Plan C)"),
        (40788, RED, "-", "SC恐慌底线 $40,788"),
    ]
    for price, col, ls, label in levels:
        ax1.axhline(price, color=col, linestyle=ls, linewidth=1.1, alpha=0.9)
        ax1.text(
            nums[0] + 0.3,
            price + 320,
            label,
            color=col,
            fontsize=8.5,
            fontweight="bold",
            va="bottom",
            bbox=dict(boxstyle="round,pad=0.18", facecolor=BG, edgecolor="none", alpha=0.75),
        )

    # 标注已发生威科夫事件（仅标事实）
    by_date = {c["date"]: (x, c) for x, c in zip(nums, btc)}
    annotations = [
        ("2026-12-03", "SOW 放量破位\n(4.58x)", (0, 26), RED, "high"),
        ("2026-12-05", "SC $40,788\n(3.01x)", (0, -34), GREEN, "low"),
        ("2026-12-09", "AR $51,134", (0, 18), BLUE, "high"),
        ("2026-12-16", "ST $42,450\n(缩量26%)", (0, -32), PURPLE, "low"),
        ("2026-12-21", "周一吞没周末\n(-3.03%)", (-18, -32), AMBER, "low"),
    ]
    for d_str, txt, offset, col, field in annotations:
        if d_str in by_date:
            x, c = by_date[d_str]
            y = c[field]
            ax1.annotate(
                txt,
                xy=(x, y),
                xytext=offset,
                textcoords="offset points",
                color=col,
                fontsize=8.5,
                fontweight="bold",
                ha="center",
                arrowprops=dict(arrowstyle="->", color=col, lw=1.0),
                bbox=dict(boxstyle="round,pad=0.22", facecolor=BG, edgecolor=col, lw=0.7, alpha=0.9),
            )

    ax1.set_title(
        "图1｜BTC-USD 日线威科夫量价结构（Coinbase 现货 · 截至 2026-12-22）\n"
        "现价 $45,267 位于 Phase B 中间区（$42,450–$48,002 阴影）→ 严禁提前定性，空仓等边界",
        color=TEXT,
        fontsize=11.5,
        fontweight="bold",
        loc="left",
        pad=12,
    )
    ax1.set_ylabel("价格 (USD)", color=MUTED, fontsize=9.5)
    ax1.set_ylim(38000, 66500)

    # 成交量 + 周末灰色标注 + 20日均量
    for x, c in zip(nums, btc):
        if c["weekday"] >= 5:
            vcol = "#484F58"  # 周末地量灰
        else:
            vcol = GREEN if c["close"] >= c["open"] else RED
        ax2.bar(x, c["vol"], width=0.62, color=vcol, alpha=0.85, zorder=2)
    ax2.plot(nums, ma20, color=AMBER, linewidth=1.4, label="20日均量", zorder=3)
    ax2.set_ylabel("现货量 (BTC)", color=MUTED, fontsize=9.5)
    ax2.legend(loc="upper right", facecolor=BG, edgecolor=GRID, labelcolor=TEXT, fontsize=8.5)
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%m-%d"))
    ax2.xaxis.set_major_locator(mdates.DayLocator(interval=4))
    ax2.text(
        nums[0] + 0.3,
        max(vols) * 0.82,
        "灰色柱 = 周末交易日（0.24x~0.28x 地量噪音）",
        color=MUTED,
        fontsize=8.5,
    )

    out_path = OUT_DIR / "01_btc_daily_wyckoff.png"
    plt.tight_layout()
    plt.savefig(out_path, dpi=160, facecolor=BG)
    plt.close(fig)
    return out_path


def plot_chart2_seg_vol_and_rs(data: dict) -> Path:
    btc = data["btc_daily"]
    eth = data["eth_daily"]
    sol = data["sol_daily"]

    def seg_avg(start: str, end: str) -> float:
        arr = [c["vol"] for c in btc if start <= c["date"] <= end]
        return sum(arr) / len(arr) if arr else 0.0

    segs = [
        ("暴跌段\n12/03-05", seg_avg("2026-12-03", "2026-12-05"), RED),
        ("自然反弹 AR\n12/06-09", seg_avg("2026-12-06", "2026-12-09"), BLUE),
        ("二次下探 ST\n12/14-16", seg_avg("2026-12-14", "2026-12-16"), PURPLE),
        ("弱反抽(含周末)\n12/17-20", seg_avg("2026-12-17", "2026-12-20"), AMBER),
        ("周一承压\n12/21", seg_avg("2026-12-21", "2026-12-21"), "#FF7B72"),
    ]
    base_v = segs[0][1]

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(11.5, 7.2), gridspec_kw={"height_ratios": [1.05, 1.25]})
    fig.patch.set_facecolor(BG)
    style_ax(ax1)
    style_ax(ax2)

    # 上图：分段日均量
    labels = [s[0] for s in segs]
    vals = [s[1] for s in segs]
    cols = [s[2] for s in segs]
    bars = ax1.bar(labels, vals, color=cols, width=0.52, alpha=0.9)
    for bar, v in zip(bars, vals):
        pct = v / base_v * 100
        ax1.text(
            bar.get_x() + bar.get_width() / 2,
            v + base_v * 0.03,
            f"{v:,.0f} BTC\n({pct:.1f}%)",
            ha="center",
            va="bottom",
            color=TEXT,
            fontsize=9,
            fontweight="bold",
        )
    ax1.set_ylim(0, base_v * 1.28)
    ax1.set_ylabel("日均现货量 (BTC)", color=MUTED, fontsize=9.5)
    ax1.set_title(
        "图2｜分段日均量供需对比（上） & 跨币种相对强弱 BTC vs ETH vs SOL（下）",
        color=TEXT,
        fontsize=11.5,
        fontweight="bold",
        loc="left",
        pad=10,
    )

    # 下图：11-29 暴跌前至今归一化相对强弱
    def slice_from(arr, start="2026-11-29"):
        sub = [c for c in arr if c["date"] >= start]
        b0 = sub[0]["close"]
        return [datetime.strptime(c["date"], "%Y-%m-%d") for c in sub], [(c["close"] / b0 - 1) * 100 for c in sub]

    d_b, r_b = slice_from(btc)
    d_e, r_e = slice_from(eth)
    d_s, r_s = slice_from(sol)

    ax2.axhline(0, color=MUTED, linestyle="--", linewidth=0.8, alpha=0.7)
    ax2.plot(d_e, r_e, color=GREEN, linewidth=2.2, label=f"ETH（最强 {r_e[-1]:+.1f}%）")
    ax2.plot(d_s, r_s, color=BLUE, linewidth=2.0, label=f"SOL（居中 {r_s[-1]:+.1f}%）")
    ax2.plot(d_b, r_b, color=RED, linewidth=2.2, label=f"BTC（最弱 {r_b[-1]:+.1f}%）")
    ax2.set_ylabel("相对 11-29 涨跌幅 (%)", color=MUTED, fontsize=9.5)
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%m-%d"))
    ax2.xaxis.set_major_locator(mdates.DayLocator(interval=3))
    ax2.legend(loc="lower left", facecolor=BG, edgecolor=GRID, labelcolor=TEXT, fontsize=9.5)
    ax2.text(
        d_b[0],
        min(r_b) - 1.5,
        "威科夫强弱铁律：若触发 Plan B 转多优先选 ETH；若触发 Plan A/C 做空优先盯 BTC",
        color=AMBER,
        fontsize=9,
        fontweight="bold",
    )

    out_path = OUT_DIR / "02_segment_vol_and_rs.png"
    plt.tight_layout()
    plt.savefig(out_path, dpi=160, facecolor=BG)
    plt.close(fig)
    return out_path


def plot_chart3_filters(data: dict) -> Path:
    frs = data["okx_funding"]
    ois = data["okx_oi"]

    fig, (ax1, ax2, ax3) = plt.subplots(
        3, 1, figsize=(11.5, 7.6), gridspec_kw={"height_ratios": [1.0, 1.0, 1.0]}
    )
    fig.patch.set_facecolor(BG)
    for ax in (ax1, ax2, ax3):
        style_ax(ax)

    # 1. 美国 BTC 现货 ETF 周净流向（实测 Farside / SoSoValue 数据）
    etf_labels = ["12/07-12/11 周\n(反弹流入)", "12/14-12/18 周\n(重回大幅流出)", "12/21 单日\n(周一继续失血)"]
    etf_vals = [571.3, -902.4, -216.6]
    etf_cols = [GREEN if v >= 0 else RED for v in etf_vals]
    bars = ax1.bar(etf_labels, etf_vals, color=etf_cols, width=0.45, alpha=0.9)
    ax1.axhline(0, color=MUTED, linewidth=0.8)
    for bar, v in zip(bars, etf_vals):
        y_pos = v + (45 if v >= 0 else -110)
        ax1.text(
            bar.get_x() + bar.get_width() / 2,
            y_pos,
            f"{v:+.1f}M USD",
            ha="center",
            color=TEXT,
            fontsize=9.5,
            fontweight="bold",
        )
    ax1.set_ylim(-1150, 800)
    ax1.set_ylabel("净流向 ($M)", color=MUTED, fontsize=9)
    ax1.set_title(
        "图3｜Crypto 外部防伪滤镜体检（总评：[黄红灯] — 否决盲目左侧抄底）",
        color=TEXT,
        fontsize=11.5,
        fontweight="bold",
        loc="left",
        pad=10,
    )

    # 2. OKX BTC 永续年化资金费率
    from datetime import timezone
    fr_dates = [datetime.fromtimestamp(x["ts"] / 1000, tz=timezone.utc) for x in frs]
    fr_vals = [x["apr_pct"] for x in frs]
    ax2.axhline(0, color=MUTED, linewidth=0.8)
    ax2.axhline(10, color=RED, linestyle="--", linewidth=0.8, alpha=0.7)
    ax2.plot(fr_dates, fr_vals, color=AMBER, linewidth=1.6, label=f"OKX 永续年化费率（最新 {fr_vals[-1]:+.2f}%）")
    ax2.fill_between(fr_dates, fr_vals, 0, where=[v >= 0 for v in fr_vals], color=AMBER, alpha=0.18)
    ax2.fill_between(fr_dates, fr_vals, 0, where=[v < 0 for v in fr_vals], color=GREEN, alpha=0.18)
    ax2.set_ylabel("年化费率 (%)", color=MUTED, fontsize=9)
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%m-%d"))
    ax2.legend(loc="upper left", facecolor=BG, edgecolor=GRID, labelcolor=TEXT, fontsize=8.8)

    # 3. OKX BTC 合约 OI
    oi_dates = [datetime.strptime(x["date"], "%Y-%m-%d") for x in ois]
    oi_vals = [x["oi_usd"] / 1e9 for x in ois]
    ax3.plot(oi_dates, oi_vals, color=BLUE, linewidth=2.0, marker="o", markersize=3.5, label=f"OKX BTC 合约 OI（最新 ${oi_vals[-1]:.2f}B）")
    ax3.fill_between(oi_dates, oi_vals, min(oi_vals) * 0.92, color=BLUE, alpha=0.14)
    ax3.set_ylabel("OI ($B)", color=MUTED, fontsize=9)
    ax3.xaxis.set_major_formatter(mdates.DateFormatter("%m-%d"))
    ax3.legend(loc="upper left", facecolor=BG, edgecolor=GRID, labelcolor=TEXT, fontsize=8.8)

    out_path = OUT_DIR / "03_filter_dashboard.png"
    plt.tight_layout()
    plt.savefig(out_path, dpi=160, facecolor=BG)
    plt.close(fig)
    return out_path


def main() -> None:
    data = json.loads(SNAP_PATH.read_text(encoding="utf-8"))
    p1 = plot_chart1_wyckoff(data)
    p2 = plot_chart2_seg_vol_and_rs(data)
    p3 = plot_chart3_filters(data)
    print("Generated charts:")
    for p in (p1, p2, p3):
        print(" -", p)


if __name__ == "__main__":
    main()
