---
id: vetlelunde
name: "@VetleLunde"
market: [altcoin-cex, btc]
role: [trader, researcher, researcher]
timeframe: [position]
lang: en
follow_value: 1
learn_value: 1
risk: moderate
depth: lite
---

# @VetleLunde — derivatives · 中长线(周级+) · 偏多

## 基本信息

| 项目 | 内容 |
|------|------|
| 识别ID | [@VetleLunde](https://x.com/VetleLunde) |
| 活跃市场 | Crypto（BTC, ETH, BTC perps, CME futures, BTC ETFs）|
| 流派 | derivatives + 宏观/链上分析/市场结构 |
| 时间框架 | 中长线(周级+) |
| 默认偏向 | 偏多 |
| 数据来源 | crypto-kol-quant LLM 蒸馏（推文 + 图表截图）|
| 量化信任度 | 信号较弱（IC -0.039） |

## 核心特征

他和典型画线型 TA 交易员差异很大，核心不是形态，而是“衍生品仓位结构 + ETF/机构吸筹 + 宏观流动性”三位一体。最鲜明的特点是对数据口径极度敏感，尤其会主动拆穿交易所清算、OI、成交量等表面数据的失真。相比纯情绪派，他更像做市场微观结构审计，再把审计结果转成方向判断。

## 交易风格

| 维度 | 判断 |
|------|------|
| 时间框架 | 中长线(周级+) |
| 进场逻辑 | derivatives + 宏观/链上分析/市场结构 |
| 风险偏好 | 稳健 |
| 默认偏向 | 偏多 |
| 常交易标的 | BTC, ETH, BTC perps, CME futures, BTC ETFs, MSTR |

## 能力标签

- **主要能力**: event_reaction（Etf Flows Proxy）, derivatives_signal（Oi Climb Price Flat）, derivatives_signal（Funding Extreme Negative）, derivatives_signal（Basis Blowout）
- **辅助能力**: derivatives_signal（Funding Divergence）, derivatives_signal（Funding Extreme Positive）, macro_correlation（Spx Risk On Off）

## 方法论框架（LLM 蒸馏）

| 能力 | 权重 | 证据 |
|------|------|------|
| cap_040_etf_flows_proxy | 0.98 | 这是他最核心的框架之一。2024-06-10 直接写“2024 continues to see a clear positive correlation between 30d ETF inflows and 30d BTC return… |
| cap_033_oi_climb_price_flat | 0.93 | 他反复用 OI 累积来判断压力堆积和即将发生的方向性 move。2024-08-22：“BTC perps notional open interest has jumped by 30k BTC since August 13, with… |
| cap_031_funding_extreme_negative | 0.92 | 负 funding + OI 累积是他最常见的多头触发器之一。2024-08-20：“Notional perp open interest has climbed by more than 20,000 BTC ... 7d averag… |
| cap_060_basis_blowout | 0.84 | 他非常重视 CME basis / futures premium 作为机构杠杆温度计。2025-01-28：“Bitcoin futures basis fell to negative terrain for the first tim… |
| cap_059_funding_divergence | 0.77 | 他不只看 funding 绝对值，也看 funding 与 price/basis 的相对关系。2024-10-29 明确说“when rates aligned, the setup looks ripe for a continued … |
| cap_032_funding_extreme_positive | 0.63 | 他也会把过热正 funding 视为风险信号。2024-10-29 的表述本质上就是“funding premiums over CME basis”时应考虑卖出；2024-11-28 对 2x leveraged ETH ETF 的狂热需… |
| cap_028_spx_risk_on_off | 0.58 | 他承认 BTC 在风险偏好框架下与传统风险资产联动。2025-04-05：“Yesterday was the fourth-worst daily return in ES1 futures ... BTC usually mirrors… |
| cap_029_yields_liquidity | 0.56 | 宏观流动性是他的次级框架。2024-09-24 直接把“Global easing”列为 Q4 看多理由之一；其整体表述经常把 easing / liquidity improvement 与 BTC 走强联系起来。… |

## 核心交易哲学

> "“Liquidation data from exchanges are bogus and a vast underrepresentation of actual liquidation volumes in the market.”"

**解读**: 先质疑数据口径，再做交易判断；尤其不直接相信交易所自报清算数据。

> "“Q4 looks so solid - Global easing (good for bitcoin) - Spot ETF options, a new inflow wave (good for bitcoin) - Seasonality...”"

**解读**: 当宏观流动性、资金流和季节性同时共振时，允许提高方向性 conviction。

> "“Fwiw, I am a buyer at these levels, but it's definitely not motivated by the Fear and Greed index.”"

**解读**: 做多要基于结构和仓位数据，不基于情绪指标段子化解读。

## 明确反对的行为

- 对交易所数据保持审计式怀疑，优先做交叉验证和重建。
  > "“Don't trust all the data you see; avoid exchanges fluffing their data.”"

## 信心词汇

- **高信心**: `ripe for a short squeeze`, `Q4 looks so solid`, `clear catalyst`, `solid setup`, `strong oomph behind this push higher`
- **低信心**: `likely`, `looks`, `fwiw`, `IMO v. likely`, `makes me wonder`

## 独创能力（LLM 涌现）

### ETP Absorption Elasticity（ETP 吸筹弹性模型）

通过跟踪现货 ETF/ETP 的净流入、AUM 里程碑和滚动窗口内“吸筹量 vs 现货收益”的关系来判断 BTC 方向；当持续净流入/净流出显著改变流通供给时触发。

> 2024-06-10：“30d ETF inflows and 30d BTC returns ... R^2 of 0.8368”；2024-10-31：“U.S. Spot BTC ETF exposure surpassed 1 million BTC under management.”

### CME Participant Position Decomposition（CME 持仓分层拆解）

把 CME OI 拆成主动市场参与者、杠杆 ETF、被动持有者等分层，再结合 basis 和 OI 变化，判断是谁在推动风险暴露，以及上涨/下跌是否健康。

> 2024-03-08、2024-05-01、2024-10-16、2024-10-17、2024-11-20 多次直接拆解 CME OI 由哪类参与者驱动。

### Adjusted Liquidation Estimation（修正后清算估算法）

不直接相信交易所上报的清算数据，而是结合 OI 变化、交易所 API 口径变更和全市场永续合约暴露重建，估算真实清算强度。

> 2024-08-29 说“Liquidation data from exchanges are bogus”；图片 2、3、4、5 全都围绕 liquidation 数据失真、API 变更、估算方法展开。

## 评估

- **量化 IC（30d）**: -0.039
- **跟单/学习价值**: 低(信号不显著)
- **核心优势**: derivatives体系 + 中长线(周级+)视角
- **核心弱点**: 画像基于 LLM 蒸馏，非实盘验证

## 备注

- 数据来源：crypto-kol-quant 项目（39,843 条推文 + 17,657 张图表，99 交易员蒸馏）
- IC 计算：trader_composite_ic.csv，30d forward return，832 天回测
- 画像为 LLM 自动提取，可能存在遗漏或误读——素材充分时建议手动校对升级
