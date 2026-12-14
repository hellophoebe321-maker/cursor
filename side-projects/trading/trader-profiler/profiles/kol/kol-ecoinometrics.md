---
id: ecoinometrics
name: "@ecoinometrics"
market: [altcoin-cex, btc, commodities]
role: [trader, researcher]
timeframe: [swing]
lang: en
follow_value: 1
learn_value: 3
risk: moderate
depth: lite
---

# @ecoinometrics — 混合 · macro · 偏多

## 基本信息

| 项目 | 内容 |
|------|------|
| 识别ID | [@ecoinometrics](https://x.com/ecoinometrics) |
| 活跃市场 | Crypto（BTC, ETH, MSTR, BTC_ETF, NASDAQ100）|
| 流派 | 混合 + 宏观/周期分析/市场结构 |
| 时间框架 | macro |
| 默认偏向 | 偏多 |
| 数据来源 | crypto-kol-quant LLM 蒸馏（推文 + 图表截图）|
| 量化信任度 | 正向信号（IC +0.078，可跟） |

## 核心特征

他不像传统画形态的 TA 交易员，更像把 BTC 当成一个由 ETF 资金流、宏观流动性、纳指 beta 和减半周期共同驱动的“可量化宏观资产”。他的图表几乎都是模型图、回归图、滚动流量图和跨周期对比图，而不是入场点精细化的 K 线 setup。另一个显著特征是强烈的 BTC-first 视角：他更愿意解释机构需求、货币贬值、MSTR/ETF 持仓集中，而不是追逐山寨短线叙事。

## 交易风格

| 维度 | 判断 |
|------|------|
| 时间框架 | macro |
| 进场逻辑 | 混合 + 宏观/周期分析/市场结构 |
| 风险偏好 | 稳健 |
| 默认偏向 | 偏多 |
| 常交易标的 | BTC, ETH, MSTR, BTC_ETF, NASDAQ100, GOLD |

## 能力标签

- **主要能力**: event_reaction（Etf Flows Proxy）, cycle_time（Halving Cycle Phase）, cycle_time（4Year Cycle）, macro_correlation（Spx Risk On Off）
- **辅助能力**: macro_correlation（Yields Liquidity）, macro_correlation（M2 Growth Proxy）, indicator_rule（Btc Dominance Shift）

## 方法论框架（LLM 蒸馏）

| 能力 | 权重 | 证据 |
|------|------|------|
| cap_040_etf_flows_proxy | 0.98 | 这是他最核心的框架之一，反复把 ETF 净流入/流出直接当成 BTC 价格驱动器。例：2024-04-27 “When the demand coming from the ETFs is flat, Bitcoin gets stuck.… |
| cap_037_halving_cycle_phase | 0.90 | 图 1 直接把第 4 次减半后的路径与前三个周期叠加比较，并用 ‘post-halving range’ 判断当前所处阶段；2025-03-17 推文也明确写 “Bitcoin's growth trajectory for this 4t… |
| cap_038_4year_cycle | 0.80 | 他经常把 BTC 放进跨周期、跨减半的长期比较框架，而不是短线 K 线形态。2024-02-14 “The last Bitcoin bull market came in below expectations. But now that … |
| cap_028_spx_risk_on_off | 0.78 | 他持续把 BTC 当作风险资产去看，与美股尤其科技股同步。2025-03-03 “Given the strong link between Bitcoin and US tech stocks, Bitcoin's long-term r… |
| cap_029_yields_liquidity | 0.74 | 他的宏观框架高度依赖金融条件、利率和流动性松紧。2025-06-26 “Bitcoin performs best when financial conditions are loose.”；2025-06-24 “The Fed stil… |
| cap_062_m2_growth_proxy | 0.73 | 他反复用货币供应扩张解释 BTC 的长期 beta。2024-11-29 “The US M2 money supply is growing. Historically, this has been positive for Bitcoi… |
| cap_065_btc_dominance_shift | 0.62 | 他明确跟踪 BTC dominance，并把其视为是否进入 alt season 的开关。2024-08-25 “Bitcoin's dominance continues to rise... We haven't seen anythi… |
| cap_030_gold_flight_to_safety | 0.50 | 他常把 BTC 与黄金放在储值/避险/货币贬值框架里比较。2024-03-09 “Meanwhile gold is making a new all-time high but the GLD ETF is bleeding cash.”… |

## 核心交易哲学

> "When the demand coming from the ETFs is flat, Bitcoin gets stuck."

**解读**: ETF 资金流是 BTC 中期价格的主驱动之一，没有持续净流入就不要期待顺畅趋势行情。

> "Bitcoin is the most effective hedge against currency debasement."

**解读**: 他把 BTC 的长期核心叙事定义为对货币贬值的对冲，而不是简单 CPI 通胀对冲。

> "There is no such thing as diminishing returns. There are only assets with small total market size."

**解读**: 不要机械地因为市值变大就假设 BTC 涨不动；先看总可寻址市场和机构化渗透空间。

> "This is the year of Bitcoin, not Ethereum."

**解读**: 在机构资金主导阶段默认优先配置 BTC 而不是 ETH，除非出现明确的轮动证据。

## 信心词汇

- **高信心**: `Historically, this has been positive for Bitcoin.`, `There is a statistically significant link`, `That’s a strong macro setup for Bitcoin.`, `This is exactly the kind of momentum needed to drive Bitcoin's price upward.`, `Bitcoin performs best when financial conditions are loose.`
- **低信心**: `If this breakout is genuine`, `could push higher`, `tends to`, `for now`, `not very encouraging`

## 独创能力（LLM 涌现）

### Nasdaq-Implied Fair Value Model（纳指隐含公允价值模型）

基于 BTC 与纳斯达克100长期对数线性关系估算公允价值，把现价相对模型价的折价/溢价当作交易与择时框架。

> 图 2 标题直接是 “Bitcoin’s Nasdaq-Implied Fair Value: $156,000”，并标注 “BTC at a 31% discount”；2025-03-26 推文也说 “There is a statistically significant link betwe

### Drawdown Depth-to-Duration Model（回撤深度-修复时长模型）

依据历史样本中 BTC 回撤幅度与修复耗时的关系，估计当前回撤大概还要持续多久。

> 图 8 直接写 “The deeper Bitcoin’s drawdowns The longer it takes to resolve”；2026-03-26 推文也说 “every additional 10% of drawdown adds about 80 days to the to

### Corporate Treasury Accumulation Acceleration（企业比特币金库加速吸筹）

跟踪上市公司尤其是 MicroStrategy 一类主体的 BTC 金库扩张速度，把其视为结构性需求和叙事放大器。

> 图 3、图 6 都是 MicroStrategy 持仓垂直上升；2025-03-24 推文 “MicroStrategy just added another 7,000 Bitcoin to their treasury.”；2024-11-25 “Bitcoin's price isn't th

## 评估

- **量化 IC（30d）**: +0.078
- **跟单/学习价值**: 中~高(信号正向)
- **核心优势**: 混合体系 + macro视角
- **核心弱点**: 画像基于 LLM 蒸馏，非实盘验证

## 备注

- 数据来源：crypto-kol-quant 项目（39,843 条推文 + 17,657 张图表，99 交易员蒸馏）
- IC 计算：trader_composite_ic.csv，30d forward return，832 天回测
- 画像为 LLM 自动提取，可能存在遗漏或误读——素材充分时建议手动校对升级
