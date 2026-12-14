---
id: cryptomichnl
name: "@CryptoMichNL"
market: [altcoin-cex, btc]
role: [trader, researcher]
timeframe: [swing]
lang: en
follow_value: 1
learn_value: 3
risk: moderate
depth: lite
---

# @CryptoMichNL — 混合 · 波段(天级) · 偏多

## 基本信息

| 项目 | 内容 |
|------|------|
| 识别ID | [@CryptoMichNL](https://x.com/CryptoMichNL) |
| 活跃市场 | Crypto（BTC, ETH, BTC.D, OTHERS, LINK）|
| 流派 | 混合 + 周期分析/宏观/市场结构 |
| 时间框架 | 波段(天级) |
| 默认偏向 | 偏多 |
| 数据来源 | crypto-kol-quant LLM 蒸馏（推文 + 图表截图）|
| 量化信任度 | 正向信号（IC +0.072，可跟） |

## 核心特征

他不是纯图形派，也不是纯宏观派，而是把周期估值、全球流动性、BTC.D 轮动和简单直观的支撑阻力/流动性扫单框架揉在一起。与很多 TA 交易员不同，他长期公开表达强烈的山寨季偏见，尤其强调 ETH 领涨与 BTC.D 见顶后的资金轮动。另一个明显特征是内容创作者属性很强，经常把复杂判断压缩成易传播的宏观结论和几张高时间框架图。

## 交易风格

| 维度 | 判断 |
|------|------|
| 时间框架 | 波段(天级) |
| 进场逻辑 | 混合 + 周期分析/宏观/市场结构 |
| 风险偏好 | 稳健 |
| 默认偏向 | 偏多 |
| 常交易标的 | BTC, ETH, BTC.D, OTHERS, LINK, ALT market cap |

## 能力标签

- **主要能力**: indicator_rule（Btc Dominance Shift）, cycle_time（Mvrv Zscore Cycle）, structural_bias（Liquidity Grab Sweep）, macro_correlation（M2 Growth Proxy）
- **辅助能力**: macro_correlation（Yields Liquidity）, pattern_setup（Trend Pullback Continuation）, indicator_rule（Rsi Bullish Divergence）

## 方法论框架（LLM 蒸馏）

| 能力 | 权重 | 证据 |
|------|------|------|
| cap_065_btc_dominance_shift | 0.95 | 反复把 BTC Dominance 当作山寨季开关。推文如 [2025-08-31]“First actual breakdown of the #Bitcoin dominance in three years. This #Altcoi… |
| cap_068_mvrv_zscore_cycle | 0.90 | 图1就是“Bitcoin: MVRV Z-Score 2YR Rolling”，并用历史低点箭头标出周期底部；[2026-01-30]“The current Z-Score of $BTC is lower than during the… |
| cap_052_liquidity_grab_sweep | 0.88 | “take liquidity”几乎是他的核心语言。[2024-12-30]“Liquidity taken and bounce back on #Altcoins and #Bitcoin.”；[2024-09-30]“Took the… |
| cap_062_m2_growth_proxy | 0.82 | 图2直接用“Bitcoin - Global Liquidity”与 BTC 价格拟合，并写出 fair value；[2025-11-30]“The fair value of #Bitcoin, based on liquidity, … |
| cap_029_yields_liquidity | 0.80 | 多次把收益率/美元回落与加密走强直接挂钩。[2025-01-30]“Yields down, Dollar down, $ETH vs. $BTC up strongly, #Altcoins surging.”；[2024-10-30]“… |
| cap_014_trend_pullback_continuation | 0.78 | 他大量用‘上涨后回踩找 higher low，再续涨’的思路。[2024-12-30]“The uptrend has begun. It's now searching for a higher low”; [2025-05-31]“$E… |
| cap_015_rsi_bullish_divergence | 0.76 | 他非常常用 bullish divergence 来抓轮动或底部。[2025-01-31]“Massive bullish divergence on $ETH / $BTC.”；[2024-10-30]“Massive bullish d… |
| cap_069_moving_average_reclaim | 0.74 | 图7 在 OTHERS/BTC 周线图上直接写“Same conclusion & reclaim of 200-week MA.”，说明他把关键均线收复当作趋势切换确认。图6/图8 也明显用均线作趋势与回踩判断。… |

## 核心交易哲学

> "People want the 1,000% upside, but can't handle the 50% downside. You can't have the first without the latter, part of the game."

**解读**: 高收益必然伴随深回撤，承受不了波动就拿不到大周期回报。

> "The first move after the FOMC is almost always a fake move on #Bitcoin and #Altcoins. It traps everyone and then it rotates the other way around."

**解读**: 重大事件后的第一脚走势常是诱多/诱空，先等假动作完成再判断真方向。

> "We're at disbelief with #Bitcoin. We're at depression with #Altcoins. Both of them turn out to be great events in the future with great returns."

**解读**: 把市场心理阶段当成反向配置工具，尤其偏爱抑郁/怀疑阶段的买点。

> "The general lesson is: - Stay in your positions. - Avoid leverage. - Do the opposite of your emotions. - Don't panic during massive volatility. Up or down."

**解读**: 大波动期不被情绪驱动，少用杠杆，以持仓耐心穿越波动。

## 明确反对的行为

- 他的执行风格是逆情绪、逆拥挤度，在无人问津时布局。
  > "Nobody wants to buy #Altcoins at the lows. Everyone wants to buy #Altcoins at the highs."

## 信心词汇

- **高信心**: `about to explode`, `100% certainty`, `the bull market has barely begun`, `the end of the bear market is indeed here`, `party time`
- **低信心**: `I think`, `I expect`, `likely`, `should`, `wouldn't be surprised`

## 独创能力（LLM 涌现）

### Liquidity Sweep Then Reversal（扫流动性后反转）

价格先去扫明显前高/前低或局部流动性池，随后快速反向回到区间或原趋势中。他把这个当作方向确认和时机触发器，尤其常用于关键位与事件窗口前后。

> [2024-09-30]“Took the liquidity above the recent highs, and is coming back down.”；[2024-12-30]“Liquidity taken and bounce back on #Altcoins and #Bitco

### ETH-Led Altcoin Rotation（ETH 领涨驱动山寨轮动）

当 ETH/BTC 走强或出现看多背离时，预期资金从 BTC 轮动进入山寨。他用它来判断风格切换，而不是单纯判断大盘涨跌。

> [2025-01-31]“Massive bullish divergence on $ETH / $BTC... rotation taking place.”；[2025-06-29]“#Altcoin summer... it's because of $ETH.”；[2024-11-30]“

### Altcoin Sentiment Washout Accumulation（山寨极端冷清期吸筹）

当山寨严重跑输、社交热度极低、情绪进入抑郁/怀疑阶段时，他把这视为后续延迟牛市前的优质吸筹窗口。

> [2024-12-29]“Most #Altcoins are still at their cycle low in $BTC valuation. The social media platforms are ghost towns.”；[2025-03-30]“We're at depress

## 评估

- **量化 IC（30d）**: +0.072
- **跟单/学习价值**: 中~高(信号正向)
- **核心优势**: 混合体系 + 波段(天级)视角
- **核心弱点**: 画像基于 LLM 蒸馏，非实盘验证

## 备注

- 数据来源：crypto-kol-quant 项目（39,843 条推文 + 17,657 张图表，99 交易员蒸馏）
- IC 计算：trader_composite_ic.csv，30d forward return，832 天回测
- 画像为 LLM 自动提取，可能存在遗漏或误读——素材充分时建议手动校对升级
