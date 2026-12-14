---
id: hsakatrades
name: "@HsakaTrades"
market: [altcoin-cex, btc]
role: [trader]
timeframe: [intraday]
lang: en
follow_value: 2
learn_value: 2
risk: aggressive
depth: lite
---

# @HsakaTrades — derivatives · 日内 · 逆向

## 基本信息

| 项目 | 内容 |
|------|------|
| 识别ID | [@HsakaTrades](https://x.com/HsakaTrades) |
| 活跃市场 | Crypto（BTC, ETH, SOL, ALT-PERPS, MEMECOINS）|
| 流派 | derivatives + contrarian/risk_first/市场结构 |
| 时间框架 | 日内 |
| 默认偏向 | 逆向 |
| 数据来源 | crypto-kol-quant LLM 蒸馏（推文 + 图表截图）|
| 量化信任度 | 反向指标（IC -0.118，反着做） |

## 核心特征

他区别于典型 TA 交易员的地方，在于核心 edge 更偏永续合约微观结构：OI、funding、清算位、上新节奏、注意力轮动，而不是密集画经典形态。公开表达极度 meme 化，但底层方法很一致：先分 regime，再找拥挤与流动性错位，最后做相对强弱和被迫平仓链。当前附图里真正的 K 线标注并不多，反而强化了这一点：他更像用梗图传播 position/risk 框架，而不是靠公开贴图教科书式讲解 TA。

## 交易风格

| 维度 | 判断 |
|------|------|
| 时间框架 | 日内 |
| 进场逻辑 | derivatives + contrarian/risk_first/市场结构 |
| 风险偏好 | 激进 |
| 默认偏向 | 逆向 |
| 常交易标的 | BTC, ETH, SOL, ALT-PERPS, MEMECOINS |

## 能力标签

- **主要能力**: derivatives_signal（Oi Climb Price Flat）, derivatives_signal（Liquidation Cluster Magnet）, regime_classifier（Regime Ranging）, regime_classifier（Regime Volatile）
- **辅助能力**: derivatives_signal（Funding Extreme Positive）, risk_rule（Cut Losses Early）, indicator_rule（Btc Dominance Shift）

## 方法论框架（LLM 蒸馏）

| 能力 | 权重 | 证据 |
|------|------|------|
| cap_033_oi_climb_price_flat | 0.90 | 他反复用 OI 读拥挤与即将释放的波动。例：2025-01-30 "Saylor on forbes cover >Global crypto OI -$700m in 15 minutes"；2025-02-03 "total OI do… |
| cap_034_liquidation_cluster_magnet | 0.87 | 明显盯清算位和被迫平仓链条。2024-02-29: "Whoever is throwing up these sell walls on binance futs $BTC, see you on the liq feed soon"；2… |
| cap_046_regime_ranging | 0.84 | 他经常先做市场环境分类。2024-08-19: "markets so muted we're back to yapping about the futility/utility of tokens"；2024-08-20: "when … |
| cap_047_regime_volatile | 0.82 | 他对事件波动 regime 很敏感。2025-01-23: "thanks for participating in the daily headline induced volatility event"；2025-01-29: "tim… |
| cap_032_funding_extreme_positive | 0.76 | 他显然会把极端 funding 当成 crowding 信号。2024-01-20: "Today you're asking for the one ticker that is paying 2% in funding every 4h… |
| cap_043_cut_losses_early | 0.70 | 风险处理并不恋战。2025-10-30: "closed everything at breakeven yesterday btw"；2024-02-28: "perfectly hedged let the rotatooors fig… |
| cap_065_btc_dominance_shift | 0.67 | 他非常重视 BTC/ETH/alt 之间的轮动，但不是机械预测拐点。2024-02-29: "no interest in trying to time the btc<>eth<>alt rotations  positioned in … |
| cap_044_regime_trending_up | 0.63 | 他的多头默认打法是抓强者延续而非抄底。2024-01-20: "Market chopping around? We simply continue longing the outperformers before they're the … |

## 核心交易哲学

> "Market chopping around?  We simply continue longing the outperformers before they're the outperformers"

**解读**: 震荡市不强行预测大盘方向，转而提前埋伏相对强势标的。

> "no interest in trying to time the btc<>eth<>alt rotations  positioned in all. more important is coin selection for alts."

**解读**: 不要执着于精确抓大类切换点，分散站位后把精力放在 alt 的筛选质量上。

> "thanks for participating in the daily headline induced volatility event   you can now go back to discussing whether the top is in or not until the next headline hits"

**解读**: 新闻驱动的剧烈波动通常是可重复的短周期事件，不要把每次 headline 都误判成结构性拐点。

## 明确反对的行为

- meme 交易尽量避免把仓位绑定在单一事件催化上，避免 thesis 过度脆弱。
  > "never burden your memes with an event driven catalyst."

## 信心词汇

- **高信心**: `see you on the liq feed soon`, `time to lock in`, `there is no second best market`, `choose pre outperformers`, `slurped a little`
- **低信心**: `probably`, `hopefully`, `I think`, `can assume`, `real number is probably 5x this`

## 独创能力（LLM 涌现）

### Pre-Outperformer Relative Strength Positioning（提前卡位相对强势币）

不是等币已经明显领涨才追，而是先找在回撤后抗跌、先吸收资金、即将接过注意力的标的，提前埋伏“未来的 outperformer”。

> 2024-01-20: "continue longing the outperformers before they're the outperformers"；2024-03-29: "put on the hat a month ago ... about to hit a 10x with 

### Perp Listing Rotation Trade（合约上新轮动交易）

跟踪交易所永续合约上新节奏，以及它对新币和相关板块造成的短时资金迁移；交易的是流动性转移，不是假设市场出现了净新增需求。

> 2024-01-18: "short term probably going to be more fruitful to play the flavour of the 24-72hr cartel coins perps"；2025-01-24: "a new listing doesn't m

### Headline Volatility Event Cycle（新闻标题波动事件周期）

把新闻/政策/舆情爆点视为周期性波动事件，短时压过慢变量叙事；降低方向执念，预期杠杆被清洗，交易的是反应与仓位结构，而不是新闻标题本身。

> 2025-01-23: "thanks for participating in the daily headline induced volatility event"；2025-01-29: "time to lock in for the weekly volatility event"。

## 评估

- **量化 IC（30d）**: -0.118
- **跟单/学习价值**: 中(反向指标价值)
- **核心优势**: derivatives体系 + 日内视角
- **核心弱点**: 画像基于 LLM 蒸馏，非实盘验证

## 备注

- 数据来源：crypto-kol-quant 项目（39,843 条推文 + 17,657 张图表，99 交易员蒸馏）
- IC 计算：trader_composite_ic.csv，30d forward return，832 天回测
- 画像为 LLM 自动提取，可能存在遗漏或误读——素材充分时建议手动校对升级
