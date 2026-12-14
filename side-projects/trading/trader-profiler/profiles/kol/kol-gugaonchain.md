---
id: gugaonchain
name: "@GugaOnChain"
market: [btc]
role: [trader, researcher, researcher]
timeframe: [swing]
lang: en
follow_value: 2
learn_value: 2
risk: conservative
depth: lite
---

# @GugaOnChain — 链上分析 · 波段(天级) · 中性

## 基本信息

| 项目 | 内容 |
|------|------|
| 识别ID | [@GugaOnChain](https://x.com/GugaOnChain) |
| 活跃市场 | Crypto（BTC）|
| 流派 | 链上分析 + 宏观/derivatives/risk_first |
| 时间框架 | 波段(天级) |
| 默认偏向 | 中性 |
| 数据来源 | crypto-kol-quant LLM 蒸馏（推文 + 图表截图）|
| 量化信任度 | 反向指标（IC -0.143，反着做） |

## 核心特征

他不像传统 TA 交易员那样以 K 线形态为中心，而是把 BTC 看成一个由链上流向、OTC 吸收、交易所库存、稳定币流动性和宏观冲击共同决定的“流动性系统”。他的特色是把机构吸筹与脆弱盘口并置分析：同一组数据既能说明中期底部稳固，也能说明短线极易发生 squeeze 或 flash crash。语言上经常构建“结构底座 + 战术脆弱性”的双层框架。

## 交易风格

| 维度 | 判断 |
|------|------|
| 时间框架 | 波段(天级) |
| 进场逻辑 | 链上分析 + 宏观/derivatives/risk_first |
| 风险偏好 | 保守 |
| 默认偏向 | 中性 |
| 常交易标的 | BTC |

## 能力标签

- **主要能力**: onchain_signal（Exchange Inflow Bearish）, event_reaction（Etf Flows Proxy）, onchain_signal（Lth Holding）, regime_classifier（Regime Volatile）
- **辅助能力**: derivatives_signal（Funding Extreme Positive）, derivatives_signal（Oi Climb Price Flat）, risk_rule（Dont Catch Falling Knives）

## 方法论框架（LLM 蒸馏）

| 能力 | 权重 | 证据 |
|------|------|------|
| cap_035_exchange_inflow_bearish | 0.93 | 反复把交易所净流入/鲸鱼入所当成抛压核心信号，例如 [2026-02-23] “Whales Dominate Exchange Deposits, Triggering Bitcoin Alert”；[2026-04-06] “capit… |
| cap_040_etf_flows_proxy | 0.83 | ETF 资金流是他分析 BTC 方向的高频变量，例如 [2025-11-22] “Record Bitcoin ETF Outflows Expose Retail Investor Exodus”；[2026-01-25] “Bitcoi… |
| cap_036_lth_holding | 0.80 | 多次强调强手/矿工不卖形成托底，例如 [2026-04-01] “Mineradores seguem segurando seus estoques”；[2025-12-17] “miners hold the line with a l… |
| cap_047_regime_volatile | 0.79 | 他非常重视高波动环境中的防守与脆弱性，例如 [2026-03-27] “Proteção de Capital”；[2026-03-31] “Low exchange liquidity makes $65k support a Flash… |
| cap_032_funding_extreme_positive | 0.76 | 经常把高资金费视为多头拥挤和挤压风险，例如 [2026-03-30] “High Funding Rates Signal Pressure”；[2026-04-08] “Long Squeeze Risk”；[2026-03-30] “F… |
| cap_033_oi_climb_price_flat | 0.74 | 高度关注 OI/价格背离和仓位堆积，例如 [2026-03-30] “Binance OI drops -2.13% ($6.23B), but Funding ... shows pressure on longs”；[2025-11-2… |
| cap_041_dont_catch_falling_knives | 0.71 | 他不是激进抄底型，遇到宏观灰犀牛/流动性恶化时倾向先保护资本，例如 [2026-03-27] “O momento agora é de Proteção de Capital”；[2026-04-09] 低量反弹吸引卖盘；[2026-04… |
| cap_034_liquidation_cluster_magnet | 0.68 | 语言里经常出现被动扫流动性/flash crash/long squeeze 的路径推演，例如 [2026-03-31] “$65k support a Flash Crash target”；[2026-04-08] “Long Sque… |

## 核心交易哲学

> "Nominal price is noise; structural value is the compass."

**解读**: 不要被现价噪音带着走，先找结构价值锚点，再做方向判断。

> "BTC at $67.9k and '0' signal (Risk On) suggest appetite, but -$177M Netflow reveals an "empty storefront.""

**解读**: 即便表面是 risk-on，也要检查交易所流动性是否空心化；价强不代表结构健康。

> "O momento agora é de Proteção de Capital."

**解读**: 宏观灰天鹅或流动性恶化时，优先保护本金而不是强行交易。

## 明确反对的行为

- 反对单因子宏观叙事，不接受“美元弱所以 BTC 必涨”这种粗糙相关性。
  > "The Myth of a Weak Dollar Boosting Bitcoin: Understanding What Really Matters"

## 信心词汇

- **高信心**: `confirms`, `cements`, `structural floor`, `defines Bitcoin`, `reveals`
- **低信心**: `suggest`, `could`, `risk`, `vulnerable`, `masks`

## 独创能力（LLM 涌现）

### OTC absorption dominance（OTC 吸筹主导度）

当 OTC 份额显著上升、交易所可见流通量下降时，视为机构在场外吸筹；这既能形成价格底座，也会让盘面流动性变薄、增加快速插针风险。

> [2026-03-29] “With 90.23% OTC dominance and record capitulation ... Smart Money locks supply”；[2026-03-30] “On exchanges, only $761M (6.17%) remain”。

### Structural floor ladder（结构底价阶梯）

用机构成本区和链上估值带构建多层下行地图，区分结构支撑、周期底和极端投降底，而不是只给单一目标位。

> [2026-03-25] “$70K: New institutional re-pricing support. $60K: Current cyclical Bottom ... $54K: Absolute ...”；[2026-03-23] “Liquidity ladder: $65k, 

### Empty storefront liquidity warning（空橱窗流动性预警）

如果价格维持或上涨，但交易所流动性和稳定币库存同步流失，则把行情视为战术上脆弱；浅盘口会放大挤压与闪崩。

> [2026-03-31] “-$177M de USDT saíram das exchanges ... 'vitrine esvaziada'”；[2026-03-31] “Low exchange liquidity makes $65k support a Flash Crash targe

## 评估

- **量化 IC（30d）**: -0.143
- **跟单/学习价值**: 中(反向指标价值)
- **核心优势**: 链上分析体系 + 波段(天级)视角
- **核心弱点**: 画像基于 LLM 蒸馏，非实盘验证

## 备注

- 数据来源：crypto-kol-quant 项目（39,843 条推文 + 17,657 张图表，99 交易员蒸馏）
- IC 计算：trader_composite_ic.csv，30d forward return，832 天回测
- 画像为 LLM 自动提取，可能存在遗漏或误读——素材充分时建议手动校对升级
