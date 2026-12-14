---
id: hyblockcapital
name: "@hyblockcapital"
market: [altcoin-cex, btc]
role: [trader]
timeframe: [intraday]
lang: en
follow_value: 1
learn_value: 1
risk: moderate
depth: lite
---

# @hyblockcapital — derivatives · 日内 · 逆向

## 基本信息

| 项目 | 内容 |
|------|------|
| 识别ID | [@hyblockcapital](https://x.com/hyblockcapital) |
| 活跃市场 | Crypto（BTC, ETH, SOL, BNB, LINK）|
| 流派 | derivatives + 市场结构/contrarian/混合 |
| 时间框架 | 日内 |
| 默认偏向 | 逆向 |
| 数据来源 | crypto-kol-quant LLM 蒸馏（推文 + 图表截图）|
| 量化信任度 | 信号较弱（IC +0.042） |

## 核心特征

他和常见 TA 交易员的区别在于，核心不是形态或均线，而是把订单簿失衡、清算热力图、OI 变化、散户/鲸鱼仓位这些微观结构数据拼成一套“流动性地图”。他的分析极度事件化和路径化：先判断哪边流动性更密集，再判断是否已经被扫、扫完后 orderbook 有没有翻转。相比纯图表派，他更像是在做加密市场微结构与仓位拥挤度交易。

## 交易风格

| 维度 | 判断 |
|------|------|
| 时间框架 | 日内 |
| 进场逻辑 | derivatives + 市场结构/contrarian/混合 |
| 风险偏好 | 稳健 |
| 默认偏向 | 逆向 |
| 常交易标的 | BTC, ETH, SOL, BNB, LINK, TRX |

## 能力标签

- **主要能力**: derivatives_signal（Liquidation Cluster Magnet）, structural_bias（Liquidity Grab Sweep）, derivatives_signal（Oi Climb Price Flat）, regime_classifier（Regime Ranging）
- **辅助能力**: regime_classifier（Regime Volatile）, pattern_setup（Fake Breakout Trap）, pattern_setup（Range Fade High Low）

## 方法论框架（LLM 蒸馏）

| 能力 | 权重 | 证据 |
|------|------|------|
| cap_034_liquidation_cluster_magnet | 0.99 | 这是他最核心的框架。多条高赞推文都在讲价格被流动性簇“吸”过去：如 2025-08-18“Into the liquidity we went 🧲”、2025-03-19“Into the liquidity we go ...”、2024… |
| cap_052_liquidity_grab_sweep | 0.96 | 他不仅看流动性目标，还反复强调“先扫再反转”。2024-01-23 直接写“Liquidity hunting at its finest”；2025-08-11“the short liquidity sitting at 120k - … |
| cap_033_oi_climb_price_flat | 0.82 | 他频繁用 OI 热力图/Spaghetti Graph 判断参与度和潜在突破。2024-12-26“Open Interest across all tickers has started increasing again... This … |
| cap_046_regime_ranging | 0.78 | 他经常先定义当前环境是均值回归/震荡，再用流动性图做两端猎杀。2025-10-24“We're in a pretty strong mean-reverting (ranging) market recently. Price is hu… |
| cap_047_regime_volatile | 0.73 | 他明显把高波动视为独立交易环境。2024-08-27“Stay cautious out there, volatility is back 👀”；2025-07-31 在 FOMC 日特别结合 orderbook 与 liquidatio… |
| cap_057_fake_breakout_trap | 0.68 | 他经常将清算扫单后的回落/回抽视为假突破陷阱。2025-10-22“swept the big short liq cluster and instantly reversed”就是典型的上扫流动性后失败；2024-02-21 ETH “b… |
| cap_013_range_fade_high_low | 0.66 | 他大量交易思路是区间内从一侧流动性打到另一侧，而不是追逐中间段。2024-07-12“$BTC is playing a game of bouncing between liquidity zones”；2025-10-24 直接说在均值… |
| cap_032_funding_extreme_positive | 0.61 | 他会把极端正 funding 当作反向指标扫描异常币种。2024-12-28“$NERIO stands out as an outlier... Historically, a very high positive funding rat… |

## 核心交易哲学

> "Liquidity hunting at its finest"

**解读**: 市场的核心行为之一是主动猎杀显眼流动性；交易上应先找哪里容易被扫。

> "Retail Long% is inversely correlated with price. - Retail Long% is an oscillator that is bounded by 0% to 100%.   This is the alpha."

**解读**: 散户多头占比是其独特核心信号，且要用反向思维理解。

> "Into the liquidity we went 🧲"

**解读**: 把价格视为被清算簇/止损簇吸引的运动，而不是先验看传统支撑阻力。

## 明确反对的行为

- 即使出现底部条件，也倾向于等待额外确认，而不是单指标梭哈。
  > "Worth keeping an eye on this 👀"

## 信心词汇

- **高信心**: `The last 3 occurrences have marked a significant local bottom`, `solid indicator for catching local bottoms`, `Like clockwork`, `This is the alpha.`, `Historically, this has been`
- **低信心**: `Worth keeping an eye on this`, `something to be aware`, `potential shift`, `could lead to`, `may rise`

## 独创能力（LLM 涌现）

### Bid-Ask Ratio Positive Flip Bottom Finder（买卖盘失衡翻正找底）

跟踪现货订单簿固定深度的买卖盘失衡；当失衡从卖盘主导翻转为买盘主导时，视为局部底部信号，若此前刚完成一次流动性扫单则置信度更高。

> 2025-08-19“We are finally seeing the bid ask ratio (spot, 10% depth) flip positive. The last 3 occurrences have marked a significant local bottom.”；20

### Retail Long Percent Mean-Reversion Oscillator（散户多头占比均值回归振荡器）

将散户多头占比视为反向振荡器：极低 long% 若开始回归上升，常对应底部；极高 long% 则常对应拥挤与清洗，需等多头出清、空头进入后再寻找反向机会。

> 2025-07-29“- Retail Long% is inversely correlated with price. - Retail Long% is an oscillator that is bounded by 0% to 100%. This is the alpha.”；2025-

### Slippage Spike Reversal（滑点尖峰反转）

单根 K 线出现异常大的滑点峰值，特别是发生在恐慌性卖压或完成流动性扫单之后时，视为衰竭/反转标记，或至少意味着短期进入盘整。

> 2025-08-11“Local top was marked by the largest spike in slippage ... plus a significant orderbook ask imbalance.”；2025-11-24“Slippage once again spike

## 评估

- **量化 IC（30d）**: +0.042
- **跟单/学习价值**: 低(信号不显著)
- **核心优势**: derivatives体系 + 日内视角
- **核心弱点**: 画像基于 LLM 蒸馏，非实盘验证

## 备注

- 数据来源：crypto-kol-quant 项目（39,843 条推文 + 17,657 张图表，99 交易员蒸馏）
- IC 计算：trader_composite_ic.csv，30d forward return，832 天回测
- 画像为 LLM 自动提取，可能存在遗漏或误读——素材充分时建议手动校对升级
