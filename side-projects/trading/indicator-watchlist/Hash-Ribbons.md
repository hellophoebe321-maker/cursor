# Hash Ribbons -- 矿工算力均线交叉，投降与复苏信号

## 基本信息

| 项目 | 内容 |
|------|------|
| 指标类别 | Mining |
| 适用标的 | BTC |
| 信号周期 | 日 |
| 信号方向 | 矿工投降 / 复苏信号 |
| 来源 / 提出者 | Charles Edwards (Capriole Investments, 2019) |

> 待展开。已有策略引用：[Hash 动量策略](../strategy-lib/strategies/Hash动量策略.md)

## 备注

- 数据源：Glassnode（Hash Rate 30d/60d MA）、LookIntoBitcoin
- 30d MA < 60d MA = 矿工投降（算力下降，弱势矿工关机）= 历史上买入信号
- 30d MA 上穿 60d MA = 投降结束、复苏开始 = 经典底部确认
- 2020-03 COVID、2022-12 FTX 底部均触发 Hash Ribbons 买入信号
- 与 [MVRV Z-Score](MVRV-Z-Score.md) 组合：MVRV < 0 + Hash Ribbons 投降 = 双底确认
