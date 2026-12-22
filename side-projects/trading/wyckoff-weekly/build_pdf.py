#!/usr/bin/env python3
"""
生成浅色机构研报风《BTC 威科夫量价周报》PDF（HTML/CSS + 浅色高清图 + Chrome Headless）。
"""

from __future__ import annotations

import base64
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

plt.rcParams["font.sans-serif"] = ["PingFang SC", "Hiragino Sans GB", "Heiti SC", "Arial Unicode MS", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

# 浅色券商/杂志研报配色
BG = "#FFFFFF"
PANEL = "#F8FAFC"
GRID = "#E2E8F0"
TEXT = "#0F172A"
MUTED = "#64748B"
GREEN = "#059669"
RED = "#DC2626"
AMBER = "#D97706"
BLUE = "#2563EB"
PURPLE = "#7C3AED"

BASE_DIR = Path(__file__).resolve().parent
SNAP_PATH = BASE_DIR / "data" / "2026-12-23-snapshot.json"
CHART_DIR = BASE_DIR / "charts" / "2026-12-23-light"
OUT_DIR = BASE_DIR / "reports"
CHART_DIR.mkdir(parents=True, exist_ok=True)
OUT_DIR.mkdir(parents=True, exist_ok=True)

CHROME_BIN = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def style_ax(ax) -> None:
    ax.set_facecolor(PANEL)
    ax.tick_params(colors=MUTED, labelsize=8.8)
    ax.grid(True, color=GRID, linestyle="--", linewidth=0.7, alpha=0.9)
    for spine in ax.spines.values():
        spine.set_color("#CBD5E1")
        spine.set_linewidth(0.8)


def render_light_charts(data: dict) -> dict[str, Path]:
    paths: dict[str, Path] = {}

    # ---------- 图 1：BTC 日线威科夫量价结构 ----------
    btc = data["btc_daily"][-38:]
    dates = [datetime.strptime(c["date"], "%Y-%m-%d") for c in btc]
    nums = mdates.date2num(dates)
    full_vols = [c["vol"] for c in data["btc_daily"]]
    ma20 = [
        sum(full_vols[max(0, i - 19) : i + 1]) / len(full_vols[max(0, i - 19) : i + 1])
        for i in range(len(full_vols))
    ][-38:]

    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(11.2, 6.2), gridspec_kw={"height_ratios": [3.3, 1.15]}, sharex=True
    )
    fig.patch.set_facecolor(BG)
    style_ax(ax1)
    style_ax(ax2)

    ax1.axhspan(42450, 48002, color="#FEF3C7", alpha=0.55, zorder=0)

    w = 0.56
    for x, c in zip(nums, btc):
        col = GREEN if c["close"] >= c["open"] else RED
        ax1.plot([x, x], [c["low"], c["high"]], color=col, linewidth=1.15, zorder=2)
        low_b = min(c["open"], c["close"])
        h_b = max(abs(c["close"] - c["open"]), 90)
        ax1.add_patch(Rectangle((x - w / 2, low_b), w, h_b, facecolor=col, edgecolor=col, zorder=3))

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
            nums[0] + 0.25,
            price + 340,
            label,
            color=col,
            fontsize=8.3,
            fontweight="bold",
            va="bottom",
            bbox=dict(boxstyle="round,pad=0.16", facecolor=BG, edgecolor="none", alpha=0.88),
        )

    by_date = {c["date"]: (x, c) for x, c in zip(nums, btc)}
    annots = [
        ("2026-12-03", "SOW 放量破位\n(4.58x)", (0, 24), RED, "high"),
        ("2026-12-05", "SC $40,788\n(3.01x)", (0, -32), GREEN, "low"),
        ("2026-12-09", "AR $51,134", (0, 16), BLUE, "high"),
        ("2026-12-16", "ST $42,450\n(缩量26%)", (0, -30), PURPLE, "low"),
        ("2026-12-21", "周一吞没周末\n(-3.03%)", (-14, -30), AMBER, "low"),
    ]
    for d_str, txt, offset, col, field in annots:
        if d_str in by_date:
            x, c = by_date[d_str]
            ax1.annotate(
                txt,
                xy=(x, c[field]),
                xytext=offset,
                textcoords="offset points",
                color=col,
                fontsize=8.2,
                fontweight="bold",
                ha="center",
                arrowprops=dict(arrowstyle="->", color=col, lw=1.0),
                bbox=dict(boxstyle="round,pad=0.22", facecolor=BG, edgecolor=col, lw=0.8, alpha=0.96),
            )

    ax1.set_ylabel("价格 (USD)", color=MUTED, fontsize=9)
    ax1.set_ylim(37800, 66500)

    for x, c in zip(nums, btc):
        vcol = "#CBD5E1" if c["weekday"] >= 5 else (GREEN if c["close"] >= c["open"] else RED)
        ax2.bar(x, c["vol"], width=0.6, color=vcol, alpha=0.88, zorder=2)
    ax2.plot(nums, ma20, color=AMBER, linewidth=1.4, label="20日均量", zorder=3)
    ax2.set_ylabel("现货量 (BTC)", color=MUTED, fontsize=9)
    ax2.legend(loc="upper right", facecolor=BG, edgecolor=GRID, labelcolor=TEXT, fontsize=8.3)
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%m-%d"))
    ax2.xaxis.set_major_locator(mdates.DayLocator(interval=4))
    ax2.text(nums[0] + 0.3, max(c["vol"] for c in btc) * 0.80, "浅灰柱 = 周末地量交易日（0.24x~0.28x）", color=MUTED, fontsize=8.2)

    p1 = CHART_DIR / "01_wyckoff.png"
    plt.tight_layout()
    plt.savefig(p1, dpi=180, facecolor=BG)
    plt.close(fig)
    paths["c1"] = p1

    # ---------- 图 2：分段日均量 & 跨币种强弱 ----------
    btc_all, eth_all, sol_all = data["btc_daily"], data["eth_daily"], data["sol_daily"]

    def seg_avg(start: str, end: str) -> float:
        arr = [c["vol"] for c in btc_all if start <= c["date"] <= end]
        return sum(arr) / len(arr) if arr else 0.0

    segs = [
        ("暴跌段\n12/03-05", seg_avg("2026-12-03", "2026-12-05"), RED),
        ("自然反弹 AR\n12/06-09", seg_avg("2026-12-06", "2026-12-09"), BLUE),
        ("二次下探 ST\n12/14-16", seg_avg("2026-12-14", "2026-12-16"), PURPLE),
        ("弱反抽(含周末)\n12/17-20", seg_avg("2026-12-17", "2026-12-20"), AMBER),
        ("周一承压\n12/21", seg_avg("2026-12-21", "2026-12-21"), "#EF4444"),
    ]
    base_v = segs[0][1]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.1), gridspec_kw={"width_ratios": [1.0, 1.15]})
    fig.patch.set_facecolor(BG)
    style_ax(ax1)
    style_ax(ax2)

    bars = ax1.bar([s[0] for s in segs], [s[1] for s in segs], color=[s[2] for s in segs], width=0.52, alpha=0.88)
    for bar, (_, v, _) in zip(bars, segs):
        ax1.text(
            bar.get_x() + bar.get_width() / 2,
            v + base_v * 0.03,
            f"{v:,.0f}\n({v/base_v*100:.0f}%)",
            ha="center",
            va="bottom",
            color=TEXT,
            fontsize=8.2,
            fontweight="bold",
        )
    ax1.set_ylim(0, base_v * 1.28)
    ax1.set_title("分段日均现货量（占暴跌段比例）", color=TEXT, fontsize=10, fontweight="bold", pad=8)
    ax1.set_ylabel("BTC / 日", color=MUTED, fontsize=8.8)
    ax1.tick_params(axis="x", labelsize=7.8)

    def slice_from(arr, start="2026-11-29"):
        sub = [c for c in arr if c["date"] >= start]
        b0 = sub[0]["close"]
        return [datetime.strptime(c["date"], "%Y-%m-%d") for c in sub], [(c["close"] / b0 - 1) * 100 for c in sub]

    d_b, r_b = slice_from(btc_all)
    d_e, r_e = slice_from(eth_all)
    d_s, r_s = slice_from(sol_all)
    ax2.axhline(0, color=MUTED, linestyle="--", linewidth=0.8)
    ax2.plot(d_e, r_e, color=GREEN, linewidth=2.1, label=f"ETH 最强 ({r_e[-1]:+.1f}%)")
    ax2.plot(d_s, r_s, color=BLUE, linewidth=1.9, label=f"SOL 居中 ({r_s[-1]:+.1f}%)")
    ax2.plot(d_b, r_b, color=RED, linewidth=2.1, label=f"BTC 最弱 ({r_b[-1]:+.1f}%)")
    ax2.set_title("相对强弱对比（11/29 暴跌前至今）", color=TEXT, fontsize=10, fontweight="bold", pad=8)
    ax2.set_ylabel("累计涨跌幅 (%)", color=MUTED, fontsize=8.8)
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%m-%d"))
    ax2.xaxis.set_major_locator(mdates.DayLocator(interval=5))
    ax2.legend(loc="lower left", facecolor=BG, edgecolor=GRID, labelcolor=TEXT, fontsize=8.3)

    p2 = CHART_DIR / "02_vol_rs.png"
    plt.tight_layout()
    plt.savefig(p2, dpi=180, facecolor=BG)
    plt.close(fig)
    paths["c2"] = p2

    # ---------- 图 3：外部防伪滤镜三联 ----------
    frs = data["okx_funding"]
    ois = data["okx_oi"]
    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(11.2, 3.5))
    fig.patch.set_facecolor(BG)
    for ax in (ax1, ax2, ax3):
        style_ax(ax)

    etf_labels = ["12/07-11\n周净流入", "12/14-18\n周净流出", "12/21\n周一单日"]
    etf_vals = [571.3, -902.4, -216.6]
    bars = ax1.bar(etf_labels, etf_vals, color=[GREEN if v >= 0 else RED for v in etf_vals], width=0.5, alpha=0.88)
    ax1.axhline(0, color=MUTED, linewidth=0.8)
    for bar, v in zip(bars, etf_vals):
        ax1.text(
            bar.get_x() + bar.get_width() / 2,
            v + (45 if v >= 0 else -125),
            f"{v:+.0f}M",
            ha="center",
            color=TEXT,
            fontsize=8.2,
            fontweight="bold",
        )
    ax1.set_ylim(-1150, 820)
    ax1.set_title("美国 BTC 现货 ETF ($M)", color=TEXT, fontsize=9.5, fontweight="bold", pad=8)
    ax1.tick_params(axis="x", labelsize=8)

    fr_dates = [datetime.fromtimestamp(x["ts"] / 1000, tz=timezone.utc) for x in frs]
    fr_vals = [x["apr_pct"] for x in frs]
    ax2.axhline(0, color=MUTED, linewidth=0.8)
    ax2.plot(fr_dates, fr_vals, color=AMBER, linewidth=1.6)
    ax2.fill_between(fr_dates, fr_vals, 0, where=[v >= 0 for v in fr_vals], color="#FEF3C7", alpha=0.8)
    ax2.set_title(f"OKX 永续年化费率 ({fr_vals[-1]:+.1f}%)", color=TEXT, fontsize=9.5, fontweight="bold", pad=8)
    ax2.xaxis.set_major_formatter(mdates.DateFormatter("%m-%d"))
    ax2.xaxis.set_major_locator(mdates.DayLocator(interval=6))

    oi_dates = [datetime.strptime(x["date"], "%Y-%m-%d") for x in ois]
    oi_vals = [x["oi_usd"] / 1e9 for x in ois]
    ax3.plot(oi_dates, oi_vals, color=BLUE, linewidth=1.8, marker="o", markersize=2.8)
    ax3.fill_between(oi_dates, oi_vals, min(oi_vals) * 0.94, color="#DBEAFE", alpha=0.6)
    ax3.set_title(f"OKX BTC 合约 OI (${oi_vals[-1]:.2f}B)", color=TEXT, fontsize=9.5, fontweight="bold", pad=8)
    ax3.xaxis.set_major_formatter(mdates.DateFormatter("%m-%d"))
    ax3.xaxis.set_major_locator(mdates.DayLocator(interval=8))

    p3 = CHART_DIR / "03_filters.png"
    plt.tight_layout()
    plt.savefig(p3, dpi=180, facecolor=BG)
    plt.close(fig)
    paths["c3"] = p3

    return paths


