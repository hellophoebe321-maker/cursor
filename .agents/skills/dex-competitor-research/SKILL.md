---
name: dex-competitor-research
description: >-
  Conduct structured competitive analysis for DEX (Decentralized Exchange) Product Managers,
  covering fundamental on-chain/business metrics and granular product feature breakdowns
  across Spot AMM, Perp DEX, and Aggregator protocols. Use when the user asks to research,
  benchmark, or compare DEX competitors, inspect DEX metrics (TVL, volume, OI, fees, users),
  or dissect DEX product features and UX flows.
---

# DEX Competitor Research (PM Edition)

This skill guides a structured, data-backed competitive analysis tailored for DEX Product Managers. It covers two core pillars: **Fundamental Metrics** and **Feature Details**, producing an actionable comparison report.

## Step 1: Scope & Classify the Target(s)

Before gathering data, confirm (or infer from the prompt):
1. **Competitor(s)**: Single deep-dive or multi-protocol benchmark (e.g., Hyperliquid vs. dYdX vs. GMX; Uniswap vs. PancakeSwap vs. Jupiter).
2. **DEX Category**:
   - **Spot AMM / CLMM** (e.g., Uniswap, Curve, Aerodrome, Raydium)
   - **Perp DEX** (e.g., Hyperliquid, GMX, dYdX, Drift, Lighter)
   - **Aggregator / Intent / RFQ** (e.g., 1inch, CowSwap, Jupiter, Odos)
   - **Hybrid / Appchain**
3. **Focus Area** (optional): If the user specifies a focus (e.g., "limit orders", "fee tiers", "mobile UX", "points/referral"), weight the feature breakdown accordingly.

## Step 2: Gather Fundamental Data

Collect objective, up-to-date metrics. **Always record the data source and capture date (`as of YYYY-MM-DD`).** Never fabricate numbers; mark unavailable metrics as `N/A`.

### Core Metrics Checklist
- **Liquidity & Scale**: TVL, Pool depth / Top pairs liquidity, Supported chains, Number of listed pairs/tokens.
- **Trading Activity**: 24h / 7d / 30d Trading Volume, Open Interest (Perp only), Volume / TVL (capital efficiency).
- **Monetization**: 24h / 30d Fees, Protocol Revenue, Fee split (LP vs. Treasury vs. Stakers/Buyback), Maker/Taker fee schedule & VIP tiers.
- **Users & Growth**: DAU / WAU / MAU (active traders), Cumulative users, Referral/Affiliate volume share (if public).
- **Token & Incentives**: Token ticker, FDV / Market Cap, Ongoing liquidity mining / points / fee rebate programs.

### Recommended Data Sources
- **DefiLlama** (`defillama.com`): TVL, DEX/Perps Volume, Fees, Revenue.
- **Dune Analytics / Token Terminal**: Active users, retention, market share, protocol revenue.
- **CoinGecko / CoinMarketCap**: Token price, FDV, market cap.
- **Official Docs & Governance Forums**: Fee schedules, tokenomics, recent upgrades.

## Step 3: Dissect Feature Details

Analyze product mechanics and UX details. When live UI inspection is helpful (e.g., verifying order form options, fee display, or onboarding flow), use the browser (`ego-browser` or browser subagent) to inspect the competitor's web app directly.

### 1. Trading & Execution Mechanics
- **Pricing / Matching Engine**: AMM (v2/v3/v4), CLOB (on-chain/off-chain), Oracle-based, RFQ, or Intent-based.
- **Order Types**: Market, Limit, TWAP, DCA, Stop-Loss / Take-Profit (TP/SL), Trailing Stop, Reduce-Only, Post-Only, Scale orders.
- **Execution UX**: Slippage settings, MEV protection, Gasless / Account Abstraction / 1-Click Trading (Session Keys), Multi-hop / cross-chain routing.

### 2. Liquidity, Margin & Risk (Category-Specific)
- **Spot**: Concentrated liquidity range management, auto-rebalancing, hooks/plugins, impermanent loss mitigation, launchpad/bonding curve integration.
- **Perp**: Margin modes (Cross / Isolated / Unified / Multi-collateral), Max leverage by asset tier, Funding rate model & interval, Liquidation engine & ADL, Protocol Vaults (e.g., HLP / GLP / JLP) and copy-trading.
- **Security & Oracles**: Oracle providers (Pyth, Chainlink, custom), audit firms, bug bounty, notable historical incidents.

### 3. Onboarding, Ecosystem & Growth
- **Onboarding**: Supported wallets, social/email login, fiat on-ramp, built-in bridge / cross-chain deposit.
- **Distribution**: Web app, Mobile (PWA / Native), Telegram Bot, API / SDK / Institutional connectivity.
- **Growth Loops**: Referral & rebate tiers, Points / Season campaigns, Leaderboards, Competitions, VIP fee discounts.

## Step 4: Synthesize & Deliver the Report

Use the structured template in [report-template.md](./references/report-template.md) to format the output.

### Quality Bar
- **PM-Oriented**: Don't just list features—explain *how* they work, *why* they matter to traders/LPs, and *trade-offs* (e.g., UX simplicity vs. decentralization/latency).
- **Comparable**: Use side-by-side Markdown tables for both metrics and feature matrices.
- **Actionable**: End with **Key Takeaways & Product Recommendations** (what to adopt, what to differentiate on, what to avoid).
