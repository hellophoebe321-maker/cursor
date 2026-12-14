---
id: bigcheds
name: "@BigCheds"
market: [altcoin-cex, btc]
role: [trader]
timeframe: [swing]
lang: en
follow_value: 1
learn_value: 2
risk: conservative
depth: lite
---

# @BigCheds — 纯技术分析 · 波段(天级) · 中性

## 基本信息

| 项目 | 内容 |
|------|------|
| 识别ID | [@BigCheds](https://x.com/BigCheds) |
| 活跃市场 | Crypto（BTC, ETH, SOL, FET, XRP）|
| 流派 | 纯技术分析 + risk_first/内容创作者/混合 |
| 时间框架 | 波段(天级) |
| 默认偏向 | 中性 |
| 数据来源 | crypto-kol-quant LLM 蒸馏（推文 + 图表截图）|
| 量化信任度 | 反向指标（IC -0.061，反着做） |

## 核心特征

他和很多泛宏观或链上叙事型交易员不同，核心是极度纯粹的图表派：布林带、均线、K线实体结构、颈线/箱体/throwback，形成一套很稳定的价格行为语言。其次，他不是只讲形态名称，而是特别强调形态所在的位置、均线关系、是否回踩确认、以及 candle body progression 这类细节。最后，他有很强的教育者属性，会把 setup 拆成可复用 playbook，但风险控制语气始终压过预测语气。

## 交易风格

| 维度 | 判断 |
|------|------|
| 时间框架 | 波段(天级) |
| 进场逻辑 | 纯技术分析 + risk_first/内容创作者/混合 |
| 风险偏好 | 保守 |
| 默认偏向 | 中性 |
| 常交易标的 | BTC, ETH, SOL, FET, XRP, WIF, TAO |

## 能力标签

- **主要能力**: risk_rule（Cut Losses Early）, indicator_rule（Bollinger Squeeze Breakout）, pattern_setup（Trend Pullback Continuation）, risk_rule（Position Sizing Cap）
- **辅助能力**: indicator_rule（Moving Average Reclaim）, regime_classifier（Regime Ranging）, pattern_setup（Inverse Head Shoulders）

## 方法论框架（LLM 蒸馏）

| 能力 | 权重 | 证据 |
|------|------|------|
| cap_043_cut_losses_early | 0.95 | 2025-03-31“Refusing to take a small loss will often lead to the opportunity to refuse to take a big loss.”，2024-03-31“If… |
| cap_021_bollinger_squeeze_breakout | 0.90 | 图1、图3、图4、图5、图8都明显叠加布林带；他在 2024-09-30 明说“$BTC 4H hidden bullish divergence on lower BB dip with volume”，2025-07-31 又说“dai… |
| cap_014_trend_pullback_continuation | 0.90 | 大量推文围绕回踩均线后的延续：2024-06-30“daily strength flirting with first close above EMA 8 since June 7”，2024-06-30“trying 4H SMA 50… |
| cap_042_position_sizing_cap | 0.88 | 2025-08-31“cut your position size by 75%”；他的公开建议明显偏向先活下来、先缩仓，再谈抓大行情。… |
| cap_069_moving_average_reclaim | 0.86 | 2026-02-28“$BTC 4H reclaim as daily works on a bullish pinbar”，2025-05-30“first 4H MA 200 tag”，2024-09-30“now throwback … |
| cap_046_regime_ranging | 0.84 | 2024-04-30“needs to hold here on daily or we likely see 52k range”，2024-07-30“$BTC consolidating like a champ”，2026-02-2… |
| cap_006_inverse_head_shoulders | 0.80 | 2024-11-30“$FET clean break of I-HNS neckbase line on daily”，2024-01-31“$BTC 4H can also be viewed as I-HNS continuation… |
| cap_041_dont_catch_falling_knives | 0.77 | 2026-01-31“Remember, we don’t buy oversold, we buy when RSI leaves oversold territory”；这是标准的先等止跌确认、避免直接接飞刀。… |

## 核心交易哲学

> "“If the reason you entered your trade no longer exists then a reason to exit your trade now does.”"

**解读**: 入场逻辑失效就立刻退出，不为仓位找借口。

> "“Why would they? Good charts are strong, bad charts are weak. Avoid the weak stuff. Don't worry about what "alts" are doing, focus on your individual charts. Don't get distracted”"

**解读**: 先筛强图，弱图直接回避；交易对象靠个体结构，不靠题材叙事。

> "“Refusing to take a small loss will often lead to the opportunity to refuse to take a big loss.”"

**解读**: 先接受小亏，避免把普通错误养成灾难性亏损。

## 明确反对的行为

- 不直接抄超卖，要等动能真正拐头离开极端区域再做。
  > "“Remember, we don’t buy oversold, we buy when RSI leaves oversold territory”"

## 信心词汇

- **高信心**: `needs to hold here`, `clean break`, `confirmation`, `on track`, `highest weekly candle close in history`
- **低信心**: `if I had to guess`, `likely`, `prob`, `working on`, `trying`

## 独创能力（LLM 涌现）

### Hidden RSI Divergence（RSI 隐性背离）

在既有趋势中，用 RSI 隐性看多/看空背离作为延续信号，常与布林带位置和价格结构联合使用。

> 2024-09-30“$BTC 4H hidden bullish divergence on lower BB dip with volume”；2025-02-28“$BTC 4H RSI working on hidden bearish divergence”

### Outside/Inside Bar Context Read（内外包K线语境读取）

将日线或4H的 outside bar、inside bar、2x inside 与附近枢轴位、趋势状态和后续跟随结合解读，而不是孤立看单根K线。

> 2024-04-29“needs above 64.5k for daily outside”；2024-09-29“$BTC closing in on 2x inside daily”；2025-03-31“now working on daily outside bar with 84.5k 

### Throwback Retest（突破后回踩确认）

突破或收复后，不追第一脚，而是等价格回踩突破位、通道线或关键均线，确认守住后再做延续。

> 2024-07-30“another throwback to 66k range”；2024-05-31“another throwback on daily”；2025-04-30“nice response to the throwback”；图4、图5 都是在颈线/箱体上沿附近等待回踩确认。

## 评估

- **量化 IC（30d）**: -0.061
- **跟单/学习价值**: 中(反向指标价值)
- **核心优势**: 纯技术分析体系 + 波段(天级)视角
- **核心弱点**: 画像基于 LLM 蒸馏，非实盘验证

## 备注

- 数据来源：crypto-kol-quant 项目（39,843 条推文 + 17,657 张图表，99 交易员蒸馏）
- IC 计算：trader_composite_ic.csv，30d forward return，832 天回测
- 画像为 LLM 自动提取，可能存在遗漏或误读——素材充分时建议手动校对升级
