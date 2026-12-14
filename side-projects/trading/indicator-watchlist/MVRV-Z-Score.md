# MVRV Z-Score -- BTC 现价相对链上均价的标准差距离，周期顶底最精确的单一指标

## 基本信息

| 项目 | 内容 |
|------|------|
| 指标类别 | 链上 |
| 适用标的 | BTC |
| 信号周期 | 日 |
| 信号方向 | 周期顶底定位 |
| 来源 / 提出者 | David Puell & Murad Mahmudov (2018)；Glassnode 标准化 |

## 指标原理

MVRV = Market Value / Realized Value。Market Value 是 BTC 当前市值（价格 x 流通量），Realized Value 是每枚 BTC 按其最后一次链上移动时的价格加总——可理解为"全网平均持仓成本"。

MVRV > 1 表示全网平均盈利，< 1 表示全网平均亏损。Z-Score 对历史均值做标准差标准化，消除了 BTC 长期上涨趋势带来的基线偏移，使不同周期的极值具有可比性。

**失真条件**：
- 大量 BTC 进入 ETF 托管/机构冷钱包后长期不动，导致 Realized Value 被低估（这些币的"成本基础"冻结在买入价，不反映托管机构的真实浮盈浮亏判断）
- 链上隐私技术（CoinJoin、跨链桥）可能制造虚假的"移动"事件，扰动 Realized Value

## 读法与阈值

| 状态 | 阈值/条件 | 信号含义 |
|------|----------|---------|
| 历史周期顶部 | Z > 7 | 全网极度浮盈，获利了结概率极高。2013/2017/2021 均在此区域见顶 |
| 牛市中段 | Z 2-7 | 全网盈利但未极端，趋势可持续 |
| 中性/积累 | Z 0-2 | 盈亏参半，观望或定投区间 |
| 买入区域 | Z < 0 | 全网平均亏损，历史上最优的长期买入窗口 |

方向比绝对值更重要：Z-Score 从 8 下穿 7 比 Z = 5 上穿 6 更有信号价值。

## 数据源与获取方式

| 平台 | 链接/路径 | 刷新频率 | 免费/付费 |
|------|---------|---------|---------|
| Glassnode | studio.glassnode.com → MVRV Z-Score | 日更 | 免费（延迟）/ 付费（实时） |
| LookIntoBitcoin | lookintobitcoin.com/charts/mvrv-zscore | 日更 | 免费 |
| CryptoQuant | cryptoquant.com → Market Indicators | 日更 | 免费基础版 |
| TradingView | 搜索 "MVRV" 社区指标 | 日更 | 免费 |

## 历史信号时刻

| 日期 | 指标值 | 市场结果 | 备注 |
|------|--------|---------|------|
| 2013-11 | Z ~ 9.5 | BTC $1,100 周期顶，随后跌至 $200 | 第一轮泡沫顶 |
| 2017-12 | Z ~ 9.4 | BTC $19,800 周期顶，随后跌至 $3,200 | ICO 泡沫顶 |
| 2018-12 | Z ~ -0.3 | BTC $3,200 周期底 | 2019 年反弹至 $14K |
| 2020-03 | Z ~ 0.1 | BTC $3,800 COVID 底 | 12 个月内涨 18x |
| 2021-04 | Z ~ 7.5 | BTC $64K 局部顶 | 5 月暴跌 50% |
| 2021-11 | Z ~ 7.0 | BTC $69K 周期顶 | 随后跌至 $16K |
| 2022-11 | Z ~ -0.1 | BTC $16K 周期底 | FTX 崩盘底部 |
| 2024-03 | Z ~ 3.0 | BTC $73K 创新高 | 减半前 ETF 驱动 |

## 与其他指标的配合

- **强化信号（同向）**: [稳定币供应量](稳定币供应量.md) 同步增长 + MVRV Z 上穿 0 = 牛市启动的高置信度信号
- **过滤噪音（反向确认）**: [资金费率](资金费率.md) 极端正值 + MVRV Z > 7 = 顶部信号叠加确认
- **常见组合**: MVRV Z-Score + NUPL（Net Unrealized Profit/Loss）+ Puell Multiple 三合一周期定位，David Puell 的 "1 sigma / 3 sigma" 框架

## 关联

- **相关策略**: [四年周期策略](../strategy-lib/strategies/四年周期策略.md)（变体表中已提到 MVRV+NUPL 确认）
- **使用此指标的交易员**: [David Puell](../trader-profiler/profiles/david-puell.md)（MVRV 指标共同提出者）、[Yadox](../trader-profiler/profiles/yadox.md)（MVRV 作为底部验证）、[kol-ki_young_ju](../trader-profiler/profiles/kol-ki_young_ju.md)（CryptoQuant CEO，链上指标核心用户）、[kol-therationalroot](../trader-profiler/profiles/kol-therationalroot.md)
- **延伸阅读**: David Puell 原始论文 "Bitcoin MVRV Ratio" (Medium, 2018)

## 备注

- crypto-kol-quant 中对应因子：`cap_068_mvrv_zscore_cycle`（当前 mock，等 Glassnode API 接入）
- MVRV 的"Realized Value"计算依赖 UTXO 模型，对 ETH 等账户模型链的适用性较弱
- 2024 年后 ETF 持仓占比上升，可能需要调整 Z-Score 的历史阈值——当前 7 的顶部阈值可能偏高
