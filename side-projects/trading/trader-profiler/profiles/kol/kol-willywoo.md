---
id: willywoo
name: "@WillyWoo"
market: [btc, commodities, us-stock]
role: [trader, researcher, researcher]
timeframe: [position]
lang: en
follow_value: 0
learn_value: 1
risk: moderate
depth: lite
---

# @WillyWoo — 链上分析 · 中长线(周级+) · 偏多

## 基本信息

| 项目 | 内容 |
|------|------|
| 识别ID | [@WillyWoo](https://x.com/WillyWoo) |
| 活跃市场 | Crypto（BTC, MSTR, SPX, XAU）|
| 流派 | 链上分析 + 宏观/市场结构/周期分析 |
| 时间框架 | 中长线(周级+) |
| 默认偏向 | 偏多 |
| 数据来源 | crypto-kol-quant LLM 蒸馏（推文 + 图表截图）|
| 量化信任度 | 信号较弱（IC -0.004） |

## 核心特征

他和纯 TA 交易员最大的不同，是把 BTC 当成可被链上资本流、ETF/公司金库买盘、全球流动性共同驱动的“网络资产”，而不是单一 K 线标的。技术分析在他这里更多是择时和风险压缩工具，真正的方向锚来自链上资金流与宏观流动性。另一个鲜明特点是长期显著偏多，但短期并不盲目追价，常用背离、VWAP 偏离和风险模型来避免在过热阶段犯错。

## 交易风格

| 维度 | 判断 |
|------|------|
| 时间框架 | 中长线(周级+) |
| 进场逻辑 | 链上分析 + 宏观/市场结构/周期分析 |
| 风险偏好 | 稳健 |
| 默认偏向 | 偏多 |
| 常交易标的 | BTC, MSTR, SPX, XAU |

## 能力标签

- **主要能力**: macro_correlation（M2 Growth Proxy）, event_reaction（Etf Flows Proxy）, regime_classifier（Regime Trending Up）, indicator_rule（Rsi Bearish Divergence）
- **辅助能力**: derivatives_signal（Basis Blowout）, macro_correlation（Spx Risk On Off）, macro_correlation（Yields Liquidity）

## 方法论框架（LLM 蒸馏）

| 能力 | 权重 | 证据 |
|------|------|------|
| cap_062_m2_growth_proxy | 0.90 | [2024-09-30] 直接发图并写："#Bitcoin is a proven safeguard against money printing. Global Liquidity has once again broken out"；… |
| cap_040_etf_flows_proxy | 0.84 | [2024-02-29] 他把现货 ETF 批准定义为需求释放触发器："Full demand for #Bitcoin unleashed... he changed his mind when the spot ETF approved… |
| cap_044_regime_trending_up | 0.79 | [2025-04-27] "All dips are for buying under the present regime."；他不是逢点位交易，而是先定 regime，再决定所有回撤是否应被视作买点。… |
| cap_016_rsi_bearish_divergence | 0.77 | [2025-05-30] "you have 2 days 16 hours to rally or your gonna print a bearish divergence on weekly charts"；附图 #5 顶部 RSI … |
| cap_060_basis_blowout | 0.70 | [2024-01-04] "The basis trade*** on BTC perpetuals is earning 75% right now, a level unseen since the 2021 bull market."… |
| cap_028_spx_risk_on_off | 0.66 | [2025-02-27] 明说："BTC's correlation to stocks takes out a cluster of liquidations..."；附图 #2 是 S&P 500 E-mini futures 配 RS… |
| cap_029_yields_liquidity | 0.64 | [2025-04-27] "Our Risk Model has started its trend back down. This means liquidity has returned to the market. Downside … |
| cap_036_lth_holding | 0.58 | [2025-01-25] "BTC chops around sideways quietly hiding coins being accumulated"；他经常把“横盘但筹码被强手吸收”当成中期偏多依据，和长期持币者锁仓思路一致。… |

## 核心交易哲学

> "All dips are for buying under the present regime."

**解读**: 先判定市场 regime；只要大框架未坏，回撤默认是加仓机会，不是做空机会。

> "The Bitcoin chart that matters the most right now looks pretty good to me."

**解读**: 他高度依赖少数核心主图，而不是堆砌十几个技术指标；主图好看，其他噪音都降级。

> "Markets are always wrong in the short term and very roughly correct in the long term."

**解读**: 短期价格容易被战术性博弈扭曲，长期才回归基本面与资本流。

## 明确反对的行为

- 不要因为指标超卖就机械抄底；时机错误会先把你洗出局。
  > "Warning: BTC can stay oversold for more months that one can stay solvent."

## 信心词汇

- **高信心**: `All dips are for buying`, `The chart that matters the most`, `fundamentals have turned bullish`, `solid long term setup`, `proved safeguard against money printing`
- **低信心**: `not a bad setup`, `looks pretty good to me`, `my working thesis`, `if capital flows follow through`, `probably`

## 独创能力（LLM 涌现）

### Bitcoin Network Capital Flows（比特币网络资本流）

跟踪进入或流出比特币网络的总资本、投机资本及 1d/7d/30d 期限资本流，通常基于 realized cap 类模型。底部后的流入回升代表吸筹与结构改善；价格走强但流量走弱则代表内在动能转差。

> [2025-01-25] "Capital inflows into the Bitcoin network starting to climb again, while BTC chops around sideways quietly hiding coins being accumulated

### Onchain VWAP Z-Score Extension（链上 VWAP 标准差扩张）

衡量现价相对链上 VWAP 偏离了多少个标准差。正向极值说明即便基本面偏多，价格也处于过度延伸状态，更适合等待横盘消化或浅回撤，而不是追高。

> [2025-04-27] "onchain VWAP is at +3 standard deviations, meaning it'll be hard to move upwards with decent momentum due to over extension."

### Macro Cycle Risk Compression（宏观周期风险压缩模型）

用宏观与流动性合成风险模型判断投资者风险是见顶、压缩还是回落。宏观周期风险下降，通常意味着流动性重新回到网络中，下行回撤会被削弱。

> [2025-08-30] "Macro Cycle Risk printed a lower high and has started a drop in risk"；[2025-04-27] "Our Risk Model has started its trend back down. This

## 评估

- **量化 IC（30d）**: -0.004
- **跟单/学习价值**: 低(信号不显著)
- **核心优势**: 链上分析体系 + 中长线(周级+)视角
- **核心弱点**: 画像基于 LLM 蒸馏，非实盘验证

## 备注

- 数据来源：crypto-kol-quant 项目（39,843 条推文 + 17,657 张图表，99 交易员蒸馏）
- IC 计算：trader_composite_ic.csv，30d forward return，832 天回测
- 画像为 LLM 自动提取，可能存在遗漏或误读——素材充分时建议手动校对升级
