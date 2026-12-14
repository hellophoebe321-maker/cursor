---
id: whalepanda
name: "@WhalePanda"
market: [altcoin-cex, btc, us-stock]
role: [trader, researcher]
timeframe: [swing]
lang: en
follow_value: 1
learn_value: 3
risk: na
depth: lite
---

# @WhalePanda — 混合 · 波段(天级) · 逆向

## 基本信息

| 项目 | 内容 |
|------|------|
| 识别ID | [@WhalePanda](https://x.com/WhalePanda) |
| 活跃市场 | Crypto（BTC, ETH, USDT, BTC ETF proxies, Nasdaq）|
| 流派 | 混合 + contrarian/宏观/derivatives |
| 时间框架 | 波段(天级) |
| 默认偏向 | 逆向 |
| 数据来源 | crypto-kol-quant LLM 蒸馏（推文 + 图表截图）|
| 量化信任度 | 正向信号（IC +0.067，可跟） |

## 核心特征

他不像典型画线型 TA 交易员，核心不是复杂形态，而是把 ETF 流、Bitfinex 大户仓位、链上转账验证、美股相对强弱拼成一个“结构失真监控框架”。他长期偏 BTC 多头，但表达方式高度反共识，常用价格对利好无反应来反推市场内部有压制或纸面供给。图表上也更偏截图式证据链，而不是教科书式标注形态。

## 交易风格

| 维度 | 判断 |
|------|------|
| 时间框架 | 波段(天级) |
| 进场逻辑 | 混合 + contrarian/宏观/derivatives |
| 风险偏好 | undefined |
| 默认偏向 | 逆向 |
| 常交易标的 | BTC, ETH, USDT, BTC ETF proxies, Nasdaq, S&P 500 |

## 能力标签

- **主要能力**: event_reaction（Etf Flows Proxy）, event_reaction（Etf Flows Proxy）, macro_correlation（Spx Risk On Off）, derivatives_signal（Oi Climb Price Flat）
- **辅助能力**: regime_classifier（Regime Trending Down）, cycle_time（Halving Cycle Phase）, regime_classifier（Regime Ranging）

## 方法论框架（LLM 蒸馏）

| 能力 | 权重 | 证据 |
|------|------|------|
| cap_040_etf_flows_proxy | 0.98 | 这是他最高频框架。多次逐日播报 ETF 净流入并据此判断需求/失真，例如 [2024-10-30] “Yesterday's Bitcoin ETF flows were positive for $870.1 million...”, [… |
| cap_040_etf_flows_proxy | 0.98 | 他不仅用 ETF 流，还把 ETF 流与价格响应之间的背离当成核心信息。[2025-05-29] “yesterday Blackrock did another $480 million on inflows with 0 impact … |
| cap_028_spx_risk_on_off | 0.78 | 经常把 BTC 和美股风险偏好并列比较，作为相对强弱判断。[2025-06-26] “Nasdaq ATH S&P Almost ATH Bitcoin: not even close”, [2026-02-05] “Stocks stop… |
| cap_033_oi_climb_price_flat | 0.71 | 明显关注衍生品大户仓位累积，尤其是 Bitfinex whale。核心例子是 [2024-12-30] “2 days ago the Bitfinex whale has started building his long positio… |
| cap_045_regime_trending_down | 0.64 | 当结构转弱时，他会迅速切到偏空/防守解释，而不是死多。[2025-11-20] “objectively an absolute horrible performance”, [2025-11-21] “Bitcoin keeps maki… |
| cap_037_halving_cycle_phase | 0.62 | 他明确把减半周期作为中期框架使用。[2024-02-29] “We're above $60k, 53 days before the halving... This is going to be a crazy ride.” [2024-… |
| cap_046_regime_ranging | 0.57 | 他很擅长识别 BTC 处于长时间横盘/失真状态，而不是永远套牛市叙事。[2025-08-29] “prices literally going sideways since December last year.” [2025-05-31]… |
| cap_038_4year_cycle | 0.54 | 他反复拿 4 年周期当参照系，有时是引用，有时是反讽修正。[2025-11-20] “4 year chart is horrific.” [2026-02-05] 直接吐槽 “this is just 4 year cycle bro” … |

## 核心交易哲学

> "He is sometimes early, but he's never wrong."

**解读**: 把少数被他认可的大户当作高质量先行指标，允许 timing 误差但相信方向正确。

> "The US hates Bitcoin."

**解读**: 把美盘时段视为系统性逆风窗口，默认对美盘价格表现保持怀疑。

> "Don't trust, verify. Where's the tx?"

**解读**: 凡是涉及抛压、储备、国家买卖币的叙事，都要求链上或可验证证据，不接受空口故事。

## 明确反对的行为

- 在他判断的大级别机会区，不鼓励极端等待完美底部，宁可提前配置而非踏空。
  > "If you are still more than 80% in stables/fiat at this point you're doing it wrong. Yeah we might go lower but you're not going to buy the bottom bro."

## 信心词汇

- **高信心**: `he's never wrong`, `The US hates Bitcoin`, `objectively an absolute horrible performance`, `Something broke`, `Paper Bitcoin, unlimited supply`
- **低信心**: `my guess`, `feels like`, `might`, `I wonder`, `I want to be wrong`

## 独创能力（LLM 涌现）

### ETF Flow / Price Divergence（ETF 资金流与价格背离）

当现货 ETF 连续多日净流入很强，但 BTC 不涨反跌时，将其视为合成供给、场外对冲吸收或结构性压价的证据。

> [2025-06-26] “Bitcoin: not even close and that despite all those treasury companies and ETFs buying up $1.5 billion...” [2025-06-30] “$2 billion in ET

### US Session Dump Seasonality（美盘开盘砸盘季节性）

当 BTC 在亚洲或欧盘走强但未获延续确认时，于美股现金市场开盘前后倾向反手，假设华尔街时段存在系统性卖压。

> [2025-07-31] “Why does Bitcoin always look great until US wakes up?” [2025-02-28] “2 hours until US market open, so dumping should start soon.” [2025-

### Bitfinex Whale Smart-Money Tracker（Bitfinex 巨鲸聪明钱追踪）

追踪特定 Bitfinex 大户的多头仓位变化，作为领先方向信号；在价格走弱或横盘时增仓被视为高信息量行为。

> [2024-12-30] “the Bitfinex whale has started building his long position again... he's never wrong.” 图7 直接展示 longs 与利率的监控图。

## 评估

- **量化 IC（30d）**: +0.067
- **跟单/学习价值**: 中~高(信号正向)
- **核心优势**: 混合体系 + 波段(天级)视角
- **核心弱点**: 画像基于 LLM 蒸馏，非实盘验证

## 备注

- 数据来源：crypto-kol-quant 项目（39,843 条推文 + 17,657 张图表，99 交易员蒸馏）
- IC 计算：trader_composite_ic.csv，30d forward return，832 天回测
- 画像为 LLM 自动提取，可能存在遗漏或误读——素材充分时建议手动校对升级
