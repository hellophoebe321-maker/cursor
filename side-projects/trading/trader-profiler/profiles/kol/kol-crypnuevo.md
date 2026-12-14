---
id: crypnuevo
name: "@CrypNuevo"
market: [altcoin-cex, btc]
role: [trader]
timeframe: [swing]
lang: en
follow_value: 2
learn_value: 2
risk: moderate
depth: lite
---

# @CrypNuevo — derivatives · 波段(天级) · 逆向

## 基本信息

| 项目 | 内容 |
|------|------|
| 识别ID | [@CrypNuevo](https://x.com/CrypNuevo) |
| 活跃市场 | Crypto（BTC, ETH, BTC.D）|
| 流派 | derivatives + 市场结构/contrarian/risk_first |
| 时间框架 | 波段(天级) |
| 默认偏向 | 逆向 |
| 数据来源 | crypto-kol-quant LLM 蒸馏（推文 + 图表截图）|
| 量化信任度 | 反向指标（IC -0.118，反着做） |

## 核心特征

他和常规 TA 交易员最大的区别，是把“流动性/清算/止损分布”放在 K 线形态之前，用做市商会先扫哪里来组织整个分析。其次，他有很强的路径投影能力，不只是给方向，而是给出先扫哪边、再回补哪段影线、最后去哪个区间边界的动态剧本。最后，1W50EMA、CME gap、影线回补这些工具在他手里不是独立指标，而是围绕“市场操纵与流动性收割”整合成一套执行框架。

## 交易风格

| 维度 | 判断 |
|------|------|
| 时间框架 | 波段(天级) |
| 进场逻辑 | derivatives + 市场结构/contrarian/risk_first |
| 风险偏好 | 稳健 |
| 默认偏向 | 逆向 |
| 常交易标的 | BTC, ETH, BTC.D |

## 能力标签

- **主要能力**: derivatives_signal（Liquidation Cluster Magnet）, structural_bias（Liquidity Grab Sweep）, pattern_setup（Trend Pullback Continuation）, regime_classifier（Regime Ranging）
- **辅助能力**: pattern_setup（Range Fade High Low）, structural_bias（Ict Breaker Block）, risk_rule（Dont Catch Falling Knives）

## 方法论框架（LLM 蒸馏）

| 能力 | 权重 | 证据 |
|------|------|------|
| cap_034_liquidation_cluster_magnet | 0.99 | 他反复把清算区当作价格主导变量。2025-09-22 直说“Liquidations lead the way, always... it's the ultimate form of liquidity profitability”；20… |
| cap_052_liquidity_grab_sweep | 0.96 | 他的核心框架就是先扫流动性再走真实方向。2025-03-29 说“usual market manipulation targetting stop losses”；2026-02-04 说“the first part of this n… |
| cap_014_trend_pullback_continuation | 0.93 | 他极度依赖 1W50EMA/1D50EMA 作为趋势延续锚点。2025-02-27 只愿意在“$77k-$78k: CME gap + 1W50EMA”做多；2025-05-18 说“we've simply retested the 1W… |
| cap_046_regime_ranging | 0.90 | 他经常先定义区间，再只做区间边缘与假突破。2025-08-24 明说“Price is clearly ranging between $112k & $120k”；2026-04-05 说“I'm only looking to trad… |
| cap_013_range_fade_high_low | 0.88 | 他的具体执行往往是区间上下沿反手。2025-09-22 说“Retraced done to range lows... added some swing longs again”；2025-02-25 说不在 range lows 直接接… |
| cap_048_ict_breaker_block | 0.86 | 他大量使用 R/S flip 与 reclaim 逻辑。2024-09-23 说“Bitcoin needs to find acceptance above the previous high ... a resistance/suppo… |
| cap_041_dont_catch_falling_knives | 0.84 | 他多次强调不要在瀑布里抢反弹。2025-02-24 说“without knife catching”；2024-09-30 说“Support sliced like butter so I'm not engaging in longs… |
| cap_049_ict_fair_value_gap | 0.81 | 虽然他更常说 imbalance / wick / CME gap，但本质上是在交易不平衡回补。2025-10-27 说在“we filled the CME gap at $107k”后满仓；2024-12-26 说自己的指标“marks… |

## 核心交易哲学

> "Liquidations lead the way, always... it's the ultimate form of liquidity profitability for the hands that control this market."

**解读**: 先找清算与止损堆，再推演价格路径；价格不是随机走，而是先去最赚钱的流动性口袋。

> "The wick fill strategy is my favorite trading strategy!"

**解读**: 长影线不是噪音，而是后续高概率回补目标；影线本身就是 setup。

## 明确反对的行为

- 关键支撑若被无反应击穿，不做主观抄底，等下一层流动性或重新收复。
  > "Support sliced like butter so I'm not engaging in longs atm."

## 信心词汇

- **高信心**: `very likely`, `clear`, `projection playing out perfectly`, `100% completed`, `there should be a very strong reaction`
- **低信心**: `could`, `perhaps`, `I think`, `imo`, `let's see`

## 独创能力（LLM 涌现）

### Multi-timeframe Wick Fill Strategy（多周期影线回补策略）

当 4H/1D/1W 出现明显长影线时，价格倾向回补该影线，常先回到 50%，再看是否走向 100%。影线回补位被他当作方向磁铁与择时工具。

> 2026-02-22 说“Price tends to fill the 100% of the wick after revisiting the 50% level”；2026-03-16 说“The wick fill strategy is my favorite trading strat

### Weekly 50EMA Bull/Bear Pivot（周线50EMA牛熊分界支撑）

将 1W50EMA 作为最核心的牛市支撑/熊市阻力。价格对该均线的反应决定是否做波段多、减仓，或等待收复确认。

> 2025-02-28 直接说“1W50EMA is historically the best $BTC bull/bear market support & resistance indicator level”；图3、图4、图7都把 1W50EMA 写成 Bull Market Support 

### Liquidity Run Then Reversal Projection（先扫流动性再反转路径投影）

在明确区间或局部结构中，先预判价格会去扫某一侧止损/清算池，随后被拒绝，再朝另一侧流动性池移动。这更像路径投影，而不是单点形态。

> 2026-01-30 说“projection 100% completed... projecting this 1 month in advance”；图1、图2都画出先上扫 local resistance/liquidity run，再跌向 local support/local low 的

## 评估

- **量化 IC（30d）**: -0.118
- **跟单/学习价值**: 中(反向指标价值)
- **核心优势**: derivatives体系 + 波段(天级)视角
- **核心弱点**: 画像基于 LLM 蒸馏，非实盘验证

## 备注

- 数据来源：crypto-kol-quant 项目（39,843 条推文 + 17,657 张图表，99 交易员蒸馏）
- IC 计算：trader_composite_ic.csv，30d forward return，832 天回测
- 画像为 LLM 自动提取，可能存在遗漏或误读——素材充分时建议手动校对升级
