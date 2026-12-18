---
name: trader-profiling
description: Conduct structured trader profiling (交易员侧写) for crypto, stock, or macro traders based on X/Twitter posts, live trading records (币COIN, OKX, Binance, Hyperliquid), on-chain addresses, interviews, or essays, and archive the dossier into `learning/traders/`. Use whenever the user asks to profile, analyze, or archive a trader ("做侧写", "分析这个交易员", "研究一下这个人的交易系统", "归档交易员").
---

# Trader Profiling Skill (交易员侧写)

Systematically research, fact-check, and archive trader dossiers into `learning/traders/<trader-name>.md`, separating verifiable edge from survivorship bias.

## Workflow

### 1. Gather Multi-Source Evidence (Priority Order)
Collect information from as many of the following tiers as available, and explicitly note the source tier and credibility at the top of the dossier:
1. **Verifiable Live / On-Chain Data (Highest weight)**: 币COIN live accounts, Hyperliquid/Arkham/DeBank/Nansen addresses, OKX/Binance copy-trading leaderboards, verified PnL curves.
2. **Primary First-Hand Content**: Trader's own X/Twitter profile (pinned posts, threads, replies), long-form essays/reviews, podcasts, or interviews.
3. **High-Quality Third-Party Breakdowns**: Structured X Articles, K-line trade replay videos, community archives.
4. **Counter-Perspectives & Risks**: Reply-section critiques, historical blowups/drawdowns, survivorship bias checks.

> **Tooling tip**: For X/Twitter links or JS-rendered pages, use the `browser` subagent (or `ego` browser CLI if configured). Use `search_web` for broader background, essays, and historical context.

### 2. Fact-Check & De-Noise
Before writing the profile, explicitly separate:
- **Verified facts** (live stats, on-chain txns, public screenshots with timestamps) vs. **Self-reported claims / rumors** (net worth, early backstory, private accounts).
- **Position size relative to net worth**: Always check whether the trader is risking 0.1% of net worth or going all-in — high-leverage "lottery ticket" sizing with deep off-exchange reserves is fundamentally different from retail all-in gambling.
- **Drawdowns & withdrawals**: Check whether profits were actually withdrawn and what drawdowns occurred along the way.

### 3. Write the Structured Dossier
Save the profile to `learning/traders/<trader-name>.md` (overwrite or update if an existing file for that trader already exists) using the exact 7-section structure below:

```markdown
# 交易员侧写：<交易员名称>

> **档案建立日期**：YYYY-MM-DD  
> **信息来源**：[实盘/链上链接、X账号、文章/访谈链接]  
> **可信度标注**：[区分可验证实盘/链上数据 vs 自述/二手整理]

## 1. 基础画像
| 维度 | 内容 |
|---|---|
| **昵称 / 实盘ID / X账号** | ... |
| **活跃平台** | ... |
| **主要市场与标的** | ... |
| **核心标签** | 3–5个关键词 |
| **代表战绩** | 时间窗口、初始本金、收益、胜率、提现情况 |

## 2. 成长路径与心理底色
- 早期经历（低谷、爆仓、负债、转型节点）
- 风险偏好与心理机制（如何看待亏损、回撤、出金）

## 3. 资金管理与风控体系
- 单笔风险敞口 / 分仓结构
- 杠杆上限与止损机制
- 出金与利润保护规则

## 4. 交易系统与策略拆解
- **标的筛选**：做什么、明确不做什么
- **决策依据**：K线周期、链上/资金流/宏观/情绪指标
- **建仓与加仓（滚仓）逻辑**
- **止盈与离场逻辑**
- **胜率 vs 盈亏比特征**

## 5. 执行习惯与典型案例
- 看盘/下单习惯、工具链、交易摩擦成本控制（手续费/滑点/资金费率）
- 1–2 笔具体交易案例（方向、点位、持仓时长、止损止盈计划）

## 6. 优缺点评估与可借鉴点
### 可直接借鉴的底层原则
- ...
### 不可盲目照搬的风险点
- ...（重点提示幸存者偏差、资金体量差异、抗回撤门槛）

## 7. 参考链接
- ...
```

### 4. Maintain the Index (Optional when 3+ Traders Exist)
If `learning/traders/` has 3 or more trader profiles, offer to create or update `learning/traders/index.md` with a side-by-side comparison table (标的、周期、杠杆、胜率/盈亏比、核心优势、致命风险).
