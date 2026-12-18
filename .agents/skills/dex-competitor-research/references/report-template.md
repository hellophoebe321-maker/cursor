# DEX Competitor Research Report Template

Use this structure when delivering a DEX competitive analysis. Omit sections that do not apply to the target DEX category (e.g., omit Open Interest / Funding Rate for pure Spot AMMs).

---

# [Competitor Name(s)] 竞品调研报告

> **调研范围**：[Spot AMM / Perp DEX / Aggregator]  
> **数据基准日**：YYYY-MM-DD  
> **主要数据源**：DefiLlama / Dune / 官方文档 / 实测产品前端

## 1. 一句话总结 (TL;DR)
- **核心定位**：...
- **最大优势**：...
- **核心短板**：...
- **对我方最值得借鉴的 1-3 点**：...

---

## 2. 基本面数据对比 (Fundamental Metrics)

| 维度 | 指标 | 竞品 A | 竞品 B | 数据口径 / 来源 |
| :--- | :--- | :--- | :--- | :--- |
| **规模** | TVL | | | DefiLlama |
| | 支持链数 / 交易对数 | | | 官网 |
| **交易活跃度** | 24h / 30d 交易量 | | | DefiLlama |
| | Open Interest (Perp) | | | DefiLlama |
| | 资金效率 (30d Vol / TVL) | | | 计算值 |
| **商业化** | 30d Fees / Protocol Revenue | | | DefiLlama / Token Terminal |
| | Maker / Taker 费率 | | | 官方文档 |
| | 收入分配 (LP / 国库 / 回购) | | | 官方文档 |
| **用户** | DAU / MAU (活跃交易地址) | | | Dune / 公开数据 |
| **代币与激励** | Token / FDV | | | CoinGecko |
| | 当前激励 (积分 / 返佣 / 挖矿) | | | 官网 |

---

## 3. 功能细节拆解 (Feature Deep-Dive)

### 3.1 交易与执行体验
| 功能模块 | 竞品 A | 竞品 B | 体验点评 / 差异点 |
| :--- | :--- | :--- | :--- |
| 撮合 / 定价机制 | | | |
| 订单类型 (Market/Limit/TP-SL/TWAP/DCA) | | | |
| 滑点 & MEV 保护 | | | |
| 一键交易 / Gas 抽象 / 签名体验 | | | |
| 跨链 / 路由聚合 | | | |

### 3.2 流动性、保证金与风控
| 功能模块 | 竞品 A | 竞品 B | 体验点评 / 差异点 |
| :--- | :--- | :--- | :--- |
| 流动性模型 / Vault 机制 (LP/HLP/GLP) | | | |
| 保证金模式 (全仓/逐仓/多币种) | | | |
| 最大杠杆 & 资金费率机制 (Perp) | | | |
| 预言机 & 清算 / ADL 机制 | | | |
| 审计与历史安全记录 | | | |

### 3.3 增长、分发与生态细节
| 功能模块 | 竞品 A | 竞品 B | 体验点评 / 差异点 |
| :--- | :--- | :--- | :--- |
| 入金体验 (钱包/社交登录/法币/内置桥) | | | |
| 多端覆盖 (Web/Mobile/TG Bot/API) | | | |
| 返佣 / Referral / VIP 体系 | | | |
| 积分 / 排行榜 / 交易赛 | | | |

---

## 4. 重点功能与交互亮点（可选）
针对本次调研最关注的 1-2 个核心功能，拆解其用户路径、界面信息层级与设计取舍。

---

## 5. 总结与产品建议 (Actionable Insights)
1. **必做项（Parity）**：竞品已验证的标配能力，我方需补齐。
2. **差异化机会（Differentiation）**：竞品体验薄弱或存在取舍的环节，我方可切入。
3. **避坑点（Risks / Trade-offs）**：竞品踩过的坑或高成本低回报的设计。
