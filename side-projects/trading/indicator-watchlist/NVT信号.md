# NVT 信号 (Network Value to Transactions) -- 链上交易量相对市值的估值指标

## 基本信息

| 项目 | 内容 |
|------|------|
| 指标类别 | 链上 |
| 适用标的 | BTC |
| 信号周期 | 日 |
| 信号方向 | 估值过热/低估 |
| 来源 / 提出者 | Willy Woo (2017)；Dmitry Kalichkin 改进为 NVT Signal |

> 待展开。

## 备注

- crypto-kol-quant 对应因子：`cap_067_nvt_extreme`（mock）
- 数据源：Glassnode（NVT Ratio / NVT Signal）、CryptoQuant
- 类比传统金融的 PE 比率：NVT 高 = 市值相对链上活跃度"贵"
- 与 [MVRV Z-Score](MVRV-Z-Score.md) 组合可从"成本基础"和"使用量"两个角度交叉验证估值
