---
id: byzgeneral
name: "@byzgeneral"
market: [altcoin-cex, btc]
role: [trader, researcher]
timeframe: [swing]
lang: en
follow_value: 1
learn_value: 1
risk: moderate
depth: lite
---

# @byzgeneral — derivatives · 波段(天级) · 逆向

## 基本信息

| 项目 | 内容 |
|------|------|
| 识别ID | [@byzgeneral](https://x.com/byzgeneral) |
| 活跃市场 | Crypto（BTC, ETH, SOL, BTC.D, altcoins）|
| 流派 | derivatives + 市场结构/宏观/contrarian |
| 时间框架 | 波段(天级) |
| 默认偏向 | 逆向 |
| 数据来源 | crypto-kol-quant LLM 蒸馏（推文 + 图表截图）|
| 量化信任度 | 信号较弱（IC -0.031） |

## 核心特征

他和常规 TA 交易员的差别在于，核心不是形态学本身，而是把 OI、funding、basis、CVD、ETF flows 这些衍生品与订单流变量叠加到结构位上做判断。图表里几乎总有‘价格 + OI + funding/basis + volume/CVD’四件套，说明他更像是以仓位结构和流动性清洗为中心的交易员。整体上偏反身性与拥挤度分析，喜欢找‘杠杆被洗净后继续’或‘先扫流动性再走真实方向’的机会。

## 交易风格

| 维度 | 判断 |
|------|------|
| 时间框架 | 波段(天级) |
| 进场逻辑 | derivatives + 市场结构/宏观/contrarian |
| 风险偏好 | 稳健 |
| 默认偏向 | 逆向 |
| 常交易标的 | BTC, ETH, SOL, BTC.D, altcoins |

## 能力标签

- **主要能力**: derivatives_signal（Oi Climb Price Flat）, derivatives_signal（Funding Divergence）, derivatives_signal（Basis Blowout）, derivatives_signal（Liquidation Cluster Magnet）
- **辅助能力**: structural_bias（Liquidity Grab Sweep）, regime_classifier（Regime Ranging）, pattern_setup（Range Fade High Low）

## 方法论框架（LLM 蒸馏）

| 能力 | 权重 | 证据 |
|------|------|------|
| cap_033_oi_climb_price_flat | 0.98 | 他反复盯着 OI 与价格背离。[2024-06-30]“$BTC's OI went up $1b while price didn't go anywhere at all”; [2024-11-29]“Open interest res… |
| cap_059_funding_divergence | 0.91 | 他经常把 funding 当成健康度/拥挤度过滤器。[2025-04-29]“Neutral basis, keeps grinding against resistance... kinda looks like $BTC wants t… |
| cap_060_basis_blowout | 0.87 | 他直接用 perps basis / premium 判断多空拥挤。[2024-04-30]“perps basis is closer to neutral now”; [2024-01-31]“We still got a nice s… |
| cap_034_liquidation_cluster_magnet | 0.84 | 他明显在看清算分布与扫损路径。图4是 coinalyze 的全市场 liquidations；[2025-09-25]“quite likely that it does one more stop run, tapping 110k be… |
| cap_052_liquidity_grab_sweep | 0.82 | 图7 直接圈出 BTC 冲上区间上沿后的局部扫高；[2026-03-31]“Significant amount of liquidity taken at that local low... now probably wants to o… |
| cap_046_regime_ranging | 0.80 | 他很常先定义‘chop / range / no man's land’再决定不追单。[2025-03-29]“It's clear that we're just chopping, waiting for a catalyst”; [2… |
| cap_013_range_fade_high_low | 0.74 | 他常把交易框架建立在箱体边界与局部高低点上。图7 画出明显水平区间并在上沿附近评估反应；[2025-07-31]“I would only take a trade if takes either the local low/high ou… |
| cap_057_fake_breakout_trap | 0.73 | 图7 是突破区间上沿后在高位犹豫的典型真假突破观察；[2025-09-29]“$ETH starting to look like this was just a bear trap”; [2025-09-25] 先冲 110k 再 rel… |

## 核心交易哲学

> "Open interest reset, support held up. Looks to me like we're gonna take out the local highs and potentially take a stab at piercing 100k."

**解读**: 先看杠杆是否被洗掉，再看结构位是否仍然成立；若成立，则倾向顺原方向继续。

> "The market is stalling here. Even Coinbase's last bullish bidding session couldn't get us out of the range. Makes a lot of sense to be defensive here."

**解读**: 如果最强的买盘代理都推不出区间，就降低风险，不预设突破一定发生。

> "These smol moves from the past two weeks are basically irrelevant because the books are so dead. It's clear that we're just chopping, waiting for a catalyst to push us in a direction."

**解读**: 订单簿太薄、缺催化时，微小波动没有信息含量，不值得赋予趋势意义。

## 明确反对的行为

- 区间中部不交易，只在边界扫损后做反手或极短线反应。
  > "For me this is in no man's land. I would only take a trade if takes either the local low/high out and then you can scalp it into the other direction."

## 信心词汇

- **高信心**: `100%`, `pretty clear`, `very healthy`, `one of the most free trades ever`, `hard to imagine that this isn't`
- **低信心**: `kinda looks like`, `I think`, `personally`, `perhaps I'm wrong`, `mixed signals`

## 独创能力（LLM 涌现）

### Spot-Perp Orderflow Divergence（现货/永续订单流背离）

识别现货交易所流向与永续合约仓位/基差不一致的情形，例如现货在卖而永续溢价上升，或现货在买而杠杆并未同步扩张。用于判断上涨是否真实需求、是否存在被动派发，或是否处于挤仓前夜。

> [2024-04-30]“spot dumping... perps basis is closer to neutral now”; [2024-10-31]“The perps basis is rising because spot has been selling off today. Es

### Venue-Specific Passive Buyer/Seller Detection（分交易所被动买卖盘识别）

跟踪 Coinbase、Bitstamp、OKX、Bitfinex 等单一交易所的现货行为，识别持续性的被动卖家/买家、TWAP 执行，以及由特定场馆主导的方向压力。

> [2024-01-30]“Someone on OKX has been offloading a bunch of spot with limit orders all day”; [2024-07-30]“Coinbase $BTC spot CVD skyrocketed today, but

### OI Reset After Flush（清洗后持仓重置）

在一次剧烈但未破坏结构的价格波动后，未平仓合约显著回落，而价格仍守住关键支撑/阻力。该重置被视为杠杆洗净，提升原趋势延续概率。

> [2024-11-29]“Open interest reset, support held up. Looks to me like we're gonna take out the local highs”; [2025-05-30]“about $2b in OI closed on that

## 评估

- **量化 IC（30d）**: -0.031
- **跟单/学习价值**: 低(信号不显著)
- **核心优势**: derivatives体系 + 波段(天级)视角
- **核心弱点**: 画像基于 LLM 蒸馏，非实盘验证

## 备注

- 数据来源：crypto-kol-quant 项目（39,843 条推文 + 17,657 张图表，99 交易员蒸馏）
- IC 计算：trader_composite_ic.csv，30d forward return，832 天回测
- 画像为 LLM 自动提取，可能存在遗漏或误读——素材充分时建议手动校对升级
