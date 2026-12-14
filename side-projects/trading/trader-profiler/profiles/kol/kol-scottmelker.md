---
id: scottmelker
name: "@scottmelker"
market: [altcoin-cex, btc]
role: [trader]
timeframe: [swing]
lang: en
follow_value: 1
learn_value: 1
risk: moderate
depth: lite
---

# @scottmelker — 混合 · 波段(天级) · 偏多

## 基本信息

| 项目 | 内容 |
|------|------|
| 识别ID | [@scottmelker](https://x.com/scottmelker) |
| 活跃市场 | Crypto（BTC, ETH, XRP, SOL, ADA）|
| 流派 | 混合 + 纯技术分析/周期分析/contrarian |
| 时间框架 | 波段(天级) |
| 默认偏向 | 偏多 |
| 数据来源 | crypto-kol-quant LLM 蒸馏（推文 + 图表截图）|
| 量化信任度 | 信号较弱（IC +0.049） |

## 核心特征

他不是纯图形派，也不是纯宏观派，而是把高周期技术结构、均线关键位、周期叙事和新闻流/ETF 流量揉在一起做 swing bias。与很多 TA 交易员不同，他公开表达强烈长期看多和逢跌偏买的世界观，同时又强调必须有清晰失效位，宁愿在关键支撑做高赔率试错，而不是在半空中接刀。另一个显著特点是内容创作者属性很强，常把图表、新闻和情绪指标转化成易传播的口号式判断。

## 交易风格

| 维度 | 判断 |
|------|------|
| 时间框架 | 波段(天级) |
| 进场逻辑 | 混合 + 纯技术分析/周期分析/contrarian |
| 风险偏好 | 稳健 |
| 默认偏向 | 偏多 |
| 常交易标的 | BTC, ETH, XRP, SOL, ADA |

## 能力标签

- **主要能力**: pattern_setup（Bull Flag）, pattern_setup（Trend Pullback Continuation）, regime_classifier（Regime Trending Up）, indicator_rule（Bollinger Squeeze Breakout）
- **辅助能力**: risk_rule（Cut Losses Early）, indicator_rule（Rsi Bearish Divergence）, event_reaction（Etf Flows Proxy）

## 方法论框架（LLM 蒸馏）

| 能力 | 权重 | 证据 |
|------|------|------|
| cap_003_bull_flag | 0.94 | 2024-04-30 直接写道: "$BTC DAILY ... we now have a perfect theoretical bull flag on the daily"；附图也是标准旗杆后下倾通道。… |
| cap_014_trend_pullback_continuation | 0.88 | 同一条 2024-04-30 推文继续强调 "with a bounce right off of the 100 MA"；2026-01-31 又说 "$SOL Sitting on the WEEKLY 200 MA... I'm bu… |
| cap_044_regime_trending_up | 0.82 | 2024-09-30: "Bitcoin officially made a higher high by closing above $65,000... Now we look for dips to buy as it potenti… |
| cap_021_bollinger_squeeze_breakout | 0.78 | 2025-07-31: "How often have Bitcoin Bollinger Bands been this tight on the daily?"；配图就是日线布林带极窄收口，典型等待波动扩张。… |
| cap_043_cut_losses_early | 0.77 | 2026-01-31 谈 XRP: "Easy to cut loose with ..."，明显强调失效位清晰的交易；这和他一贯偏好高赔率、好止损定义的 setup 一致。… |
| cap_016_rsi_bearish_divergence | 0.76 | 2024-01-31: "$BTC 4-HOUR Bitcoin has bearish divergence with overbought RSI on the 4-hour chart"，这是非常明确的 RSI 顶背离用法。… |
| cap_040_etf_flows_proxy | 0.74 | 2026-02-27: "U.S. SPOT $BTC ETFS SEE $1.1B INFLOWS IN 3 DAYS"；同日还写到 "ETF flows hit $258 million"，把 ETF 流入当需求强弱代理变量。… |
| cap_041_dont_catch_falling_knives | 0.69 | 虽然他偏多，但不是盲目抄底。2025-02-28 在大跌后说 "Feels like some of us may have invested money we could not afford to lose"；更常见的是先等结构或关键位… |

## 核心交易哲学

> "Sell your dollars."

**解读**: 他的底层世界观长期偏向法币贬值、加密资产升值，因此默认持有风险资产而不是现金。

> "The only thing that has changed for Bitcoin is the price."

**解读**: 大跌未必改变基本 thesis，价格下跌本身不自动等于逻辑破坏。

> "It’s turn your brain off and do nothing season"

**解读**: 当趋势和持仓状态都对自己有利时，最优动作往往是不乱操作。

## 明确反对的行为

- 反对高杠杆和情绪化追单，把不被清算视为生存第一原则。
  > "Pro tip - stop getting liquidated."

## 信心词汇

- **高信心**: `perfect theoretical bull flag`, `I'm buying this`, `best risk/reward you get on an asset`, `Huge`, `Nothing but tailwinds`
- **低信心**: `for illustrative purposes`, `if the "normal" halving and 4-year cycle repeats`, `May not repeat`, `If this last wick down was somehow the bottom`, `about to`

## 独创能力（LLM 涌现）

### Sentiment Gauge Dislocation（情绪指标错位识别）

把大众情绪指标当作反向过滤器；当恐惧贪婪等读数与价格体感明显错位时，视为市场情绪度量滞后或失真，从而提高对反向交易/均值回归的关注。

> 2024-04-30: "There is NO way we are still at 'greed' lol." 配图是 Fear & Greed 仍显示 67 Greed，但他认为市场体感已不匹配。

### High-Timeframe Reversal Candle（高周期反转K线）

关注周线或月线在长趋势后即将形成的大级别反转实体或长影线，把它作为趋势拐点叙事信号，而不是精确入场信号。

> 2025-04-30: "$ETH MONTHLY Ethereum is about to print an epic reversal candle on the monthly chart."

### Asymmetric Support-defined Trade（支撑定义清晰的不对称交易）

只在最后关键支撑或重要均线附近出手，前提是失效位非常清晰，这样才能获得显著偏斜的盈亏比。

> 2026-01-31: "$XRP ... at the last meaningful support ... best risk/reward ... Easy to cut loose"；同日对 SOL 也因 WEEKLY 200MA 支撑而买入。

## 评估

- **量化 IC（30d）**: +0.049
- **跟单/学习价值**: 低(信号不显著)
- **核心优势**: 混合体系 + 波段(天级)视角
- **核心弱点**: 画像基于 LLM 蒸馏，非实盘验证

## 备注

- 数据来源：crypto-kol-quant 项目（39,843 条推文 + 17,657 张图表，99 交易员蒸馏）
- IC 计算：trader_composite_ic.csv，30d forward return，832 天回测
- 画像为 LLM 自动提取，可能存在遗漏或误读——素材充分时建议手动校对升级
