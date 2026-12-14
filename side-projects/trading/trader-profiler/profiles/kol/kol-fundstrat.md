---
id: fundstrat
name: "@fundstrat"
market: [altcoin-cex, btc, us-stock]
role: [trader, researcher]
timeframe: [swing]
lang: en
follow_value: 2
learn_value: 2
risk: moderate
depth: lite
---

# @fundstrat — 混合 · macro · 偏多

## 基本信息

| 项目 | 内容 |
|------|------|
| 识别ID | [@fundstrat](https://x.com/fundstrat) |
| 活跃市场 | Crypto（BTC, ETH, SPX, QQQ, XLE）|
| 流派 | 混合 + 宏观/contrarian/市场结构 |
| 时间框架 | macro |
| 默认偏向 | 偏多 |
| 数据来源 | crypto-kol-quant LLM 蒸馏（推文 + 图表截图）|
| 量化信任度 | 反向指标（IC -0.142，反着做） |

## 核心特征

他不像纯 K 线交易员那样围绕单一形态做精细进出，而是把宏观叙事、相对强弱排名、均线/RSI 状态和机构采用故事揉成一个“证据加总”的框架。最鲜明的特点是强烈的反身性与逆向思维：越是坏消息密集、市场越怀疑，他越倾向寻找已经停止下跌并开始领涨的资产。其次，他对 ETH、BTC 与传统资产之间的桥接叙事很重，尤其强调华尔街采用、代币化和相对 SPX 的领导力。

## 交易风格

| 维度 | 判断 |
|------|------|
| 时间框架 | macro |
| 进场逻辑 | 混合 + 宏观/contrarian/市场结构 |
| 风险偏好 | 稳健 |
| 默认偏向 | 偏多 |
| 常交易标的 | BTC, ETH, SPX, QQQ, XLE, GLD, SLV, BMNR, SMLR, TSLA, NVDA |

## 能力标签

- **主要能力**: macro_correlation（Gold Flight To Safety）, macro_correlation（Spx Risk On Off）, regime_classifier（Regime Trending Up）, indicator_rule（Moving Average Reclaim）
- **辅助能力**: pattern_setup（Trend Pullback Continuation）, indicator_rule（Rsi Oversold Bounce）, regime_classifier（Regime Volatile）

## 方法论框架（LLM 蒸馏）

| 能力 | 权重 | 证据 |
|------|------|------|
| cap_030_gold_flight_to_safety | 0.95 | 他反复讨论黄金/白银与加密的关系：[2025-11-27] “If one is wondering why gold went parabolic in 2025”；[2025-12-31] “Silver $SLV parabolic … |
| cap_028_spx_risk_on_off | 0.90 | 多条推文直接用美股风险偏好来判断加密与大盘方向，如 [2025-11-27] “Our base case remains a S&P 500 year-end rally to 7,000-7,350” ，[2026-04-08] “S&… |
| cap_044_regime_trending_up | 0.86 | 他常把市场分成“bull market intact / bottom in / leaders”这类 regime 语言：[2026-01-31] “bull market intact”；[2026-04-10] “Growing si… |
| cap_069_moving_average_reclaim | 0.80 | 明确引用关键均线收复作为 regime 切换：[2026-04-08] “S&P 500 $SPY now above the 200-day moving avg - 200 dma = 6,655”。附图2、图3都显示其典型框架是盯 2… |
| cap_014_trend_pullback_continuation | 0.72 | 图2 的 XAU 年内走势和图3 的 XAG 月内走势都叠加 SMA20/50/200，并用价格沿均线抬升来定义趋势延续；其叙事常不是抄底，而是确认强趋势后继续持有，如 [2025-05-31] “HODL #bitcoin”。… |
| cap_017_rsi_oversold_bounce | 0.67 | 图2、图3都显式展示 RSI(14)；同时他多次用“deeply oversold”“washed out”“meaningful low”等措辞做反弹判断，如 [2025-03-31] “markets are deeply overso… |
| cap_047_regime_volatile | 0.58 | 其交易叙事经常围绕事件驱动和高波动环境，如 [2025-12-30] “holiday trading days... bots and robots... tax-loss related selling dominate”，[2026-… |
| cap_070_parabolic_exhaustion | 0.55 | 他频繁使用“parabolic”作为状态识别词：[2025-11-27] “gold went parabolic in 2025”；[2025-12-31] “Silver $SLV parabolic in past month / G… |

## 核心交易哲学

> "stocks and crypto bottom on “bad” news - not good"

**解读**: 真正的底部不是等利好确认，而是看市场对利空是否已经免疫。

> "Truth  Own what works But don’t let FOMO make you abandon good ideas 💡"

**解读**: 顺着有效主线持有，但避免因为追逐新热点而丢掉核心仓位。

> "Growing signs the 'bottom is in' despite widespread skepticism."

**解读**: 他偏好在市场普遍不信时做底部确认，怀疑本身就是交易燃料。

> "Perseverance is key   - for investing - for your life"

**解读**: 他的持仓风格带有明显 HODL/坚持到底色彩，不是频繁翻多翻空的日内派。

## 明确反对的行为

- 反对把最近的熊市/坏行情线性外推，强调均值回归和情绪修复。
  > "The market tends to suffer from 'recency bias'"

## 信心词汇

- **高信心**: `bull market intact`, `bottom is in`, `base case remains`, `meaningful low in place`, `top of list`
- **低信心**: `we believe`, `likely`, `signs of improvement`, `growing signs`, `watching`

## 独创能力（LLM 涌现）

### Bad News Fully Priced Bottom（坏消息计价后的底部识别）

当市场在客观利空的宏观或地缘新闻下不再下跌、甚至上涨时，将其视为低点临近或已经出现的证据。

> [2026-02-24] “stocks and crypto bottom on ‘bad’ news - not good”; [2026-04-08] “stocks higher on bad news”.

### Relative Leadership Rotation（相对强弱领涨轮动）

在宏观冲击阶段按相对 S&P 500 的表现给资产和板块排序，并在市场仍怀疑时优先买入领涨者，假设强者恒强延续到下一阶段。

> 图4/图5直接做“Relative Performance to S&P 500 since start of Iran Conflict”；[2026-04-10] “consider buying what has led since the Iran war started Ethereum 

### Institutional Adoption as Price Catalyst（机构采用叙事作为价格催化剂）

将机构采用、代币化产品上线、ETF 认可、企业金库配置、交易所升级上市等事件视为提升叙事可信度并扩张估值倍数的催化剂。

> [2026-01-28] “Major financial institutions are launching their financial tokenized products on ethereum”; [2024-05-28] SMLR 因 BTC ETF 获批而采用比特币金库策略；[20

## 评估

- **量化 IC（30d）**: -0.142
- **跟单/学习价值**: 中(反向指标价值)
- **核心优势**: 混合体系 + macro视角
- **核心弱点**: 画像基于 LLM 蒸馏，非实盘验证

## 备注

- 数据来源：crypto-kol-quant 项目（39,843 条推文 + 17,657 张图表，99 交易员蒸馏）
- IC 计算：trader_composite_ic.csv，30d forward return，832 天回测
- 画像为 LLM 自动提取，可能存在遗漏或误读——素材充分时建议手动校对升级
