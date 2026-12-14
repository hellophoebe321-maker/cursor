---
id: bulltheoryio
name: "@BullTheoryio"
market: [altcoin-cex, btc, us-stock]
role: [trader, researcher]
timeframe: [swing]
lang: en
follow_value: 1
learn_value: 3
risk: moderate
depth: lite
---

# @BullTheoryio — 混合 · 波段(天级) · 逆向

## 基本信息

| 项目 | 内容 |
|------|------|
| 识别ID | [@BullTheoryio](https://x.com/BullTheoryio) |
| 活跃市场 | Crypto（BTC, SPX, TSLA, IGV, TAO）|
| 流派 | 混合 + 宏观/纯技术分析/derivatives |
| 时间框架 | 波段(天级) |
| 默认偏向 | 逆向 |
| 数据来源 | crypto-kol-quant LLM 蒸馏（推文 + 图表截图）|
| 量化信任度 | 正向信号（IC +0.066，可跟） |

## 核心特征

他不是只画加密 K 线的 TA 号，而是把 BTC、SPX、行业领先板块、油价、铜金比、钱供应和短期期权异动放在同一个决策框架里。相比常见的指标堆叠型交易员，他更像“regime + intermarket + event flow”的混合派，喜欢先定大环境，再用简单直接的结构词汇给出高置信方向。另一个明显特征是他会盯很短周期的异常期权流和单日情绪挤压，但最终仍然服务于更大的 swing/cycle 叙事。

## 交易风格

| 维度 | 判断 |
|------|------|
| 时间框架 | 波段(天级) |
| 进场逻辑 | 混合 + 宏观/纯技术分析/derivatives |
| 风险偏好 | 稳健 |
| 默认偏向 | 逆向 |
| 常交易标的 | BTC, SPX, TSLA, IGV, TAO |

## 能力标签

- **主要能力**: macro_correlation（Spx Risk On Off）, regime_classifier（Regime Trending Down）, regime_classifier（Regime Trending Up）, pattern_setup（Descending Triangle）
- **辅助能力**: cycle_time（Halving Cycle Phase）, pattern_setup（Bear Flag）, cycle_time（4Year Cycle）

## 方法论框架（LLM 蒸馏）

| 能力 | 权重 | 证据 |
|------|------|------|
| cap_028_spx_risk_on_off | 0.88 | 他反复把加密放到美股风险偏好框架里看。2026-04-10 明说“this applies to both BTC and SP500”；2026-04-09 又用“semis and transports hitting ATH’s...… |
| cap_045_regime_trending_down | 0.84 | 2026-04-10：“Look at Q1 2018 or Q1 2022... same regime: tight bounces followed by continuation.” 这是典型把市场定义为下行趋势中的反弹延续，而不是… |
| cap_044_regime_trending_up | 0.78 | 2026-04-11：“BTC added over $7,000 in just 2 weeks. Most of it occurring in the past few days.” 图片3里 BTC 日线也是连续抬高高点、抬高低点的… |
| cap_011_descending_triangle | 0.74 | 2026-04-09 直接写：“$IGV #IGV On the verge of a larger breakdown through the descending triangle.” 这是明确点名下降三角形下破。… |
| cap_037_halving_cycle_phase | 0.71 | 2026-04-11：“bull market played out exactly like my squiggle in Feb 2023... with accumulation, a midcycle correction from… |
| cap_004_bear_flag | 0.67 | 2026-04-10 的“tight bounces followed by continuation”本质上就是把短反弹当作下跌趋势中的延续结构来看，和空头旗形/弱反弹 continuation 逻辑一致。… |
| cap_038_4year_cycle | 0.64 | 他经常做跨周期类比。2026-04-10：“Over the last 3 cycles...” 2026-04-11 又回看 2023 的路径预测，说明他明显用多周期模板来锚定当前位置。… |
| cap_047_regime_volatile | 0.61 | 2026-04-10：“guys will see stocks collapsing, crypto nuking & world war 3 pending and decide to fullport neet” 明显是在识别地缘+跨… |

## 核心交易哲学

> "Only buy on big red days , till the time crude is > 95"

**解读**: 当宏观成本压力没有缓解时，不追高，只在恐慌性下跌中挑赔率更好的买点。

> "Look at Q1 2018 or Q1 2022. Independently from macro or geopolitical events, we are in the same regime: tight bounces followed by continuation."

**解读**: 先定义市场所处 regime，再把所有短反弹当作该 regime 内的延续，而不是被单次新闻带偏。

> "OH MY COIN 😂😂😂 No flipping way the bull market played out exactly like my squiggle in Feb 2023"

**解读**: 他会预先画出周期路径，并持续拿现实走势去和先验剧本做匹配验证。

> "The stock market CRASH is coming."

**解读**: 他的表达常用极端高置信措辞，愿意公开给出方向性强的宏观/指数判断。

## 明确反对的行为

- 遇到跨市场共振和事件风险时，反对情绪化满仓或在崩跌里无脑抄底。
  > "guys will see stocks collapsing, crypto nuking & world war 3 pending and decide to fullport neet"

## 信心词汇

- **高信心**: `Supremely bullish`, `The stock market CRASH is coming`, `MASSIVE green candle`, `smashed new highs`, `Higher`
- **低信心**: `Any news?!`, `Interesting.`, `Broadening flag?`, `I don’t think I’ve ever seen this before`, `on the verge`

## 独创能力（LLM 涌现）

### Unusual Options Flow via Volume/OI Dislocation（期权成交量远超未平仓量异动）

识别同日或超短期期权在多个相邻执行价上出现“成交量显著高于未平仓量”的情况，作为新仓大举进场或情绪/信息流异动信号。

> 2026-04-09：“$TSLA $TSLL ... Volume was outpacing OI on these strikes anywhere from 3x to over 10x”，且配套图片5-8展示多个 4/10 call strike 的 volume >> OI。

### Broadening Flag / Megaphone Continuation（扩张旗形 / 喇叭口延续）

识别冲击走势后的波动逐步扩张整理区，把其视为扩张旗形/喇叭口，结合趋势背景判断后续延续或破位。

> 2026-04-10：“$MU #MU Broadening flag?” 说明他会主动用非标准教科书形态命名。

### Intermarket Leadership Confirmation（跨市场领先板块确认）

用半导体、运输等领先板块，或其他对经济/风险偏好敏感的资产，来确认大盘或加密的风险开启是否真实。

> 2026-04-09：“Back to back days with the semis and transports hitting ATH’s... Market and economic leaders charging higher together. Supremely bullish.”

## 评估

- **量化 IC（30d）**: +0.066
- **跟单/学习价值**: 中~高(信号正向)
- **核心优势**: 混合体系 + 波段(天级)视角
- **核心弱点**: 画像基于 LLM 蒸馏，非实盘验证

## 备注

- 数据来源：crypto-kol-quant 项目（39,843 条推文 + 17,657 张图表，99 交易员蒸馏）
- IC 计算：trader_composite_ic.csv，30d forward return，832 天回测
- 画像为 LLM 自动提取，可能存在遗漏或误读——素材充分时建议手动校对升级
