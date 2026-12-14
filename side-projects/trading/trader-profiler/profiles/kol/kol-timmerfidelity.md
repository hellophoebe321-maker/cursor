---
id: timmerfidelity
name: "@TimmerFidelity"
market: [btc, commodities, us-stock]
role: [trader, researcher]
timeframe: [swing]
lang: en
follow_value: 0
learn_value: 1
risk: moderate
depth: lite
---

# @TimmerFidelity — 混合 · macro · 偏多

## 基本信息

| 项目 | 内容 |
|------|------|
| 识别ID | [@TimmerFidelity](https://x.com/TimmerFidelity) |
| 活跃市场 | Crypto（BTC, Gold, SPX, ACWI, US10Y）|
| 流派 | 混合 + 宏观/市场结构/周期分析 |
| 时间框架 | macro |
| 默认偏向 | 偏多 |
| 数据来源 | crypto-kol-quant LLM 蒸馏（推文 + 图表截图）|
| 量化信任度 | 信号较弱（IC +0.007） |

## 核心特征

他不是纯K线派，而是把BTC放进“宏观流动性 + 硬通货相对价值 + 网络采用率”三层框架里看。与多数加密TA不同，他大量借用股票宽度、估值、期限利差、真实利率和全球M2来解释BTC，而不是只靠链上或衍生品情绪。图表上他偏好长期幂律/采用曲线/支撑区，而非高频形态交易。

## 交易风格

| 维度 | 判断 |
|------|------|
| 时间框架 | macro |
| 进场逻辑 | 混合 + 宏观/市场结构/周期分析 |
| 风险偏好 | 稳健 |
| 默认偏向 | 偏多 |
| 常交易标的 | BTC, Gold, SPX, ACWI, US10Y, DXY |

## 能力标签

- **主要能力**: macro_correlation（Yields Liquidity）, regime_classifier（Regime Trending Up）, macro_correlation（M2 Growth Proxy）, macro_correlation（Gold Flight To Safety）
- **辅助能力**: macro_correlation（Spx Risk On Off）, cycle_time（4Year Cycle）, regime_classifier（Regime Ranging）

## 方法论框架（LLM 蒸馏）

| 能力 | 权重 | 证据 |
|------|------|------|
| cap_029_yields_liquidity | 0.95 | 他反复把收益率/流动性当成风险资产驱动器。例：[2025-05-23] “we remain in the post-COVID regime where yields are driving the bus”；[2024-08-23] 讨… |
| cap_044_regime_trending_up | 0.92 | 他极常做“牛市仍在/趋势未坏”的regime判定。例：[2025-09-30] “We remain unquestionably in both a cyclical and secular bull market”；[2025-09-2… |
| cap_062_m2_growth_proxy | 0.90 | 他频繁用全球货币供应解释BTC/黄金。例：[2024-10-31] “the global money supply is back at an all-time high”；[2025-05-30] “global M2 makes a … |
| cap_030_gold_flight_to_safety | 0.88 | 他把BTC放在“hard money team”里，但明确由黄金领衔。例：[2026-02-27] “Bitcoin is an aspirational junior player on the hard money team (led … |
| cap_028_spx_risk_on_off | 0.82 | 他经常把BTC与全球股市风险偏好绑定。例：[2025-07-24] “When the mojo hits and liquidity is on the rise, bitcoin tends to participate”；图5下方面板… |
| cap_038_4year_cycle | 0.80 | 他明确承认并跟踪BTC四年周期。例：[2025-07-23] “Bitcoin reached yet another new all-time high, and has continued to follow its 4-year cy… |
| cap_046_regime_ranging | 0.72 | 他会明确识别震荡筑底阶段。例：[2026-04-03] “Bitcoin continues to hold on to the $65-$70k range as it is trying to form a base”；图1/3都写出 … |
| cap_040_etf_flows_proxy | 0.70 | 他会把ETF/ETP流量作为需求代理。例：[2024-11-27] “Flows into BTC ETPs continue to be strong, and appear to be one of the main forces be… |

## 核心交易哲学

> "Bitcoin is an aspirational junior player on the hard money team (led by gold), and not the end-all-be-all store of value"

**解读**: 把BTC放在硬通货篮子里看，但默认黄金是主导资产，BTC只是高beta追随者。

> "We remain unquestionably in both a cyclical and secular bull market."

**解读**: 先判断周期牛和长期牛是否仍成立，再决定是否忽略中途回撤噪音。

> "Bitcoin is a network asset, and like all networks its market value has grown exponentially to the size of its network (per Metcalfe’s law)."

**解读**: 估值BTC不能只看K线，必须看网络采用率和地址增长这种底层需求。

> "nothing good happens above 4.5% when the risk-free rate is competitive with risky assets"

**解读**: 把10年美债收益率关键阈值当成风险资产估值压缩警报线。

## 信心词汇

- **高信心**: `unquestionably`, `remains highly relevant`, `there is no question`, `nothing good happens above 4.5%`, `it has been my view all along`
- **低信心**: `I think`, `my guess is`, `it’s possible, I guess`, `could`, `seems`

## 独创能力（LLM 涌现）

### BTC Power Law Support Framework（BTC 幂律支撑框架）

使用比特币长期幂律趋势线与支撑带，判断价格是在长期牛市中的筑底、过热还是均值回归重置。

> 图1/2/3都直接画出 “BTC price power law support line / trendline”，并标注 $60k 附近 support line、support zone；[2026-04-03] 也说 BTC 在 $65-$70k forming a base。

### Metcalfe Adoption Curve Valuation（梅特卡夫采用曲线估值）

把比特币视作网络资产，通过非零地址数、钱包数和S曲线增长路径，将价格与采用率代理变量进行比较估值。

> [2025-03-26] 明说 “Bitcoin is a network asset... per Metcalfe’s law”；图6《Bitcoin's Adoption Curve》与图5余额≥$1地址数都在重复这个框架。

### Breadth Divergence Regime Check（市场宽度背离状态检查）

使用市场宽度指标，如站上50/200日均线的股票比例、等权/市值加权相对表现、宽度冲刺是否跟随，来确认或质疑上涨趋势的持续性。

> 图8是典型宽度仪表板；[2025-06-24] “negative divergence between price and breadth”；[2026-02-24] 等权SPX跑赢Mag7 12%。

## 喊单命中率（图表验证）

| 维度 | 数值 |
|------|------|
| 排名 | 14/16 |
| 30d 命中率 | 33% |
| 7d 命中率 | 66% |
| 可验证 call 数 | 12 |
| call/总图比 | 15/52 |
| 给价位比例 | 26.7% |
| 多空比 | L13/S2 |

> 数据来源：crypto-kol-quant COMPARISON.md（2024-01 ~ 2026-04，BTC 30d 基准涨率 53.7%）

## 评估

- **量化 IC（30d）**: +0.007
- **跟单/学习价值**: 低(信号不显著)
- **核心优势**: 混合体系 + macro视角
- **核心弱点**: 画像基于 LLM 蒸馏，非实盘验证

## 备注

- 数据来源：crypto-kol-quant 项目（39,843 条推文 + 17,657 张图表，99 交易员蒸馏）
- IC 计算：trader_composite_ic.csv，30d forward return，832 天回测
- 画像为 LLM 自动提取，可能存在遗漏或误读——素材充分时建议手动校对升级
