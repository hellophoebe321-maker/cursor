---
id: incomesharks
name: "@IncomeSharks"
market: [altcoin-cex, btc, us-stock]
role: [trader]
timeframe: [swing]
lang: en
follow_value: 2
learn_value: 2
risk: moderate
depth: lite
---

# @IncomeSharks — 混合 · 波段(天级) · 偏多

## 基本信息

| 项目 | 内容 |
|------|------|
| 识别ID | [@IncomeSharks](https://x.com/IncomeSharks) |
| 活跃市场 | Crypto（BTC, ETH, ETHBTC, SOL, SPX）|
| 流派 | 混合 + 纯技术分析/市场结构/contrarian |
| 时间框架 | 波段(天级) |
| 默认偏向 | 偏多 |
| 数据来源 | crypto-kol-quant LLM 蒸馏（推文 + 图表截图）|
| 量化信任度 | 反向指标（IC -0.113，反着做） |

## 核心特征

他不是纯图形派，也不是纯宏观派，而是把结构、趋势、情绪和日历窗口揉成一个非常实战化的 swing 框架。与很多 TA 交易员不同，他极度重视 OBV 这类成交量先行信号，并且习惯用“假跌破后收回支撑”来定义更优质的多头重置。另一个鲜明特点是分批卖出而不是死拿到单一终点，这让他的 profile 更像一个会管理仓位的趋势投机者，而不是只画目标位的内容型分析师。

## 交易风格

| 维度 | 判断 |
|------|------|
| 时间框架 | 波段(天级) |
| 进场逻辑 | 混合 + 纯技术分析/市场结构/contrarian |
| 风险偏好 | 稳健 |
| 默认偏向 | 偏多 |
| 常交易标的 | BTC, ETH, ETHBTC, SOL, SPX, DXY |

## 能力标签

- **主要能力**: regime_classifier（Regime Trending Up）, structural_bias（Liquidity Grab Sweep）, regime_classifier（Regime Ranging）, pattern_setup（Fake Breakout Trap）
- **辅助能力**: pattern_setup（Bull Flag）, pattern_setup（Sfp Swing Failure）, indicator_rule（Btc Dominance Shift）

## 方法论框架（LLM 蒸馏）

| 能力 | 权重 | 证据 |
|------|------|------|
| cap_044_regime_trending_up | 0.90 | 整体表达长期偏多且偏好顺大趋势做回踩/续涨。例：2025-07-31 说“Buyers still aggressively in control”；图 7 把 ETH 从底部买点、支撑守住、支撑收回、阻力突破一路串成上升趋势交易框架。… |
| cap_052_liquidity_grab_sweep | 0.84 | 图 3、图 7 多次明确写“Fakeout, support reclaimed”，本质是跌破关键位后迅速收回，先扫流动性再恢复趋势；这类‘先骗线、再收回’是他非常常见的结构语言。… |
| cap_046_regime_ranging | 0.78 | 他反复把行情理解成区间/箱体折磨。2025-12-31 直接命名“Box of despair / Box of Hell”；图 5 把 BTC 描述为“Tight and compressed channel”，先识别整理区再等待方向选择… |
| cap_057_fake_breakout_trap | 0.76 | 图 8 中 BTC 价格冲到趋势线附近新高，但下方 OBV 走低，强调冲高并不健康；2026-03-31 也写到“Get the dip buyers excited with a bounce... Then continue the d… |
| cap_003_bull_flag | 0.74 | 图 1 红框圈出 ETH 在强势上涨后的短暂横向回落整理，随后继续拉升；图 5 也是强突破后进入紧凑通道，配合上升趋势线，典型延续思维而不是猜顶。… |
| cap_012_sfp_swing_failure | 0.66 | 图 3 与图 8 都体现了前高/前低附近刺破后回落或收回的 swing failure 视角；2025-10-31 还直说“obvious bear div is pretty bearish”，说明他会在前高附近寻找失败信号而非盲追突破。… |
| cap_065_btc_dominance_shift | 0.63 | 2025-08-31 连续看多 ETH 与 ETHBTC：一边说“$ETH - OBV still giving me no reason to sell”，一边说“$ETHBTC - Still in a nice uptrend”；这反… |
| cap_021_bollinger_squeeze_breakout | 0.58 | 虽然图中未直接放布林带，但他大量交易‘压缩-扩张’。图 5 明确写“Tight and compressed channel”，随后预期向上释放；其语言和 setup 非常接近波动压缩后的突破框架。… |

## 核心交易哲学

> "Where you exit a coin is more impressive than where your entry was."

**解读**: 交易能力不只看抄底，更看能否在情绪高点和目标区有效兑现利润。

> "If you wanted to buy stocks yesterday but not today you are doing it backwards. Looks like nothing more than re-testing a breakout."

**解读**: 不追涨杀跌；更偏好突破后的回测确认，而不是情绪驱动地在拉升时才想买。

> "You will be wrong many times with trading but there's a difference between being wrong with a good setup and being wrong taking a terrible trade that you emotionally went too big on..."

**解读**: 允许 setup 失效，但不允许情绪化重仓的烂交易；先保证过程质量，再谈结果。

## 明确反对的行为

- 强趋势里不要机械地把超买当顶部，要结合结构与动量环境。
  > "RSI can stay overbought a lot longer than people think."

## 信心词汇

- **高信心**: `still giving me no reason to sell`, `buyers still aggressively in control`, `textbook TA setup`, `nothing alarming, pretty expected`, `support reclaimed`
- **低信心**: `probably`, `looks like`, `will be interesting`, `possibly`, `worst case`

## 独创能力（LLM 涌现）

### OBV Lead-Lag Confirmation（OBV 领先确认）

把 OBV 当作领先指标使用：OBV 先突破或先走强，则预期价格随后跟进；若 OBV 走弱或背离，则不追多或分批减仓。

> 2025-07-31：“Ethereum OBV has broken local resistance already. As a leading indicator this often means that price will follow”；2025-08-31：“$ETH - OBV s

### Incremental Strength Selling（上涨分批止盈）

不是一次性清仓，而是在目标位、突破后拉升段、情绪过热区按固定比例分批止盈。

> 2025-09-30：“$ETH - Selling another 10% to make sure we see $5k in Pumptober.”；图 3、图 7 都在关键目标/突破后标注“Selling 10%”。

### Breakdown Reclaim Continuation（跌破后收回支撑延续）

关键支撑被跌破后快速收回，视为更强的多头重置，因为先清洗了弱手再恢复原趋势。

> 图 3、图 7 多次直接标注“Fakeout, support reclaimed”“Support reclaimed”；2025-07-31 对股票也说“Looks like nothing more than re-testing a breakout.”

## 评估

- **量化 IC（30d）**: -0.113
- **跟单/学习价值**: 中(反向指标价值)
- **核心优势**: 混合体系 + 波段(天级)视角
- **核心弱点**: 画像基于 LLM 蒸馏，非实盘验证

## 备注

- 数据来源：crypto-kol-quant 项目（39,843 条推文 + 17,657 张图表，99 交易员蒸馏）
- IC 计算：trader_composite_ic.csv，30d forward return，832 天回测
- 画像为 LLM 自动提取，可能存在遗漏或误读——素材充分时建议手动校对升级
