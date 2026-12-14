---
id: krugermacro
name: "@krugermacro"
market: [altcoin-cex, btc, commodities, us-stock]
role: [trader, researcher]
timeframe: [swing]
lang: en
follow_value: 1
learn_value: 2
risk: moderate
depth: lite
---

# @krugermacro — 宏观 · 波段(天级) · 逆向

## 基本信息

| 项目 | 内容 |
|------|------|
| 识别ID | [@krugermacro](https://x.com/krugermacro) |
| 活跃市场 | Crypto（BTC, ETH, SOL, SPX, NASDAQ）|
| 流派 | 宏观 + contrarian/市场结构/risk_first |
| 时间框架 | 波段(天级) |
| 默认偏向 | 逆向 |
| 数据来源 | crypto-kol-quant LLM 蒸馏（推文 + 图表截图）|
| 量化信任度 | 反向指标（IC -0.063，反着做） |

## 核心特征

他不是纯图形派，而是把宏观、政策沟通、战争事件和价格行为揉成一个统一框架来交易。与很多 CT 交易员不同，他特别重视“市场对坏消息的反应”以及事件是否被提前预告，这使他经常在恐慌 headline 后做反身性的逆向判断。图表上他很克制，偏爱干净的结构、区间、均线和 regime 判断，而不是堆砌指标。

## 交易风格

| 维度 | 判断 |
|------|------|
| 时间框架 | 波段(天级) |
| 进场逻辑 | 宏观 + contrarian/市场结构/risk_first |
| 风险偏好 | 稳健 |
| 默认偏向 | 逆向 |
| 常交易标的 | BTC, ETH, SOL, SPX, NASDAQ, Silver, Gold, Memecoins |

## 能力标签

- **主要能力**: macro_correlation（Spx Risk On Off）, event_reaction（Fomc Risk Off）, macro_correlation（Yields Liquidity）, regime_classifier（Regime Volatile）
- **辅助能力**: pattern_setup（Range Fade High Low）, pattern_setup（Fake Breakout Trap）, regime_classifier（Regime Trending Up）

## 方法论框架（LLM 蒸馏）

| 能力 | 权重 | 证据 |
|------|------|------|
| cap_028_spx_risk_on_off | 0.90 | 他反复把加密放进更大的 risk-on/risk-off 框架里看。例: 2026-02-28 说 'Reminder that historically the S&P 500 displays a consistent buy the … |
| cap_039_fomc_risk_off | 0.82 | 他对 FOMC 的预判是其框架核心之一。例: 2025-12-10 'My base case for today's FOMC 1) 25bp cut... 2) Powell raises the bar for additional … |
| cap_029_yields_liquidity | 0.74 | 他经常把 Fed、降息、资产购买、流动性条件映射到风险资产。例: 2025-12-11 长文区分 RMP 与 QE；2026-04-08 预期 'a non-hawkish Fed'；2025-01-30 专门讨论 'Goldilocks'… |
| cap_047_regime_volatile | 0.73 | 他非常重视 crash 后的波动率 regime。例: 2025-10-31 'A sharp increase in volatility after a major market crash is 100% normal'; 2025-… |
| cap_013_range_fade_high_low | 0.68 | 他会明确给出区间交易框架，而不是只讲方向。例: 2025-02-28 'BTC did lose its prior range by a wide margin. If that was indeed a bottom would exp… |
| cap_057_fake_breakout_trap | 0.66 | 他经常用 bear trap / failed move 思维。最直接例子仍是 2025-02-28: 'Above 92 you have a bear trap.' 这说明他不追第一段反弹，而是等确认真假突破。… |
| cap_044_regime_trending_up | 0.63 | 他在强趋势阶段会显著偏多，并不羞于表达仓位。例: 2024-11-30 'Everything is pumping... I'm max long. Not concerned at all. Quite the contrary.'；2… |
| cap_069_moving_average_reclaim | 0.58 | 他的图表偏简洁，但会用关键均线/回收作为趋势切换确认。附图 6 明确叠加了 SMA；附图 7 也是纯价格结构配合少量均线工具。对应推文 2026-02-28 'Bitcoin is now up on bad news, having fu… |

## 核心交易哲学

> "Memecoins are for trading not holding."

**解读**: 高 beta 垃圾资产只当交易工具，不赋予长期价值叙事。

> "BTC did lose its prior range by a wide margin. If that was indeed a bottom would expect it to trade up to 89-92 and then fall back to the 80s again to fill a new range. Above 92 you have a bear trap."

**解读**: 先定义区间与失败条件，再交易反弹；强反弹若无确认也可能只是陷阱。

> "Everything is pumping. And people asking me if I'm concerned. I'm max long. Not concerned at all. Quite the contrary. It's way too soon to be concerned."

**解读**: 强趋势初中段不急着找顶，趋势和仓位要允许自己偏激进。

## 明确反对的行为

- 少讨论无法交易和无法验证的宏大叙事，多看能驱动仓位决策的变量。
  > "People keep asking me what I think about a recession, or bringing it up in every conversation on X. Stop. It’s unpredictable, over-discussed, and useless for decision-making."

## 信心词汇

- **高信心**: `I'm max long`, `BTC $100k next week`, `Bitcoin turning an important corner today`, `Increasingly looking like the worst is behind`, `Risk sending`
- **低信心**: `Looks like`, `My base case`, `would expect`, `still think`, `ideal inflexion area`

## 独创能力（LLM 涌现）

### Geopolitical Shock Buy-the-News（地缘冲突利空落地反买）

当地缘军事事件引发第一波恐慌下跌时，如果袭击高度预告化、实际伤亡有限、风险资产很快止跌，则把首波下杀视为可反手买入的事件冲击，而不是新趋势起点。

> 2026-02-28 'Bitcoin is now up on bad news, having fully reversed the initial crash'; 同日又说 S&P 在军事冲突中常见 'buy the news pattern'。附图 1 和附图 8 都体现他在盯事件时间线。

### Bad-News-Up Character Change（利空不跌即性格切换）

市场面对明确利空却不再继续下跌，说明交易性格发生切换；比起新闻本身，价格对新闻的反应更重要。

> 2026-02-28 'Bitcoin is now up on bad news, having fully reversed the initial crash. First time this happens since March 2023.'

### Policy Communication Regime Mapping（政策沟通主导市场 regime）

将市场波动映射到政策沟通质量、关税表述路径和预期管理，而不是简单归因于单一变量。

> 2025-03-28 'Stocks have been plummeting because Trump's tariffs are bad for growth and earnings, and his comms increase uncertainty'; 2025-03-31 'What

## 评估

- **量化 IC（30d）**: -0.063
- **跟单/学习价值**: 中(反向指标价值)
- **核心优势**: 宏观体系 + 波段(天级)视角
- **核心弱点**: 画像基于 LLM 蒸馏，非实盘验证

## 备注

- 数据来源：crypto-kol-quant 项目（39,843 条推文 + 17,657 张图表，99 交易员蒸馏）
- IC 计算：trader_composite_ic.csv，30d forward return，832 天回测
- 画像为 LLM 自动提取，可能存在遗漏或误读——素材充分时建议手动校对升级
