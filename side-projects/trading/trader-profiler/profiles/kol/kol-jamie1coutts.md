---
id: jamie1coutts
name: "@Jamie1Coutts"
market: [btc, us-stock]
role: [trader, researcher, researcher]
timeframe: [swing]
lang: en
follow_value: 1
learn_value: 3
risk: moderate
depth: lite
---

# @Jamie1Coutts — 混合 · macro · 偏多

## 基本信息

| 项目 | 内容 |
|------|------|
| 识别ID | [@Jamie1Coutts](https://x.com/Jamie1Coutts) |
| 活跃市场 | Crypto（BTC, Crypto Top 200, L1s/L2s, DeFi apps, DXY）|
| 流派 | 混合 + 宏观/链上分析/市场结构 |
| 时间框架 | macro |
| 默认偏向 | 偏多 |
| 数据来源 | crypto-kol-quant LLM 蒸馏（推文 + 图表截图）|
| 量化信任度 | 正向信号（IC +0.066，可跟） |

## 核心特征

他不是纯价格形态派，而是把 BTC 当成全球流动性、美元、信用条件和机构资金流的高 beta 表达，再用链上/衍生品做二级确认。和一般 TA 交易员不同，他大量使用自建宏观-链上复合指标、广度指标和外推场景图，而不是只讨论支撑阻力。虽然长期偏多，但会在美元走强、流动性恶化和波动率失控时快速切换到防守或反身性复盘模式。

## 交易风格

| 维度 | 判断 |
|------|------|
| 时间框架 | macro |
| 进场逻辑 | 混合 + 宏观/链上分析/市场结构 |
| 风险偏好 | 稳健 |
| 默认偏向 | 偏多 |
| 常交易标的 | BTC, Crypto Top 200, L1s/L2s, DeFi apps, DXY, Global Liquidity/M2, ETF flows |

## 能力标签

- **主要能力**: macro_correlation（M2 Growth Proxy）, macro_correlation（Dxy Inverse Btc）, event_reaction（Etf Flows Proxy）, macro_correlation（Yields Liquidity）
- **辅助能力**: macro_correlation（Credit Spreads Widening）, cycle_time（Ism Pmi Cycle）, onchain_signal（Lth Holding）

## 方法论框架（LLM 蒸馏）

| 能力 | 权重 | 证据 |
|------|------|------|
| cap_062_m2_growth_proxy | 0.98 | 高频核心框架。2024-11-28: “Global M2 bottomed at $94T in Q4 2022 and has since climbed to $105T.”；2025-04-23: “With central ban… |
| cap_027_dxy_inverse_btc | 0.92 | 2025-01-26: “DXY is the key variable... likely bounce here, but a breakdown = BTC ATHs.”；2025-11-19: “Bitcoin and crypto… |
| cap_040_etf_flows_proxy | 0.82 | 2025-09-24: “The weight of this market now sits more with the ETF flows.”；2025-11-18: “ETF (green) & BTC Co's (orange) s… |
| cap_029_yields_liquidity | 0.76 | 2025-01-26: “US Treasury volatility (MOVE Index) is near 3-year lows. Lower volatility in the global collateral asset = … |
| cap_064_credit_spreads_widening | 0.70 | 2025-01-26: “Investment-grade corporate Spreads are tightening pointing to improving risk appetite.”；2026-03-22: “Credit… |
| cap_063_ism_pmi_cycle | 0.67 | 2025-04-23: “Bitcoin's potential trajectory given where we are in the business and liquidity cycles.”；他多次把 business cycl… |
| cap_036_lth_holding | 0.66 | 2025-05-28: “LTH-SOPR captures when that potential is realized—when long-term holders actually move coins to lock in gai… |
| cap_047_regime_volatile | 0.64 | 2026-02-06: “Bitcoin implied volatility (BVIV) at 88.55, closing in on the FTX-collapse peak...” 图片5直接把 BVIV、成交额、RSI并列观察… |

## 核心交易哲学

> "“DXY is the key variable.”"

**解读**: 交易前先看美元，不先看 K 线本身。美元是风险资产最关键的门槛变量。

> "“Below are extrapolations from past cycles, not my base case...”"

**解读**: 会做历史外推，但明确区分情景推演与基准判断。

> "“The spice must flow. Aka—monetary expansion is inevitable. It’s just a matter of time.”"

**解读**: 默认法币体系会继续扩张，长期方向先看流动性，再看币价。

## 明确反对的行为

- 少做空泛预测，更重视条件、路径和概率。
  > "“Predictions are like the proverbial, everyone's got one 😁”"

## 信心词汇

- **高信心**: `“DXY is the key variable.”`, `“It has been patently clear to me”`, `“The spice must flow”`, `“the structural bid”`, `“the weight of this market now sits more with the ETF flows”`
- **低信心**: `“potential trajectory”`, `“Fair to expect”`, `“likely”`, `“could see”`, `“my base case”`

## 独创能力（LLM 涌现）

### Global Liquidity Index Composite（全球流动性综合指数）

构建全球流动性综合指数，汇总央行资产负债表、汇率效应、货币总量与抵押品条件，用其变化率和拐点来映射加密资产 beta，而不是只盯单一宏观序列。

> 2025-04-23: “Global Liquidity hits new ATHs...”；图片7下方面板直接标注“Total Global Liquidity (EMA)”。

### Liquidity-to-BTC Lag Model（流动性到 BTC 的滞后传导模型）

用固定或自适应滞后来建模流动性扩张/收缩对 BTC 的传导，通常把比特币视为全球货币扩张的延迟高 beta 表达。

> seed 里只有 M2 增长代理，但 Jamie 的图表更进一步，图片1与图片8都在做未来 6-12 个月路径外推，而非静态相关。

### Crypto Breadth Thrust（加密市场广度推进）

用等权/市值加权比、365日新低、跨板块参与度来跟踪加密市场内部广度，识别投降、出清和向广谱山寨扩散的阶段。

> 2025-04-28: “Bullish Trinity: 1. Max Fear 2. Equities Breadth Thrust 3. Bullish Macro Regime”；2024-06-26、2024-09-26、2025-04-24 多次用 Top200 equal-weight

## 评估

- **量化 IC（30d）**: +0.066
- **跟单/学习价值**: 中~高(信号正向)
- **核心优势**: 混合体系 + macro视角
- **核心弱点**: 画像基于 LLM 蒸馏，非实盘验证

## 备注

- 数据来源：crypto-kol-quant 项目（39,843 条推文 + 17,657 张图表，99 交易员蒸馏）
- IC 计算：trader_composite_ic.csv，30d forward return，832 天回测
- 画像为 LLM 自动提取，可能存在遗漏或误读——素材充分时建议手动校对升级
