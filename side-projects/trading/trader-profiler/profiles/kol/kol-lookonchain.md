---
id: lookonchain
name: "@LookOnChain"
market: [altcoin-cex, btc]
role: [trader, researcher]
timeframe: [intraday]
lang: en
follow_value: 1
learn_value: 3
risk: moderate
depth: lite
---

# @LookOnChain — 链上分析 · 日内 · 中性

## 基本信息

| 项目 | 内容 |
|------|------|
| 识别ID | [@LookOnChain](https://x.com/LookOnChain) |
| 活跃市场 | Crypto（BTC, ETH, SOL, USDT, USDC）|
| 流派 | 链上分析 + derivatives/内容创作者/risk_first |
| 时间框架 | 日内 |
| 默认偏向 | 中性 |
| 数据来源 | crypto-kol-quant LLM 蒸馏（推文 + 图表截图）|
| 量化信任度 | 正向信号（IC +0.060，可跟） |

## 核心特征

LookOnChain 和传统 TA 交易员最大的区别，是他把“谁在转、谁在爆、谁在洗、谁在建仓”放在价格形态之前，核心框架是链上行为体识别而不是形态预测。即便发 K 线图，他也更常把清算点、交易记录、钱包流向和账户净值叠在图上，把价格当作链上事件的结果变量。内容上也明显偏事件驱动与法证化叙事，像一个实时链上情报台，而不是纯图表派。

## 交易风格

| 维度 | 判断 |
|------|------|
| 时间框架 | 日内 |
| 进场逻辑 | 链上分析 + derivatives/内容创作者/risk_first |
| 风险偏好 | 稳健 |
| 默认偏向 | 中性 |
| 常交易标的 | BTC, ETH, SOL, USDT, USDC, PEPE, WIF, MOODENG, memecoins |

## 能力标签

- **主要能力**: onchain_signal（Exchange Inflow Bearish）, event_reaction（Etf Flows Proxy）, derivatives_signal（Liquidation Cluster Magnet）, structural_bias（Liquidity Grab Sweep）
- **辅助能力**: onchain_signal（Stablecoin Supply Growth）, derivatives_signal（Funding Extreme Positive）, risk_rule（Cut Losses Early）

## 方法论框架（LLM 蒸馏）

| 能力 | 权重 | 证据 |
|------|------|------|
| cap_035_exchange_inflow_bearish | 0.95 | 这是他最稳定的框架之一：反复把“转入交易所/Prime”解读为潜在卖压。例子包括 [2024-06-26] “The US government wallets deposited 3,940 $BTC($241.22M) into #Co… |
| cap_040_etf_flows_proxy | 0.90 | 他大量跟踪 ETF / 机构钱包流向，把其当成需求代理。例子包括 [2024-09-27] “BlackRock bought another 1,434 $BTC...” 、[2024-09-28] “BlackRock bought a… |
| cap_034_liquidation_cluster_magnet | 0.88 | 附图 2 直接是 Hyperliquid 15m 图，上面密集标注多空清算点和清算价；附图 3/4 是具体爆仓记录与账户净值塌陷。他的推文也反复围绕‘谁会被清算、价格是否去扫清算位’展开，如 [2025-02-28] “When $BTC … |
| cap_052_liquidity_grab_sweep | 0.80 | 他不只是报爆仓，还会把“扫完流动性后迅速反弹”当成市场结构线索。[2026-03-30] “After liquidating Machi, the market quickly rebounded.” 这就是典型‘先扫清算/止损，再反转’… |
| cap_066_stablecoin_supply_growth | 0.78 | 稳定币增发被他明确当成流动性信号。例子包括 [2025-08-30] “Tether just minted another 1B $USDT!... combined $4B in stablecoins.”、[2025-11-29] “… |
| cap_032_funding_extreme_positive | 0.70 | 虽然他很少直接引用 funding 数值，但对高杠杆拥挤多头和长爆高度敏感。附图 4 显示 50.36x 杠杆、1 周 PnL -$99M；[2025-05-30] James Wynn 949 BTC 爆仓、[2025-07-29] PE… |
| cap_043_cut_losses_early | 0.62 | 他的内容经常以反例方式强调不止损的代价。[2025-08-29] “Whale 0xa523 is cutting losses as $ETH drops.”、[2025-09-29] “0x0ddf9 who was shorting … |
| cap_042_position_sizing_cap | 0.58 | 他不是传统教育型账号，但持续用极端案例强调仓位/杠杆失控风险。[2025-05-30] “He lost $99M+ in just one week!”、[2025-05-30] “Another gambler just wiped o… |

## 核心交易哲学

> "The winning strategy lately? Do the opposite of James Wynn."

**解读**: 把高曝光、高杠杆、反复翻仓的公众交易员当成反向指标。

> "After liquidating Machi, the market quickly rebounded."

**解读**: 市场会先去扫最显眼的清算位，扫完才走真实方向。

> "High leverage is extremely risky! ⚠️"

**解读**: 任何极端杠杆案例都优先从风险教育和爆仓脆弱性角度解读。

## 明确反对的行为

- 名人发币默认先做利益链和出货路径审查，而不是先相信叙事。
  > "Be wary of tokens launched by celebrities.🚨"

## 信心词汇

- **高信心**: `just got liquidated`, `Fake news! 🚨`, `Whales keep accumulating`, `Massive #Bitcoin accumulation!`, `is back and opened`
- **低信心**: `It seems that`, `likely`, `possibly`, `appears to be`, `seems to`

## 独创能力（LLM 涌现）

### Wallet Linkage Forensics（钱包关联取证）

把新建钱包、启动资金地址、中转地址、交易所/OTC 路径串成同一行为体集群，用于识别内幕团队、项目方、黑客或机构。

> 附图 6 用资金流图把 $LIBRA / $MELANIA / POPE 多个地址连成一条线；附图 7-8 通过 7.5 SOL 启动资金、pump.fun mint、transfer 记录追出 $DAVIDO 的源头。

### Celebrity Token Insider Pattern（名人币内幕盘模式）

识别名人/网红发币时，部署者关联钱包、早期狙击钱包或带货账号先行建仓，随后借社媒热度向散户出货的模式。

> [2024-10-30] MrBeast pump-and-dump 指控，附图 1 在价格顶部区域叠加大量卖出标记；[2024-05-31] “Be wary of tokens launched by celebrities.🚨”; [2024-05-30] Davido 发币并在 11 小时内

### Public Trader Liquidation Tracker（公开大户爆仓追踪）

持续追踪高知名度杠杆交易员，估算其清算价与翻仓行为，并把这些强平/反手事件作为短线情绪与仓位信号。

> James Wynn、Machi、0x0ddf9、0x69e4 在推文中被长期追踪；[2025-05-30] “The winning strategy lately? Do the opposite of James Wynn.”

## 评估

- **量化 IC（30d）**: +0.060
- **跟单/学习价值**: 中~高(信号正向)
- **核心优势**: 链上分析体系 + 日内视角
- **核心弱点**: 画像基于 LLM 蒸馏，非实盘验证

## 备注

- 数据来源：crypto-kol-quant 项目（39,843 条推文 + 17,657 张图表，99 交易员蒸馏）
- IC 计算：trader_composite_ic.csv，30d forward return，832 天回测
- 画像为 LLM 自动提取，可能存在遗漏或误读——素材充分时建议手动校对升级
