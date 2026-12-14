---
id: castillotrading
name: "@CastilloTrading"
market: [altcoin-cex, btc]
role: [trader]
timeframe: [swing]
lang: en
follow_value: 2
learn_value: 2
risk: moderate
depth: lite
---

# @CastilloTrading — 市场结构 · 波段(天级) · 偏多

## 基本信息

| 项目 | 内容 |
|------|------|
| 识别ID | [@CastilloTrading](https://x.com/CastilloTrading) |
| 活跃市场 | Crypto（BTC, ETH, ETHBTC）|
| 流派 | 市场结构 + 纯技术分析/contrarian/risk_first |
| 时间框架 | 波段(天级) |
| 默认偏向 | 偏多 |
| 数据来源 | crypto-kol-quant LLM 蒸馏（推文 + 图表截图）|
| 量化信任度 | 反向指标（IC -0.128，反着做） |

## 核心特征

他最有辨识度的不是传统形态学，而是把 nPOC、Current Range、acceptance/rejection 结合成一套非常可执行的区间拍卖框架。相比很多只讲宏观叙事的交易员，他更像是用“折价买入 + 裸 POC 磁吸 + 流动性扫单回归”来做中短周期 swing。另一个特点是长期偏多但不追高，嘴上很 bullish，执行上却强调分层挂单、等回踩、控制仓位。

## 交易风格

| 维度 | 判断 |
|------|------|
| 时间框架 | 波段(天级) |
| 进场逻辑 | 市场结构 + 纯技术分析/contrarian/risk_first |
| 风险偏好 | 稳健 |
| 默认偏向 | 偏多 |
| 常交易标的 | BTC, ETH, ETHBTC |

## 能力标签

- **主要能力**: pattern_setup（Range Fade High Low）, structural_bias（Liquidity Grab Sweep）, regime_classifier（Regime Ranging）, regime_classifier（Regime Trending Up）
- **辅助能力**: risk_rule（Position Sizing Cap）, indicator_rule（Btc Dominance Shift）, risk_rule（Dont Catch Falling Knives）

## 方法论框架（LLM 蒸馏）

| 能力 | 权重 | 证据 |
|------|------|------|
| cap_013_range_fade_high_low | 0.90 | 他的框架核心就是 current range 上下沿交易。2025-09-30: "both of these setups play out on $BTC and $ETH going higher based on Current R… |
| cap_052_liquidity_grab_sweep | 0.88 | 多次直接讲 deviation / spring / sweep。2024-10-29: "Beautiful breakout, re-test and spring. $80k imminent."；2024-01-29: "possi… |
| cap_046_regime_ranging | 0.87 | 他对 chop / range 的识别非常频繁。2024-07-31: "We've been ranging for 5 months"；2025-07-31: "Market chop continues sadly…"；2025-09… |
| cap_044_regime_trending_up | 0.82 | 整体长期偏多。2025-01-29: "Bitcoin structure looks flawless... it really looks like it wants higher. I refuse to get bearish"；2… |
| cap_042_position_sizing_cap | 0.77 | 非常强调 exposure 与分层进场。2025-08-29: "You are only hurting right now if you are overexposed on position sizing."；2025-06-26: … |
| cap_065_btc_dominance_shift | 0.68 | 他反复讨论 BTC.D 与山寨轮动。2025-09-29: "Bitcoin dominance going up doesnt mean your altcoins are getting crushed, just means Bitc… |
| cap_041_dont_catch_falling_knives | 0.63 | 不是无脑抄底，而是等 discounted levels 和结构确认。2025-01-23: "Would love a re-test of $91,794 nPOC level. I look to buy at discounted … |
| cap_043_cut_losses_early | 0.61 | 会明确承认错误并把风险放前面。2024-06-30: "Took a loss on an altcoin that was nuked -50%"；2024-04-30: "Added. Clenched. Risk in place. … |

## 核心交易哲学

> "I look to buy at discounted prices, not premiums."

**解读**: 只在折价区找多，不在高位追价。

> "Perfect example of how I like to be trading  DCA into levels of discounted price, and scaling out to the upside  It's not about going "all in" or "all out" at one spot."

**解读**: 偏好分批建仓、分批止盈，而不是单点梭哈。

> "Plan the trade, trade the plan."

**解读**: 先定义价位和路径，再按预案执行，不随情绪和噪音改来改去。

## 明确反对的行为

- 横盘和清淡并不自动等于转空，尤其节假日和区间环境里不要过度解读。
  > "Never mistaken slow price action for market weakness."

## 信心词汇

- **高信心**: `Long and strong`, `structure looks flawless`, `really looks like it wants higher`, `higher`, `primed`
- **低信心**: `Would love a re-test`, `Not sure if we get it`, `I think`, `Maybe we get`, `Still thinking`

## 独创能力（LLM 涌现）

### nPOC Retest Framework（nPOC 回测框架）

识别历史成交量分布留下的裸 POC（nPOC）价位，把它们当作回踩买点、反弹目标或价格磁吸位；若与当前区间上下沿重合，则优先级更高。

> 几乎是他最鲜明的方法：2025-07-30 "$115,655 nPOC print hit. Now run it back up to $122,560"；2025-01-23 "Would love a re-test of $91,794 nPOC level"；2025-03-26 "Do

### Range Acceptance / Rejection（区间接受-拒绝框架）

围绕价格是否重新被区间接纳、在边界被拒绝、或发生偏离后回归来交易，本质是拍卖市场里的接受/拒绝判断。

> 2026-01-31 "Either we run up and rejection recent support and it turns into resistance, or we get acceptance back into range"；2024-01-29 也直接提到 "gettin

### Discount vs Premium Bidding（折价区挂单、溢价区回避）

只在看涨结构中的折价区逐步建仓，尽量不在局部高位或 ATH 附近重仓追多，除非有很强的趋势延续证据。

> 2025-01-23 "I look to buy at discounted prices, not premiums."；2025-06-26 "DCA into levels of discounted price, and scaling out to the upside"。

## 喊单命中率（图表验证）

| 维度 | 数值 |
|------|------|
| 排名 | 13/16 |
| 30d 命中率 | 36% |
| 7d 命中率 | 40% |
| 可验证 call 数 | 25 |
| call/总图比 | 29/40 |
| 给价位比例 | 55.2% |
| 多空比 | L25/S0 |

> 数据来源：crypto-kol-quant COMPARISON.md（2024-01 ~ 2026-04，BTC 30d 基准涨率 53.7%）

## 评估

- **量化 IC（30d）**: -0.128
- **跟单/学习价值**: 中(反向指标价值)
- **核心优势**: 市场结构体系 + 波段(天级)视角
- **核心弱点**: 画像基于 LLM 蒸馏，非实盘验证

## 备注

- 数据来源：crypto-kol-quant 项目（39,843 条推文 + 17,657 张图表，99 交易员蒸馏）
- IC 计算：trader_composite_ic.csv，30d forward return，832 天回测
- 画像为 LLM 自动提取，可能存在遗漏或误读——素材充分时建议手动校对升级
