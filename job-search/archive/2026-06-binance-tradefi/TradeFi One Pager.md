# Binance TradeFi — 业务地图 One Pager

> 截止 2026-06-25 · 整理自内部 Confluence 文档

---

## 一句话定位

**TradeFi = Binance 把传统金融资产（美股、ETF、期权）搬进加密世界，让用户用加密货币直接交易真实证券。**

---

## 业务板块全景

```
┌─────────────────────────────────────────────────────────────────────┐
│                     Binance TradeFi 业务版图                         │
├──────────────────┬──────────────────────┬───────────────────────────┤
│   bStock         │   Equity Trading      │   Stock 永续合约           │
│  （代币化证券）   │  （直连券商现货）      │  （TradeFi Perpetual）     │
│                  │                      │                           │
│  Wallet 团队     │  DG Goh / Shunyet    │  Futures 团队              │
│  Nikki 负责      │  dingtian PM         │  DG Goh / Shunyet         │
├──────────────────┼──────────────────────┼───────────────────────────┤
│  链上 BEP-20     │  直连 Alpaca 券商     │  contractType=             │
│  Spot 24/7 交易  │  T+1 结算            │  TRADIFI_PERPETUAL         │
│  可自托管        │  加密货币支付         │  永续合约形式               │
└──────────────────┴──────────────────────┴───────────────────────────┘
                              ↓
              共同目标：把 1.8 亿 Binance 用户引入传统金融资产
```

---

## 三条产品线拆解

### 1. bStock — 代币化证券

| 项目 | 内容 |
|------|------|
| **本质** | 美股 1:1 对应的 BEP-20 链上 token，由 BTech Holdings 在 ADGM（阿布扎比）发行 |
| **交易方式** | Binance Spot，24/7，像普通加密货币一样买卖 |
| **Symbol 格式** | `NVDAB`（末尾加 B 区分） |
| **独特价值** | 可自托管到个人钱包、可用于 DeFi、无传统券商开户流程 |
| **已上线** | 0 maker fee 促销（至 2026-08-31）、Spot MM rebate |
| **当前重心** | **借贷质押**（把 bStock 作为抵押品借出 USDC）|
| **负责人** | Nikki（Wallet 团队）|

### 2. Equity Trading — 直连券商现货交易

| 项目 | 内容 |
|------|------|
| **本质** | 用加密货币（USDC/USDT/BNB 等）直接买卖真实美股/ETF |
| **券商链路** | Nest Trading Limited（介绍经纪商）→ Alpaca Securities LLC（清算/托管）|
| **Symbol 格式** | `EQ_NVDA` |
| **支付** | USDC/USDT/U/USD1/BNB，非 USDC 自动换汇 |
| **结算** | T+1，13:00 ET；卖出所得在结算前只能继续买股票 |
| **交易时段** | 盘前 04:00 / RTH 09:30-16:00 / 盘后 20:00 / 隔夜（部分股票）|
| **已上线** | 完整买卖流程、K 线、L1 订单簿、碎股交易、FPSL 出借 |
| **当前重心** | **FPSL 证券出借**（2026-06-04 上线）、**股息处理**（Phase 4）|
| **负责人** | DG Goh（CPMO）、Shunyet（最高负责人）、dingtian（PM）|

### 3. Stock 永续合约 — TradeFi Perpetual

| 项目 | 内容 |
|------|------|
| **本质** | 美股/ETF 以永续合约形式在 Futures 交易，不持有真实股票 |
| **Symbol 格式** | `NVDA`（Futures 侧）|
| **特殊机制** | 有盘前/盘后/休市状态、周末 RO 风控、需签专项协议 |
| **已上线** | 交易页、AI 关键词搜索、Futures Bots 支持（Grid/DCA/Snowball/Arbitrage）|
| **当前重心** | **Stock 期权**（Option TradeFi，7月开始 FE 适配）|
| **负责人** | DG Goh / Shunyet（Futures 团队）|

---

## 当前做了什么（已上线）

