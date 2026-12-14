---
id: chartsbtc
name: "@ChartsBTC"
market: [btc]
role: [trader, researcher, researcher]
timeframe: [position]
lang: en
follow_value: 1
learn_value: 3
risk: na
depth: lite
---

# @ChartsBTC — 周期分析 · 中长线(周级+) · 偏多

## 基本信息

| 项目 | 内容 |
|------|------|
| 识别ID | [@ChartsBTC](https://x.com/ChartsBTC) |
| 活跃市场 | Crypto（BTC）|
| 流派 | 周期分析 + 市场结构/宏观/链上分析 |
| 时间框架 | 中长线(周级+) |
| 默认偏向 | 偏多 |
| 数据来源 | crypto-kol-quant LLM 蒸馏（推文 + 图表截图）|
| 量化信任度 | 正向信号（IC +0.093，可跟） |

## 核心特征

他不是典型做短线图形交易的 TA，更像“比特币周期可视化研究员”：用减半、4 年周期、同日对照、CAGR、对数坐标把复杂行情压缩成可传播的长期框架。和一般 TA 不同，他极少讨论具体入场止损，而是不断用数据图像强化一个核心偏见：BTC 的长期结构性上升仍在延续。其风格兼具内容创作属性，图表高度标准化、叙事性强、非常适合建立长期 bullish positioning。

## 交易风格

| 维度 | 判断 |
|------|------|
| 时间框架 | 中长线(周级+) |
| 进场逻辑 | 周期分析 + 市场结构/宏观/链上分析 |
| 风险偏好 | undefined |
| 默认偏向 | 偏多 |
| 常交易标的 | BTC |

## 能力标签

- **主要能力**: cycle_time（Halving Cycle Phase）, cycle_time（4Year Cycle）, regime_classifier（Regime Trending Up）, regime_classifier（Parabolic Exhaustion）
- **辅助能力**: event_reaction（Etf Flows Proxy）, macro_correlation（M2 Growth Proxy）, onchain_signal（Lth Holding）

## 方法论框架（LLM 蒸馏）

| 能力 | 权重 | 证据 |
|------|------|------|
| cap_037_halving_cycle_phase | 0.98 | 核心内容几乎围绕减半节奏展开：如 [2024-04-29] “The first half is all about bouncing back, but the second? That's where the frenzy hits.”… |
| cap_038_4year_cycle | 0.96 | 他反复使用 4 年周期比较： [2024-05-25] “4 years ago 1 #BTC = $8,904 Today 1 #BTC = $69,032 That's a 675% increase or 67% CAGR”；[202… |
| cap_044_regime_trending_up | 0.90 | [2024-05-30] “Higher Highs Higher Lows #bitcoin”；[2024-04-28] “#bitcoin higher lows”。附图 8 用黑线分隔 epoch，并标注 $2→$152→$3k→$1… |
| cap_070_parabolic_exhaustion | 0.72 | 虽然整体偏多，但他非常强调周期内后段的‘frenzy/mania’阶段：[2024-04-29] “the second? That's where the frenzy hits.”；[2025-01-30] “I thought $10… |
| cap_040_etf_flows_proxy | 0.58 | [2024-02-29] 线程里写到 “With surging ETF demand...”；[2024-12-23] “Only $561M this week” 明显把 ETF 资金流当作需求代理变量。… |
| cap_062_m2_growth_proxy | 0.56 | [2024-03-30] 明确发过 “#bitcoin/M2”；说明他会把 BTC 与全球流动性代理做对照，不只看价格本身。… |
| cap_036_lth_holding | 0.46 | [2026-04-11] “This year 850,000 $BTC, 60,000–70,000 dolar aralığında toplandı... toplam arzın %9’undan fazlası” 这类供应在某价格… |
| cap_069_moving_average_reclaim | 0.42 | [2024-06-25] “#bitcoin mayer multiple a cool 1.07”；[2024-06-18] “Despite Realized Mayer Multiple momentum turning sour i… |

## 核心交易哲学

> "Linear scale is for amateurs. Step up your game by using  log scale."

**解读**: 分析 BTC 长周期必须优先使用对数坐标，否则会被名义价格变化误导。

> "History doesn't repeat itself, but it often rhymes"

**解读**: 不机械复制旧周期，但会用历史相似结构做情景推演。

> "The first half is all about bouncing back, but the second? That's where the frenzy hits."

**解读**: 减半后前半段偏修复，后半段才是主升和情绪狂热区。

> "Remind the family to zoom out this Christmas"

**解读**: 遇到短期噪音或情绪波动时，先拉长时间尺度，再做判断。

## 信心词汇

- **高信心**: `I'm calling it: next #bitcoin halving, six figures!`, `Bitcoin is much closer to $1M than most people realize.`, `Number go Up.`, `Heading much higher`, `Perspective is key`
- **低信心**: `if it happens again`, `may be`, `might just`, `How long will the pattern hold?`, `What do you see?`

## 独创能力（LLM 涌现）

### Log Scale Regime Framing（对数坐标长期框架）

默认用对数坐标观察比特币历史，把不同数量级的涨跌放到统一百分比尺度上，避免被名义价格锚定，并用于跨周期比较。

> [2024-05-26] “Is it even possible to make sense of the #bitcoin price history without grasping log scale?”；[2024-09-25] “Linear scale is for amateurs.

### On-This-Date Cross-Cycle Analog（同日跨周期对照）

把当前日期与 4/8/12 年前同一天对照，比较价格、CAGR 和周期位置，用于估算当前所处阶段和潜在路径。

> [2024-01-23]/[2024-01-28]/[2024-05-11]/[2024-06-17]/[2024-06-25] 多次发 “#bitcoin on this date”；[2024-10-31] “Current Bitcoin price $69,922 4 years ago $

### Realized Price Gravity（实现价格引力框架）

把实现价格及其衍生比率视为长期估值锚；熊市价格有回归实现价格的倾向，牛市中对实现价格的高溢价则定义市场过热程度。

> [2024-02-29] “Realized Price Index”; [2024-11-30] “The Bitcoin price has always revisited the realized price during bear markets.”；[2024-06-18] “Reali

## 喊单命中率（图表验证）

| 维度 | 数值 |
|------|------|
| 排名 | 2/16 |
| 30d 命中率 | 58% |
| 7d 命中率 | 47% |
| 可验证 call 数 | 17 |
| call/总图比 | 17/38 |
| 给价位比例 | 52.9% |
| 多空比 | L17/S0 |

> 数据来源：crypto-kol-quant COMPARISON.md（2024-01 ~ 2026-04，BTC 30d 基准涨率 53.7%）

## 评估

- **量化 IC（30d）**: +0.093
- **跟单/学习价值**: 中~高(信号正向)
- **核心优势**: 周期分析体系 + 中长线(周级+)视角
- **核心弱点**: 画像基于 LLM 蒸馏，非实盘验证

## 备注

- 数据来源：crypto-kol-quant 项目（39,843 条推文 + 17,657 张图表，99 交易员蒸馏）
- IC 计算：trader_composite_ic.csv，30d forward return，832 天回测
- 画像为 LLM 自动提取，可能存在遗漏或误读——素材充分时建议手动校对升级
