---
id: 52kskew
name: "@52kskew"
market: [altcoin-cex, btc]
role: [trader, researcher]
timeframe: [intraday]
lang: en
follow_value: 1
learn_value: 2
risk: moderate
depth: lite
---

# @52kskew — derivatives · 日内 · 中性

## 基本信息

| 项目 | 内容 |
|------|------|
| 识别ID | [@52kskew](https://x.com/52kskew) |
| 活跃市场 | Crypto（BTC, ETH, SOL, XMR, alts）|
| 流派 | derivatives + 市场结构/宏观/risk_first |
| 时间框架 | 日内 |
| 默认偏向 | 中性 |
| 数据来源 | crypto-kol-quant LLM 蒸馏（推文 + 图表截图）|
| 量化信任度 | 反向指标（IC -0.064，反着做） |

## 核心特征

他和常规 TA 交易员最大的区别，是把价格看成订单簿、现货/合约主导权、TWAP 执行盘和清算脆弱性的结果，而不是单纯画形态。图表里反复出现 heatmap、OI、CVD、funding、orderbook depth，说明他的核心框架是微观结构 + 拍卖市场理论。宏观与 ETF/FOMC 对他更像流动性状态切换器，而不是独立预测体系。

## 交易风格

| 维度 | 判断 |
|------|------|
| 时间框架 | 日内 |
| 进场逻辑 | derivatives + 市场结构/宏观/risk_first |
| 风险偏好 | 稳健 |
| 默认偏向 | 中性 |
| 常交易标的 | BTC, ETH, SOL, XMR, alts |

## 能力标签

- **主要能力**: derivatives_signal（Oi Climb Price Flat）, derivatives_signal（Liquidation Cluster Magnet）, structural_bias（Liquidity Grab Sweep）, regime_classifier（Regime Ranging）
- **辅助能力**: pattern_setup（Fake Breakout Trap）, regime_classifier（Regime Volatile）, risk_rule（Dont Catch Falling Knives）

## 方法论框架（LLM 蒸馏）

| 能力 | 权重 | 证据 |
|------|------|------|
| cap_033_oi_climb_price_flat | 0.92 | 多次直接用 OI 解释突破前压力累积与仓位堆积，如 [2024-06-28]“OI continues to climb with declining price $62K -> $60K”、[2024-07-29]“Overall BTC… |
| cap_034_liquidation_cluster_magnet | 0.88 | 他反复把市场理解为先扫脆弱仓位/流动性再走真实方向，如 [2025-06-30]“Casual $12M Short liquidated by this algo”、[2025-08-02]“large short closed out … |
| cap_052_liquidity_grab_sweep | 0.83 | [2024-01-29]“two failed swings (no expansion) which ended up being liquidity grabs”；[2025-08-14]“retested $112K & onto A… |
| cap_046_regime_ranging | 0.79 | [2026-02-16]“Current price action is pretty typical of developing 'value'  Clear respected market supply around $70K & C… |
| cap_057_fake_breakout_trap | 0.77 | [2024-01-29]“two failed swings”、[2025-09-16]“trying to get filled on shorts & offloaded what they bought at the low earl… |
| cap_047_regime_volatile | 0.76 | [2025-08-22]“candle so violent my tools & providers are actually lagging”、[2025-08-22]“huge unwind still underway”、[2025… |
| cap_041_dont_catch_falling_knives | 0.74 | [2026-02-16]“Trend is friend for now”、[2025-07-25]“cautionary more than panic”、[2025-10-16]“reclaim would be bullish - r… |
| cap_048_ict_breaker_block | 0.71 | 虽然不用 ICT 术语系统化命名，但大量使用“失守后收回/收回后转支撑阻力”的 pivot 逻辑，如 [2026-01-13]“$94K was key resistance & supply to crack ... Now we nee… |

## 核心交易哲学

> "One's entry is another's exit"

**解读**: 把市场理解为仓位互换与流动性交接，不把单根 K 线当作独立事件。

> "$110K is the line in the sand for the market"

**解读**: 每个阶段都要定义一个失效价/分水岭，交易围绕 pivot 展开而不是模糊主观判断。

> "Trend is friend for now"

**解读**: 在未出现接受/翻转确认前，默认顺着当前主趋势，不抢反转。

## 明确反对的行为

- 被动追价若失去真实买盘跟随，行情质量很差，容易反向踩踏。
  > "Price still being chased higher   big red flag if bid disappears & buying stops"

## 信心词汇

- **高信心**: `key price`, `pivotal price`, `line in the sand`, `very important level`, `clear respected market supply`
- **低信心**: `imo`, `I think`, `probably`, `looks like`, `appears`

## 独创能力（LLM 涌现）

### Orderbook Supply Demand Mapping（订单簿供需区映射）

持续跟踪近端被动卖墙、买墙及其撤单/加单行为，识别当前市场供给区、需求区与关键拍卖中枢价。

> [2025-08-03]“Market Demand = $112K - $110K Market Supply = $115K - $116K Current pivotal price = $114K”；[2026-02-16]“Clear respected market supply aro

### TWAP Flow Detection（TWAP 算法流识别）

通过持续的被动挂单/出货、稳定足迹压力以及价格被钉住的表现，识别算法执行盘，尤其是 TWAP 买卖流。

> [2025-09-18]“Asia twap seems to be back 👀”；[2025-07-25]“running short position which continues to twap into price”；[2025-10-16]“Constant twap selling 

### Spot vs Perp Leadership（现货/合约主导权切换）

判断当前是现货吃单、现货被动承接还是永续仓位在主导价格，并据此评估行情质量与可持续性。

> [2024-04-30]“spot buyer has been absorbing sell pressure all day on coinbase”；[2025-05-23]“de-risk selling from spot”；[2025-10-17]“loss of coinbase pr

## 喊单命中率（图表验证）

| 维度 | 数值 |
|------|------|
| 排名 | 15/16 |
| 30d 命中率 | 25% |
| 7d 命中率 | 51% |
| 可验证 call 数 | 31 |
| call/总图比 | 35/41 |
| 给价位比例 | 62.9% |
| 多空比 | L17/S12 |

> 数据来源：crypto-kol-quant COMPARISON.md（2024-01 ~ 2026-04，BTC 30d 基准涨率 53.7%）

## 评估

- **量化 IC（30d）**: -0.064
- **跟单/学习价值**: 中(反向指标价值)
- **核心优势**: derivatives体系 + 日内视角
- **核心弱点**: 画像基于 LLM 蒸馏，非实盘验证

## 备注

- 数据来源：crypto-kol-quant 项目（39,843 条推文 + 17,657 张图表，99 交易员蒸馏）
- IC 计算：trader_composite_ic.csv，30d forward return，832 天回测
- 画像为 LLM 自动提取，可能存在遗漏或误读——素材充分时建议手动校对升级
