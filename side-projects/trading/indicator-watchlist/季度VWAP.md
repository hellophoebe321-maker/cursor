# 季度 VWAP (Quarterly VWAP) -- 季度成交量加权均价，中期价格锚点

## 基本信息

| 项目 | 内容 |
|------|------|
| 指标类别 | 周期 |
| 适用标的 | BTC / 主流币 |
| 信号周期 | 季度 |
| 信号方向 | 价格锚点 |
| 来源 / 提出者 | 传统交易概念；crypto-kol-quant LLM 涌现 |

> 待展开。已有策略引用：[OHLC 锚定框架策略](../strategy-lib/strategies/OHLC锚定框架策略.md)

## 备注

- crypto-kol-quant 中由 emerged.py 实现（非 mock，有真实计算逻辑）
- 数据源：TradingView 自带 VWAP 指标（可按季度锚定）
- 价格在季度 VWAP 上方 = 当季买方主导；下方 = 卖方主导
- 与 [OHLC 锚定框架策略](../strategy-lib/strategies/OHLC锚定框架策略.md) 中的周开盘价锚点逻辑类似，但时间框架更长
