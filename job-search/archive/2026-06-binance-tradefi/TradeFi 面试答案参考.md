# TradeFi（DG Goh 团队）面试答案参考

> 配合「TradeFi 面试准备清单.md」使用，截止 2026-07-02
> 用法：先自己口述，再对照校准

---

## 一、产品知识

### 三条线的关系与分工

**一张图背下来**：
```
bStock（Wallet / Nikki）       → 链上 BEP-20 token，Spot 24/7 交易，可自托管
Equity Trading（DG Goh / dingtian）→ 直连 Alpaca，真实持股，T+1 结算
TradeFi Perpetual（DG Goh）    → 永续合约形式，不持有真实股票，合约敞口
```

用户持有的东西完全不同：
- bStock → 链上 token，自己的钱包里
- Equity → 真实股票，Alpaca 托管
- TradeFi Perp → 合约头寸，没有对应真实股票

---

### bStock 完整机制

**本质**：BTech Holdings Limited 在 ADGM（阿布扎比）发行的 BEP-20 代币化证券，1:1 对应美股现货。

**Symbol 格式**：末尾加 B → `NVDAB`。FE 处理时需要去掉末尾 B 做 symbol 映射（对应 NVDA）。

**获取方式**：
1. 买美股自动转换 bStock
2. 1:1 免费 token conversion
3. 直接在 Spot 买

**公司行为（Corporate Actions）**：
分红/拆股/合并通过 multiplier 机制处理——调整显示余额，但不改变链上余额。例如 1:2 拆股，链上 token 数量不变，但显示余额 ×2，等等值。

**当前重心：借贷质押**
把 bStock 作为抵押品借出 USDC，这是把传统证券引入 DeFi 的关键一步。本质是给链上资产加杠杆，同时保留 bStock 持仓。

---

### Equity Trading 交易规则

**四个时段（ET）**：
| 时段 | 时间 |
|------|------|
| Overnight | 20:00 – 04:00 ET |
| Pre-Market | 04:00 – 09:30 ET |
| RTH（常规交易） | 09:30 – 16:00 ET |
| Post-Market | 16:00 – 20:00 ET |

**碎股规则**：
- `fractionable=true`：支持碎股，Market Order 可用
- `fractionable=false`：只能整股，只能 Limit Order
- `fractionableEh=false`：碎股只能在 RTH 执行，Session 和 TIF 锁死（不能选 Extended Hours）

**T+1 结算**：
- 结算时间：Alpaca 13:00 ET，UI 显示 14:00 ET（加 1h buffer）
- 卖出所得进入 unsettled 状态，在 T+1 结算前只能继续买股票，不能提现/转账
- 原因：美股标准清算周期，不是 Binance 设计的限制

---

### Equity Trading 支付链路

**五种支付资产**：USDC / USDT / U / USD1 / BNB

**AutoFX 自动换汇**：
下单时如果用的不是 USDC，系统自动以市价换成 USDC 再送 Alpaca。换汇价格 5 秒刷新，用户看到的是含换汇成本的最终价格。

**资金归集**：
买入时优先扣 Funding 账户（必选），可叠加 Spot 账户。不支持从 Earn 账户直接买股票（用户容易踩坑）。

---

### FPSL 完整机制

**本质**：Full Paid Securities Lending，全额证券出借。用户授权 Alpaca 把持仓借给机构做空方，赚利息分成。

**分成比例**：User **25%** / Binance **30%** / Alpaca **45%**

**资格门槛**（满足任一即可）：
- USDC 余额 ≥ $2,500
- 年收入 ≥ $20,000
- 流动资产 ≥ $20,000
- 股票交易经验 ≥ 1 年

**合规隔离**：
CRE 产品线 `US_EQUITIES_FPSL`，独立于股票交易合规。某些地区可以交易美股但不能用 FPSL，两个开关分离。