```
基础交易体验
  ✅ 美股/ETF 买卖（Market + Limit）
  ✅ 盘前/盘后/隔夜交易
  ✅ 碎股（Fractional Shares）
  ✅ K 线图（接 Alpaca + Massive 数据源）
  ✅ L1 订单簿实时推送
  ✅ 多资产支付（USDC/USDT/U/USD1/BNB 自动换汇）

发现与搜索
  ✅ TradFi 市场页（Stocks / ETFs 分类）
  ✅ AI 关键词搜索（中英文/拼音/CEO/产品名，LLM 批量生成）
  ✅ Symbol 改名支持（FB→META 等历史映射）

衍生与增值
  ✅ Futures Bots 支持 TradeFi（Grid/DCA/Snowball/Arbitrage）
  ✅ FPSL 证券出借（User 25% / Binance 30% / Alpaca 45%，2026-06）
  ✅ Position Voucher 支持 TradeFi symbol

bStock 链上
  ✅ BEP-20 代币化证券，Spot 24/7 交易
  ✅ 1:1 免费 token conversion
  ✅ 公司行为（分红/拆股）通过 multiplier 机制处理
```

---

## 未来想做什么（H2 2026 规划）

### 近期（Q3 2026）

| 功能 | 时间 | 意义 |
|------|------|------|
| **Stock 期权（Options）** | 7月中上旬 FE 适配 | 最大扩展方向，打开衍生品空间 |
| **bStock 借贷质押** | 开发中 | bStock 进入 DeFi，提升资产利用率 |
| **股息处理（Cash Dividends）** | Phase 4 | 持股体验完整化 |
| 独立 TradFi 市场页 | PRD 中 | 提升发现性，独立入口 |
| 桌面端/移动端交易页大改版 | PRD 中 | 提升交易体验 |
| Spot AutoFX 自动换汇 | 7月中 | 降低支付门槛 |

### 中长期方向

```
交易品类扩展：美股期权 → HK 股票 → 伦敦大宗商品
资产利用率：bStock 借贷质押 → bStock 作为 DeFi 抵押品
社交化：Copy Trading × Smart Money（KOL 买卖记录显示在 K 线）
运营增长：多语言 recall 运营（简中 CTR 最高）
```

---

## 核心差异化：为什么 Binance 能做到

| 传统券商（Robinhood/TD）| Binance TradeFi |
|------------------------|-----------------|
| 法币支付，需银行账户 | 加密货币直接支付 |
| RTH 09:30-16:00 ET | 盘前/盘后/隔夜，接近 24/7 |
| 股票只能在券商账户 | bStock 可提链上，可用于 DeFi |
| 需开户，KYC 繁琐 | 复用 Binance 账户，一键开通 |
| 无加密资产联动 | 加密资产 + 股票统一账户管理 |

---

## 关键人物

| 人物 | 职责 |
|------|------|
| **Shunyet** | 最高负责人（Stock 交易整条线）|
| **DG Goh** | CPMO，Equity Trading + TradeFi Perpetual 产品负责人 |
| **Nikki** | bStock 负责人（Wallet 团队）|
| dingtian | Equity Trading PM（PRD 日常维护）|
| Archie | FE（Stock Options 适配）|
| Alvin | FE（Market Search、Auto Leverage）|

---

## 一张图理解整体逻辑

```
传统金融资产（美股/ETF/期权）
         │
         ▼
  ┌──────────────────────────────────────────┐
  │           Binance TradeFi                │
  │                                          │
  │  现货买卖          永续合约       链上代币  │
  │  Equity Trading   TradeFi Perp   bStock  │
  │  （真实持股）      （合约敞口）   （链上）  │
  │       ↓                ↓           ↓    │
  │   FPSL 出借        Bots 交易    借贷质押   │
  │  （赚利息）       （自动化）    （DeFi）   │
  └──────────────────────────────────────────┘
         │
         ▼
  Binance 1.8 亿用户
  用加密货币参与传统金融
```

---

*详细功能清单见 [TradeFi 面试准备.md](./TradeFi%20面试准备.md)*
