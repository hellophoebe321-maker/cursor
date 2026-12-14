# Toni-xie/Trading-skills 仓库分析

> 来源: [Toni-xie/Trading-skills](https://github.com/Toni-xie/Trading-skills/tree/main)
> 分析日期: 2026-04-19

## 仓库概况

| 项目 | 内容 |
|------|------|
| 作者 | Toni-xie |
| Stars / Forks | 25 / 5 |
| 文件数 | 约 6 个核心文件 |
| 技术栈 | Python + Binance API + openpyxl/pandas |
| 定位 | Binance 山寨币筛选工具集 |

## 仓库结构

```
Trading-skills/
├── Future_Alpha_analysis.py          # Alpha × 合约交集筛选
├── binance-token-analysis.skill      # 打包好的 Claude Code Skill（5.63KB）
└── Spot_future_analyze/
    ├── Spot_future_analyze.py         # 现货+合约双上线全指标聚合
    ├── extract_24h_change.py          # 山寨赛道龙头 24h/7d 涨跌+OI 分析
    └── data/                          # 输出目录
```

## 三个脚本逐一分析

### 1. Future_Alpha_analysis.py — Alpha × 合约交集筛选

**做什么：** 拉 Binance Alpha token 列表和合约列表，取交集，按市值升序排列。

**数据源：**
- Alpha 列表: `binance.com/bapi/defi/v1/public/wallet-direct/buw/wallet/cex/alpha/all/token/list`
- 合约列表: `fapi/v1/exchangeInfo`

**输出：** `data/analysis_result_*.csv` — 每行一个交集 token，含 Rank/Symbol/Price/24h%/Volume/MarketCap/Chain/ContractAddress

**策略逻辑：** Alpha 有币安筛选背书 + 合约有杠杆放大 + 小市值高弹性 = 被忽略的交集子集。按市值从小到大排，最小的弹性最大。

**代码质量：** 中规中矩。有 retry 机制、大数格式化、异常处理。无并发优化。

**已收录到策略库：** [Alpha合约交集筛选策略](Alpha合约交集筛选策略.md)

---

### 2. Spot_future_analyze.py — 现货+合约双上线全指标聚合

**做什么：** 拉 Binance 全量现货 USDT 对 + 全量 U 本位永续合约，取交集，聚合 8 类指标导出 CSV。

**聚合的 8 类数据（60+ 字段）：**

| 数据源 | 接口 | 关键字段 |
|--------|------|---------|
| 现货 exchangeInfo | `/api/v3/exchangeInfo` | 状态、精度 |
| 合约 exchangeInfo | `/fapi/v1/exchangeInfo` | 状态、合约类型、精度 |
| 现货 24hr ticker | `/api/v3/ticker/24hr` | 价格变化%、加权均价、成交量、成交额 |
| 现货 bookTicker | `/api/v3/ticker/bookTicker` | 买一/卖一价量 |
| 合约 24hr ticker | `/fapi/v1/ticker/24hr` | 合约价格变化%、成交量 |
| 合约 bookTicker | `/fapi/v1/ticker/bookTicker` | 合约买一/卖一 |
| 合约 premiumIndex | `/fapi/v1/premiumIndex` | **标记价格、指数价格、资金费率、利率** |
| 合约 openInterest | `/fapi/v1/openInterest` | **持仓量**（逐个请求，5线程并发） |

**输出：** `data/dual_listed_spot_futures_metrics.csv` — 中文列名，60+ 字段。

**代码质量：** 比脚本1好。有 ThreadPoolExecutor 并发拉 OI、rate-limit 处理、进度显示、中文列名翻译。

**亮点：** premiumIndex 接口拿到了 markPrice / indexPrice / lastFundingRate / interestRate — 这些是 A9-monitor IDEAS #5（山寨轧空信号）需要但还没接入的字段。

---

### 3. extract_24h_change.py — 山寨赛道龙头分析

**做什么：** 从 Excel 读入一批 symbol，拉每个币的 24h/7d 价格变化 + OI 变化，输出格式化 Excel。

**输出字段：**
- 当前价格、24h 涨跌%、7d 涨跌%、24h 成交额
- 当前 OI、OI 24h%、OI 7d%
- 现货/合约是否上线
- 条件格式：涨绿跌红

**代码质量：** 最完整。openpyxl 格式化（冻结首行、条件着色、百分比格式、列宽自适应）。有 7d K线回算、OI 历史百分位。

---

### 4. binance-token-analysis.skill — Claude Code Skill 包

Alpha 交集筛选的打包版。解压到 `~/.claude/skills/` 即可在 Claude Code 中调用。

---

## 与 A9-monitor 的关系

### 已有重叠
- **Alpha 合约交集**：A9 策略库已收录，逻辑一致
- **OI 监控**：A9 `strategies/oi-accumulation/` 做的是 6h 静默建仓检测，比 Toni 的简单 OI 变化更高级

### 可借鉴的增量

| Toni 仓库的能力 | A9 现状 | 进化方向 |
|----------------|---------|---------|
| `premiumIndex` 数据（markPrice/indexPrice/basis/fundingRate） | IDEAS #5 需要但未接入 | **直接接入**——轧空信号三个条件中两个（负费率、负基差）依赖这个接口 |
| 全量双上线交集 + 60 字段聚合 | 各模块各拉各的数据，没有统一视图 | **统一数据层**——shared/ 加一个 `market_snapshot.py`，一次拉全量，各模块消费 |
| 并发拉 OI（ThreadPoolExecutor 5 线程） | oi-accumulation 是串行轮询 | **并发优化**——300+ 币串行太慢，上并发 |
| Excel 格式化输出 | 只有 TG 文本推送 | 短期不需要——TG 是对的输出渠道 |

### A9 进化路线图（结合 Toni 仓库 + IDEAS）

```
Phase 1: 数据层升级（借鉴 Spot_future_analyze.py）
  ├─ shared/market_snapshot.py: 一次请求拿 exchangeInfo + 24hr + premiumIndex + OI
  ├─ 加 markPrice / indexPrice / basis / fundingRate 字段
  └─ OI 拉取改并发（ThreadPoolExecutor）

Phase 2: 轧空信号上线（IDEAS #5，数据依赖 Phase 1）
  ├─ alerts/squeeze/ 或 strategies/squeeze/
  ├─ 触发条件: 负费率 + OI 激增 + 负基差 同时满足
  └─ 推送到独立 TG 群

Phase 3: 跨源共振（IDEAS #2，架构依赖 Phase 1）
  ├─ shared/signal_bus.py: 各模块写信号记录
  ├─ aggregator: 5min 聚合，≥2 源命中 → 高优推送
  └─ 轧空信号天然是多源共振的一种

Phase 4: Alpha 交集定时刷新（可选）
  ├─ 每天定时跑 Alpha × 合约交集
  └─ 新增/移除时推 TG（"XXX 新进交集，市值 $5M"）
```

## 总结

Toni 的仓库是一个**数据聚合工具集**，不是交易策略系统。核心价值不在策略逻辑（取交集很简单），而在于：

1. **接口梳理得很全**——8 类 Binance API 端点和字段映射，省得自己查文档
2. **premiumIndex 数据**——A9 轧空信号的直接数据源，拿来就能用
3. **并发模式**——OI 批量拉取的 ThreadPoolExecutor 模式可以直接搬
4. **Skill 打包**——说明 Claude Code Trading Skill 生态在形成，Toni 是早期参与者

对 A9 最直接的价值：**Phase 1 数据层升级**可以直接参考 `Spot_future_analyze.py` 的接口调用和字段映射。
