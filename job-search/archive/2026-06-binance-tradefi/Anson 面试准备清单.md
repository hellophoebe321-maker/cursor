# Anson 同岗位面试准备清单

> 截止 2026-07-08

---

## 一、TradFi 基础知识（先看这里，打底用）

- [x] **Covered Call 期权策略**：行权价、Deep OTM、Theta 衰减、Rolling Up
- [ ] **ETF 机制**：in-kind 申赎、做市商套利、折溢价
- [ ] **基金代销商业模式**：尾随佣金（AUM 0.1–2%/年）、Regular vs Direct 份额
- [ ] **基金分类**：货基 / 债基 / 股基 / ETF / FOF 的风险收益特征
- [x] **结构化产品基础**：Short Put / Short Call 的收益风险结构；Long = 权利方，Short = 义务方；Put = 卖出资产的权利（买方看跌），Call = 买入资产的权利（买方看涨）；注意方向误区：Short Put 的卖方实际看涨/中性
- [ ] **常见结构化产品分类**：DCI / 雪球 / 鲨鱼鳍 / 凤凰 / BRC / FCN / PPN；收益越高 = 期权卖得越深度 = 被行权概率越大
- [ ] **MMF（货币市场基金）**：投资标的、NAV $1 锚定机制、crypto-native 映射（SGOV）
- [ ] **杠杆 ETF**：volatility decay 核心风险、为什么不适合长持、Binance Earn 场景下的产品设计取舍
- [ ] **PPN（本金保护票据）**：保本结构（零息债券 + 期权）、vs FCN 的核心区别、适用用户画像

---

## 二、产品知识（必须能流利讲）

- [ ] **双币投资（DCI，Dual Currency Investment）** ⚠️ Luke G大概率问：
  - 看涨版：存 USDT + 设低于当前价的目标买入价（Short Put）→ 跌到了本金买 BTC，没跌到拿回 USDT + 权利金
  - 看跌版：存 BTC + 设高于当前价的目标卖出价（Short Call）→ 涨到了本金换 USDT，没涨到拿回 BTC + 权利金
  - ⚠️ 常见误区：触发行权 = 本金被强制换币（风险），不是赚差价
  - ⚠️ 与挂单的区别：DCI 不能中途取消，挂单可以随时撤——这是核心流动性差异
  - 最好的目标用户：已有挂单习惯的人（转化门槛最低）
  - propose 话术："把你的挂单资金利用起来"——有利息的限价单
- [ ] **Earn 收益模式**：TVL（Total Value Locked，总锁仓价值）是核心指标；结构化 Earn 权利金抽 20% 作 revenue，用户拿 80%；Simple Earn 赚存贷利差
- [ ] **BTCY 完整机制**：Covered Call 策略、四个市场场景、收益分配（20/40/40）、申赎两档，2026-07-07 刚上线
- [ ] **BTCY 监管创新**：为什么用 MA 定性、措辞改造（Subscribe→Deposit）的意义
- [ ] **ETF 严选**：选品逻辑（JEPI/JEPQ/SCHD/SGOV）、为什么放 Earn 不放交易页（能买到 ≠ 会选敢买）、Legal open question（严选是否构成投顾）
- [ ] **Stock & ETF Basket**：主题篮子机制、再平衡、MA 定性套路
- [ ] **Mutual Fund 接入**：六条路径（F/E/A/B/C/D）、为什么 F+E 优先、Alpaca 不支持 MF 的 blocker
- [ ] **策略基金超市**：A/B 两大方案、不可提现 API + 子账户隔离、BTCY 先例搭车
- [ ] **结构化产品**：FCN 机制、累购累沽（Accumulator）的风险逻辑、OKX 销售数据
- [ ] **Tokenization 路线图**（Phoebe 的差异化切入点）：
  - 步骤：公募基金代销（BlackRock 等）→ Tokenize 这些基金 → ETF Basket → Wealth Management Platform（雇基金经理）
  - Tokenized 资产解锁三种能力：质押借币（Collateral for USDC borrowing）/ 期货保证金（Futures Margin）/ 二级交易（Secondary Trading）
  - Anson 原话："tokenization 这块我没怎么做过" —— 团队现在没人懂，Phoebe 的 W3W 链上经验直接填补这个缺口
  - 能主动提：Tokenization 是 DeFi composability 的本质 —— 同一份资产同时做 Earn 底层、抵押品和期货 Margin，大幅提升资产利用率和 TVL

---

## 三、监管与合规（能说清楚逻辑，不需要背条文）

