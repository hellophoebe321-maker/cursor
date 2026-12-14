---
id: stackersatoshi
name: "@StackerSatoshi"
market: [altcoin-cex, btc, commodities, us-stock]
role: [trader, researcher, researcher]
timeframe: [intraday]
lang: en
follow_value: 1
learn_value: 1
risk: moderate
depth: lite
---

# @StackerSatoshi — 混合 · 日内 · 偏多

## 基本信息

| 项目 | 内容 |
|------|------|
| 识别ID | [@StackerSatoshi](https://x.com/StackerSatoshi) |
| 活跃市场 | Crypto（BTC, ETH, BTC.D, SPX, gold）|
| 流派 | 混合 + derivatives/链上分析/宏观 |
| 时间框架 | 日内 |
| 默认偏向 | 偏多 |
| 数据来源 | crypto-kol-quant LLM 蒸馏（推文 + 图表截图）|
| 量化信任度 | 信号较弱（IC +0.045） |

## 核心特征

他不像纯图形派那样专注形态，而是把新闻催化、ETF 流、政府/巨鲸链上转账、funding/清算热力图和简单关键位揉成一个高频内容化框架。核心交易语言不是复杂指标，而是“哪里有流动性、谁会被挤、机构资金是否在进场”。整体明显长期偏多 BTC，但短线执行依赖周期开盘、CME 缺口、关键线收复与清算位路径。

## 交易风格

| 维度 | 判断 |
|------|------|
| 时间框架 | 日内 |
| 进场逻辑 | 混合 + derivatives/链上分析/宏观 |
| 风险偏好 | 稳健 |
| 默认偏向 | 偏多 |
| 常交易标的 | BTC, ETH, BTC.D, SPX, gold, MSTR |

## 能力标签

- **主要能力**: derivatives_signal（Liquidation Cluster Magnet）, event_reaction（Etf Flows Proxy）, onchain_signal（Exchange Inflow Bearish）, derivatives_signal（Funding Extreme Negative）
- **辅助能力**: indicator_rule（Btc Dominance Shift）, macro_correlation（Spx Risk On Off）, regime_classifier（Regime Trending Up）

## 方法论框架（LLM 蒸馏）

| 能力 | 权重 | 证据 |
|------|------|------|
| cap_034_liquidation_cluster_magnet | 0.97 | 这是他最稳定的框架之一。推文多次直接给出清算位："There are some major short liquidations at $109.5k and then at $114k..."、"There are significant… |
| cap_040_etf_flows_proxy | 0.92 | 他频繁把 ETF 净流入当作需求代理。推文："Spot $ETH ETFs (+$332.9M) saw larger daily net inflows than spot $BTC ETFs (+$320M) for the first… |
| cap_035_exchange_inflow_bearish | 0.86 | 他非常关注政府、Mt.Gox、巨鲸向交易所/可卖出地址的转移。推文："The US government has moved over $920M in seized #Bitcoin today"、"The US government h… |
| cap_031_funding_extreme_negative | 0.73 | 他会把负 funding 视为 squeeze 燃料。推文："Funding rates for $BTC and $ETH have flipped negative as the bears try to short this move… |
| cap_065_btc_dominance_shift | 0.70 | 他经常用 BTC.D 作为风格切换器。推文："$BTC dominance has been green for the past 8 weekly candles and for 16 of the past 20 weeks."、"Bi… |
| cap_028_spx_risk_on_off | 0.63 | 他会拿美股作为风险偏好确认。推文："The S&P 500 has opened up with a >1% dump once again."、"Another all time high weekly close for the S&P… |
| cap_044_regime_trending_up | 0.62 | 他在上行阶段非常积极地用趋势延续语言。推文："Bitcoin back above $98,000... Send $BTC to $100,000 over the weekend?"、"The $TOTAL crypto market … |
| cap_037_halving_cycle_phase | 0.61 | 他明显有减半周期框架。推文："Less than three weeks until the halving"、"With the halving projected to take place mid-April..."，并持续把价格放在… |

## 核心交易哲学

> "Few are truly prepared …"

**解读**: 喜欢把供给收缩/机构买盘包装成即将到来的 supply shock，用稀缺叙事提升看多确信度。

> "Hold this orange line and we explode upwards."

**解读**: 习惯把一个主观绘制的关键线当作市场生死线，围绕其得失做方向判断。

> "KEEP SQUEEZING THEM!"

**解读**: 把对手盘拥挤仓位视为燃料，尤其偏爱讨论空头被挤爆的路径。

> "One good trade can change your life."

**解读**: 叙事上接受高赔率机会主义，强调抓住少数大机会的重要性，而不是只讲稳定复利。

## 明确反对的行为

- 带有明显反人性、逆向情绪成分，喜欢在恐慌后提醒市场错配。
  > "People had no problems buying all kinds of altcoins 3 weeks ago. Now when they are -80% people dont want to buy.."

## 信心词汇

- **高信心**: `Bitcoin supply shock is coming`, `Few are truly prepared`, `KEEP SQUEEZING THEM!`, `This level is very important to hold`, `The demand for bitcoin is insane right now`
- **低信心**: `Do you think the bulls can do it?`, `Maybe time to have a look into my article...`, `Coincidence? 🤔`, `Are you convinced that the bottom is in?`, `Do you still believe in altseason?`

## 独创能力（LLM 涌现）

### CME Gap Fill Magnet（CME 缺口回补磁吸）

跟踪 CME 比特币期货周初/日内缺口，把未回补缺口当作短线磁吸位、均值回归目标或方向参考。

> 推文："CME $BTC futures gapped up to start the week. For this gap to be fully filled, bitcoin would need to return to $109.9k."；附图 6 直接标注周初跳空。

### Calendar Seasonality Stats（月度/季度季节性统计）

使用月末、季末以及历史同月收益统计作为概率型方向过滤器。

> 推文："Historically, when $BTC is green for September, October, and November, it is also green in December..."、"Since 2013, all five times that #Bitcoin 

### Corporate Treasury Adoption Bid（企业金库买盘叙事）

把企业或国家层面的比特币储备/金库增持公告视为结构性需求冲击，强化供给收缩与价格反身性。

> 推文："GameStop has acquired 4,170 $BTC to establish their bitcoin treasury."、"Saylor is still buying."、"Bitcoin supply shock is coming."、"Switzerland is

## 评估

- **量化 IC（30d）**: +0.045
- **跟单/学习价值**: 低(信号不显著)
- **核心优势**: 混合体系 + 日内视角
- **核心弱点**: 画像基于 LLM 蒸馏，非实盘验证

## 备注

- 数据来源：crypto-kol-quant 项目（39,843 条推文 + 17,657 张图表，99 交易员蒸馏）
- IC 计算：trader_composite_ic.csv，30d forward return，832 天回测
- 画像为 LLM 自动提取，可能存在遗漏或误读——素材充分时建议手动校对升级
