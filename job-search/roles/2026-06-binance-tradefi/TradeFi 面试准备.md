# TradeFi 面试准备

> 整理自 Confluence 内部文档 + Anson（Earn）内部信息，截止 2026-06-25

---

## 一、主站 Stock 产品全景：三条线搞清楚

这是最重要的背景，Anson 直接点明了：

| 产品线                   | 是什么                                                     | 负责团队      | 核心负责人                |
| --------------------- | ------------------------------------------------------- | --------- | -------------------- |
| **bStock**            | 代币化证券（Tokenized Securities），BEP-20 token，在 Spot 交易，24/7 | Wallet 侧  | Nikki                |
| **Stock 交易（TradeFi）** | 直连券商 Alpaca，美股/ETF 以永续合约形式在 Futures 交易                  | Futures 侧 | DG Goh，最高负责人 Shunyet |
| **Stock 期权**          | 美股期权，正在开发中                                              | Futures 侧 | Archie（FE）           |

**当前工作重心（Anson 透露）：bStock 借贷质押 + 美股期权**

### bStock vs TradeFi Stock 的核心区别

- **bStock**：链上 token（BEP-20），可提币到自己钱包，走 Spot 交易，是 BTech Holdings Limited 在 ADGM（阿布扎比）发行的代币化证券；symbol 格式是 `NVDAB`（末尾加 B）
- **TradeFi Stock**：直连 Alpaca 券商，走 Futures 永续合约，`contractType = TRADIFI_PERPETUAL`；symbol 格式是 `NVDA`（Futures）或 `EQ_NVDA`（Equity）
- **映射关系**：FE 处理 bStock 时需要去掉末尾的 "B" 来做 symbol 映射

---

## 二、TradeFi（Stock 永续合约）详解

**TradeFi = Traditional Finance**，Binance Futures 把美股、ETF、黄金等传统金融资产以**永续合约**形式上线。

- 合约类型标识：`contractType = TRADIFI_PERPETUAL`
- 对接渠道方：**Alpaca Broker API**（美股 & ETF 数据）
- 覆盖范围：UM 永续合约，面向普通用户、PM 用户、Copy Trading 用户（EU Futures 因合规排除）
- 代表品种：AAPL、TSLA、NVDA、MSTR、PLTR、XAUUSDT（黄金）、QQQ、SPY 等

---

## 三、bStock 详解

**bStock = Tokenized Securities**，由 BTech Holdings Limited 在 ADGM（阿布扎比全球市场）发行。

- 链：BNB Smart Chain（BEP-20），可自托管
- 交易：Binance Spot，24/7 交易（像普通加密货币一样）
- 获取方式：① 买股票自动转换；② 1:1 免费 token conversion；③ 直接在 Spot 买
- 公司行为（分红/拆股）：通过 multiplier 机制处理，调整显示余额但不改变链上余额
- 当前促销：0 maker fee（至 2026-08-31）；Spot MM 享 -0.008% maker rebate（至 2026-07-25）
- 不对美国用户开放

**当前重心：bStock 借贷质押**（Anson 透露，正在开发中）

---

## 四、已上线功能（TradeFi 侧）

### 核心基础设施

| 模块 | 状态 | 说明 |
|------|------|------|
| TradeFi 股票搜索 | ✅ 已上线 | `POST /tradefi/stock/search`，ES 索引 `bdp_search_tradefi_stock`，每分钟同步全量股票数据 |
| Stock Perpetual 交易页 | ✅ 已上线 | 协议签署弹窗、盘前/盘后/休市状态标签、Mark Price 特殊提示、周末 RO 风控 |
| TradeFi Tab | ✅ 已上线 | 搜索结果新增 TradeFi 分类（All / Stocks / ETFs），支持 deeplink 跳转 |
| TradeFi Keywords AI | ✅ 已上线 | `TradeFiSyncJob` + Hexa Batch Workflow，LLM 批量生成股票关键词（中英文、拼音、CEO、产品名） |
| Futures Bots 支持 TradeFi | ✅ 已上线（0514 Sprint） | Grid / DCA / Position Snowball / Arbitrage Bot 均支持 TradeFi symbol |
| TradeFi Token Info | ✅ 已上线（APP 0604） | |
| Market Search 支持 total market | ✅ 已上线（APP 0604） | |

### 近期 Developing（0625 / 0716 Sprint）

