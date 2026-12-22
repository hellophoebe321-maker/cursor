---
title: Trading Knowledge Base · 交易知识库总览 (MOC)
tags:
  - trading/moc
  - trading/knowledge-base
aliases:
  - 交易知识库
  - 市场机制知识库
updated: 2026-12-19
---

# Trading Knowledge Base · 交易知识库（MOC）

> 定位：记录 **「懂规则（市场与交易所机制）」**，与同级目录构成完整的交易认知体系：
> - `knowledge-base/`（本目录）：**懂规则** —— 交易所制度、指数与 ETF、IPO 与筹码、微观结构
> - `journal/`：**做复盘** —— 每次标的推演、交易计划与盘后心得（见 [[journal/INDEX|交易笔记总览]]）
> - `indicator-watchlist/`：**看什么** —— 宏观、链上、衍生品观测指标（见 [[indicator-watchlist/README|观测指标库]]）
> - `strategy-lib/`：**怎么交易** —— 策略规则与回测（见 [[strategy-lib/README|策略库]]）
> - `trader-profiler/`：**谁在交易** —— 交易员画像与方法论
> - `hk-ipo/`：**港股打新实操**（见 [[hk-ipo/README|港股打新策略手册]]）

---

## 知识地图

### 1. 指数与 ETF 机制
- [[主流股票指数与纳入机制]] — Nasdaq-100 / S&P 500 / FTSE Russell 对比、被动买盘底层原理、超级大票检查 SOP 与 ANT 案例
- 实时监控台账：[[us-ipo-index-monitor/tracker|美股超级 IPO 与指数纳入监控台账]]（每个工作日 09:00 自动更新）
- 延伸已有笔记：[[indicator-watchlist/ETF资金流|ETF 资金流]]、[[job-search/learning/tradfi-basics|TradFi 基础知识（含 ETF in-kind 申赎）]]
- 待建节点：`[[ETF申赎与做市商套利]]`、`[[港股通与入通机制]]`

### 2. 交易所与盘口微观结构
- [[周末跳空、节假日流动性与美股Perp机制]] — 周末跳空、节假日薄流动性历史案例、链上美股 Perp 周末预言机与费率风控
- 待建节点：`[[尾盘集合竞价与MOC机制]]`、`[[暗盘与盘前盘后流动性]]`、`[[熔断与涨跌幅限制]]`

### 3. IPO、增发与筹码供给
- 延伸已有笔记：[[hk-ipo/README|港股打新策略手册（绿鞋/回拨/基石/入通）]]
- 待建节点：`[[IPO解禁与筹码供给]]`、`[[绿鞋机制与稳价人护盘]]`

### 4. 衍生品与波动率机制
- 延伸已有笔记：[[job-search/learning/tradfi-basics|TradFi 基础知识（Covered Call / Put-Call）]]、[[indicator-watchlist/期权偏度|期权偏度]]、[[indicator-watchlist/资金费率|资金费率]]
- 待建节点：`[[四巫日与期权到期Gamma挤压]]`

### 5. 量价结构与交易方法论
- [[威科夫量价交易框架与防伪滤镜]] — 威科夫核心事件（SC/AR/ST/LPS/UTAD/SOW）、分段均量法、跨资产防伪滤镜与三套互斥条件单 SOP（提炼自 [[trader-profiler/profiles/kevinz|KevinZ]]）

---

## 维护约定（Obsidian 串联规范）

1. **命名唯一**：知识文档用清晰的中文主题名，方便全库直接用 `[[文档名]]` 双向链接。
2. **标准头部**：每篇保留 YAML frontmatter（`tags` / `aliases` / `category` / `updated`），便于 Obsidian Tags / Dataview 检索。
3. **强制关联**：每新增一篇机制文档，必须在本页 `INDEX.md` 挂入目录，并在文末「关联节点」链接到已有策略、指标或案例笔记。
4. **新建方式**：复制 [[_template]] 开始撰写。
