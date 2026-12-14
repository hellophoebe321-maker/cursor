---
id: coinhusays
name: "@CoinHuSays"
market: [altcoin-cex, btc, commodities, us-stock]
role: [trader, researcher]
timeframe: [swing]
lang: en
follow_value: 1
learn_value: 2
risk: moderate
depth: lite
---

# @CoinHuSays — 混合 · 波段(天级) · 偏多

## 基本信息

| 项目 | 内容 |
|------|------|
| 识别ID | [@CoinHuSays](https://x.com/CoinHuSays) |
| 活跃市场 | Crypto（BTC, ETH, LUNC, DOGE, PEPE）|
| 流派 | 混合 + 市场结构/宏观/内容创作者 |
| 时间框架 | 波段(天级) |
| 默认偏向 | 偏多 |
| 数据来源 | crypto-kol-quant LLM 蒸馏（推文 + 图表截图）|
| 量化信任度 | 反向指标（IC -0.100，反着做） |

## 核心特征

他不是纯粹的指标派，更像“水平位结构 + 宏观风险偏好 + 资金流叙事”的混合型交易员。图表上偏爱简单矩形区间、阻力翻支撑、周线均线与收盘确认，表达上又经常把链上大额流向、Coinbase 溢价和叙事热度揉成一个强传播性的交易故事。和常规 TA 号不同，他明显有内容创作者属性，愿意做高 Beta 的 meme/社区叙事，但真正下交易判断时仍保留‘等确认、设止损、可以不做’的底层风控。 

## 交易风格

| 维度 | 判断 |
|------|------|
| 时间框架 | 波段(天级) |
| 进场逻辑 | 混合 + 市场结构/宏观/内容创作者 |
| 风险偏好 | 稳健 |
| 默认偏向 | 偏多 |
| 常交易标的 | BTC, ETH, LUNC, DOGE, PEPE, SPX, Gold |

## 能力标签

- **主要能力**: structural_bias（Ict Breaker Block）, structural_bias（Smc Order Block）, risk_rule（Cut Losses Early）, macro_correlation（Spx Risk On Off）
- **辅助能力**: indicator_rule（Moving Average Reclaim）, pattern_setup（Trend Pullback Continuation）, regime_classifier（Regime Ranging）

## 方法论框架（LLM 蒸馏）

| 能力 | 权重 | 证据 |
|------|------|------|
| cap_048_ict_breaker_block | 0.90 | 图1明确画出前高水平阻力区，价格突破后回踩该区并尝试把阻力翻成支撑；他自己的文字也写了“BTC bulls trying to flip resistance to support ... nothing conclusive yet”。… |
| cap_026_smc_order_block | 0.82 | 图1和图5都用矩形框出关键供需区/回踩区，属于典型的水平订单块/供需带交易，而不是复杂指标体系。… |
| cap_043_cut_losses_early | 0.79 | 风控表达非常直接："如果跌破70,000我就止损，拜拜"、"想做多 不论是现货还是合约请都带好止损。就是赌，赌对了就吃一波大的，赌错了就立马认错止损。不要恋战"。… |
| cap_028_spx_risk_on_off | 0.76 | 他直接把 BTC 与 SPX 对比："If this is 2025 again, why is BTC still here? BTC was already making new ATHs at this level of retrac… |
| cap_069_moving_average_reclaim | 0.74 | 推文写道："nasdaq just closed back above its 20WMA for the first time in 10 weeks"；图4也重点展示价格重新站回周线均线带上方。… |
| cap_014_trend_pullback_continuation | 0.68 | 图4中 SPX 从均线区域强势反弹，属于典型趋势内回踩均线后延续；他对 BTC 的口径也是“early stages of a recovery, similar to what we saw in February 2023”。… |
| cap_046_regime_ranging | 0.67 | 他说："probably chops around all weekend, will assess on Monday how the weekly closed"，说明他会先识别周末震荡/无结论环境，再等周线收盘确认。… |
| cap_044_regime_trending_up | 0.65 | “$BTC likely already bottomed and is now attempting to break key high-timeframe resistance. We're in the early stages of… |

## 核心交易哲学

> "BTC bulls trying to flip resistance to support  good effort thus far but nothing conclusive yet  probably chops around all weekend, will assess on Monday how the weekly closed"

**解读**: 高时间框架关键位先看翻转是否成立，周末不轻易下结论，等周线收盘确认。

> "交易有三个方向：做多，做空，不做。第3个才是被大多数人忽略的。"

**解读**: 空仓也是主动决策，没优势时不交易。

> "交易就是找最简单的卷子来做  同一个市场找最简单的品种，不同的市场找最简单的市场道理是一样的"

**解读**: 只做最清晰、最容易的 setup，不在噪音市场里硬交易。

> "做交易中，学习技术的唯一的好处就是最终发现不用学习技术  也不需要学习技术  但是你不学技术你真的不知道无需学习技术"

**解读**: 技术分析对他更像是训练直觉和筛选框架，最终目标不是堆更多指标，而是更少更直接地决策。

## 明确反对的行为

- 预设失效位，触发即离场，不做拖延解释。
  > "如果跌破70,000我就止损，拜拜"

## 信心词汇

- **高信心**: `likely already bottomed`, `will shock the world`, `ISN’T A DREAM, IT’S DESTINY`, `God candle is loading`, `企稳就在这一两天了`
- **低信心**: `nothing conclusive yet`, `probably chops around all weekend`, `could reach`, `预计`, `大概率`

## 独创能力（LLM 涌现）

### Coinbase Premium Thrust（Coinbase 溢价脉冲）

把 Coinbase 溢价或 Coinbase 现货主导买盘的突然抬升，当作美国机构需求与短线趋势确认信号。

> 他写过“$BTC $ETH Mencetak titik tertinggi di coinbase premium index sejak Desember 2025”以及“Coinbase 一口气买了12000枚”。

### Weekly Close Gatekeeper（周线收盘确认闸门）

在高时间框架关键位附近，先不急于下结论，等周线收盘后再决定方向，把周末波动视为暂时性噪音。

> “probably chops around all weekend, will assess on Monday how the weekly closed”。

### Simple Market Rotation Filter（最简单卷子轮动筛选）

优先交易最清晰的市场和最简单的品种，不在难做的环境里硬做；必要时在加密、股票、黄金之间轮动寻找最容易的一张卷子。

> “交易就是找最简单的卷子来做 同一个市场找最简单的品种，不同的市场找最简单的市场道理是一样的 这几天在加密上亏的，在黄金上都赚回来了”。

## 评估

- **量化 IC（30d）**: -0.100
- **跟单/学习价值**: 中(反向指标价值)
- **核心优势**: 混合体系 + 波段(天级)视角
- **核心弱点**: 画像基于 LLM 蒸馏，非实盘验证

## 备注

- 数据来源：crypto-kol-quant 项目（39,843 条推文 + 17,657 张图表，99 交易员蒸馏）
- IC 计算：trader_composite_ic.csv，30d forward return，832 天回测
- 画像为 LLM 自动提取，可能存在遗漏或误读——素材充分时建议手动校对升级
