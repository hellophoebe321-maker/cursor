# Indicator Watchlist -- 观测指标库

观测指标库。记录"看什么"，与 [strategy-lib](../strategy-lib/)（记录"怎么交易"）和 [trader-profiler](../trader-profiler/)（记录"谁在交易"）互补。

这里收录的是不构成完整交易策略的观察指标——宏观温度计、链上周期标尺、衍生品情绪计、事件日历。

## 指标索引

| 指标 | 类别 | 信号方向 | 周期 | 数据源 | 相关策略 | 状态 |
|------|------|---------|------|--------|---------|------|
| [MVRV Z-Score](MVRV-Z-Score.md) | 链上 | 周期顶底定位 | 日 | Glassnode | [四年周期](../strategy-lib/strategies/四年周期策略.md) | ✓ 已展开 |
| [NVT 信号](NVT信号.md) | 链上 | 估值过热/低估 | 日 | Glassnode | -- | 待展开 |
| [交易所资金流](交易所资金流.md) | 链上 | 筹码分布 | 日 | CryptoQuant | -- | 待展开 |
| [长期持有者供应](长期持有者供应.md) | 链上 | 持仓信念 | 周 | Glassnode | [四年周期](../strategy-lib/strategies/四年周期策略.md) | 待展开 |
| [稳定币供应量](稳定币供应量.md) | 链上 | 加密流动性 | 周 | DefiLlama | -- | ✓ 已展开 |
| [资金费率](资金费率.md) | 衍生品 | 多空情绪 | 实时 | CoinGlass | [OI异动监控](../strategy-lib/strategies/OI异动监控策略.md) | ✓ 已展开 |
| [持仓量变动](持仓量变动.md) | 衍生品 | 仓位堆积 | 日内 | CoinGlass | [OI异动监控](../strategy-lib/strategies/OI异动监控策略.md) | 待展开 |
| [清算热力图](清算热力图.md) | 衍生品 | 磁石价位 | 实时 | CoinGlass | [OI背离崩盘](../strategy-lib/strategies/OI背离崩盘模型.md) | 待展开 |
| [基差](基差.md) | 衍生品 | 期现溢价/情绪 | 日 | CoinGlass | -- | 待展开 |
| [期权偏度](期权偏度.md) | 衍生品 | 尾部风险定价 | 日 | Deribit | -- | 待展开 |
| [资金费率背离](资金费率背离.md) | 衍生品 | 价格/情绪背离 | 日内 | CoinGlass | [OI背离崩盘](../strategy-lib/strategies/OI背离崩盘模型.md) | 待展开 |
| [全球 M2](全球M2.md) | 宏观 | 流动性周期 | 月 | FRED | [四年周期](../strategy-lib/strategies/四年周期策略.md) | ✓ 已展开 |
| [高收益信用利差](高收益信用利差.md) | 宏观 | 风险偏好 | 日 | FRED | -- | 待展开 |
| [ISM PMI](ISM-PMI.md) | 宏观 | 制造业周期 | 月 | ISM | -- | 待展开 |
| [FOMC 日历](FOMC日历.md) | 事件 | 利率决议风险窗口 | 季度 | CME FedWatch | -- | 待展开 |
| [ETF 资金流](ETF资金流.md) | 事件 | 机构需求 | 日 | SoSoValue | -- | ✓ 已展开 |
| [BTC 市占率](BTC市占率.md) | 结构 | 山寨轮动信号 | 日 | TradingView | -- | 待展开 |
| [季度 VWAP](季度VWAP.md) | 周期 | 价格锚点 | 季度 | TradingView | [OHLC锚定](../strategy-lib/strategies/OHLC锚定框架策略.md) | 待展开 |
| [Hash Ribbons](Hash-Ribbons.md) | Mining | 矿工投降信号 | 日 | Glassnode | [Hash动量](../strategy-lib/strategies/Hash动量策略.md) | 待展开 |
| <!-- 新增时追加 --> | | | | | | |

## 类别速查

- **链上 (On-chain)**: 筹码结构、周期定位、持仓信念、加密流动性
- **衍生品 (Derivatives)**: 实时多空情绪、资金费率、清算压力、期现价差
- **宏观 (Macro)**: 全球流动性、信用风险偏好、制造业周期
- **事件 (Event)**: 政策窗口、机构资金流
- **结构 (Structural)**: 市场内部轮动
- **周期 (Cycle)**: 中期价格锚点
- **Mining**: 矿工行为与成本压力

## 用法

1. 复制 `_template.md` 建新指标
2. 填写读法、阈值、信号历史、数据源
3. 在 strategy-lib 相关策略的"关联"中添加反向链接
4. 在 trader-profiler 相关画像的"能力标签"下标注指标名称