| 功能 | 目标时间 | 负责人 |
|------|---------|--------|
| Trading time widget（盘前盘后时间组件）| Web 0520 ✅ / App 0625 | Kevin |
| TradeFi Position Voucher（免费开仓券支持 TradeFi symbol）| App 0625 / Web 0716 | Growth: YuTeng + Futures: Grace |
| 自动下调 Symbol Leverage on FE | App 0625 | Alvin |
| Share position to Square | App 0625 | Kevin |
| Customized trading layout revamp | App 0625 | Charles |
| Market search: Stock tab → TradFi tab 改名 | App 0716 | Alvin |
| **Option TradeFi Frontend Adapt（期权支持 TradeFi）** | July early-mid | Archie |
| Stock balance PNL | App 0625 | Dingtian |
| TradFi market page | In PRD / In design | Kai |
| Desktop web trading page revamp | In PRD | Kavi |
| Mobile trading web page revamp | In PRD | Alvin |
| Spot AutoFX（自动换汇）| Mid July | Dingtian |
| Stock Options（Equity Stock Options）| In PRD | Archie |

---

## 五、未来方向（H2 2026 重心）

**Anson 直接说的两个重心：**
1. **bStock 借贷质押** — bStock 作为抵押品借贷，扩展 DeFi 属性
2. **美股期权** — Option TradeFi，7月中上旬开始 FE 适配

**其他规划：**
- 独立 TradFi 市场页（提升发现性）
- 桌面端/移动端交易页大改版
- Copy Trading × Smart Money（KOL 买卖记录显示在 K 线）
- Stock Perpetuals 多语言 recall 运营（简中 CTR 最高 1.122%，越南/繁中 open rate 最高）

---

## 六、技术架构关键点

```
用户搜索 → bdp-search-recall 服务
         → ES 索引 bdp_search_tradefi_stock
         → 每分钟从 Alpaca API 同步静态/动态数据

交易页 → exchangeInfo API 判断 contractType=TRADIFI_PERPETUAL
       → tradingSchedule REST API + WebSocket 获取盘前/盘后状态
       → 协议签署 API: /v2/private/future/account/stock/contract

AI Keywords → TradeFiSyncJob → Hexa Batch Workflow
            → LLM 生成结构化关键词（中英文/拼音/CEO/产品）
            → 写回 ES keywords2 字段

Symbol 映射（三种格式）：
  Futures TradeFi → "NVDA"
  Equity          → "EQ_NVDA"
  Spot bStock     → "NVDAB"（FE 去掉末尾 B 做映射）
```

---

## 七、面试可能被问到的问题 & 准备角度

### 产品理解类

- **"bStock 和 TradeFi Stock 有什么区别？"** → bStock 是链上代币化证券（Wallet 做，Nikki），走 Spot；TradeFi 是直连 Alpaca 的永续合约（Futures 做，DG Goh），两个完全独立的产品线
- **"TradeFi 和普通合约有什么不同？"** → 有盘前/盘后/休市状态、周末 RO 风控、需签专项协议、Mark Price 逻辑不同、杠杆上限更低
- **"他们现在工作重心是什么？"** → bStock 借贷质押 + 美股期权（Anson 透露）

### 规划/方向类

- **"你觉得 TradeFi 下一步会做什么？"** → 期权（7月开始 FE 适配）、bStock 借贷质押、独立市场页、交易页大改版
- **"增长方向怎么看？"** → 多语言 recall 运营、Copy Trading × Smart Money、Position Voucher 扩大活动覆盖

### PM 角色类

- **"如果你来做 TradeFi PM，你会优先做什么？"** → ① 期权是最大扩展方向；② bStock 借贷质押打通 DeFi 场景；③ 独立市场页提升发现性；④ 用户教育（盘前盘后机制）

---

## 八、关键人物

| 人物          | 角色                                      |
| ----------- | --------------------------------------- |
| **DG Goh**  | Stock 交易（TradeFi）负责人                    |
| **Shunyet** | 最高负责人（Stock 交易线）                        |
| **Nikki**   | bStock（Wallet 侧，代币化证券）                  |
| Grace C     | Futures PM（TradeFi Position Voucher）    |
| Yu Teng     | Growth PM（Position Voucher 活动侧）         |
| Alvin       | FE（Market Search、Kline、Auto Leverage）   |
| Kevin       | FE（Trading time widget、Share to Square） |
| Charles     | FE（交易页 layout revamp）                   |
| Archie      | FE（Option TradeFi）                      |
| Kai         | Alpha / DYOR / TradFi market page       |
| Dingtian    | Stock balance PNL / AutoFX              |
| Kavi        | Desktop web revamp                      |

---

## 九、相关 Confluence 文档

