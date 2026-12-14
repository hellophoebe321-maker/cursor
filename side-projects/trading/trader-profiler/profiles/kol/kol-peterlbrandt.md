---
id: peterlbrandt
name: "@PeterLBrandt"
market: [btc]
role: [trader]
timeframe: [swing]
lang: en
follow_value: 1
learn_value: 1
risk: moderate
depth: lite
---

# @PeterLBrandt — 混合 · 波段(天级) · 逆向

## 基本信息

| 项目 | 内容 |
|------|------|
| 识别ID | [@PeterLBrandt](https://x.com/PeterLBrandt) |
| 活跃市场 | Crypto（BTC, HYPE, PLTR, WTI, US software equities）|
| 流派 | 混合 + 纯技术分析/市场结构/contrarian |
| 时间框架 | 波段(天级) |
| 默认偏向 | 逆向 |
| 数据来源 | crypto-kol-quant LLM 蒸馏（推文 + 图表截图）|
| 量化信任度 | 信号较弱（IC +0.043） |

## 核心特征

他不是只画经典形态的纯图表派，而是把艾略特波浪、斐波回撤、均线、TD Sequential、成交量分布和“institutional zone”拼成一个可执行的结构化框架。与一般 TA 交易员不同，他很明显带有强烈的估值/叙事反身性和逆向色彩，愿意在热门共识里公开找错价。另一点很突出的是，他会把具体止损、长期均线、波动环境和宏观信用线索放进同一决策流程里。

## 交易风格

| 维度 | 判断 |
|------|------|
| 时间框架 | 波段(天级) |
| 进场逻辑 | 混合 + 纯技术分析/市场结构/contrarian |
| 风险偏好 | 稳健 |
| 默认偏向 | 逆向 |
| 常交易标的 | BTC, HYPE, PLTR, WTI, US software equities |

## 能力标签

- **主要能力**: structural_bias（Elliott Wave 3）, indicator_rule（Fib 618 Retracement Support）, indicator_rule（Moving Average Reclaim）, risk_rule（Cut Losses Early）
- **辅助能力**: pattern_setup（Trend Pullback Continuation）, regime_classifier（Regime Trending Down）, indicator_rule（Ma Death Cross）

## 方法论框架（LLM 蒸馏）

| 能力 | 权重 | 证据 |
|------|------|------|
| cap_023_elliott_wave_3 | 0.87 | 图4清楚标注了(1)(2)(3)(4)(5)与后续 ABC 调整，并把未来上行目标写成 3、4、5 三个浪位，这是标准艾略特框架。… |
| cap_022_fib_618_retracement_support | 0.84 | 图4、图6都直接标出 0.5 / 0.618 回撤区作为潜在买回或目标区，典型用法是把前一推动段的 0.618 当作主要支撑带。… |
| cap_069_moving_average_reclaim | 0.78 | 推文“$HIMS Bulls need to help the stock recover its 200 WMA... a move above this price will give bulls momentum”就是典型的关键均线收… |
| cap_043_cut_losses_early | 0.76 | 推文“Bought some DOCN(SL $75)/NET today”直接公开止损位 SL；另一条还转发“getting better at cutting losers”，说明止损执行是显性规则。… |
| cap_014_trend_pullback_continuation | 0.72 | 图6在大趋势上涨后，等待价格回撤到均线与回撤带附近；图1还写到“still holding long-dated put options… since the fall of 2025”，说明他会围绕大趋势做延续而不是纯短线噪音。… |
| cap_045_regime_trending_down | 0.70 | 图6显示价格跌破中期均线、向下进入 C 浪目标区；图1里他公开维持对 PLTR 的长期看空观点，属于识别并顺应下行 regime。… |
| cap_019_ma_death_cross | 0.66 | 图4、图6都叠加了 50/200 MA；推文“$HIMS Bulls need to help the stock recover its 200 WMA”明确把长期均线当作趋势分界。… |
| cap_070_parabolic_exhaustion | 0.62 | 图4的走势先经历近乎抛物线加速上冲，再进入急跌 ABC 调整；他对高估值 PLTR 的连续唱空也体现对抛物线估值/价格末端的衰竭判断。… |

## 核心交易哲学

> "The first step to profitable trading is entering at an institutional zone."

**解读**: 先找大资金真实成交区，再谈方向和盈亏比；没有机构区位，其他线条都不够硬。

> "Bought some DOCN(SL $75)/NET today, and also bought PLTR/APP as a short term bounce trade."

**解读**: 交易可以做反弹，但必须预先定义止损，而且把它写出来。

> "$HIMS Bulls need to help the stock recover its 200 WMA"

**解读**: 长期均线不是装饰物，而是多空力量要重新夺回的关键边界。

## 明确反对的行为

- 对热门叙事和拥挤共识天然保持怀疑，尤其在估值脱离增长现实的时候。
  > "I think this is $PLTR fanboi math"

## 信心词汇

- **高信心**: `The first step to profitable trading is`, `Bulls need to help the stock recover its 200 WMA`, `should be`, `breaking bear pennant`, `fanboi math`
- **低信心**: `I think`, `at best`, `short term bounce trade`, `should be safe`, `Market expecting negotiations to go well?`

## 独创能力（LLM 涌现）

### Institutional Zone Entry（机构成交区入场）

识别机构资金大概率集中建仓/派发的成交区，等待价格回到该区域后再入场；该区域的重要性高于普通支撑阻力线。

> 推文原话：“The first step to profitable trading is entering at an institutional zone. This is exactly where institutional money placed large buy or sell or

### Volume Profile Node Map（成交量分布节点地图）

使用可见区间成交量分布识别高成交接受区与低成交拒绝区，并围绕这些节点制定回归或延续目标。

> 图6右侧明显叠加 VRVP/Volume Profile，用成交密集区和空白区来定义 C 浪回撤区与潜在支撑。

### TD Sequential Exhaustion（TD Sequential 衰竭计数）

利用 DeMark/TD Sequential 的 setup/countdown 递减、重置或衰竭来判断趋势何时失去动能，以及反转/停顿概率何时上升。

> 推文“ The TD has decreased significantly in recent weeks which signals ...”；图4、图6底部也都显示 TD 指标栏。

## 评估

- **量化 IC（30d）**: +0.043
- **跟单/学习价值**: 低(信号不显著)
- **核心优势**: 混合体系 + 波段(天级)视角
- **核心弱点**: 画像基于 LLM 蒸馏，非实盘验证

## 备注

- 数据来源：crypto-kol-quant 项目（39,843 条推文 + 17,657 张图表，99 交易员蒸馏）
- IC 计算：trader_composite_ic.csv，30d forward return，832 天回测
- 画像为 LLM 自动提取，可能存在遗漏或误读——素材充分时建议手动校对升级