**自动召回场景**（5 个）：
1. 用户卖出持仓
2. VCA（自愿企业行为）事件前
3. 股票拆分
4. 账户被暂停
5. 用户主动关闭 FPSL

**税务提示**：出借期间的现金分红按**普通收入**征税，不是合格股息税率（税率更高）。这是 FPSL 的潜在 downside，需要对用户说清楚。

---

### TradeFi Perpetual 与普通合约的区别

| 维度 | 普通永续合约 | TradeFi Perpetual |
|------|------------|-------------------|
| 标的 | 加密资产 | 美股/ETF（如 NVDA、AAPL、SPY） |
| 交易时段 | 24/7 | 有盘前/盘后/休市状态标签 |
| 周末风控 | 无 | 周末 RO（仅能平仓，不能开仓）|
| 专项协议 | 无 | 首次开仓需签署证券交易协议 |
| Mark Price | 加密市场指数价 | 对应 Alpaca 行情，逻辑不同 |
| 杠杆上限 | 较高（最高 125x） | 更低（合规要求）|

**契约标识**：`contractType = TRADIFI_PERPETUAL`，FE 用这个字段区分逻辑。

---

### Symbol 三种格式

| 场景 | 格式 | 例子 |
|------|------|------|
| TradeFi Perpetual | 直接 ticker | `NVDA` |
| Equity Trading | 加 EQ_ 前缀 | `EQ_NVDA` |
| bStock | 加 B 后缀 | `NVDAB` |

**FE 映射逻辑**：处理 bStock 时去掉末尾 B 得到 Equity symbol；处理 Equity 时去掉 EQ_ 前缀得到 Futures symbol。三套 symbol 背后是三套完全独立的系统。

---

### FPSL 和 bStock 借贷质押的区别

容易混淆，要说清楚：
- **FPSL**：Equity 账户里的真实股票出借给机构，赚利息，走 Alpaca 托管体系
- **bStock 借贷质押**：链上 BEP-20 token 作为抵押品，借出 USDC，走 DeFi 协议，两个完全不同的技术栈和法律结构

---

## 二、竞品

### Robinhood vs Binance TradeFi

| 维度 | Robinhood | Binance TradeFi |
|------|-----------|-----------------|
| 支付方式 | 法币（银行账户/借记卡） | 加密货币（USDC/USDT/BNB 等）|
| 交易时段 | RTH + Extended Hours（有限）| 四个时段，接近 24/7 |
| 开户流程 | 独立 KYC，需绑定银行账户 | 复用 Binance 账户，一键开通 |
| 链上能力 | 无 | bStock 可提链，可用 DeFi |
| 目标用户 | 美国零售用户 | 全球加密用户 |
| FPSL | 有（Robinhood Gold 功能）| 有（25% 分成给用户）|

**差异化核心**：Binance 的护城河是"加密账户 + 股票交易一体化"，用户不需要在加密世界和传统金融之间来回切换。

---

### Bybit 美股产品的局限

Bybit 没有真实美股交易，只有合约形式的美股敞口（类似 TradeFi Perpetual，但没有直连券商的真实持股）。

Binance 的差异化在于：Equity Trading 是真实持股（T+1 结算，Alpaca 托管），用户真正拥有股票，而不是加密合约敞口。

---

## 三、技术架构（PM 视角）

### 引介经纪商模型

```
用户 → Binance（前端 + 资金管理）
     → Nest Trading Limited（ADGM，介绍经纪商，Cat 3A）
     → Alpaca Securities LLC（清算 / 托管 / 执行）
```

**关键点**：Binance 不直接托管证券，Alpaca 持有。所以合规风险在 Alpaca 侧，Binance 做的是用户体验和资金管理。这套结构是 PM 和 Legal 协作的基础——很多产品决策（FPSL 合规、BTCY 定性）都源于这个分层。

---

### 7 个微服务大致职责

