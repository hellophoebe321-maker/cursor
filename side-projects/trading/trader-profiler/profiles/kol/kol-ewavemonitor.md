---
id: ewavemonitor
name: "@EWaveMonitor"
market: [altcoin-cex, btc, commodities, us-stock]
role: [trader]
timeframe: [swing]
lang: en
follow_value: 1
learn_value: 2
risk: na
depth: lite
---

# @EWaveMonitor — 纯技术分析 · 波段(天级) · 中性

## 基本信息

| 项目 | 内容 |
|------|------|
| 识别ID | [@EWaveMonitor](https://x.com/EWaveMonitor) |
| 活跃市场 | Crypto（GOLD, XAUUSD, BTC, EURUSD, ETH）|
| 流派 | 纯技术分析 + 市场结构/内容创作者 |
| 时间框架 | 波段(天级) |
| 默认偏向 | 中性 |
| 数据来源 | crypto-kol-quant LLM 蒸馏（推文 + 图表截图）|
| 量化信任度 | 反向指标（IC -0.052，反着做） |

## 核心特征

他本质上是一个以 Elliott Wave 为核心叙事引擎的图表派，几乎所有市场结论都被包装成推动浪/修正浪/终结浪的结构判断。与很多泛 TA 账号不同，他会反复把 61.8% Fibonacci、对称波段和具体浪级编号绑定在一起，形成非常模板化但可复制的分析产出。另一个明显特征是账号内容噪音极大，交易推文只占一部分，因此更像“内容流里夹带高辨识度 Elliott Wave 帖子”的创作者型交易员。

## 交易风格

| 维度 | 判断 |
|------|------|
| 时间框架 | 波段(天级) |
| 进场逻辑 | 纯技术分析 + 市场结构/内容创作者 |
| 风险偏好 | undefined |
| 默认偏向 | 中性 |
| 常交易标的 | GOLD, XAUUSD, BTC, EURUSD, ETH, SILVER, WTI, SPX |

## 能力标签

- **主要能力**: structural_bias（Elliott Wave 3）, indicator_rule（Fib 618 Retracement Support）, pattern_setup（Fake Breakout Trap）, regime_classifier（Parabolic Exhaustion）
- **辅助能力**: pattern_setup（Pin Bar Rejection）, regime_classifier（Regime Trending Up）, regime_classifier（Regime Trending Down）

## 方法论框架（LLM 蒸馏）

| 能力 | 权重 | 证据 |
|------|------|------|
| cap_023_elliott_wave_3 | 0.99 | 几乎所有交易相关推文都围绕 Elliott Wave 展开，如“$Gold on the yearly timeframe continues to follow the classic Elliott Wave structure, Af… |
| cap_022_fib_618_retracement_support | 0.87 | 明确反复用 61.8% 回撤位定位拐点，如“corrective wave (2) seems to have ended precisely at the classic 61.8% Fibonacci retracement level… |
| cap_057_fake_breakout_trap | 0.72 | 直接使用假突破叙事，如“$EURUSD Forecast & Analysis ... made a false breakout above 1.1919, completing wave b”以及其方法里常把 wave b/假突破视为陷… |
| cap_070_parabolic_exhaustion | 0.63 | 多次对 GOLD/BTC 做末升浪衰竭判断，如“Gold has reached the 5th wave (V) after a historical rally. The next expectation: a strong corre… |
| cap_055_pin_bar_rejection | 0.58 | 有专门教育型推文“Pin Bar Candle: The Secret to Strong Reversals! Do You Use It In Your Trading?”，说明他把单根 K 线拒绝信号当作反转确认工具。… |
| cap_044_regime_trending_up | 0.56 | 同样也频繁做顺趋势看多波段，如“potential continuation of wave (v) of (iii)”和“expectation of a price increase to reach wave (iii)”，说明他是先… |
| cap_045_regime_trending_down | 0.54 | 大量分析本质是在识别 impulsive down move / corrective bounce，如“$GOLD Is Expected To Plunge Towards The $3190 Level Within The Next… |
| cap_069_moving_average_reclaim | 0.22 | 提供的推文里均线不是核心，但他会做趋势切换式确认；只是相比波浪/Fib 明显是次要工具，因此权重较低。… |

## 核心交易哲学

> "Wave 3 is coming... Don’t miss it!"

**解读**: 偏好捕捉最有爆发力的主升/主跌段，而不是只做均值回归。

> "Pin Bar Candle: The Secret to Strong Reversals!  Do You Use It In Your Trading?"

**解读**: 虽然主框架是波浪，但会用单根反转 K 线做战术级确认。

> "When the Trend Is Up & We See Big Candles, Then The Price Starts Forming Smaller Candles…  ▪️Two Possibilities: 1. A Trend Reversal Is Coming 2. Low Liquidity"

**解读**: 他把动能衰减先体现在 K 线实体压缩上，而不是先看宏观或链上。

## 信心词汇

- **高信心**: `is expected to plunge`, `Wave 3 is coming`, `Don’t miss it`, `The next expectation`, `will hit`
- **低信心**: `two possible scenarios`, `could reach`, `might be headed next`, `potential continuation`, `appears`

## 独创能力（LLM 涌现）

### Elliott Corrective Wave Counting（艾略特修正浪计数）

识别 wave II/IV 回调、zigzag、flat、irregular flat 等修正结构，并据此推演下一段推动浪或更深回撤。

> “currently trading within wave (c) of the corrective wave (IV)”；“wave (iii) has been completed, and a retracement within wave (iv) is expected”；“follo

### Elliott Leading/Ending Diagonal（艾略特引导/终结楔形）

把引导楔形和终结楔形作为 Elliott Wave 计数中的趋势起始或末端衰竭结构。

> 他单独发过“Leading Diagonal In Elliott Wave Theory”与“Ending diagonal in Elliott Wave Theory”。

### ICT PD Array Violation Rule（ICT PD Array 三层失守规则）

跟踪连续排列的 ICT PD Arrays；当相邻三层阵列被跌破/破坏时，认为结构失效，需要调整止损和减仓。

> “3 PD Array Rule ✔️ ‘When 3 PD Arrays are violated, your ass is next.’ ... Learn where to keep yours stops, partial according to ICT”。

## 评估

- **量化 IC（30d）**: -0.052
- **跟单/学习价值**: 中(反向指标价值)
- **核心优势**: 纯技术分析体系 + 波段(天级)视角
- **核心弱点**: 画像基于 LLM 蒸馏，非实盘验证

## 备注

- 数据来源：crypto-kol-quant 项目（39,843 条推文 + 17,657 张图表，99 交易员蒸馏）
- IC 计算：trader_composite_ic.csv，30d forward return，832 天回测
- 画像为 LLM 自动提取，可能存在遗漏或误读——素材充分时建议手动校对升级
