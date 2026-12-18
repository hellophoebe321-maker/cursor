# TradeFi（DG Goh 团队）面试准备清单

> 配合「TradeFi 面试答案参考.md」使用，截止 2026-07-02
> 用法：逐条自测，不能流利讲的划出来重点攻

---

## 一、产品知识（必须能流利讲）

- [ ] **三条线的关系与分工**：bStock / Equity Trading / TradeFi Perpetual 各自是什么，谁负责，用户持有什么
- [ ] **bStock 完整机制**：链上 BEP-20、Symbol 格式 NVDAB、公司行为 multiplier 机制、借贷质押（当前重心）
- [ ] **Equity Trading 交易规则**：四个时段（ET）、碎股规则（fractionable/fractionableEh）、T+1 结算、卖出所得 unsettled 逻辑
- [ ] **Equity Trading 支付链路**：五种支付资产、AutoFX 自动换汇、资金归集（Funding 账户 + Spot 账户）
- [ ] **FPSL 完整机制**：本质、分成比例（User 25% / BN 30% / Alpaca 45%）、资格门槛、合规隔离、自动召回场景、税务提示
- [ ] **TradeFi Perpetual 与普通合约的区别**：盘前盘后状态、周末 RO 风控、专项协议签署、Mark Price 差异
- [ ] **Symbol 三种格式**：TradeFi Perpetual（NVDA）/ Equity（EQ_NVDA）/ bStock（NVDAB），FE 如何做映射
- [ ] **Futures Bots 支持 TradeFi**：四种 Bot（Grid/DCA/Snowball/Arbitrage）均支持 TradeFi symbol，意义是什么
- [ ] **近期重点功能**：Stock Options（7月 FE 适配）、Trading Time Widget、Position Voucher TradeFi 扩展

---

## 二、竞品（要能主动讲）

- [ ] **Robinhood vs Binance TradeFi**：支付方式、交易时段、开户流程、链上能力的差异
- [ ] **富途（Futu）vs Binance TradeFi**：亚太市场定位、加密资产联动差异
- [ ] **Bybit 的美股产品**：Bybit 没有真实美股交易（只有合约），Binance 的真实持股是差异化
- [ ] **核心差异化叙事**：加密货币直接支付 + 接近 24/7 交易 + bStock 链上化 + 复用 Binance 账户

---

## 三、技术架构（PM 了解程度即可，不需要背代码）

- [ ] **引介经纪商模型**：Nest Trading Limited（介绍经纪商）→ Alpaca Securities LLC（清算/托管/执行），Binance 不直接托管证券
- [ ] **7 个微服务**：各自职责能大致说出来（BFF / 核心下单结算 / SSE 消费 / 运营工具 / K线 / 行情 / 挂单状态）
- [ ] **结算三层幂等**：DB → RAFT Ledger → Redis，为什么需要三层
- [ ] **NTA 企业行为**：分红/拆股/合并的处理方式，Strategy 模式
- [ ] **RepairJob**：P 状态订单自动修复机制，PM 需要关注的边界（5min~15天，超过人工介入）

---

## 四、TradFi 基础知识

- [ ] **美股交易时段**：Overnight / Pre-Market / RTH / Post-Market 的具体时间（ET），RTH 09:30-16:00 必背
- [ ] **碎股（Fractional Shares）**：fractionable=true/false 对应什么规则，fractionableEh 的额外限制
- [ ] **T+1 结算的含义**：结算时间（Alpaca 13:00 ET），卖出所得在结算前只能买股票的原因
- [ ] **股票期权基础（Call/Put）**：行权价、到期日、权利金，为什么 Stock Options 是下一个大方向
- [ ] **FPSL（全额证券出借）基础**：传统券商的标准功能，Binance 做的是合规化落地
- [ ] **费用结构**：Min Order Fee $0.35 / Commission BPS / Spread，实际费用计算逻辑

---

## 五、PM 能力题（准备具体案例）

- [ ] **如何做有合规约束的产品**：举一个自己推过的例子，类比 Binance FPSL 的合规隔离逻辑
- [ ] **如何推动跨团队（Wallet / Futures / Growth）协作**：bStock / TradeFi Perp / FPSL 涉及多个团队
- [ ] **如何判断用户的真实需求**：Equity Trading 用户和 Futures 用户在 TradeFi 场景下的需求差异
- [ ] **近期版本优先级判断**：7月有 Options / bStock 质押 / 市场页大改版三件事同时压，你会怎么排
- [ ] **准备一个增长相关案例**：Position Voucher 扩展到 TradeFi 是增长思路，类比你做过的活动扩展

---

## 六、要问 DG Goh / Shunyet 的问题（面试结尾）

- [ ] **Stock Options 的具体时间节点**：7月 FE 开始适配，上线目标是什么时候？期权支持的品种范围怎么定？
- [ ] **bStock 借贷质押的进展**：现在到哪一步了？法律结构是和 Equity FPSL 用同一套还是独立设计？
- [ ] **TradeFi Perpetual 和 Equity Trading 的用户重叠度**：同一批用户会同时用两种产品吗？你们怎么看两者的关系？
- [ ] **FPSL 上线后的数据反馈**：用户参与率、投诉情况、最常触发自动召回的场景是哪个？
- [ ] **H2 增长策略**：多语言 recall 运营（简中 CTR 最高）有没有系统化做，还是还在试验阶段？

---

**优先级**：一（产品知识）→ 三（技术架构 PM 视角）→ 四（TradFi 基础）→ 二（竞品）→ 五（PM 案例）
