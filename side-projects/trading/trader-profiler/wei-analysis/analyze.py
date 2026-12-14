"""
魏神 (coolish/paulwei) BTC Trading Data Deep Analysis
Data source: https://github.com/bwjoke/BTC-Trading-Since-2020
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json
import warnings
warnings.filterwarnings('ignore')

DATA_DIR = "/Users/panphoebe/Desktop/Cursor/projects/trading/wei-analysis/data"

# ── Load Data ──────────────────────────────────────────────────────────────

print("=" * 80)
print("Loading data...")
orders = pd.read_csv(f"{DATA_DIR}/api-v1-order.csv", parse_dates=["timestamp", "transactTime"])
execs = pd.read_csv(f"{DATA_DIR}/api-v1-execution-tradeHistory.csv", parse_dates=["timestamp", "transactTime"])
equity = pd.read_csv(f"{DATA_DIR}/derived-equity-curve.csv", parse_dates=["timestamp"])
wallet = pd.read_csv(f"{DATA_DIR}/api-v1-user-walletHistory.csv", parse_dates=["timestamp", "transactTime"])
position = pd.read_csv(f"{DATA_DIR}/api-v1-position.snapshot.csv")

print(f"  Orders: {len(orders):,} rows")
print(f"  Executions: {len(execs):,} rows")
print(f"  Equity curve: {len(equity):,} rows")
print(f"  Wallet history: {len(wallet):,} rows")

# ══════════════════════════════════════════════════════════════════════════════
# PHASE 1: ORDER BEHAVIOR
# ══════════════════════════════════════════════════════════════════════════════

print("\n" + "=" * 80)
print("PHASE 1: ORDER BEHAVIOR ANALYSIS")
print("=" * 80)

# 1a. Order type distribution
print("\n── 1a. Order Type Distribution ──")
ord_type_counts = orders["ordType"].value_counts()
print(ord_type_counts)
total_orders = len(orders)
for t, c in ord_type_counts.items():
    print(f"  {t}: {c:,} ({c/total_orders*100:.1f}%)")

# 1b. Buy vs Sell
print("\n── 1b. Buy vs Sell ──")
side_counts = orders["side"].value_counts()
for s, c in side_counts.items():
    print(f"  {s}: {c:,} ({c/total_orders*100:.1f}%)")

# 1c. Fill rates
print("\n── 1c. Order Status (Fill Rates) ──")
status_counts = orders["ordStatus"].value_counts()
for s, c in status_counts.items():
    print(f"  {s}: {c:,} ({c/total_orders*100:.1f}%)")

# 1d. Limit order fill rate specifically
limit_orders = orders[orders["ordType"] == "Limit"]
limit_filled = limit_orders[limit_orders["ordStatus"] == "Filled"]
limit_partial = limit_orders[limit_orders["ordStatus"] == "PartiallyFilled"]
limit_cancelled = limit_orders[limit_orders["ordStatus"] == "Canceled"]
print(f"\n  Limit orders total: {len(limit_orders):,}")
print(f"  Limit filled: {len(limit_filled):,} ({len(limit_filled)/len(limit_orders)*100:.1f}%)")
print(f"  Limit cancelled: {len(limit_cancelled):,} ({len(limit_cancelled)/len(limit_orders)*100:.1f}%)")

# 1e. Time in Force
print("\n── 1e. Time in Force ──")
tif_counts = orders["timeInForce"].value_counts()
for t, c in tif_counts.items():
    print(f"  {t}: {c:,} ({c/total_orders*100:.1f}%)")

# 1f. ExecInst (Post-Only etc.)
print("\n── 1f. Execution Instructions ──")
ei_counts = orders["execInst"].value_counts(dropna=False)
for e, c in ei_counts.items():
    print(f"  {e}: {c:,} ({c/total_orders*100:.1f}%)")

# ══════════════════════════════════════════════════════════════════════════════
# PHASE 2: TRADE EXECUTION ANALYSIS
# ══════════════════════════════════════════════════════════════════════════════

print("\n" + "=" * 80)
print("PHASE 2: TRADE EXECUTION ANALYSIS")
print("=" * 80)

# Filter to actual trades (not funding/settlement)
trades = execs[execs["execType"] == "Trade"].copy()
print(f"\nActual trades: {len(trades):,} (out of {len(execs):,} total execution events)")

# Non-trade exec types
print("\n── Execution Types ──")
exec_type_counts = execs["execType"].value_counts()
for t, c in exec_type_counts.items():
    print(f"  {t}: {c:,}")

# 2a. Symbol concentration
print("\n── 2a. Symbol Concentration (by trade count) ──")
sym_counts = trades["symbol"].value_counts()
for s, c in sym_counts.head(15).items():
    print(f"  {s}: {c:,} ({c/len(trades)*100:.1f}%)")

# 2b. Symbol concentration by notional value
print("\n── 2b. Symbol Concentration (by abs notional USD) ──")
trades["absNotional"] = trades["foreignNotional"].abs()
sym_notional = trades.groupby("symbol")["absNotional"].sum().sort_values(ascending=False)
total_notional = sym_notional.sum()
for s, v in sym_notional.head(15).items():
    print(f"  {s}: ${v:,.0f} ({v/total_notional*100:.1f}%)")

# 2c. Maker vs Taker
print("\n── 2c. Maker vs Taker ──")
liq_counts = trades["lastLiquidityInd"].value_counts()
for l, c in liq_counts.items():
    print(f"  {l}: {c:,} ({c/len(trades)*100:.1f}%)")

# 2d. Commission analysis
print("\n── 2d. Commission Analysis ──")
# execComm is in satoshis for XBt-settled
total_comm = execs["execComm"].sum()
print(f"  Total commissions paid: {total_comm:,} satoshis ({total_comm/1e8:.4f} XBT)")
# Negative commission means rebate
maker_trades = trades[trades["lastLiquidityInd"] == "AddedLiquidity"]
taker_trades = trades[trades["lastLiquidityInd"] == "RemovedLiquidity"]
if len(maker_trades) > 0:
    print(f"  Maker total commission: {maker_trades['execComm'].sum():,} sat ({maker_trades['execComm'].sum()/1e8:.6f} XBT)")
if len(taker_trades) > 0:
    print(f"  Taker total commission: {taker_trades['execComm'].sum():,} sat ({taker_trades['execComm'].sum()/1e8:.6f} XBT)")

# 2e. Trade size distribution
print("\n── 2e. Trade Size Distribution (USD notional per execution) ──")
trade_sizes = trades["foreignNotional"].abs()
print(f"  Mean: ${trade_sizes.mean():,.0f}")
print(f"  Median: ${trade_sizes.median():,.0f}")
print(f"  P25: ${trade_sizes.quantile(0.25):,.0f}")
print(f"  P75: ${trade_sizes.quantile(0.75):,.0f}")
print(f"  P95: ${trade_sizes.quantile(0.95):,.0f}")
print(f"  P99: ${trade_sizes.quantile(0.99):,.0f}")
print(f"  Max: ${trade_sizes.max():,.0f}")

# 2f. Order-level size distribution (cumQty = total filled for the order)
print("\n── 2f. Order-Level Size Distribution (cumQty USD) ──")
filled_orders = orders[orders["ordStatus"].isin(["Filled", "PartiallyFilled"])].copy()
order_sizes = filled_orders["cumQty"].dropna()
print(f"  Mean: ${order_sizes.mean():,.0f}")
print(f"  Median: ${order_sizes.median():,.0f}")
print(f"  P75: ${order_sizes.quantile(0.75):,.0f}")
print(f"  P95: ${order_sizes.quantile(0.95):,.0f}")
print(f"  Max: ${order_sizes.max():,.0f}")

# ══════════════════════════════════════════════════════════════════════════════
# PHASE 3: EQUITY CURVE & DRAWDOWN ANALYSIS
# ══════════════════════════════════════════════════════════════════════════════

print("\n" + "=" * 80)
print("PHASE 3: EQUITY CURVE & DRAWDOWN ANALYSIS")
print("=" * 80)

eq = equity.copy()
eq = eq.sort_values("timestamp")

# Use adjustedWealthXBT as the main metric
eq["wealth"] = pd.to_numeric(eq["adjustedWealthXBT"], errors="coerce")
eq = eq.dropna(subset=["wealth"])

# 3a. Key milestones
print("\n── 3a. Key Milestones ──")
eq["multiple"] = pd.to_numeric(eq["adjustedWealthMultipleVsBaseline"], errors="coerce")
milestones = [2, 5, 10, 20, 30, 40, 50]
for m in milestones:
    hits = eq[eq["multiple"] >= m]
    if len(hits) > 0:
        first_hit = hits.iloc[0]
        print(f"  {m}x reached: {first_hit['timestamp'].strftime('%Y-%m-%d')} (wealth: {first_hit['wealth']:.2f} XBT)")

# 3b. Drawdown analysis
print("\n── 3b. Drawdown Analysis ──")
eq["peak"] = eq["wealth"].cummax()
eq["drawdown"] = (eq["wealth"] - eq["peak"]) / eq["peak"]

# Find top 5 drawdowns
eq["in_dd"] = eq["drawdown"] < 0
dd_groups = []
current_dd_start = None
for i, row in eq.iterrows():
    if row["drawdown"] < 0 and current_dd_start is None:
        current_dd_start = row["timestamp"]
    elif row["drawdown"] >= 0 and current_dd_start is not None:
        dd_groups.append({
            "start": current_dd_start,
            "end": row["timestamp"],
            "min_dd": eq[(eq["timestamp"] >= current_dd_start) & (eq["timestamp"] <= row["timestamp"])]["drawdown"].min()
        })
        current_dd_start = None

# If still in drawdown
if current_dd_start is not None:
    dd_groups.append({
        "start": current_dd_start,
        "end": eq.iloc[-1]["timestamp"],
        "min_dd": eq[eq["timestamp"] >= current_dd_start]["drawdown"].min()
    })

dd_df = pd.DataFrame(dd_groups)
if len(dd_df) > 0:
    dd_df = dd_df.sort_values("min_dd")
    print(f"  Total drawdown episodes: {len(dd_df)}")
    print(f"\n  Top 10 Worst Drawdowns:")
    for _, row in dd_df.head(10).iterrows():
        duration = (row["end"] - row["start"]).days
        print(f"    {row['min_dd']*100:.1f}% | {row['start'].strftime('%Y-%m-%d')} → {row['end'].strftime('%Y-%m-%d')} ({duration}d)")

# 3c. Annual returns (XBT terms)
print("\n── 3c. Annual Performance (XBT terms) ──")
eq["year"] = eq["timestamp"].dt.year
for year in sorted(eq["year"].unique()):
    year_data = eq[eq["year"] == year]
    start_w = year_data.iloc[0]["wealth"]
    end_w = year_data.iloc[-1]["wealth"]
    pct = (end_w - start_w) / start_w * 100
    max_dd = year_data["drawdown"].min() * 100
    print(f"  {year}: {start_w:.2f} → {end_w:.2f} XBT ({pct:+.1f}%) | max DD: {max_dd:.1f}%")

# 3d. Withdrawal timeline
print("\n── 3d. Withdrawal Timeline ──")
withdrawals = wallet[(wallet["transactType"] == "Withdrawal") & (wallet["transactStatus"] == "Completed")]
for _, w in withdrawals.iterrows():
    amt_xbt = abs(w["amount"]) / 1e8 if w["currency"] == "XBt" else abs(w["amount"]) / 1e6
    curr = "XBT" if w["currency"] == "XBt" else w["currency"]
    print(f"  {w['timestamp'].strftime('%Y-%m-%d')}: {amt_xbt:.4f} {curr}")

# ══════════════════════════════════════════════════════════════════════════════
# PHASE 4: TRADING RHYTHM
# ══════════════════════════════════════════════════════════════════════════════

print("\n" + "=" * 80)
print("PHASE 4: TRADING RHYTHM ANALYSIS")
print("=" * 80)

# 4a. Yearly trading frequency
print("\n── 4a. Yearly Trading Frequency ──")
trades["year"] = trades["timestamp"].dt.year
yearly_counts = trades.groupby("year").size()
for y, c in yearly_counts.items():
    days_in_year = 366 if y % 4 == 0 else 365
    # Count actual trading days
    trading_days = trades[trades["year"] == y]["timestamp"].dt.date.nunique()
    print(f"  {y}: {c:,} trades over {trading_days} trading days ({c/trading_days:.1f} trades/active day)")

# 4b. Monthly trading frequency
print("\n── 4b. Monthly Trading Frequency (top 10 most active) ──")
trades["yearmonth"] = trades["timestamp"].dt.to_period("M")
monthly_counts = trades.groupby("yearmonth").size().sort_values(ascending=False)
for ym, c in monthly_counts.head(10).items():
    print(f"  {ym}: {c:,} trades")

print("\n── 4b2. Monthly Trading Frequency (least active, >0) ──")
for ym, c in monthly_counts.tail(10).items():
    print(f"  {ym}: {c:,} trades")

# 4c. Hour of day distribution (UTC)
print("\n── 4c. Hour of Day Distribution (UTC) ──")
trades["hour"] = trades["timestamp"].dt.hour
hourly = trades.groupby("hour").size()
peak_hour = hourly.idxmax()
quiet_hour = hourly.idxmin()
print(f"  Peak hour (UTC): {peak_hour}:00 ({hourly[peak_hour]:,} trades)")
print(f"  Quietest hour (UTC): {quiet_hour}:00 ({hourly[quiet_hour]:,} trades)")
# Group into sessions
asia = hourly[0:8].sum()  # 00-07 UTC = Asia morning
europe = hourly[8:16].sum()  # 08-15 UTC = Europe
us = hourly[16:24].sum()  # 16-23 UTC = US
total_h = asia + europe + us
print(f"  Asia session (00-07 UTC): {asia:,} ({asia/total_h*100:.1f}%)")
print(f"  Europe session (08-15 UTC): {europe:,} ({europe/total_h*100:.1f}%)")
print(f"  US session (16-23 UTC): {us:,} ({us/total_h*100:.1f}%)")

# 4d. Day of week
print("\n── 4d. Day of Week Distribution ──")
trades["dow"] = trades["timestamp"].dt.day_name()
dow_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
for d in dow_order:
    c = len(trades[trades["dow"] == d])
    print(f"  {d}: {c:,} ({c/len(trades)*100:.1f}%)")

# 4e. Gaps — longest periods without trading
print("\n── 4e. Longest Gaps Between Trades ──")
trade_dates = trades["timestamp"].dt.date.unique()
trade_dates = sorted(trade_dates)
gaps = []
for i in range(1, len(trade_dates)):
    gap = (trade_dates[i] - trade_dates[i-1]).days
    if gap > 1:
        gaps.append({"from": trade_dates[i-1], "to": trade_dates[i], "days": gap})
gaps_df = pd.DataFrame(gaps).sort_values("days", ascending=False)
for _, g in gaps_df.head(10).iterrows():
    print(f"  {g['days']}d gap: {g['from']} → {g['to']}")

# ══════════════════════════════════════════════════════════════════════════════
# PHASE 5: ANOMALY DETECTION & RISK EVENTS
# ══════════════════════════════════════════════════════════════════════════════

print("\n" + "=" * 80)
print("PHASE 5: ANOMALY DETECTION & RISK EVENTS")
print("=" * 80)

# 5a. Funding payments analysis
print("\n── 5a. Funding Payments ──")
funding = execs[execs["execType"] == "Funding"].copy()
print(f"  Total funding events: {len(funding):,}")
funding_total = funding["execComm"].sum()  # positive = paid, negative = received
funding_received = funding[funding["execComm"] < 0]["execComm"].sum()
funding_paid = funding[funding["execComm"] > 0]["execComm"].sum()
print(f"  Total funding received: {abs(funding_received)/1e8:.4f} XBT")
print(f"  Total funding paid: {funding_paid/1e8:.4f} XBT")
print(f"  Net funding: {funding_total/1e8:.4f} XBT ({'paid' if funding_total > 0 else 'received'})")

# 5b. Largest single-trade PnL events
print("\n── 5b. Largest Realized PnL Events (single execution) ──")
trades_with_pnl = trades[trades["realisedPnl"] != 0].copy()
trades_with_pnl["pnl_xbt"] = trades_with_pnl["realisedPnl"] / 1e8

print("  Top 10 Wins:")
top_wins = trades_with_pnl.nlargest(10, "pnl_xbt")
for _, t in top_wins.iterrows():
    print(f"    +{t['pnl_xbt']:.4f} XBT | {t['timestamp'].strftime('%Y-%m-%d %H:%M')} | {t['symbol']} {t['side']} @ ${t['lastPx']:,.0f}")

print("\n  Top 10 Losses:")
top_losses = trades_with_pnl.nsmallest(10, "pnl_xbt")
for _, t in top_losses.iterrows():
    print(f"    {t['pnl_xbt']:.4f} XBT | {t['timestamp'].strftime('%Y-%m-%d %H:%M')} | {t['symbol']} {t['side']} @ ${t['lastPx']:,.0f}")

# 5c. Daily PnL analysis
print("\n── 5c. Daily Realized PnL Distribution ──")
daily_pnl = wallet[wallet["transactType"] == "RealisedPNL"].copy()
# Group by date and sum
daily_pnl["date"] = daily_pnl["timestamp"].dt.date
daily_pnl_sum = daily_pnl.groupby("date")["amount"].sum()
daily_pnl_xbt = daily_pnl_sum / 1e8

print(f"  Total trading days with PnL: {len(daily_pnl_xbt)}")
profitable_days = (daily_pnl_xbt > 0).sum()
losing_days = (daily_pnl_xbt < 0).sum()
print(f"  Profitable days: {profitable_days} ({profitable_days/len(daily_pnl_xbt)*100:.1f}%)")
print(f"  Losing days: {losing_days} ({losing_days/len(daily_pnl_xbt)*100:.1f}%)")
print(f"  Mean daily PnL: {daily_pnl_xbt.mean():.6f} XBT")
print(f"  Median daily PnL: {daily_pnl_xbt.median():.6f} XBT")
print(f"  Std daily PnL: {daily_pnl_xbt.std():.6f} XBT")

# Best and worst days
print("\n  Top 5 Best Days:")
for date, pnl in daily_pnl_xbt.nlargest(5).items():
    print(f"    {date}: +{pnl:.4f} XBT")
print("\n  Top 5 Worst Days:")
for date, pnl in daily_pnl_xbt.nsmallest(5).items():
    print(f"    {date}: {pnl:.4f} XBT")

# 5d. Behavioral shifts — trading intensity changes
print("\n── 5d. Behavioral Shifts (Quarterly Activity) ──")
trades["quarter"] = trades["timestamp"].dt.to_period("Q")
quarterly = trades.groupby("quarter").agg(
    trade_count=("symbol", "size"),
    unique_symbols=("symbol", "nunique"),
    avg_size=("absNotional", "mean"),
    maker_pct=("lastLiquidityInd", lambda x: (x == "AddedLiquidity").mean() * 100)
).reset_index()
for _, q in quarterly.iterrows():
    print(f"  {q['quarter']}: {q['trade_count']:,} trades | {q['unique_symbols']} symbols | avg ${q['avg_size']:,.0f} | {q['maker_pct']:.0f}% maker")

# 5e. Leverage analysis from position snapshot
print("\n── 5e. Current Position Snapshot ──")
for _, p in position.iterrows():
    print(f"  Symbol: {p.get('symbol', 'N/A')}")
    print(f"  Qty: {p.get('currentQty', 'N/A')}")
    print(f"  Avg Entry: {p.get('avgEntryPrice', 'N/A')}")
    print(f"  Mark Price: {p.get('markPrice', 'N/A')}")
    print(f"  Leverage: {p.get('leverage', 'N/A')}x")
    print(f"  Liq Price: {p.get('liquidationPrice', 'N/A')}")
    print(f"  Cross Margin: {p.get('crossMargin', 'N/A')}")
    print(f"  Unrealised PnL: {p.get('unrealisedPnl', 'N/A')} sat")
    print(f"  Realised PnL: {p.get('realisedPnl', 'N/A')} sat")

# 5f. Stop loss usage
print("\n── 5f. Stop Order Usage ──")
stop_orders = orders[orders["ordType"].isin(["Stop", "StopLimit", "MarketIfTouched", "LimitIfTouched"])]
print(f"  Stop/conditional orders: {len(stop_orders):,} ({len(stop_orders)/len(orders)*100:.1f}% of all orders)")
if len(stop_orders) > 0:
    stop_type_counts = stop_orders["ordType"].value_counts()
    for t, c in stop_type_counts.items():
        print(f"    {t}: {c:,}")

# 5g. Order cancellation patterns
print("\n── 5g. Cancelled Orders Analysis ──")
cancelled = orders[orders["ordStatus"] == "Canceled"]
print(f"  Total cancelled: {len(cancelled):,} ({len(cancelled)/len(orders)*100:.1f}%)")
cancel_by_type = cancelled["ordType"].value_counts()
for t, c in cancel_by_type.items():
    print(f"    {t}: {c:,}")

# 5h. Check for any rejected orders
print("\n── 5h. Rejected Orders ──")
rejected = orders[orders["ordStatus"] == "Rejected"]
print(f"  Total rejected: {len(rejected):,}")
if len(rejected) > 0:
    rej_reasons = rejected["ordRejReason"].value_counts()
    for r, c in rej_reasons.items():
        print(f"    {r}: {c:,}")

# ══════════════════════════════════════════════════════════════════════════════
# PHASE 6: STRATEGY INFERENCE
# ══════════════════════════════════════════════════════════════════════════════

print("\n" + "=" * 80)
print("PHASE 6: STRATEGY INFERENCE")
print("=" * 80)

# 6a. Order price distance from execution (limit order precision)
print("\n── 6a. Limit Order Price vs Execution Price ──")
limit_filled_trades = trades.merge(
    orders[["orderID", "price", "ordType"]].rename(columns={"price": "orderPrice"}),
    on="orderID",
    how="inner"
)
limit_filled_trades = limit_filled_trades[limit_filled_trades["ordType_y"] == "Limit"]
if len(limit_filled_trades) > 0:
    limit_filled_trades["price_diff_pct"] = abs(limit_filled_trades["lastPx"] - limit_filled_trades["orderPrice"]) / limit_filled_trades["orderPrice"] * 100
    print(f"  Matched limit-to-exec rows: {len(limit_filled_trades):,}")
    print(f"  Mean price improvement: {limit_filled_trades['price_diff_pct'].mean():.4f}%")
    print(f"  Median price improvement: {limit_filled_trades['price_diff_pct'].median():.4f}%")

# 6b. BTC-only analysis: average holding time proxy via order pairs
print("\n── 6b. BTC Trading Concentration Over Time ──")
btc_symbols = ["XBTUSD", "XBTUSDT", "XBTH21", "XBTM21", "XBTU21", "XBTZ21",
               "XBTH22", "XBTM22", "XBTU22", "XBTZ22", "XBTH23", "XBTM23",
               "XBTU23", "XBTZ23", "XBTH24", "XBTM24", "XBTU24", "XBTZ24",
               "XBTH25", "XBTM25", "XBTU25", "XBTZ25", "XBTH26", "XBTM26"]
trades["is_btc"] = trades["symbol"].str.startswith("XBT")
yearly_btc = trades.groupby("year").agg(
    total=("symbol", "size"),
    btc=("is_btc", "sum")
)
yearly_btc["pct"] = yearly_btc["btc"] / yearly_btc["total"] * 100
for y, row in yearly_btc.iterrows():
    print(f"  {y}: {row['btc']:,.0f}/{row['total']:,.0f} BTC trades ({row['pct']:.1f}%)")

# 6c. Average trade frequency by market regime
# Use equity curve as proxy for regime
print("\n── 6c. Trading Activity vs Equity Growth Rate ──")
eq_monthly = eq.set_index("timestamp").resample("M")["wealth"].last().dropna()
eq_monthly_pct = eq_monthly.pct_change()
trades["month"] = trades["timestamp"].dt.to_period("M")
monthly_trade_count = trades.groupby("month").size()

# Align
aligned = pd.DataFrame({
    "trades": monthly_trade_count,
    "return_pct": eq_monthly_pct.values[:len(monthly_trade_count)] if len(eq_monthly_pct) >= len(monthly_trade_count) else None
})

# 6d. Execution speed — time between order creation and fill
print("\n── 6d. Order Lifetime (creation to fill) ──")
filled = orders[orders["ordStatus"] == "Filled"].copy()
filled["lifetime_sec"] = (filled["timestamp"] - filled["transactTime"]).dt.total_seconds()
# Note: timestamp is final status time, transactTime is creation
# positive means it took time to fill
lifetimes = filled["lifetime_sec"].abs()
print(f"  Mean order lifetime: {lifetimes.mean():.0f}s ({lifetimes.mean()/3600:.1f}h)")
print(f"  Median order lifetime: {lifetimes.median():.0f}s ({lifetimes.median()/3600:.1f}h)")
print(f"  P75: {lifetimes.quantile(0.75):.0f}s ({lifetimes.quantile(0.75)/3600:.1f}h)")
print(f"  P95: {lifetimes.quantile(0.95):.0f}s ({lifetimes.quantile(0.95)/3600:.2f}h)")
print(f"  P99: {lifetimes.quantile(0.99):.0f}s ({lifetimes.quantile(0.99)/3600:.1f}h)")
print(f"  Max: {lifetimes.max():.0f}s ({lifetimes.max()/86400:.1f}d)")

# Orders filled within different timeframes
instant = (lifetimes < 1).sum()
under_1m = (lifetimes < 60).sum()
under_1h = (lifetimes < 3600).sum()
under_1d = (lifetimes < 86400).sum()
print(f"\n  Filled < 1s (instant): {instant:,} ({instant/len(lifetimes)*100:.1f}%)")
print(f"  Filled < 1min: {under_1m:,} ({under_1m/len(lifetimes)*100:.1f}%)")
print(f"  Filled < 1hr: {under_1h:,} ({under_1h/len(lifetimes)*100:.1f}%)")
print(f"  Filled < 1day: {under_1d:,} ({under_1d/len(lifetimes)*100:.1f}%)")

print("\n" + "=" * 80)
print("ANALYSIS COMPLETE")
print("=" * 80)