| 服务 | 职责（PM 要记住的）|
|------|---------------|
| binance-mgs-equity | 用户侧 BFF，所有 /bapi/equity/* 入口 |
| **equity**（核心）| 下单、结算、订单历史、NTA 企业行为 |
| equity-sse | 消费 Alpaca SSE 事件推入 Kafka |
| equity-ops | 运营工具，Admin 后台，股票信息维护 |
| equity-kline | K 线数据 |
| equity-market | 实时行情（价格/报价）|
| equity-streamer | 挂单状态管理 |

**PM 最需要关注的**：equity（核心服务）的 RepairJob——P 状态订单 5min~15 天自动修复，超过 15 天需人工介入。这是运营异常处理的边界，上线新功能前必须确认 repair 逻辑覆盖。

---

### 结算三层幂等（为什么需要三层）

问题场景：Alpaca 通知结算，但网络抖动导致消息重复或延迟。

| 层 | 机制 | 覆盖场景 |
|----|------|---------|
| DB | > 30min 去重 | 常规重复事件 |
| RAFT Ledger | > 2h 去重 | 跨重启恢复 |
| Redis | 40min TTL | 短时高频去重 |

PM 视角：这意味着一笔结算可能在 T+1 后才最终确认，中间有 40min~2h 的窗口期。用户看到余额更新的时间点可能比结算通知晚，PM 需要和 BE 对齐 UI 展示时机。

---

## 四、TradFi 基础知识

### 美股交易时段（必背）

ET = 美国东部时间（UTC-5 冬 / UTC-4 夏）

- **RTH（常规交易）**：09:30–16:00 ET，Market Order 只在这个时段执行
- **Pre-Market**：04:00–09:30 ET，部分 Limit Order 可执行
- **Post-Market**：16:00–20:00 ET
- **Overnight**：20:00–04:00 ET

**PM 要知道的重要细节**：Market Order 在非 RTH 时段不执行，进入队列等下一个 RTH 开盘。Limit Order + Extended Hours Session 才能在盘前盘后执行。这是用户最容易踩坑的地方，也是 Trading Time Widget 存在的意义。

---

### 碎股规则（3 种情况）

| 情况 | fractionable | fractionableEh | 可用 Order 类型 | 可用时段 |
|------|------------|----------------|----------------|---------|
| 全支持 | true | true | Market + Limit | 全时段 |
| 只能整数+Limit | false | — | 只能 Limit | 全时段 |
| 碎股仅 RTH | true | false | Market(RTH) + Limit(RTH) | 只能 RTH |

**为什么有 fractionableEh**：Extended Hours 流动性低，做市商不愿处理碎股，所以部分股票在盘前盘后不支持碎股交易。

---

### 股票期权基础（为什么 Stock Options 是下一个大方向）

**Call（看涨期权）**：持有人有权在到期日以行权价买入股票。
**Put（看跌期权）**：持有人有权在到期日以行权价卖出股票。
**权利金（Premium）**：期权的价格，买方付出，卖方收入。

**为什么是大方向**：
1. 期权的交易量和费率都比现货高，带来更多手续费收入
2. 期权 + 现货结合，可以做 Covered Call（BTCY 那套逻辑）、保护性 Put、领口策略等
3. 竞品（IBKR、Tastytrade）的期权产品是核心护城河，Binance 要补齐
4. 已有 TradeFi Perpetual 用户基础，迁移成本低

---

### FPSL 是传统券商标准功能

**类比**：Robinhood Gold（每月 $5）的核心功能之一就是 Securities Lending。Schwab、IBKR、TD Ameritrade 都有类似功能。

**Binance 做的差异**：
- 传统券商通常不告诉用户自己的持仓在被出借（直接进尾随佣金里了）
- Binance FPSL 透明展示分成（User 25%），是用户可以主动开关的功能

---

## 五、PM 能力题

### 有合规约束的产品推进方法

**核心原则**：合规是约束，不是否定。PM 的工作是在约束内找到最大的产品空间。

**可说的案例框架**（套自己的经历）：
1. 先和 Legal 对齐红线是什么（哪些绝对不能做）
2. 确认有哪些"已有的许可"可以复用（Nest MA 授权、已有合规通道）
3. 在许可范围内设计 MVP，把边界情况做成 FAQ 和客服话术
4. 上线后收集真实合规事件，反馈给 Legal 更新边界

**具体类比**：FPSL 的合规隔离（`US_EQUITIES_FPSL` 独立 CRE）就是 PM 和 Legal 协作的产物——不是把 FPSL 资格和股票交易资格绑在一起，而是独立设计两套开关，让两者可以分别扩展。

---

### 如何判断 H2 优先级（三件事同时压）

**假设题目**：Stock Options / bStock 借贷质押 / 市场页大改版，你会怎么排？

**答题框架**：从用户价值 × 战略意义 × 工程可行性三维度打分。

| 功能 | 用户价值 | 战略意义 | 工程可行性 | 结论 |
|------|---------|---------|-----------|------|
| Stock Options | 高（新品类，带新用户+更高交易频率） | 高（补齐和 IBKR 的差距） | 中（FE 已开始适配，BE 待确认）| 🔴 P0 |
| bStock 借贷质押 | 高（释放链上资产流动性） | 高（DeFi × TradFi 战略级功能）| 中（法律结构复杂，周期长）| 🟡 P1，并行推进 |
| 市场页大改版 | 中（改善发现性，不带新功能）| 中（体验优化） | 低（纯前端）| 🟢 P2，不 block 其他 |

**结论**：Options 和 bStock 质押并行推进（两个独立后端团队），市场页改版可以穿插在 Options 上线后空档期。

---

### 跨团队协作案例（bStock / Equity / Futures 三个团队）

**说法**：TradeFi 是 Binance 内部协作最复杂的产品线之一，因为同一个用户的同一笔操作可能跨 Wallet 团队（bStock）、Futures 团队（TradeFi Perp）、Equity 团队（现货）三个系统。

**PM 的工作**是维护"一致性边界"：确保三个团队对同一概念的定义一致（比如 symbol 映射规则）、用户体验没有割裂感（比如从 bStock 持仓跳转到 Equity 卖出的流程）。

**可以说的具体例子**（套自己的跨团队协作经历）：确认统一的 symbol 格式规范 / 协调 FPSL 上线时的 K 线数据对齐 / 多团队功能在同一个 Sprint 落地时的排期协调。

---

## 六、要问 DG Goh / Shunyet 的问题（面试结尾）

> 展示你认真研究了他们的产品，不是礼貌性提问

1. **Stock Options 的品种范围怎么定的？** 是全量支持所有可期权化的股票，还是先选重点标的（AAPL/NVDA 等）？定价模型（Mark Price）和普通股票 Perpetual 有什么不同？

2. **bStock 借贷质押的法律结构**：是套现有 FPSL 的框架，还是独立设计？因为 bStock 是链上 token，Alpaca 不直接管，会不会涉及新的 ADGM 许可？

3. **FPSL 上线后有没有超预期的数据？** 用户参与率如何，最常触发自动召回的场景是哪个（我猜是用户卖出触发的而不是 VCA），有没有影响 FPSL 2.0 的想法？

4. **TradeFi Perpetual 和 Equity Trading 的用户重叠度**：用两种产品的用户，行为模式有什么差异？Perp 更偏短线，Equity 更偏持有，这个假设对吗？

5. **多语言运营（简中 CTR 最高）有没有系统化做**？还是还在靠 Push 通知试验？这个数据能不能沉淀成选品策略（比如简中用户更偏 MSTR/NVDA，越南用户偏不同标的）？

---

**优先级**：一（产品知识）→ 三（技术架构 PM 视角）→ 四（TradFi 基础）→ 二（竞品）→ 五（PM 案例）
