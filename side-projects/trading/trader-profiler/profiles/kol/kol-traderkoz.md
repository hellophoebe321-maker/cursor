---
id: traderkoz
name: "@TraderKoz"
market: [altcoin-cex, btc, us-stock]
role: [trader]
timeframe: [swing]
lang: en
follow_value: 1
learn_value: 1
risk: aggressive
depth: lite
---

# @TraderKoz — 混合 · 波段(天级) · 偏多

## 基本信息

| 项目 | 内容 |
|------|------|
| 识别ID | [@TraderKoz](https://x.com/TraderKoz) |
| 活跃市场 | Crypto（BTC, SOL, ETH, BONK, FWOG）|
| 流派 | 混合 + 纯技术分析/市场结构/contrarian |
| 时间框架 | 波段(天级) |
| 默认偏向 | 偏多 |
| 数据来源 | crypto-kol-quant LLM 蒸馏（推文 + 图表截图）|
| 量化信任度 | 信号较弱（IC +0.050） |

## 核心特征

他不是纯 ICT 也不是纯经典形态派，而是把高时间框架趋势叙事、前高前低流动性、关键开盘位收复和情绪反身性揉在一起用。与很多 TA 交易员不同，他极度偏好多头周期框架，常把市场最显眼的看空共识解释为陷阱。另一个明显特征是图表表达非常“路径化”，喜欢用分形、月线 S/R 和扫流动性后的回收来做未来路线图。

## 交易风格

| 维度 | 判断 |
|------|------|
| 时间框架 | 波段(天级) |
| 进场逻辑 | 混合 + 纯技术分析/市场结构/contrarian |
| 风险偏好 | 激进 |
| 默认偏向 | 偏多 |
| 常交易标的 | BTC, SOL, ETH, BONK, FWOG, DEAI, BNB, SPX |

## 能力标签

- **主要能力**: regime_classifier（Regime Trending Up）, structural_bias（Liquidity Grab Sweep）, pattern_setup（Trend Pullback Continuation）, pattern_setup（Range Fade High Low）
- **辅助能力**: regime_classifier（Regime Ranging）, pattern_setup（Fake Breakout Trap）, structural_bias（Ict Fair Value Gap）

## 方法论框架（LLM 蒸馏）

| 能力 | 权重 | 证据 |
|------|------|------|
| cap_044_regime_trending_up | 0.95 | 整体表达长期偏多，反复把回调视作趋势中的买点。2024-09-27 说“Dips are for buying, don't flip bearish on the first pullback.”；2025-02-12 说“prices … |
| cap_052_liquidity_grab_sweep | 0.92 | 这是他最显著的执行框架之一。2024-09-30 明确写“Sweep of last week's low and all those equal lows and then reclaim the quarterly open”；2025… |
| cap_014_trend_pullback_continuation | 0.90 | 多次等待回踩后延续。2024-10-30 说“$SOL Looking for a continuation play on a sweep of Monday's low if the market offers it”；2025-01-… |
| cap_013_range_fade_high_low | 0.82 | 2024-05-30 直接描述区间交易思路：“In a ranging market I want to see stops taken out, then reversals.” 这就是典型区间边缘反手，不追中间。… |
| cap_046_regime_ranging | 0.80 | 他能明确区分趋势盘和震荡盘。2024-05-30 说“as the market chops, my attention shifts towards where I believe there is liquidity”；2025-02-… |
| cap_057_fake_breakout_trap | 0.78 | 图3核心就是多次突破/跌破后回到区间内部；2024-10-31 高赞文案先调侃“double top, bull market over...”随后反向看多，说明他经常把明显形态的共识解读为陷阱。… |
| cap_049_ict_fair_value_gap | 0.72 | 2026-04-11 明确给出规则：“Wait for a sweep of London's high/low. Wait for a 5 min FVG to form opposite the sweep. Enter on that… |
| cap_037_halving_cycle_phase | 0.71 | 多次用“this cycle”“previous ATH's this cycle”来给 SOL、BTC 做上行预期，图4 ETH 月线和图5 SOL 周线也是典型周期视角，而不是只盯短线。… |

## 核心交易哲学

> "Dips are for buying, don't flip bearish on the first pullback."

**解读**: 大级别结构未破前，第一次像样回调默认是机会，不是反转确认。

> "As the market chops, my attention shifts towards where I believe there is liquidity. In a ranging market I want to see stops taken out, then reversals."

**解读**: 震荡市不追方向，优先寻找流动性堆积区，等扫损后反手。

> "Choosing not to take other people’s trades has helped me more than anything"

**解读**: 坚持独立分析，不机械复制他人 setup。

## 明确反对的行为

- 不要被单次宏观事件噪音打断更大的周期/结构性交易逻辑。
  > "If you sell your bags because of CPI, you've completely lost the plot"

## 信心词汇

- **高信心**: `Dips are for buying`, `prices resolve higher from here`, `Higher`, `magnet straight up to $300`, `I think we're ready for the next leg`
- **低信心**: `if the market offers it`, `watching for something like this`, `if I had to guess`, `would be`, `let's see if we can reclaim`

## 独创能力（LLM 涌现）

### Yearly/Quarterly Open Reclaim（年开盘价/季开盘价收复）

把年开盘价、季开盘价、月开盘价作为高时间框架枢轴位；价格在扫流动性或回调后重新收复这些开盘位，被视为趋势延续确认。

> 2024-01-31：“reclaim the yearly open and I think we push higher”; 2024-09-30：“reclaim the quarterly open”。

### Historical Fractal Analog Projection（历史分形类比路径投射）

把当前市场结构映射到上一轮某个历史阶段，利用相似走势进行路径投射，通常会在图上直接叠加未来预期路线。

> 2024-04-30：“wyd if the jan 2021 fractal plays out?”；图1用蓝色路径把 2024 结构类比到 2021 年 1 月后的延续上冲。

### Sweep Then Reclaim Trigger（扫流动性后收回触发）

先等价格扫掉明显等高/等低、上周高低点或会话高低点，再等待收回关键参考位后反向入场。

> 2024-09-30：“Sweep of last week's low and all those equal lows and then reclaim the quarterly open”; 2025-01-31：“sweep of the local lows into monthly d

## 评估

- **量化 IC（30d）**: +0.050
- **跟单/学习价值**: 低(信号不显著)
- **核心优势**: 混合体系 + 波段(天级)视角
- **核心弱点**: 画像基于 LLM 蒸馏，非实盘验证

## 备注

- 数据来源：crypto-kol-quant 项目（39,843 条推文 + 17,657 张图表，99 交易员蒸馏）
- IC 计算：trader_composite_ic.csv，30d forward return，832 天回测
- 画像为 LLM 自动提取，可能存在遗漏或误读——素材充分时建议手动校对升级
