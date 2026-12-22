---
name: ui-ux-prototype-pro
description: High-craft UI/UX design system and prototyping guide for Web3 trading interfaces, crypto dashboards, and modern web apps. Use when building interactive prototypes, trading terminals, analytics dashboards, or landing pages to avoid generic AI-looking UI.
---

# UI/UX Prototype Pro (Trading & Dashboard Craft)

## Anti-AI-Slop Checklist
Before writing any HTML/CSS/React prototype, enforce these rules:
1. **No Generic Gradients**: Avoid default purple-blue SaaS gradients, excessive drop shadows, and glowing neon borders unless explicitly requested.
2. **Intentional Density**:
   - **Trading Terminals / Pro Dashboards**: High information density, compact spacing (`4px/8px` grid), crisp `1px` hairline borders, dark-mode first (`#0B0E11` / `#12161C` canvas, `#181D25` cards, `#262D38` borders).
   - **Consumer / Wallet / Landing**: Generous whitespace, clear typographic hierarchy, restrained accent color (1 primary + semantic green/red only).
3. **Tabular Numbers**: ALWAYS apply `font-variant-numeric: tabular-nums` (or `tabular-nums` in Tailwind) to prices, percentages, PnL, orderbooks, timestamps, and tables so digits align vertically without jitter.
4. **Semantic Color Discipline**:
   - Up / Long / Buy / Positive PnL: `#0ECB81` or `#22C55E`
   - Down / Short / Sell / Negative PnL: `#F6465D` or `#EF4444`
   - Never use red/green for decorative badges when they conflict with financial direction.
5. **Typography**: Pair a clean sans-serif (`Inter`, `Plus Jakarta Sans`, or system-ui) with a crisp monospace (`JetBrains Mono`, `SF Mono`) for addresses, hashes, and numerical tickers.

## Required States for Every Interactive Prototype
Never deliver a "happy-path only" mockup. Include interactive toggles or realistic states for:
- **Realistic Domain Data**: Use believable Web3/trading tickers (`SOL/USDC`, `HYPE-PERP`, `PEPE`, realistic OI/TVL/Funding figures), never `Lorem ipsum` or `Item 1`.
- **Interactive Feedback**: Hover states, active tab transitions, clickable order-side switches (Buy/Sell, Long/Short), and instant calculation updates (e.g., leverage slider updating Est. Liq Price & Margin).
- **Edge States**: Clear visual treatment for Empty state, Loading skeleton, and Warning/Error banners (e.g., high price impact > 5%, insufficient gas).

## Layout Patterns for Crypto / Trading UI
- **Trading Terminal**: Top ticker bar (Price, 24h Change, OI, Funding/Countdown) -> Left/Center Chart + Bottom Positions/Orders tabs -> Right Orderbook + Order Entry panel.
- **Analytics / Competitor Dashboard**: Top KPI summary strip (4 cards max, with delta % and sparkline) -> Main comparison chart -> Sortable/filterable data table with sticky header.
- **Mobile Wallet / Meme App**: Bottom tab bar, thumb-friendly primary CTA, quick-buy preset chips (`0.1 / 0.5 / 1 SOL`), clear token safety badges (Audit / LP Burned / Top 10 Holders %).

## User Aesthetic Preferences (2026-12 更新)
- **Visual Style**: For consumer/personal apps (e.g., ledger, mobile tools), prefer **warm white + ink black (暖白墨黑)**, restrained & clean layouts, and subtle **blurred gradients / glassmorphism (模糊渐变、毛玻璃)** for depth.
- **Strict Avoids**: Never use **skeuomorphic / realistic simulation effects (拟物/仿真效果)** or redundant explanatory small subtitles/captions (注释型小标题).
- **Workflow**: For homepages or key screens, present **3–4 distinct lightweight layout options** for comparison and selection before building.
