---
id: macrocrg
name: "@MacroCRG"
market: [altcoin-cex, btc]
role: [trader, researcher]
timeframe: [swing]
lang: en
follow_value: 1
learn_value: 2
risk: moderate
depth: lite
---

# @MacroCRG — 混合 · 波段(天级) · 偏多

## 基本信息

| 项目 | 内容 |
|------|------|
| 识别ID | [@MacroCRG](https://x.com/MacroCRG) |
| 活跃市场 | Crypto（BTC, ETH, SOL, DOGE, WIF）|
| 流派 | 混合 + 纯技术分析/derivatives/宏观 |
| 时间框架 | 波段(天级) |
| 默认偏向 | 偏多 |
| 数据来源 | crypto-kol-quant LLM 蒸馏（推文 + 图表截图）|
| 量化信任度 | 反向指标（IC -0.092，反着做） |

## 核心特征

他不是纯粹的画线派，而是把高周期收盘、均线收复、资金费/OI、周末流动性和宏观流动性揉成一个很交易员化的执行框架。相比一般 TA 账号，他对 perp 结构扭曲、Bart 行情、清算与 spot bid 的敏感度明显更高。整体上长期偏多，但短线非常接受先扫流动性、先折磨持仓再走主趋势的市场现实。

## 交易风格

| 维度 | 判断 |
|------|------|
| 时间框架 | 波段(天级) |
| 进场逻辑 | 混合 + 纯技术分析/derivatives/宏观 |
| 风险偏好 | 稳健 |
| 默认偏向 | 偏多 |
| 常交易标的 | BTC, ETH, SOL, DOGE, WIF, memecoins, FARTCOIN |

## 能力标签

- **主要能力**: pattern_setup（Pin Bar Rejection）, indicator_rule（Moving Average Reclaim）, structural_bias（Liquidity Grab Sweep）, derivatives_signal（Funding Divergence）
- **辅助能力**: pattern_setup（Fake Breakout Trap）, regime_classifier（Regime Ranging）, derivatives_signal（Liquidation Cluster Magnet）

## 方法论框架（LLM 蒸馏）

| 能力 | 权重 | 证据 |
|------|------|------|
| cap_055_pin_bar_rejection | 0.90 | 2024-06-30: "weekly candle is a ginormous pinbar with an 8% wick (high probability reversal candle)   Full send"，明显把长影线拒… |
| cap_069_moving_average_reclaim | 0.84 | 2024-06-30: "BTC tryna reclaim its 1H200EMA/MA for first time since early June"；2024-04-30 也单独发 "BTC 1D100EMA"。说明他频繁用关键均… |
| cap_052_liquidity_grab_sweep | 0.83 | 2024-10-31: "Lovely late long flush after NY open"；2026-01-31 期待 "capitulation spike"；图 7 在周线低点下方画出粉色流动性区域，明显关注扫低点后的反应。… |
| cap_059_funding_divergence | 0.82 | 2024-06-30: "Funding + perps basis flat"，但他同时配合 breakout/pinbar 看多，说明他会把价格强、杠杆情绪不热视为更健康的上涨结构。… |
| cap_057_fake_breakout_trap | 0.81 | 图 1、图 2 反复用 Bart / double Bart 头像标注冲高回落、急跌拉回的假突破路径；2024-12-30: "They double Barted us  Pain"。他非常在意破位后无法维持的陷阱行情。… |
| cap_046_regime_ranging | 0.79 | 2025-03-30: "Still just chopping/ranging, waiting for resolution"；2025-11-30: "either reclaim $92k or ~$87k is area to w… |
| cap_034_liquidation_cluster_magnet | 0.77 | 2026-01-31: "Hopefully we get a nice high volume capitulation spike w/ liquidations to set a bottom"；2026-02-28: "i wond… |
| cap_033_oi_climb_price_flat | 0.76 | 2024-04-30: "Open interest +12,000BTC in less than 24H"；2024-07-30: "$2B BTC OI cleansed yday"。他持续跟踪 OI 的堆积与清洗来判断下一段波动。… |

## 核心交易哲学

> "They double Barted us  Pain"

**解读**: 把 Bart / double Bart 当成典型的合约陷阱与低流动性反复抽打结构。

> "BTC either reclaim $92k or ~$87k is area to watch, not much to do in-between"

**解读**: 只做区间边界和关键收复/失守，中间噪音区域不硬做。

> "The Big Short as a movie caused an irreparable amount of damage to market participants over the last decade"

**解读**: 反对为了做英雄而过早猜顶做空，顺大趋势比自我叙事更重要。

## 明确反对的行为

- 周末价格行为默认降权，必须等工作日和现货确认。
  > "never trust a weekend short squeeze  never trust any weekend move for that matter..."

## 信心词汇

- **高信心**: `Full send`, `time to pay attention`, `phenomenal looking low`, `high probability`, `That's a beauty of a breakout`
- **低信心**: `probably nothing`, `Interesting.`, `Could it be...`, `manifesting`, `not much to do in-between`

## 独创能力（LLM 涌现）

### Bart Pattern / Double Bart（Bart 形态 / 双 Bart）

价格先垂直拉升或下杀，随后横盘，再以近似对称的方式反向走完，常见于低流动性或合约主导的假突破/假跌破行情。

> 2024-12-30: "They double Barted us  Pain"；图 1、图 2 直接用辛普森头像把多个 Bart 路径画在 BTC 5m 图上。

### Higher Timeframe Candle Close Anchoring（高周期收盘锚定框架）

把周线、月线、季度线收盘视为趋势确认核心节点；强收盘提高趋势延续概率，弱收盘则降低信心或等待确认。

> 2024-03-31: "Bitcoin about to close highest quarterly candle *ever*"；2024-06-30: "That's a mf gorgeous weekly candle"；2025-06-29: "What a weekly candl

### Weekend Crypto Move Skepticism（周末行情低可信度过滤）

对周末的突破、逼空或急拉保持怀疑，除非工作日开盘后有明确现货跟随确认。

> 2026-02-28: "never trust a weekend short squeeze  never trust any weekend move for that matter"；2025-11-30: "Question is, do we trust the Sunday pamp"

## 评估

- **量化 IC（30d）**: -0.092
- **跟单/学习价值**: 中(反向指标价值)
- **核心优势**: 混合体系 + 波段(天级)视角
- **核心弱点**: 画像基于 LLM 蒸馏，非实盘验证

## 备注

- 数据来源：crypto-kol-quant 项目（39,843 条推文 + 17,657 张图表，99 交易员蒸馏）
- IC 计算：trader_composite_ic.csv，30d forward return，832 天回测
- 画像为 LLM 自动提取，可能存在遗漏或误读——素材充分时建议手动校对升级
