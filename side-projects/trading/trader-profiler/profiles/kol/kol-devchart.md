---
id: devchart
name: "@devchart"
market: [altcoin-cex, btc]
role: [trader]
timeframe: [swing]
lang: en
follow_value: 1
learn_value: 1
risk: aggressive
depth: lite
---

# @devchart — 混合 · 波段(天级) · 逆向

## 基本信息

| 项目 | 内容 |
|------|------|
| 识别ID | [@devchart](https://x.com/devchart) |
| 活跃市场 | Crypto（BTC, ETH, ALTS, WIF, CORE）|
| 流派 | 混合 + 内容创作者/contrarian/纯技术分析 |
| 时间框架 | 波段(天级) |
| 默认偏向 | 逆向 |
| 数据来源 | crypto-kol-quant LLM 蒸馏（推文 + 图表截图）|
| 量化信任度 | 信号较弱（IC -0.047） |

## 核心特征

他不像纯技术派那样堆大量指标，更像是“高时间框架水平位 + 失效位交易 + 头条/情绪催化”的混合型交易者。内容风格极强，很多推文是 meme、政治或市场情绪表达，但真正有用的方法论浓缩在少数几句：守关键位、等 flip、错了就按 invalidation 认错。相较其他 TA 账号，他更依赖叙事和社媒情绪温度计，而不是系统化指标矩阵。

## 交易风格

| 维度 | 判断 |
|------|------|
| 时间框架 | 波段(天级) |
| 进场逻辑 | 混合 + 内容创作者/contrarian/纯技术分析 |
| 风险偏好 | 激进 |
| 默认偏向 | 逆向 |
| 常交易标的 | BTC, ETH, ALTS, WIF, CORE, MOVE, PUMP |

## 能力标签

- **主要能力**: pattern_setup（Range Fade High Low）, regime_classifier（Regime Trending Down）, risk_rule（Dont Catch Falling Knives）, risk_rule（Cut Losses Early）
- **辅助能力**: structural_bias（Ict Breaker Block）, structural_bias（Liquidity Grab Sweep）, pattern_setup（Pin Bar Rejection）

## 方法论框架（LLM 蒸馏）

| 能力 | 权重 | 证据 |
|------|------|------|
| cap_013_range_fade_high_low | 0.86 | 图表中最明确的是 ETHUSDT 周线用黄色框标出上方约 3.9k-4.0k 阻力、下方约 1.9k 支撑，属于典型高时间框架区间位交易。推文也反复强调 support/support zone：如 [2024-04-30] “$BTC d… |
| cap_045_regime_trending_down | 0.80 | ETH 周线图从 2025 高点快速回落至 1.9k 附近，结构是 lower highs + 强下跌腿；他对市场的措辞也常是弱势环境判断，如 [2025-10-30] “This market just looks horrible. M… |
| cap_041_dont_catch_falling_knives | 0.78 | [2025-03-29] “What will you do if $ETH ends up dropping to the $1k level?” 显示他会预设更深跌幅而不是盲目抄底；[2025-01-29] 询问 WIF 是否可 ref… |
| cap_043_cut_losses_early | 0.71 | [2026-04-10] “Trading the invalidation.” 这是很典型的以失效位为止损/反手锚点的表达，说明他不是预测式死扛，而是围绕 invalidation 做交易执行。… |
| cap_048_ict_breaker_block | 0.64 | ETH 周线图里前期平台/突破位被重新标为黄色支撑区，接近“前阻力变支撑/前支撑变阻力”的 breaker 思路；[2024-08-24] “we need to see a flip of the $1.5 region to fully… |
| cap_052_liquidity_grab_sweep | 0.56 | 图表在 2025 下跌到 1.9k 区域前后有明显长针插入关键位后收回，说明他关注关键区域的扫流动性/插针反应，而不只是收盘价本身。… |
| cap_055_pin_bar_rejection | 0.53 | ETH 周线图多个顶部与中继位置都出现长上影/长下影的拒绝 K，尤其 3.8k-4.0k 附近多次长针回落，显示他会把 wick rejection 作为区域有效性的证据。… |
| cap_065_btc_dominance_shift | 0.52 | [2024-10-30] “Now who do we have to sacrifice to finally see an Ethereum pump?”、图 5 “ALT SEASON 2021 / ALT SEASON 2025” … |

## 核心交易哲学

> "Trading the invalidation."

**解读**: 交易先看 thesis 何处失效，失效就撤，不为观点死扛。

> "we need to see a flip of the $1.5 region to fully reverse trend."

**解读**: 趋势反转不是猜出来的，要等关键位真正翻转确认。

> "What will you do if $ETH ends up dropping to the $1k level?😱"

**解读**: 默认预演极端 downside，不把当前支撑当成必守。

## 明确反对的行为

- 在高 beta 山寨上会做小仓位投机，但语气上就把它归类为可承受损失的风险资金。
  > "Eh fuck it, I am throwing some of my ramen noodle fund into a $PUMP entry at this level."

## 信心词汇

- **高信心**: `Trading the invalidation`, `need to see a flip`, `fully reverse trend`, `main support has been holding strong`, `support zone hit`
- **低信心**: `I guess`, `considering entering`, `really not seeing anything interesting`, `if we don't bounce from here`, `would consider refilling in?`

## 独创能力（LLM 涌现）

### HTF Horizontal Zone Mapping（高时间框架水平供需区标定）

在 1D/1W 图上先标出多月级别水平支撑阻力箱体，再等待价格在箱体附近出现反应、收回或拒绝后才承担方向性风险。

> ETH 周线图把 1.9k 与 3.9k 一带画成宽黄区；[2024-08-24] 直接说 $CORE main support holding，且需要 $1.5 region flip。

### Invalidation-First Trade Framing（先定义失效位再交易）

先定义哪一个价位会让交易逻辑失效，再围绕这个失效位去做仓位和执行，而不是先讲目标位故事。

> [2026-04-10] 直接写 “Trading the invalidation.”，这是他少数明确暴露方法论的原话。

### Headline Shock Repricing（政治头条冲击再定价）

当市场本就偏弱或压在关键支撑上时，把突发地缘政治或政策头条视作加密资产再定价催化剂。

> [2025-01-31] “Dude woke up and just decided he is going to nuke all our bags..”、[2025-02-28] “Did Trump announce another tariff while I was asleep or 

## 评估

- **量化 IC（30d）**: -0.047
- **跟单/学习价值**: 低(信号不显著)
- **核心优势**: 混合体系 + 波段(天级)视角
- **核心弱点**: 画像基于 LLM 蒸馏，非实盘验证

## 备注

- 数据来源：crypto-kol-quant 项目（39,843 条推文 + 17,657 张图表，99 交易员蒸馏）
- IC 计算：trader_composite_ic.csv，30d forward return，832 天回测
- 画像为 LLM 自动提取，可能存在遗漏或误读——素材充分时建议手动校对升级
