# FOMC 日历 -- 美联储利率决议时间窗口，政策风险日历

## 基本信息

| 项目 | 内容 |
|------|------|
| 指标类别 | 事件 |
| 适用标的 | 全市场 |
| 信号周期 | 季度（每年 8 次会议） |
| 信号方向 | 利率决议风险窗口 |
| 来源 / 提出者 | CME FedWatch / 美联储官网 |

> 待展开。

## 备注

- crypto-kol-quant 对应因子：`cap_039_fomc_risk_off`（mock，event.py 文件缺失）
- 数据源：CME FedWatch Tool（利率概率）、美联储官网 FOMC Calendar
- FOMC 前 48h 通常波动率上升，FOMC 后 24h 方向明朗化
- 关键不是决议本身，而是**与市场预期的偏差**（鸽派超预期 vs 鹰派超预期）
- 2024 FOMC 日期可在 federalreserve.gov/monetarypolicy/fomccalendars.htm 查看
