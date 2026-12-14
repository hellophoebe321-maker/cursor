---
id: ledgerstatus
name: "@LedgerStatus"
market: [altcoin-cex, btc]
role: [trader, researcher]
timeframe: [swing]
lang: en
follow_value: 0
learn_value: 1
risk: moderate
depth: lite
---

# @LedgerStatus — 混合 · 波段(天级) · 偏多

## 基本信息

| 项目 | 内容 |
|------|------|
| 识别ID | [@LedgerStatus](https://x.com/LedgerStatus) |
| 活跃市场 | Crypto（BTC, ETH, SOL, XRP）|
| 流派 | 混合 + 纯技术分析/宏观/周期分析 |
| 时间框架 | 波段(天级) |
| 默认偏向 | 偏多 |
| 数据来源 | crypto-kol-quant LLM 蒸馏（推文 + 图表截图）|
| 量化信任度 | 信号较弱（IC +0.028） |

## 核心特征

他不是纯图形派，而是把大级别均线框架、箱体结构、季节性和宏观变量混合在一起做中周期判断。和很多只会画支撑阻力的 TA 账户不同，他尤其强调 20/200、200 周均线这种跨周期统计锚点，并且明显偏好在确认后的趋势中加风险。与此同时，他对 ETF、DXY、金属和主流币相对强弱都有持续关注，因此更像“会画图的宏观 swing trader”，而不是单纯的图表内容号。

## 交易风格

| 维度 | 判断 |
|------|------|
| 时间框架 | 波段(天级) |
| 进场逻辑 | 混合 + 纯技术分析/宏观/周期分析 |
| 风险偏好 | 稳健 |
| 默认偏向 | 偏多 |
| 常交易标的 | BTC, ETH, SOL, XRP |

## 能力标签

- **主要能力**: indicator_rule（Moving Average Reclaim）, pattern_setup（Trend Pullback Continuation）, regime_classifier（Regime Trending Up）, regime_classifier（Regime Ranging）
- **辅助能力**: macro_correlation（Dxy Inverse Btc）, event_reaction（Etf Flows Proxy）, indicator_rule（Ma Golden Cross）

## 方法论框架（LLM 蒸馏）

| 能力 | 权重 | 证据 |
|------|------|------|
| cap_069_moving_average_reclaim | 0.95 | 这是他最明确、最高频的框架之一。推文 [2025-03-24] 直接把“20/200 reflippening + price over both”定义为“historically a pretty great place to take … |
| cap_014_trend_pullback_continuation | 0.89 | 多张图都围绕价格与关键均线的关系做判断：图4 BTC 在价格重新站上两条均线附近后发图；图7 SOL 爆量上冲前沿着白色均线抬升；图8 ETH 也是沿短期均线拉升。推文 [2025-03-24]：“Pretty strong signal … |
| cap_044_regime_trending_up | 0.83 | 他偏好在趋势确认后做风险暴露，而不是猜底。推文 [2024-07-28]：“Majors look like they want to melt up”；[2025-05-21]：“Things are looking Up”；图7、图8 … |
| cap_046_regime_ranging | 0.78 | 推文 [2024-09-25]：“Six months in a large range after markup. Going into election, annual seasonality. Interesting.” 图1 SOL… |
| cap_027_dxy_inverse_btc | 0.73 | 推文 [2026-01-30]：“Multi year DXY lows, new fed chair, metals record highs. Crypto got their guy in the White House. This … |
| cap_040_etf_flows_proxy | 0.71 | 推文 [2024-07-31]：“The ETFs are being underestimated.”；[2024-03-28]：“Bought IBIT in the degen Ira. First time doing one of… |
| cap_018_ma_golden_cross | 0.67 | 虽然 seed 定义是 50/200 金叉，但他的常用版本显然是 20/200。推文 [2025-03-24] 明确提到“reflippening of 20/200”；图表也普遍只挂两条核心均线，用均线翻转做大级别风险开关。… |
| cap_041_dont_catch_falling_knives | 0.64 | 他的入场话术不是‘这里一定到底’，而是‘price over both’‘great place to take risk’，即先等确认再出手。图4、图8 都是等价格重新站回关键均线后再表达看多，不是下跌中盲接。… |

## 核心交易哲学

> "Pretty strong signal seeing the reflippening of 20/200 and price over both — historically a pretty great place to take risk."

**解读**: 先等价格重新站上双关键均线，再扩大风险敞口；他偏好确认后的趋势风险，而不是主观抄底。

> "Eth and Sol and below 200 week average. Historically good buy zones."

**解读**: 把 200 周均线视作主流币深度价值锚点，极端回撤到这里反而进入长期配置区。

> "Six months in a large range after markup. Going into election, annual seasonality. Interesting."

**解读**: 他会把箱体整理放进更大的宏观/季节性时钟里解读，而不是孤立看图。

> "Don’t forget you are always trading for more buying power. That is the only target."

**解读**: 交易目标不是喊单正确，而是提升净购买力；本质是资金曲线导向而不是观点导向。

## 信心词汇

- **高信心**: `one of the nicest charts I’ve ever seen`, `pretty strong signal`, `historically a pretty great place to take risk`, `historically good buy zones`, `majors look like they want to melt up`
- **低信心**: `interesting`, `look like`, `if we could send all our bags`, `now what?`, `what if it’s our time`

## 独创能力（LLM 涌现）

### 20W/200W Reflip（20周/200周均线重夺）

价格在回调后同时重新站上 20 周均线和 200 周均线，把这种“双均线重夺”视为历史上较优的风险暴露窗口。

> 推文 [2025-03-24]：“Pretty strong signal seeing the reflippening of 20/200 and price over both — historically a pretty great place to take risk.”

### 200-Week Mean Reversion Buy Zone（200周均线深度价值买区）

当主流币触及或略微跌破 200 周均线时，将其视为长期统计意义上的优质吸筹区。

> 推文 [2026-01-31]：“Eth and Sol and below 200 week average. Historically good buy zones. Bitcoin would have to go sub $60k...”

### Post-Markup Box Consolidation（上涨后大箱体整理）

价格在一轮快速上涨后进入持续数月的大箱体整理，交易员将其视为下一波方向选择前的消化阶段，常结合季节性或事件催化判断。

> 推文 [2024-09-25]：“Six months in a large range after markup. Going into election, annual seasonality. Interesting.” 图1 也是明显的上涨后大箱体。

## 评估

- **量化 IC（30d）**: +0.028
- **跟单/学习价值**: 低(信号不显著)
- **核心优势**: 混合体系 + 波段(天级)视角
- **核心弱点**: 画像基于 LLM 蒸馏，非实盘验证

## 备注

- 数据来源：crypto-kol-quant 项目（39,843 条推文 + 17,657 张图表，99 交易员蒸馏）
- IC 计算：trader_composite_ic.csv，30d forward return，832 天回测
- 画像为 LLM 自动提取，可能存在遗漏或误读——素材充分时建议手动校对升级