def img_to_data_uri(path: Path) -> str:
    b64 = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:image/png;base64,{b64}"


def build_html(charts: dict[str, Path]) -> str:
    c1 = img_to_data_uri(charts["c1"])
    c2 = img_to_data_uri(charts["c2"])
    c3 = img_to_data_uri(charts["c3"])

    return f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<title>BTC 威科夫量价周报｜2026-12-23</title>
<style>
  @page {{
    size: A4 portrait;
    margin: 14mm 14mm 15mm 14mm;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    font-family: "PingFang SC", "Hiragino Sans GB", -apple-system, BlinkMacSystemFont, sans-serif;
    color: #0F172A;
    background: #FFFFFF;
    margin: 0;
    padding: 0;
    font-size: 10.5pt;
    line-height: 1.55;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }}
  .header {{
    border-top: 4px solid #1E293B;
    padding-top: 12px;
    margin-bottom: 16px;
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
    border-bottom: 1px solid #E2E8F0;
    padding-bottom: 10px;
  }}
  .header h1 {{
    font-size: 19pt;
    margin: 0 0 4px 0;
    letter-spacing: -0.3px;
    color: #0F172A;
  }}
  .subtitle {{
    font-size: 9pt;
    color: #64748B;
    margin: 0;
  }}
  .meta-right {{
    text-align: right;
    font-size: 8.5pt;
    color: #475569;
    line-height: 1.45;
  }}
  .kpi-grid {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 10px;
    margin-bottom: 16px;
  }}
  .kpi {{
    background: #F8FAFC;
    border: 1px solid #E2E8F0;
    border-radius: 6px;
    padding: 9px 11px;
  }}
  .kpi-label {{
    font-size: 8pt;
    color: #64748B;
    margin-bottom: 3px;
  }}
  .kpi-val {{
    font-size: 11.5pt;
    font-weight: 700;
    color: #0F172A;
  }}
  .kpi-sub {{
    font-size: 7.8pt;
    color: #64748B;
    margin-top: 2px;
  }}
  .badge {{
    display: inline-block;
    padding: 1.5px 7px;
    border-radius: 999px;
    font-size: 8pt;
    font-weight: 600;
  }}
  .b-red {{ background: #FEE2E2; color: #B91C1C; }}
  .b-amber {{ background: #FEF3C7; color: #B45309; }}
  .b-green {{ background: #D1FAE5; color: #047857; }}
  .b-slate {{ background: #E2E8F0; color: #334155; }}
  .section {{
    margin-bottom: 15px;
    break-inside: avoid;
  }}
  h2 {{
    font-size: 12pt;
    color: #0F172A;
    border-left: 3.5px solid #2563EB;
    padding-left: 8px;
    margin: 14px 0 8px 0;
  }}
  .callout {{
    background: #F8FAFC;
    border-left: 3px solid #D97706;
    padding: 8px 12px;
    font-size: 9.4pt;
    color: #334155;
    margin: 8px 0 12px 0;
    border-radius: 0 4px 4px 0;
  }}
  table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 8.8pt;
    margin: 6px 0 10px 0;
  }}
  th {{
    background: #F1F5F9;
    color: #334155;
    font-weight: 600;
    text-align: left;
    padding: 6px 8px;
    border-bottom: 1.5px solid #CBD5E1;
  }}
  td {{
    padding: 6px 8px;
    border-bottom: 1px solid #E2E8F0;
    vertical-align: top;
  }}
  .num {{
    text-align: right;
    font-variant-numeric: tabular-nums;
    font-family: "SF Mono", Menlo, monospace;
    font-size: 8.4pt;
  }}
  .chart-box {{
    margin: 8px 0 10px 0;
    border: 1px solid #E2E8F0;
    border-radius: 6px;
    padding: 8px;
    background: #FFFFFF;
    break-inside: avoid;
  }}
  .chart-box img {{
    width: 100%;
    height: auto;
    display: block;
  }}
  .chart-cap {{
    font-size: 8pt;
    color: #64748B;
    margin-top: 5px;
    text-align: center;
  }}
  .page-break {{ page-break-before: always; }}
  .alarms {{
    display: grid;
    grid-template-columns: repeat(5, 1fr);
    gap: 8px;
    margin: 8px 0 10px 0;
  }}
  .alarm-card {{
    background: #F8FAFC;
    border: 1px solid #CBD5E1;
    border-radius: 5px;
    padding: 6px 8px;
    text-align: center;
  }}
  .alarm-px {{
    font-family: "SF Mono", Menlo, monospace;
    font-weight: 700;
    font-size: 10pt;
    color: #0F172A;
  }}
  .alarm-lbl {{
    font-size: 7.5pt;
    color: #64748B;
    margin-top: 2px;
  }}
  .rules {{
    background: #FFFBEB;
    border: 1px solid #FDE68A;
    border-radius: 6px;
    padding: 9px 12px;
    font-size: 9pt;
    color: #78350F;
  }}
  .rules ul {{ margin: 4px 0 0 16px; padding: 0; }}
  .rules li {{ margin-bottom: 3px; }}
  .footer {{
    margin-top: 14px;
    padding-top: 8px;
    border-top: 1px solid #E2E8F0;
    font-size: 7.8pt;
    color: #94A3B8;
    display: flex;
    justify-content: space-between;
  }}
</style>
</head>
<body>

<div class="header">
  <div>
    <h1>BTC 威科夫量价周报</h1>
    <p class="subtitle">用证据代替观点 · 用条件代替预测 · 用风险预算约束行动 · 用复盘承认错误</p>
  </div>
  <div class="meta-right">
    <strong>2026-12-23｜第 1 期（试刊）</strong><br/>
    数据源：Coinbase 现货 · OKX/HL 永续 · Farside ETF
  </div>
</div>

<div class="kpi-grid">
  <div class="kpi">
    <div class="kpi-label">当前执行动作</div>
    <div class="kpi-val" style="color:#B45309;">空仓观望</div>
    <div class="kpi-sub">现价 $45,267 处中间区</div>
  </div>
  <div class="kpi">
    <div class="kpi-label">威科夫阶段（周/日）</div>
    <div class="kpi-val">Phase B 偏空</div>
    <div class="kpi-sub">箱体 $40,788 – $51,134</div>
  </div>
  <div class="kpi">
    <div class="kpi-label">外部防伪滤镜</div>
    <div class="kpi-val"><span class="badge b-red">黄红灯</span></div>
    <div class="kpi-sub">否决盲目左侧抄底</div>
  </div>
  <div class="kpi">
    <div class="kpi-label">跨币种相对强弱</div>
    <div class="kpi-val">ETH &gt; SOL &gt; BTC</div>
    <div class="kpi-sub">做多选 ETH｜做空盯 BTC</div>
  </div>
</div>

<div class="section">
  <h2>一、结构演变复盘（试刊基线）</h2>
  <table>
    <thead>
      <tr>
        <th style="width:16%;">日期区间</th>
        <th style="width:24%;">威科夫事实事件</th>
        <th style="width:32%;">量价硬证据</th>
        <th style="width:28%;">纪律复盘要点</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><strong>12/03 – 12/05</strong></td>
        <td>SOW 破位 + SC 恐慌底</td>
        <td>放天量跌破 $60,000，3日均量 68,088 BTC（3.0x–4.6x），底 $40,788</td>
        <td>确立周线破位，开启新箱体构建</td>
      </tr>
      <tr>
        <td><strong>12/09</strong></td>
        <td>自然反弹 AR 见顶</td>
        <td>缩量反抽至 $51,134，精准止步暴跌段 50% 半位（$51,113）</td>
        <td>确认箱体上沿有效阻力</td>
      </tr>
      <tr>
        <td><strong>12/14 – 12/16</strong></td>
        <td>二次下探 ST 守底</td>
        <td>探底 $42,450，3日均量缩至 18,108 BTC（占暴跌段 26.6%）</td>
        <td>恐慌抛压减轻，但未见多头接盘</td>
      </tr>
      <tr>
        <td><strong>12/19 – 12/21</strong></td>
        <td>周末虚拉 → 周一吞没</td>
        <td>周末 0.28x 地量虚拉至 $47,438；12/21 美盘 -3.03% 砸回 $44,424</td>
        <td>验证“剔除周末地量假动作”铁律</td>
      </tr>
    </tbody>
  </table>
</div>

<div class="section">
  <h2>二、BTC 日线威科夫量价结构（只标已发生事实）</h2>
  <div class="chart-box">
    <img src="{c1}" alt="BTC Wyckoff Daily" />
    <div class="chart-cap">图 1｜Coinbase BTC-USD 日线 K 线与成交量（截至 2026-12-22 UTC）。浅黄阴影区为当前中间震荡区（$42,450 – $48,002）。</div>
  </div>
</div>

<div class="page-break"></div>

<div class="section">
  <h2>三、分段日均量供需尺子 &amp; 跨币种强弱对比</h2>
  <div class="callout">
    <strong>核心读盘</strong>：ST 缩量到暴跌段的 <strong>26.6%</strong> 说明空头暂缓砸盘，但随后 4 天反抽均量仅 <strong>15.6%</strong>（不足下探量一半），买盘明显缺席。跨币种维度 <strong>ETH（-11.2%）显著强于 BTC（-24.5%）</strong>，严格执行“做多选最强、做空盯最弱”。
  </div>
  <div class="chart-box">
    <img src="{c2}" alt="Segment Volume and Relative Strength" />
    <div class="chart-cap">图 2｜左：BTC 各波段日均现货量占比；右：11/29 暴跌前至今 BTC / ETH / SOL 归一化相对强弱。</div>
  </div>
  <table>
    <thead>
      <tr>
        <th>标的</th>
        <th class="num">现价 (12-22)</th>
        <th class="num">近 7 日</th>
        <th class="num">11-29 至今</th>
        <th class="num">12-05 低点至今</th>
        <th>强弱评级</th>
        <th>选标策略</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><strong>ETH</strong></td>
        <td class="num">$1,469.73</td>
        <td class="num" style="color:#059669;">+6.58%</td>
        <td class="num"><strong>-11.17%</strong></td>
        <td class="num" style="color:#059669;"><strong>+18.45%</strong></td>
        <td><span class="badge b-green">最强</span></td>
        <td>触发 Plan B 转多时<strong>首选</strong></td>
      </tr>
      <tr>
        <td><strong>SOL</strong></td>
        <td class="num">$57.34</td>
        <td class="num" style="color:#059669;">+4.58%</td>
        <td class="num">-19.59%</td>
        <td class="num">+8.25%</td>
        <td><span class="badge b-slate">居中</span></td>
        <td>反弹偏弱，破位空备选</td>
      </tr>
      <tr>
        <td><strong>BTC</strong></td>
        <td class="num">$45,267.37</td>
        <td class="num" style="color:#059669;">+2.33%</td>
        <td class="num" style="color:#DC2626;"><strong>-24.48%</strong></td>
        <td class="num">+10.98%</td>
        <td><span class="badge b-red">最弱</span></td>
        <td>触发 Plan A / C 做空时<strong>首选</strong></td>
      </tr>
    </tbody>
  </table>
</div>

<div class="section">
  <h2>四、外部防伪滤镜体检（仅行使降仓 / 否决权）</h2>
  <div class="chart-box">
    <img src="{c3}" alt="External Filter Dashboard" />
    <div class="chart-cap">图 3｜左：美国 BTC 现货 ETF 净流向；中：OKX 永续年化资金费率；右：OKX BTC 合约 OI 走势。</div>
  </div>
  <table>
    <thead>
      <tr>
        <th style="width:18%;">滤镜维度</th>
        <th style="width:38%;">最新实测数据</th>
        <th style="width:12%;">状态灯</th>
        <th style="width:32%;">交易含义</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><strong>美国现货 ETF</strong></td>
        <td>上周净流出 <strong>-$902.4M</strong>；12/21 周一再流出 <strong>-$216.6M</strong>（IBIT/FBTC 主导）</td>
        <td><span class="badge b-red">红灯</span></td>
        <td>机构筹码持续撤出，直接压制 BTC 相对强弱</td>
      </tr>
      <tr>
        <td><strong>永续资金费率</strong></td>
        <td>OKX 最新年化 <strong>+7.08%</strong>（7日均值 +4.20%）；Hyperliquid <strong>+4.20%</strong></td>
        <td><span class="badge b-amber">黄灯</span></td>
        <td>大跌中仍维持正费率，多头抄底杠杆未恐慌出清</td>
      </tr>
      <tr>
        <td><strong>合约 OI</strong></td>
        <td>OKX BTC OI <strong>$2.19B</strong>（7日 +1.58%）；Hyperliquid <strong>$2.11B</strong></td>
        <td><span class="badge b-amber">黄灯</span></td>
        <td>未见深度去杠杆，下方仍存在清算燃料</td>
      </tr>
    </tbody>
  </table>
</div>

<div class="page-break"></div>

<div class="section">
  <h2>五、三套互斥条件单状态机（2R 盈亏比红线）</h2>
  <div class="callout">
    当前现价 <strong>$45,267</strong> 位于 <strong>$42,450 – $48,002 中间区</strong>，严格保持 <strong>空仓观望</strong>。以下三套剧本互斥，仅当价格触及边界并满足确认条件时执行其一。
  </div>
  <table>
    <thead>
      <tr>
        <th style="width:16%;">剧本</th>
        <th style="width:30%;">触发条件（必须同时满足）</th>
        <th style="width:18%;">标的与入场区</th>
        <th style="width:16%;">结构止损 (1R)</th>
        <th style="width:20%;">目标与盈亏比</th>
      </tr>
    </thead>
    <tbody>
      <tr>
        <td><strong>Plan A</strong><br/><span class="badge b-red">主计划 · 空</span></td>
        <td>反抽至 <strong>$47,500–$48,200</strong> 阻力带出现缩量滞涨或假突破收回</td>
        <td>做空 <strong>BTC</strong><br/>$47,800 附近</td>
        <td><strong>$49,500</strong><br/>(R ≈ $1,700)</td>
        <td>T1 $42,500 (<strong>3.1R</strong>)<br/>T2 $40,800 (<strong>4.1R</strong>)</td>
      </tr>
      <tr>
        <td><strong>Plan B</strong><br/><span class="badge b-green">反手 · 多</span></td>
        <td><strong>正式日线放量站稳 $51,134 上方</strong> + 现货 ETF 净流向连续转正</td>
        <td>回踩 LPS 接多<br/><strong>优先配 ETH</strong></td>
        <td><strong>$47,800</strong><br/>(R ≈ $2,200)</td>
        <td>$58,000+<br/>(<strong>≥ 3.5R</strong>，不追高)</td>
      </tr>
      <tr>
        <td><strong>Plan C</strong><br/><span class="badge b-amber">破位 · 空</span></td>
        <td>放量有效收破 <strong>$42,450</strong>（或 $40,788），等缩量反抽 $42,450 不过（LPSY）</td>
        <td>做空 <strong>BTC / SOL</strong><br/>$42,200 附近</td>
        <td><strong>$44,200</strong><br/>(R ≈ $2,000)</td>
        <td>$36,000–$37,000<br/>(<strong>≥ 2.6R</strong>)</td>
      </tr>
    </tbody>
  </table>
</div>

<div class="section">
  <h2>六、5 个必设闹钟价位 &amp; 2 条保命纪律</h2>
  <div class="alarms">
    <div class="alarm-card">
      <div class="alarm-px">$60,000</div>
      <div class="alarm-lbl">周线偏空证伪线</div>
    </div>
    <div class="alarm-card">
      <div class="alarm-px">$51,134</div>
      <div class="alarm-lbl">AR 上沿 / Plan B</div>
    </div>
    <div class="alarm-card">
      <div class="alarm-px">$48,002</div>
      <div class="alarm-lbl">阻力带 / Plan A</div>
    </div>
    <div class="alarm-card">
      <div class="alarm-px">$42,450</div>
      <div class="alarm-lbl">ST 防线 / Plan C</div>
    </div>
    <div class="alarm-card">
      <div class="alarm-px">$40,788</div>
      <div class="alarm-lbl">SC 恐慌底线</div>
    </div>
  </div>
  <div class="rules">
    <strong>保命纪律（红线不可破）</strong>
    <ul>
      <li><strong>中间区与周末禁开新仓</strong>：$42,450 – $48,002 中间区及圣诞周/周末地量薄盘口一律观望，拒绝来回扫损。</li>
      <li><strong>2R 盈亏比一票否决</strong>：若实际触发或滑点导致目标空间跌破 2R，直接放弃该笔交易，宁可踏空不硬凑单。</li>
    </ul>
  </div>
</div>

<div class="footer">
  <span>BTC 威科夫量价周报 · 第 1 期试刊（2026-12-23）</span>
  <span>仅供个人交易系统复盘与纪律校验，不构成投资建议</span>
</div>

</body>
</html>
"""


def html_to_pdf(html_path: Path, pdf_path: Path) -> None:
    cmd = [
        CHROME_BIN,
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--no-pdf-header-footer",
        f"--print-to-pdf={pdf_path}",
        html_path.resolve().as_uri(),
    ]
    subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    print(f"[OK] 无水印 PDF 已生成: {pdf_path} ({pdf_path.stat().st_size / 1024:.1f} KB)")


def main() -> None:
    import argparse

    parser = argparse.ArgumentParser(description="生成浅色研报风 PDF（默认用最新快照或指定 HTML 转 PDF）")
    parser.add_argument("--html", help="将指定 HTML 文件转为无水印 PDF")
    parser.add_argument("--pdf", help="输出 PDF 路径（与 --html 配合使用）")
    args = parser.parse_args()

    if args.html:
        hp = Path(args.html)
        pp = Path(args.pdf) if args.pdf else hp.with_suffix(".pdf")
        html_to_pdf(hp, pp)
        return

    snap = (BASE_DIR / "data" / "latest-snapshot.json")
    if not snap.is_file():
        snap = SNAP_PATH
    data = json.loads(snap.read_text(encoding="utf-8"))
    charts = render_light_charts(data)
    html_str = build_html(charts)
    today_str = datetime.now().strftime("%Y-%m-%d")
    html_path = OUT_DIR / f"{today_str}-BTC-威科夫量价周报.html"
    pdf_path = OUT_DIR / f"{today_str}-BTC-威科夫量价周报.pdf"
    html_path.write_text(html_str, encoding="utf-8")
    html_to_pdf(html_path, pdf_path)


if __name__ == "__main__":
    main()
