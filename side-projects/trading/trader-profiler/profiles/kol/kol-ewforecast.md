---
id: ewforecast
name: "@ewforecast"
market: [altcoin-cex, btc, commodities, us-stock]
role: [trader, researcher]
timeframe: [swing]
lang: en
follow_value: 0
learn_value: 1
risk: moderate
depth: lite
---

# @ewforecast — 市场结构 · 波段(天级) · 中性

## 基本信息

| 项目 | 内容 |
|------|------|
| 识别ID | [@ewforecast](https://x.com/ewforecast) |
| 活跃市场 | Crypto（BTC, ETH, XRP, XAU, XAG）|
| 流派 | 市场结构 + 纯技术分析/宏观/risk_first |
| 时间框架 | 波段(天级) |
| 默认偏向 | 中性 |
| 数据来源 | crypto-kol-quant LLM 蒸馏（推文 + 图表截图）|
| 量化信任度 | 信号较弱（IC -0.000） |

## 核心特征

他与一般 TA 交易员的区别在于，核心不是裸形态，而是先用 Elliott Wave 给出大结构，再用 Fib、均线、三角形/楔形、invalidations 去做落地执行。另一个鲜明特征是跨资产映射很强，经常把 DXY、SPX、收益率、BTC dominance、BTC/NDQ ratio 放进同一叙事里。虽然发图很多、带教育属性，但口径通常保留条件句，强调确认位而非绝对预测。

## 交易风格

| 维度 | 判断 |
|------|------|
| 时间框架 | 波段(天级) |
| 进场逻辑 | 市场结构 + 纯技术分析/宏观/risk_first |
| 风险偏好 | 稳健 |
| 默认偏向 | 中性 |
| 常交易标的 | BTC, ETH, XRP, XAU, XAG, DXY, SPX, EURUSD, OIL |

## 能力标签

- **主要能力**: structural_bias（Elliott Wave 3）, indicator_rule（Fib 618 Retracement Support）, risk_rule（Dont Catch Falling Knives）, indicator_rule（Moving Average Reclaim）
- **辅助能力**: pattern_setup（Trend Pullback Continuation）, pattern_setup（Falling Wedge Breakout）, pattern_setup（Ascending Triangle）

## 方法论框架（LLM 蒸馏）

| 能力 | 权重 | 证据 |
|------|------|------|
| cap_023_elliott_wave_3 | 0.98 | 核心语言几乎全是 Elliott Wave：如“$USDJPY Shows Sharp Decline – Wave 3 of Bearish Impulse in Play”“$ALGOrand ... above March 2024 … |
| cap_022_fib_618_retracement_support | 0.86 | 2026-04-09 QQQ: “Closed above the 200 day MA and the 62% ret. at 605 yesterday.” 图片2直接标出 0.5、0.618、0.786；图片5/7 也大量使用 0.3… |
| cap_041_dont_catch_falling_knives | 0.84 | 2024-03-15 直接写“Never buy the first dip.” 这是非常鲜明的反抄底规则，和其等待 wave 4/ABC 完成后再接 wave 5 的做法一致。… |
| cap_069_moving_average_reclaim | 0.82 | 2026-04-09 QQQ: “Closed above the 200 day MA... Today it closed above the 100 DMA too.” 2026-04-10 还明确说“Use the EMA 200 … |
| cap_014_trend_pullback_continuation | 0.80 | 他反复写“wave 4 correction”后接“wave 5 can be now in progress”。例如 2025-01-28 黄金“bouncing from projected support for wave 4, so… |
| cap_001_falling_wedge_breakout | 0.72 | 2026-02-25 BTC CME: “bounced after yesterday’s intraday wedge in subwave (c) of wave 'b'. A move back above channel resi… |
| cap_010_ascending_triangle | 0.68 | 他大量做三角形突破叙事。2024-11-15 “Ripple Is Breaking Bullish Triangle”，2026-04-09 “EUR/JPY: Bullish Trend Extends After Triangle B… |
| cap_043_cut_losses_early | 0.66 | 2026-04-09 “3 PD Array Rule... Learn where to keep yours stops, partial according to ICT” 明确在讲止损位置与分批止盈；图片8 也直接标注 “INVAL… |

## 核心交易哲学

> "3 PD Array Rule ✔️  “When 3 PD Arrays are violated, your ass is next.” - Michael J Huddleston"

**解读**: 连续失守多个 PD Array/关键结构位时，不要硬扛，止损和减仓必须跟上。

> "Use the EMA 200 for identifying bull or bear markets, and EMA 100 as a slightly faster alternative or complement."

**解读**: 先用慢均线定义市场状态，再在该状态内寻找波浪与回调机会。

> "How to change your life in 12 months:  1) Stop trading 0DTEs every week. 2) Stick with further-dated options. (+1 month out) 3) Use the 15/30minute chart for confirmation on entries/exits."

**解读**: 避免高噪音、高 Gamma 的短期期权博弈，用更长久期和更高一层级的确认改善执行质量。

## 明确反对的行为

- 第一次急跌后的反弹不急着接，等修正结构与确认位完成后再做多。
  > "Never buy the first dip."

## 信心词汇

- **高信心**: `as expected`, `should act as support`, `bears back`, `risk-on is still here`, `price still obeys this rule`
- **低信心**: `can be`, `could be`, `there's a chance`, `ideally`, `watch out`

## 独创能力（LLM 涌现）

### Elliott ABC Correction Mapping（艾略特 ABC 修正结构映射）

识别之字形、平台形、复杂修正等 ABC 结构，判断当前处于 A、B、C 哪一段，以及修正完成后趋势恢复或延续的概率。

> 推文里高频出现“after an ABC correction”“intraday ABC pullback in wave iv”“corrective rebound suggests more consolidation before bearish continuation”。seed 里只

### Wave Triangle Breakout（波浪三角形突破）

识别收敛/运行三角形，尤其是出现在 wave B 或 wave IV 时，交易其突破后进入终端推动浪的那一段。

> 2026-02-20 黄金“final wave (e) of a bullish running triangle in wave 'b'”；2026-04-10 Brent “Wave triangle theory in progress”；2026-01-26 EURUSD “Breaks 

### Leading/Ending Diagonal Recognition（引导楔形/终结楔形识别）

识别艾略特波浪中的引导楔形或终结楔形，并以对角线边界的突破/跌破作为方向确认。

> 2025-01-29 DXY: “After a broken wedge with a leading diagonal pattern...” 2025-10-28 LTC 也提到“leading diagonal into wave A/1”。这不是 seed 里普通 wedge 能完整表达的

## 喊单命中率（图表验证）

| 维度 | 数值 |
|------|------|
| 排名 | 8/16 |
| 30d 命中率 | 46% |
| 7d 命中率 | 40% |
| 可验证 call 数 | 15 |
| call/总图比 | 39/39 |
| 给价位比例 | 94.9% |
| 多空比 | L26/S12 |

> 数据来源：crypto-kol-quant COMPARISON.md（2024-01 ~ 2026-04，BTC 30d 基准涨率 53.7%）

## 评估

- **量化 IC（30d）**: -0.000
- **跟单/学习价值**: 低(信号不显著)
- **核心优势**: 市场结构体系 + 波段(天级)视角
- **核心弱点**: 画像基于 LLM 蒸馏，非实盘验证

## 备注

- 数据来源：crypto-kol-quant 项目（39,843 条推文 + 17,657 张图表，99 交易员蒸馏）
- IC 计算：trader_composite_ic.csv，30d forward return，832 天回测
- 画像为 LLM 自动提取，可能存在遗漏或误读——素材充分时建议手动校对升级