- [ ] **ADGM/FSRA 牌照体系**：Cat 3A / Cat 3C / Cat 4 / MA 各自适用场景
- [ ] **CIS 认定逻辑**：什么情况构成基金，Anson 如何绕开
- [ ] **AMC/SPV 证券化结构**：为什么发追踪凭证不构成基金
- [ ] **合格投资者 vs 零售客户**：限制差异、为什么 BTCY 试点只开合格投资者

---

## 四、竞品（要能主动讲）

- [ ] **Bybit RWA Earn**：DigiFT 持牌代币化、PIMCO PDO、$10k 门槛、Plume 链、收益机制
- [ ] **Binance vs Bybit 差异化**：门槛、用户定位、链、品类宽度
- [ ] **补充了解**：BlackRock BUIDL（Securitize）、Ondo Finance——RWA 赛道格局
- [ ] **交易所生息抵押品赛道**：BFUSD（2024首发，生息保证金）/ RWUSD（2025，本金保护储蓄，99.9%抵押率）/ OKUSD（OKX 2026，黑箱借据，98%折扣率）——OKUSD vs RWUSD 是错位对比，真正对手是 BFUSD
- [ ] **USDe（Ethena）**：Delta Neutral 策略底层（买现货 + 做空永续，价格风险对冲，收益来源是资金费率）；牛市高收益、熊市资金费率转负；依赖 CEX 托管风险；与 BFUSD/RWUSD 的定位差异（外部协议 vs Binance 自发稳定币）

---

## 五、自我介绍

→ 见 [自我介绍 - Luke G 面试.md](./自我介绍%20-%20Luke%20G%20面试.md)

---

## 六、面试核心问题（Luke G会问的）

- [ ] **你有什么想法，觉得后面能做什么**（最重要）：准备 2 分钟回答，说清楚 ETF 严选 → Basket → MF 代销的路径逻辑，以及你来了能推进哪块
- [ ] **对基金/ETF 的理解**：能讲出基金代销商业模式（尾随佣金）、ETF 严选的核心洞察（发现与决策）
- [ ] **双币投资策略和底层**：Short Put/Short Call、收权利金、到期触发换币逻辑
- [ ] **BTCY 底层逻辑**：Covered Call、FOF 结构、Convert 账户、净额结算
- [ ] **转岗动机**：包装成"从 W3W 用户发现和决策的经验，迁移到 Earn TradFi 的理财发现场景"；强调链上经验（tokenization 是加分项，Anson 自己没做过）和对外对接经验
- [ ] **你的差异化**：内部平台认知（Nest/Alpaca/MA 定性）+ 链上/tokenization 经验 + 内部转岗能快速 on board
- [ ] **Tokenization 差异化讲法**（Anson 建议主动提）：
  - 一句话框架："Tokenization 的价值不是把资产'上链'本身，而是解锁 DeFi composability——同一份资产可以同时作为 Earn 底层、借贷抵押品和期货 Margin，大幅提升资产利用率和 TVL。"
  - 对接到团队路线图：公募基金代销之后的 Tokenize 环节，Phoebe 的 W3W 链上经验可以直接贡献
  - 追问可以问：Tokenize 之后的资产，计划走链上协议还是 Binance 自有账本？是否对接 BNB Chain DeFi？

## 六、PM 能力题（准备具体案例）

- [ ] 如何做路径优先级判断（后端是否就绪 × 是否需第三方同意 × 牌照是否覆盖）
- [ ] 如何与 Legal 协作推进有监管约束的产品（BTCY 措辞改造案例）
- [ ] 准备一个"从 0 到 1 推进复杂产品"的案例（跨职能推动 blocker → 最小阻力路径）

---

## 七、团队情况（已确认）

- **老板**：Luke G（[yalu.ge@binance.com](mailto:yalu.ge@binance.com)），管两个 team：结构化产品 team（Anson 这边）+ Web3 Earn / On-chain Earn team
- **团队规模**：Luke G + Anson + 1 实习生 + 1 marketing，极度缺人
- **未来两年重点**：公募基金代销（BlackRock 等）→ Tokenization → ETF Basket → 财富管理平台（雇基金经理）
- **BTCY**：2026-07-07 刚上线
- **监管节奏**：新产品要把 proposal 发给 FSRA review，通过了才能上，这是产品做得慢的主要原因

---

**今天优先准备**：双币投资底层逻辑 → 你的想法和转岗动机 → BTCY 底层 → OKX 竞品快扫

**优先级**：五（面试核心问题）→ 二（产品知识）→ 一（TradFi 基础）→ 三（监管）→ 四（竞品）
