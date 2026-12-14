---
id: cryptocred
name: "@CryptoCred"
market: [altcoin-cex, btc]
role: [trader]
timeframe: [swing]
lang: en
follow_value: 2
learn_value: 2
risk: moderate
depth: lite
---

# @CryptoCred — 混合 · 波段(天级) · 中性

## 基本信息

| 项目 | 内容 |
|------|------|
| 识别ID | [@CryptoCred](https://x.com/CryptoCred) |
| 活跃市场 | Crypto（BTC, ETH）|
| 流派 | 混合 + risk_first/市场结构/derivatives |
| 时间框架 | 波段(天级) |
| 默认偏向 | 中性 |
| 数据来源 | crypto-kol-quant LLM 蒸馏（推文 + 图表截图）|
| 量化信任度 | 反向指标（IC -0.140，反着做） |

## 核心特征

他不是纯图形派，也不是纯宏观派，而是把高时间框架水平位、区间结构、reclaim/failed move 与 funding、OI、risk sentiment 结合起来，用很少但很有效的变量做决策。和很多 TA 交易员不同，他极少宣称精确抄底摸顶，更强调“别追、别抄刀、别在区间中间乱做”，以及用现货底仓解决 FOMO。其内容风格强烈自嘲，但底层框架其实非常纪律化、概率化，并且明显偏向教育型表达。

## 交易风格

| 维度 | 判断 |
|------|------|
| 时间框架 | 波段(天级) |
| 进场逻辑 | 混合 + risk_first/市场结构/derivatives |
| 风险偏好 | 稳健 |
| 默认偏向 | 中性 |
| 常交易标的 | BTC, ETH |

## 能力标签

- **主要能力**: risk_rule（Dont Catch Falling Knives）, regime_classifier（Regime Ranging）, pattern_setup（Range Fade High Low）, structural_bias（Liquidity Grab Sweep）
- **辅助能力**: pattern_setup（Fake Breakout Trap）, pattern_setup（Trend Pullback Continuation）, pattern_setup（Sfp Swing Failure）

## 方法论框架（LLM 蒸馏）

| 能力 | 权重 | 证据 |
|------|------|------|
| cap_041_dont_catch_falling_knives | 0.95 | 高频口头禅级规则。2025-02-27: "Market goes down - Don’t knife catch, wait for reclaim"；2025-07-18 再次重复："Wait for confirmation, bu… |
| cap_046_regime_ranging | 0.93 | 他反复强调震荡市不要在中间乱做。2025-02-27: "Market goes sideways - Don’t diddle in the middle, wait for range to resolve"；2025-07-18 同样… |
| cap_013_range_fade_high_low | 0.89 | 图 2 明确画出周线 range high、range low、weekly support，并写 "buy strength above here"、"risk is buying the range high top"；图 8 也是 E… |
| cap_052_liquidity_grab_sweep | 0.88 | 图 2 提到 "wick refill"；图 8 是 ETH 一根大阳线刺穿前高后回落到水平位附近，明显在观察扫流动性后的承接。其推文也常用 failed breakout/failed breakdown 语言。… |
| cap_057_fake_breakout_trap | 0.87 | 2024-06-25: "Whenever a market forms a failed breakdown at a level and then later comes back and closes below it again I… |
| cap_014_trend_pullback_continuation | 0.84 | 2025-02-27: "Market goes up - Don’t chase, wait for a pullback"；2025-08-13: "Then I didn’t buy ETH because it went up to… |
| cap_012_sfp_swing_failure | 0.82 | 他经常围绕前高/前低扫一下再反向的结构思考。图 8 的 ETH 上冲前高后快速回到黑线附近；图 2 文字里直接讨论 wick、reclaim、lower high，本质就是 swing failure/failure test 交易。… |
| cap_044_regime_trending_up | 0.80 | 2025-07-11: "carefully buy enough spot Bitcoin in the last few months to allow me to relax and ride this trend without F… |

## 核心交易哲学

> "Market goes down - Don’t knife catch, wait for reclaim"

**解读**: 急跌时先等结构收复确认，再考虑做多；弱势里不接飞刀。

> "Did I carefully buy enough spot Bitcoin in the last few months to allow me to relax and ride this trend without FOMO?"

**解读**: 用现货底仓管理情绪和参与权，避免因为没抓到完美位置而追涨。

> "Market goes sideways - Don’t diddle in the middle, wait for range to resolve"

**解读**: 区间中部没有优势，不交易也是交易；只在边界或突破后做决定。

> "You probably don’t have a tariff/macro edge. Simplify your trading. Trade when people do stupid shit at obvious levels. Keep it short to medium-term. Trade less"

**解读**: 除非真有宏观优势，否则回到最朴素的价格行为与明显位置，减少交易频率。

## 信心词汇

- **高信心**: `wait for reclaim`, `buy strength not weakness`, `trade when people do stupid shit at obvious levels`, `comfy in spot`, `ride this trend without FOMO`
- **低信心**: `I suck at trading`, `What the fuck am I meant to do with this`, `markets look a bit meh`, `I missed the entire rally`, `Damn open interest is really high`

## 独创能力（LLM 涌现）

### Level Reclaim After Damage（关键位受损后收复）

在急跌或结构受损后，不直接抄底，而是等待价格重新收复明确的水平位/区间边界后再偏多。

> 2025-02-27: "Don’t knife catch, wait for reclaim"；图 4 在大阴线跌破区间后，核心问题就是是否重新站回蓝线/区间。

### Mid-Range No-Trade Filter（区间中部禁做过滤器）

当价格位于清晰区间中部、上下边界都不占优时，主动空仓，等待到区间边缘或等待突破解决方向。

> 2025-02-27 和 2025-07-18 都使用原话："Don’t diddle in the middle"。这几乎是他的签名规则，但 seed 里没有把“区间中部禁止交易”单独抽象出来。

### Core Spot Inventory For Trend Participation（核心现货底仓抗 FOMO）

在高时间框架结构健康时持有核心现货底仓，这样即使短线没有完美做到，也能顺势参与而不陷入 FOMO 追涨。

> 2025-07-11: "buy enough spot Bitcoin... to allow me to relax and ride this trend without FOMO"；2025-09-28: "Comfy in spot contains meaningful wisdom"。

## 评估

- **量化 IC（30d）**: -0.140
- **跟单/学习价值**: 中(反向指标价值)
- **核心优势**: 混合体系 + 波段(天级)视角
- **核心弱点**: 画像基于 LLM 蒸馏，非实盘验证

## 备注

- 数据来源：crypto-kol-quant 项目（39,843 条推文 + 17,657 张图表，99 交易员蒸馏）
- IC 计算：trader_composite_ic.csv，30d forward return，832 天回测
- 画像为 LLM 自动提取，可能存在遗漏或误读——素材充分时建议手动校对升级
