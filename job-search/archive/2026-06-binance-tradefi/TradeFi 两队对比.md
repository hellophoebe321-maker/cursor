# TradeFi 两队对比：DG Goh vs Anson

> 整理自两份面试准备文档，截止 2026-07-01

---

## 一、一句话定位

| | DG Goh 团队 | Anson 团队 |
|---|---|---|
| **归属** | Futures 侧 | Earn 侧 |
| **核心命题** | 让用户**交易**美股/ETF | 让用户**持有并生息** TradFi 资产 |
| **产品形态** | 永续合约 + 现货美股 | 理财产品（基金/ETF 组合/策略产品） |
| **用户心智** | 交易、做多做空、杠杆 | 配置、生息、长持 |
| **汇报线** | Shunyet（最高负责人） | Earn 团队 |

---

## 二、产品线对比

| 产品 | DG Goh 团队 | Anson 团队 |
|------|-------------|------------|
| 美股交易 | ✅ TradeFi 永续合约（NVDA 等） | — |
| 美股现货 | ✅ Equity Trading（直连 Alpaca） | — |
| 美股期权 | ✅ Stock Options（开发中，Archie FE） | — |
| bStock 代币化证券 | ✅ 链上 BEP-20 token（Nikki 主导，DG Goh 侧） | — |
| FPSL 证券出借 | ✅ 已上线（User 25% / BN 30% / Alpaca 45%） | — |
| BTCY 比特币收益基金 | — | ✅ 接近上线（Covered Call 策略） |
| ETF 严选货架 | — | ✅ 规划中（JEPI/JEPQ/SCHD/SGOV） |
| Stock & ETF Basket | — | ✅ 规划中（主题篮子+再平衡） |
| Mutual Fund 代销 | — | ✅ 中期（待基金管道+Cat 4） |
| 策略基金超市 | — | ✅ 规划中（做市商合作） |
| 结构化产品（FCN/累购累沽） | — | 🔍 调研中 |

---

## 三、共用基础设施

两个团队**共用同一套后端**，这是理解两者关系的关键：

| 组件 | 说明 | 两队共用 |
|------|------|----------|
| Nest Trading Limited | ADGM/FSRA 持牌实体（Cat 3A + MA 授权），所有产品的法律主体 | ✅ |
| Alpaca Securities LLC | 美股/ETF 清算托管后端 | ✅（Anson 的 ETF 路径也走 Alpaca） |
| BTECH Holdings SPV | ADGM SPV，代币化证券发行壳 | ✅（bStock + Anson ETF 封装） |
| Binance Earn 平台 | 前端资金漏斗 | Anson 侧 |
| Binance Futures 平台 | 合约交易引擎 | DG Goh 侧 |

**Alpaca 的关键限制**：支持 ETF/股票，**不支持 Mutual Fund** → Anson 的 MF 路径需另接 Allfunds/Calastone/NSCC。

---

## 四、牌照结构对比

| 维度 | DG Goh 团队 | Anson 团队 |
|------|-------------|------------|
| 法律主体 | Nest Trading Limited（Cat 3A） | Nest Trading Limited（Cat 3A + MA 授权） |
| 产品定性 | 证券经纪（Introducing Broker） | MA 定性（代客全权委托管理）/ AMC-SPV 证券化 |
| 避开的牌照 | — | CIS（集体投资计划）牌照 |
| 监管难点 | 盘前/盘后合规、周末风控 | BTCY 措辞改造（Subscribe→Deposit，避免被认定为基金） |
| 中长期目标 | — | Cat 3C（自持 CIS，真·基金管理） |

---

## 五、商业模式对比

| 维度 | DG Goh 团队 | Anson 团队 |
|------|-------------|------------|
| 主要收入 | 交易手续费 + Spread + FPSL 分成（30%） | 尾随佣金（AUM 0.1–2%/年）+ 投顾费（~0.25%）+ 管理费 |
| 收入逻辑 | 交易量驱动（用户越活跃越好） | AUM 驱动（用户越长持越好） |
| FPSL 分成 | User 25% / Binance 30% / Alpaca 45% | — |
| 竞争壁垒 | 24/7 交易 + 加密货币支付 + 碎股 | 低门槛零售 + 稳定币入金 + 品类丰富 |

