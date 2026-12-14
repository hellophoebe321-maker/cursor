---
id: mmcrypto
name: "@MMCrypto"
market: [altcoin-cex, btc]
role: [trader]
timeframe: [position]
lang: en
follow_value: 1
learn_value: 3
risk: aggressive
depth: lite
---

# @MMCrypto — 混合 · 中长线(周级+) · 偏多

## 基本信息

| 项目 | 内容 |
|------|------|
| 识别ID | [@MMCrypto](https://x.com/MMCrypto) |
| 活跃市场 | Crypto（BTC, ETH, SOL, XRP, DOGE）|
| 流派 | 混合 + 纯技术分析/周期分析/内容创作者 |
| 时间框架 | 中长线(周级+) |
| 默认偏向 | 偏多 |
| 数据来源 | crypto-kol-quant LLM 蒸馏（推文 + 图表截图）|
| 量化信任度 | 正向信号（IC +0.085，可跟） |

## 核心特征

他不是纯粹的冷静量化型 TA，而是把经典形态、周期叙事和高情绪动员式内容包装合在一起。图表上最常见的是杯柄、压缩后突破、关键均线与关键价位确认；表达上则大量使用“GAME OVER”“IMMINENT”“COILING UP”这种高确信度口号。另一个明显特征是公开展示大额仓位和盈利截图，把交易分析和个人品牌/群体信念绑定在一起。

## 交易风格

| 维度 | 判断 |
|------|------|
| 时间框架 | 中长线(周级+) |
| 进场逻辑 | 混合 + 纯技术分析/周期分析/内容创作者 |
| 风险偏好 | 激进 |
| 默认偏向 | 偏多 |
| 常交易标的 | BTC, ETH, SOL, XRP, DOGE |

## 能力标签

- **主要能力**: pattern_setup（Cup And Handle）, cycle_time（Halving Cycle Phase）, regime_classifier（Regime Trending Up）, cycle_time（4Year Cycle）
- **辅助能力**: pattern_setup（Ascending Triangle）, indicator_rule（Moving Average Reclaim）, derivatives_signal（Funding Extreme Positive）

## 方法论框架（LLM 蒸馏）

| 能力 | 权重 | 证据 |
|------|------|------|
| cap_009_cup_and_handle | 0.93 | 图表里最明确的一张就是标准杯柄形态：白色U形杯体+右侧小柄，目标位直接上投到 120,000；对应推文 [2024-06-16] “#BTC: TARGET IS $120‘000!”。… |
| cap_037_halving_cycle_phase | 0.84 | [2024-04-19] “#BITCOIN HALVING: URGENT MESSAGE!!!!!!!!!” [2024-01-28] “#Bitcoin halving in less then 3 months!” [2024-12… |
| cap_044_regime_trending_up | 0.82 | 整体发言高度偏向趋势延续和牛市主升段，例如 [2024-10-29] “Bitcoin Bears: GAME OVER!” [2024-08-28] “The moment Bitcoin breaks $70‘000 it’s GAME… |
| cap_038_4year_cycle | 0.79 | [2024-07-27] “2011: UP ... 2024: UP 2025: ?? ... DOWN ... UP!!!” 是典型 4 年周期/年度方向类比；[2024-08-20] “Bitcoin: 2020 vs 2024.” … |
| cap_010_ascending_triangle | 0.74 | 图 #7 显示一串抬高低点持续挤压 1.70 一线水平阻力，红圈标注顶部突破位；他在推文中高频使用同类语言：“ETHEREUM BREAKOUT ATTEMPT!!”“ETHEREUM DAILY BREAK!”“BITCOIN HOURL… |
| cap_069_moving_average_reclaim | 0.72 | [2025-09-22] “ETHEREUM DUMPED BELOW EMA ON 1D! Last time this happens $ETH pumped 132% in 2 months!” 说明他把关键 EMA 的跌破/收复当成… |
| cap_032_funding_extreme_positive | 0.67 | [2024-04-30] “#Bitcoin Bull market is over when funding fees reach 1% a day. We reached 0.33% at the high. Now we at 0.0… |
| cap_014_trend_pullback_continuation | 0.63 | 他常在强趋势里等待回踩再继续，例如 [2025-09-22] 用 1D EMA 跌破后的修复类比后续拉升；[2025-01-31] “We need to hold above $3’270 to stay golden. A break … |

## 核心交易哲学

> "Crypto became boring! I am SO BORED right now!!!! But it’s a good thing. Calm before the storm ⛈️ 🚀"

**解读**: 低波动、无聊盘整不是坏事，往往预示后续大行情。

> "People were LAUGHING at my months/year long position trades. I have proven to the world it is the least risky & most profitable way of trading."

**解读**: 偏好长期持仓式方向交易，而不是频繁短打；把长持仓定义为更低风险高收益。

> "Monday is Pump Day!"

**解读**: 把周一当作偏多的情绪/季节性触发器。

> "The moment Bitcoin breaks $70‘000 it’s GAME OVER for Bears!"

**解读**: 关键水平一旦突破，就迅速切换到高确信度趋势延续叙事。

## 明确反对的行为

- 把剧烈回撤优先解释成洗盘/扫流动性，而非趋势终结。
  > "LAST SHAKE OUT BEFORE BULL!"

## 信心词汇

- **高信心**: `TARGET IS $120‘000`, `GAME OVER for Bears`, `IMMINENT`, `ABOUT TO GO`, `COILING UP`
- **低信心**: `I think`, `Hopefully`, `I feel`, `I don’t like this…`, `This really doesn’t look beautiful`

## 独创能力（LLM 涌现）

### Compression Breakout（压缩盘整突破）

反复识别“盘整收缩/挤压/无聊行情”后接方向性放量突破的 setup，核心不是标准三角或旗形，而是泛化的 box/coil 压缩突破。

> [2025-01-31] “ETHEREUM IS COILING UP!!!! BIG TIMES!!!!!” [2024-10-29] “Bitcoin is coiling up like it has never been coiling up before!” [2024-08-30] “

### Weekday Pump Seasonality（星期级别上涨季节性）

把工作日季节性，尤其“周一上涨效应”，当作轻量择时因子叠加到趋势看多框架上。

> [2024-05-27] “Monday is Pump Day!” [2025-05-26] “Monday Bitcoin Pumps are the FREAKING BEST IN THE WORLD!!!!”

### Public PnL Conviction Signaling（公开盈亏截图强化信念）

通过公开账户截图、未实现/已实现利润和仓位规模，强化自己的方向判断与受众跟随度；这是他的内容化交易框架的一部分。

> 图 #1 为 SOL 11x 多单巨额浮盈截图；图 #8 为 ETH 现货大额持仓；[2024-11-30] “People were LAUGHING at my months/year long position trades...” [2025-04-22] “$8.6 MILLION UNR

## 评估

- **量化 IC（30d）**: +0.085
- **跟单/学习价值**: 中~高(信号正向)
- **核心优势**: 混合体系 + 中长线(周级+)视角
- **核心弱点**: 画像基于 LLM 蒸馏，非实盘验证

## 备注

- 数据来源：crypto-kol-quant 项目（39,843 条推文 + 17,657 张图表，99 交易员蒸馏）
- IC 计算：trader_composite_ic.csv，30d forward return，832 天回测
- 画像为 LLM 自动提取，可能存在遗漏或误读——素材充分时建议手动校对升级