- [Stock Perpetual FE](https://confluence.toolsfdg.net/display/FUT/Stock+Perpetual+FE) — 基础 FE 规范（2025-09 起）
- [TradeFi Stock Search](https://confluence.toolsfdg.net/display/BD/29.+TradeFi+Stock+Search) — 搜索模块技术设计
- [TradeFi Keywords Agent Workflow Design](https://confluence.toolsfdg.net/display/BD/TradeFi+Keywords+Agent+Workflow+Design) — AI 关键词生成
- [TradFi Position Voucher](https://confluence.toolsfdg.net/display/FUT/TradFi+Position+Voucher) — 0625 Sprint PRD
- [Support TradeFi symbols for Futures Bots - app](https://confluence.toolsfdg.net/display/FUT/Support+TradeFi+symbols+for+Futures+Bots+-+app) — Bots 支持 TradeFi
- [bStock (VIP)](https://confluence.toolsfdg.net/display/VIP/bStock) — bStock 产品说明
- [Stock & bStock 运营](https://confluence.toolsfdg.net/pages/viewpage.action?pageId=572121145) — Growth 运营策略
- [Bstocks and TradeFi symbol mapping](https://confluence.toolsfdg.net/pages/viewpage.action?pageId=582834786) — symbol 格式映射说明
- [F-retail product update 2026.6.22](https://confluence.toolsfdg.net/display/FUT/2026.6.22+F-retail+product+update) — 最新 roadmap 一览
- [Anson 的 Confluence 空间](https://confluence.toolsfdg.net/pages/viewpage.action?pageId=575418744)

---

## 十、DG Goh 主导的 Equity Trading 产品详解

> 来源：[Phase 1 - Equity Trading](https://confluence.toolsfdg.net/display/Technology/Phase+1+-+Equity+Trading)、[1. Equities - Product Knowledge](https://confluence.toolsfdg.net/display/TEC/1.+Equities+-+Product+Knowledge)、[Equity FPSL Product Brief](https://confluence.toolsfdg.net/pages/viewpage.action?pageId=578562735)

### 产品定位

- **Binance 美股交易**：用户用加密货币（USDC/USDT/U/USD1/BNB）直接买卖美股/ETF
- **券商链路**：Nest Trading Limited（介绍经纪商）→ Alpaca Securities LLC（清算/托管/执行）
- **Binance 不直接托管证券**，所有证券由 Alpaca 持有
- **PM Owner**：dingtian（所有 PRD 更新记录均由 dingtian 维护）

### Phase 1 核心功能（已上线）

| # | 功能 | 说明 |
|---|------|------|
| 1 | TradFi 市场页 | 新增 TradFi 分类（Stocks/ETFs），支持按名称/成交量/涨跌幅排序 |
| 2 | 股票搜索 | 支持 ticker/公司名搜索，支持改名后的 symbol（如 FB→META）|
| 3 | K 线图 | 线图+蜡烛图，1D/1W/1M/6M/1Y/5Y/Max；区分盘前/盘中/盘后/隔夜 |
| 4 | 订单簿 | L1（最优买卖价+量），WebSocket 推送 |
| 5 | 交易页 | Market/Limit 切换，支持 USDC/USDT/U/USD1/BNB 支付 |
| 6 | 非 USDC 自动换汇 | 下单时自动将非 USDC 资产换成 USDC 再送 Alpaca，5s 刷价 |
| 7 | 首次签署 Disclaimer | 两个 checkbox（证券交易条款 + 个人信息共享 Alpaca），签后自动开 Alpaca 账户 |
| 8 | Market Order | 仅 RTH（09:30-16:00 ET）执行；非 RTH 排队等下一个 RTH；不支持碎股 |
| 9 | Limit Order | 支持 RTH/Extended Hours/24H 三种 Session；TIF：Day 或 GTC（最多 90 天）|
| 10 | 结算日展示 | Limit+GTC 显示"T+1 upon fill"；Market/Limit+Day 显示具体时间（Alpaca 13:00 ET，UI +1h buffer）|
| 11 | 持仓/订单历史 | 最多 6 个月；支持按 symbol/类型/状态/时间筛选 |
| 12 | FPSL（全额证券出借）| 用户授权 Alpaca 出借持仓赚利息；利息分成 User 25% / Binance 30% / Alpaca 45% |

### 交易规则关键点

**交易时段（ET）：**
- Overnight：20:00 - 04:00 ET
- Pre-Market：04:00 - 09:30 ET
- RTH（Regular Trading Hours）：09:30 - 16:00 ET
- Post-Market：16:00 - 20:00 ET

**支付资产：** USDC / USDT / USD1 / U / BNB（全部最终转为 USDC 与 Alpaca 结算）

**结算：** T+1，13:00 ET（UI 显示 14:00 ET 加 1h buffer）；卖出所得 USDC 在结算前只能继续买股票，不能提现/转账

**碎股（Fractional）规则：**
- `fractionable=true`：支持碎股，Market Order 可用
- `fractionable=false`：只能整股，只能 Limit Order
- `fractionableEh=false`：碎股只能在 RTH 交易，Session 和 TIF 锁死

**费用结构：**
- Min Order Fee：$0.35
- Commission：BPS 计算，上限 $0.35
- Spread：加在 Ask 上（买）/ 从 Bid 扣（卖）
- 实际费用 = max(spread% + commission%, $0.35)

### FPSL（全额证券出借）详解

> 来源：[Equity FPSL Product Brief](https://confluence.toolsfdg.net/pages/viewpage.action?pageId=578562735)

**这是 Anson 说的"bStock 借贷质押"的 Equity 侧对应功能，当前工作重心之一**

- **本质**：用户授权 Alpaca 把持仓借给机构做空方，赚利息
- **利息分成**：User 25% / Binance 30% / Alpaca 45%
- **资格门槛**（满足任一）：USDC 余额 ≥ $2,500 / 年收入 ≥ $20,000 / 流动资产 ≥ $20,000 / 股票交易经验 ≥ 1 年
- **上线时间**：App 3.16.0（2026-06-04）
- **合规隔离**：CRE 产品线 `US_EQUITIES_FPSL`，独立于股票交易合规；某些地区可以交易美股但不能用 FPSL
- **操作限制**：每天最多切换 3 次，切换后 5 分钟冷却
- **自动召回场景**：用户卖出持仓 / VCA 事件前 / 股票拆分 / 账户被暂停
- **税务提示**：出借期间的现金分红按普通收入征税（非合格股息税率）

### Phase 4 新功能（近期）

- **股息（Dividends）**：Cash Dividends 处理，含 ex_date / payable_date / process_date / rate 字段展示

---

## 十一、核心技术架构（equity 服务）

> 来源：[equity Business Overview](https://confluence.toolsfdg.net/display/TEC/equity+Business+Overview)

### 7 个微服务

| # | 服务 | 职责 |
|---|------|------|
| 1 | binance-mgs-equity | 用户侧 BFF 网关，/bapi/equity/* |
| 2 | **equity**（核心） | 下单、结算、订单历史、NTA 企业行为处理 |
| 3 | equity-sse | 消费 Alpaca SSE 事件 → Kafka |
| 4 | equity-ops | 运营工具：股票信息维护、Admin 后台 |
| 5 | equity-kline | K 线数据 |
| 6 | equity-market | 实时行情（价格/报价）|
| 7 | equity-streamer | 挂单状态管理 |

### 数据流

```
用户 → binance-mgs-equity (BFF)
     → equity (下单) → Alpaca Broker API

Alpaca SSE → equity-sse → Kafka
           → equity (结算/NTA/订单持久化)
```

### 关键技术点

- **结算三层幂等**：DB（>30min）→ RAFT Ledger（>2h）→ Redis（40min TTL）
- **资金归集**：买入时 Funding 账户（必选）+ Spot 账户（可选），不支持 Earn
- **卖出所得**：进入 unsettled 状态，只能继续买股票，T+1 结算后才能提现
- **RepairJob**：P 状态订单（5min~15天）自动修复，超过 15 天需人工介入
- **NTA 企业行为**：分红/拆股/合并/自愿企业行为（VCA），通过 Strategy 模式处理
- **Tokenized（bStock）**：Mint/Redeem 流程，链上操作通过 Capital API

### 关键 PM/Tech 联系人

| 人物       | 邮箱                     | 职责                        |
| -------- | ---------------------- | ------------------------- |
| dingtian | —                      | PM Owner（所有 PRD 更新）       |
| DG Goh   | —                      | CPMO，产品整体负责人              |
| Shunyet  | —                      | 最高负责人                     |
| felix.zz | felix.zzzz@binance.com | BE 核心（FPSL/Asset Service） |
| damon.q  | —                      | 下单/结算/对账                  |
| sirius.z | sirius.z@binance.com   | 订单历史/行情                   |
| eva.m    | eva.m@binance.com      | 新闻/公司信息/Admin             |

---

## 十二、面试加分：能聊的深度话题

### 关于 FPSL（当前重心）
- "他们刚上线 FPSL（全额证券出借），用户可以把持仓借给机构赚利息，利息分成 User 25% / Binance 30% / Alpaca 45%，这是传统券商的标准功能，Binance 在做合规化落地"
- "FPSL 的合规挑战在于：某些地区可以交易美股但不能参与 FPSL，需要独立的 CRE 合规检查"

### 关于 bStock 借贷质押（当前重心）
- "bStock 是链上代币化证券，下一步做借贷质押，就是把 bStock 作为抵押品借出 USDC，这是 DeFi 里的标准玩法，但合规要求很高"

### 关于产品差异化
- "Binance 的美股交易和传统券商最大的区别是：24/7 交易（隔夜/盘前/盘后）+ 加密货币直接支付 + 碎股交易，降低了普通用户的参与门槛"
- "bStock 更进一步，把股票变成链上 token，可以自托管、可以在 DeFi 里用，这是传统金融没有的"
