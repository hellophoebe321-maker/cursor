---
id: coldbloodshill
name: "@ColdBloodShill"
market: [altcoin-cex, btc]
role: [trader]
timeframe: [swing]
lang: en
follow_value: 2
learn_value: 2
risk: moderate
depth: lite
---

# @ColdBloodShill — 混合 · 波段(天级) · 偏多

## 基本信息

| 项目 | 内容 |
|------|------|
| 识别ID | [@ColdBloodShill](https://x.com/ColdBloodShill) |
| 活跃市场 | Crypto（BTC, ETH, SOL, HYPE, PENGU）|
| 流派 | 混合 + 市场结构/纯技术分析/contrarian |
| 时间框架 | 波段(天级) |
| 默认偏向 | 偏多 |
| 数据来源 | crypto-kol-quant LLM 蒸馏（推文 + 图表截图）|
| 量化信任度 | 反向指标（IC -0.126，反着做） |

## 核心特征

他和一般只画形态的 TA 交易员不同，强烈依赖高周期水平位、收盘、回踩、sweep 这些结构确认词，而不是复杂指标堆叠。另一方面，他是明显的牛市语境交易员，长期偏多，但又会在 chop、divergence、薄量波动时主动切到更克制的执行模式。内容表达上极具煽动性和情绪感染力，不过底层框架其实相当统一：顺趋势、等确认、把红盘和流动性清洗当机会。

## 交易风格

| 维度 | 判断 |
|------|------|
| 时间框架 | 波段(天级) |
| 进场逻辑 | 混合 + 市场结构/纯技术分析/contrarian |
| 风险偏好 | 稳健 |
| 默认偏向 | 偏多 |
| 常交易标的 | BTC, ETH, SOL, HYPE, PENGU, WIF, PEPE, COIN, RIOT, MSTR |

## 能力标签

- **主要能力**: regime_classifier（Regime Trending Up）, structural_bias（Liquidity Grab Sweep）, pattern_setup（Sfp Swing Failure）, regime_classifier（Regime Ranging）
- **辅助能力**: indicator_rule（Rsi Bearish Divergence）, regime_classifier（Regime Volatile）, structural_bias（Ict Breaker Block）

## 方法论框架（LLM 蒸馏）

| 能力 | 权重 | 证据 |
|------|------|------|
| cap_044_regime_trending_up | 0.95 | 他大量用趋势框架看市场，如“Classic trending price action.”、“you just buy an uptrending market.”；图4是 BTC 4h 典型抬高高点/低点上行结构，图7 的 PENGU 也… |
| cap_052_liquidity_grab_sweep | 0.90 | 这是他最鲜明的结构语言之一：推文直接反复写 sweep；图3 是 ETH 站上水平位后回踩，图6 是 BTC 长时间压着前高横盘后准备扫上方流动性。… |
| cap_012_sfp_swing_failure | 0.82 | 他高频使用“sweep”一词，如“bullish sweep so far”“Weekly closes, retests and sweeps”；这基本就是前高/前低流动性刺穿后反转的 SFP 语言。… |
| cap_046_regime_ranging | 0.80 | 推文里大量讨论 chop：“2 weeks of chop PA did this to people”“Find other ways to entertain yourself while ... chops”“Spent the we… |
| cap_016_rsi_bearish_divergence | 0.78 | 他明确说“HTF bearish divergences present”“Obvious 3D divergence”；图2、图7 都配 RSI 面板，说明背离/动能衰减是他常用确认工具。… |
| cap_047_regime_volatile | 0.76 | 他会在高波动时主动降预期并提醒风险，如“Dont get fucked around in the volatility today.”、“FOMC前后/US open 后一小时抱怨价格行为”；图1 的 Pepe 表情包也强化了高波动压迫感… |
| cap_048_ict_breaker_block | 0.74 | 图3 的 ETH 周线把前高平台画成粉色横带，价格突破后回踩该带，完全符合“前阻力变支撑”的 breaker/retest 逻辑；他文案也常写“retests as support”。… |
| cap_015_rsi_bullish_divergence | 0.72 | 图2 在 ETH 4h 上用粉框标出价格低点与 RSI 低点对比，明显是在看多背离/动能修复；推文里多次把 sweep + retest + close 组合成看多论据。… |

## 核心交易哲学

> "you just buy an uptrending market."

**解读**: 核心不是预测每一根 K，而是在明确上升趋势里顺势持有或逢回调买入。

> "The best days in a bull market are red days and this is just giving us the opportunity many have been waiting for"

**解读**: 牛市中的下跌日主要被他视为加仓窗口，而不是趋势反转证据。

## 明确反对的行为

- 他对高杠杆极其警惕，认为多数交易者不是方向错，而是杠杆和持仓结构先把自己淘汰。
  > "how many warnings do you need to hear about leverage before you actually listen"

- 他把过度交易看作心理偏差问题，强调并非所有波动都需要参与。
  > "There’s always a reason your mind will convince you to trade"

## 信心词汇

- **高信心**: `Send.`, `higher`, `looks chill af`, `beast mode`, `clean air`
- **低信心**: `if`, `imo`, `I assume`, `I'd imagine`, `I still think`

## 独创能力（LLM 涌现）

### HTF Horizontal Level Reclaim And Retest（高周期水平位收复与回踩确认）

价格收复关键周线/3日水平位，收盘站上后回踩确认支撑，再做趋势延续判断。

> 2025-09-29: “Weekly closes, retests and sweeps”; 图3 ETH 周线粉色横带就是收复后回踩；图6 BTC 也是长期前高平台即将/正在收复。

### Momentum Reset Within Uptrend（上升趋势中的动能重置）

强趋势中通过横盘或浅回调让 RSI/短线动能降温，但不破坏结构，从而为下一段上涨蓄势。

> 2025-08-25: “In strong trends divergences tend to invalidate in the prevailing trend direction.”；2025-04-29: “vertical accumulation with a nice trend 

### Weekend Thin Book Flush（周末薄量订单簿杠杆清洗）

周末或低流动性时段，薄量订单簿中的急跌/急拉更像杠杆清洗，若高周期方向未坏，通常提供顺势加仓机会。

> 2025-08-24: “Nothing like a leverage flush on a quiet orderbook Sunday.”；他多次把红日、周末下杀定义为 bull market 中的机会。

## 评估

- **量化 IC（30d）**: -0.126
- **跟单/学习价值**: 中(反向指标价值)
- **核心优势**: 混合体系 + 波段(天级)视角
- **核心弱点**: 画像基于 LLM 蒸馏，非实盘验证

## 备注

- 数据来源：crypto-kol-quant 项目（39,843 条推文 + 17,657 张图表，99 交易员蒸馏）
- IC 计算：trader_composite_ic.csv，30d forward return，832 天回测
- 画像为 LLM 自动提取，可能存在遗漏或误读——素材充分时建议手动校对升级