---

## 六、用户画像对比

| 维度 | DG Goh 团队目标用户 | Anson 团队目标用户 |
|------|---------------------|-------------------|
| 核心诉求 | 交易美股、做多做空、杠杆 | 配置 TradFi 资产、稳定生息 |
| 加密经验 | 有合约交易经验 | 加密原生用户，偏 Earn/理财 |
| 资金规模 | 不限（碎股低门槛） | BTCY 试点合格投资者；ETF 严选 $5 起 |
| 操作频率 | 高频（交易） | 低频（持有+定期再平衡） |
| TradFi 对标 | 传统券商（Robinhood、Futu） | Bybit RWA Earn（但更低门槛）、Betterment |

---

## 七、当前工作重心

| | DG Goh 团队 | Anson 团队 |
|---|---|---|
| **最近上线** | FPSL（2026-06-04）、TradeFi Bots、Token Info | — |
| **当前冲刺** | 期权 FE 适配（7月）、bStock 借贷质押、交易页大改版 | BTCY 试点上线（100 BTC 上限） |
| **中期规划** | 独立 TradFi 市场页、Copy Trading × Smart Money | ETF 严选货架、Stock & ETF Basket |
| **长期规划** | 桌面端/移动端全面改版 | Mutual Fund 代销、策略基金超市 |

---

## 八、竞品对比

| | DG Goh 团队 | Anson 团队 |
|---|---|---|
| **主要竞品** | Robinhood、Futu（富途）、Interactive Brokers | Bybit RWA Earn、Betterment、富途大象财富 |
| **差异化** | 24/7 + 加密支付 + 链上代币化（bStock） | 低门槛零售（vs Bybit $10k 起）、BNB Chain 原生、品类更丰富 |
| **Bybit 对比** | Bybit 没有真实美股交易（只有合约） | Bybit RWA Earn 主打机构（$10k USDC 起），Binance 切零售空白 |

---

## 九、面试策略差异

### 去 DG Goh 面试要展示的
- 理解合约产品（永续合约、盘前盘后、碎股规则）
- 理解 bStock 链上代币化的技术和合规逻辑
- 对 FPSL 有了解（传统券商标准功能，Binance 在做合规落地）
- 能聊期权产品（下一个大方向）

### 去 Anson 面试要展示的
- 理解 TradFi 产品的监管框架（MA vs CIS，牌照路径）
- 能用基金代销 / FOF / ETF 投顾三个框架定位任何产品
- 对 Bybit RWA Earn 有竞品分析（DigiFT 外包代币化，Binance 差异化在哪）
- 理解 Covered Call 策略（BTCY 的核心机制，能向用户解释）

### 两边都要展示的
- 理解 Nest Trading + Alpaca 的引介经纪商模型
- 理解 bStock / TradeFi / Earn 三条线的关系和分工
- 对 Binance 平台基础设施（Earn、Spot、Futures）有整体认知

---

## 十、一张图总结

```
Binance TradeFi 生态
│
├── 交易侧（DG Goh / Shunyet）
│   ├── TradeFi 永续合约（Futures，NVDA 等）
│   ├── Equity Trading 现货美股（直连 Alpaca）
│   ├── bStock 代币化证券（BEP-20，Spot）
│   ├── FPSL 证券出借（User 25% / BN 30% / Alpaca 45%）
│   └── Stock Options（开发中）
│
└── 理财侧（Anson / Earn 团队）
    ├── BTCY 比特币收益基金（Covered Call，接近上线）
    ├── ETF 严选货架（JEPI/JEPQ 等，规划中）
    ├── Stock & ETF Basket（主题篮子，规划中）
    ├── Mutual Fund 代销（中期，待基金管道）
    └── 策略基金超市（做市商合作，规划中）
         │
         └── 共用底座：Nest Trading（ADGM）+ Alpaca + BTECH SPV
```
