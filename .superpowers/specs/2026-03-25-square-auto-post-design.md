# Binance Square 自动发帖系统 — 设计规范

**日期**: 2026-03-25
**状态**: 待实现
**目标**: 基于 Social Hype 数据和期货市场异动，全自动向 Binance Square 发布有价值的市场内容，建立内容权威和账号影响力。

---

## 一、整体架构

```
定时触发（09:30 UTC+8）/ 轮询触发（每 30 分钟）
         │
         ▼
    数据拉取层
    ├─ Social Hype Leaderboard（BSC + Base + Solana）
    ├─ Unified Token Rank（Alpha filter，rankType=20）
    ├─ Binance Futures API（USDT-M 永续，fapi.binance.com）
    └─ 昨日榜单快照（本地 JSON，用于 diff）
         │
         ▼
    代币分级
    主站期货合约 > Binance Alpha > 普通 meme
         │
         ├──────────────────────────────────┐
         ▼                                  ▼
    A 轨（定时 09:30 UTC+8）      B 轨 + C 轨（事件触发）
    今日社媒热度日报               B: LLM 热点叙事
                                  C: 期货短时异动分析
         │                                  │
         └──────────────┬───────────────────┘
                        ▼
               防重复过滤（4h 同代币不重发）
               B + C 同代币时合并为一条
               每日总帖数上限检查
                        │
                        ▼
               Square Post API 发布
               失败则进入重试 / 告警流程
```

---

## 二、数据源说明

### Social Hype Leaderboard API

**注意**：这是独立于 Topic Rush 的另一条 API，数据结构不同。

```
GET https://web3.binance.com/bapi/defi/v1/public/wallet-direct/buw/wallet/market/token/pulse/social/hype/rank/leaderboard
    ?chainId={56|8453|CT_501}
    &sentiment=All
    &socialLanguage=ALL
    &targetLanguage=zh
    &timeRange=1
```

**关键响应字段**（`data.leaderBoardList[]`）：

| 字段 | 说明 |
|------|------|
| `metaInfo.symbol` | 代币 symbol |
| `marketInfo.priceChange` | 24h 价格变动 % |
| `marketInfo.marketCap` | 市值 USD |
| `socialHypeInfo.socialHype` | 社媒热度指数（排序依据）|
| `socialHypeInfo.sentiment` | Positive / Negative / Neutral |
| `socialHypeInfo.socialSummaryBriefTranslated` | 简短社媒摘要（中文）|
| `socialHypeInfo.socialSummaryDetailTranslated` | 详细社媒摘要（中文）|

---

## 三、代币分级逻辑

每个出现在 Social Hype 榜单的代币，按以下顺序判断层级：

| 级别 | 判断方式 | API |
|------|---------|-----|
| **Tier 1：主站期货** | symbol 有 USDT-M 永续合约交易对 | `GET https://fapi.binance.com/fapi/v1/exchangeInfo` |
| **Tier 2：Binance Alpha** | 出现在 Unified Token Rank（rankType=20）| `POST /bapi/defi/v1/.../unified/rank/list` |
| **Tier 3：普通 meme** | 以上均未命中 | — |

分级结果影响：榜单排序优先级、帖子措辞、风险描述力度。Tier 3 帖子语气更谨慎，仅描述热度现象，不做行情判断，不加买卖建议。

---

## 四、A 轨 — 今日社媒热度日报

### 触发时间
每天 **09:30 UTC+8** 定时执行。

### 数据来源
- Social Hype Leaderboard：BSC（chainId=56）+ Base（chainId=8453）+ Solana（chainId=CT_501）三链全拉
- 昨日 Top 10 快照文件（见第九节）

### 内容生成逻辑
1. 三链合并后按 `socialHypeInfo.socialHype` 降序排列
2. Tier 1 在同等热度区间优先展示（热度差距 <10% 时 Tier 1 优先）
3. 取 Top 3 作为主体内容
4. 用 `socialSummaryBriefTranslated` 生成每条代币的一句话描述
5. LLM 从 Top 5 的 `socialSummaryDetailTranslated` 提炼「今日叙事主线」一句话（≤20 字）
6. 与昨日快照做 diff：新上榜 = 今日 Top 10 中昨日 Top 10 不含的；已下榜 = 昨日 Top 10 中今日 Top 10 不含的
7. 保存当日 Top 10 为新快照，覆盖昨日文件（见第九节快照格式）

### 帖子模板

```
📅 今日社媒热度日报

热度 Top 3：

$XXX · 正面情绪 · 24h +X%
[一句话社区讨论焦点]

$YYY · 负面情绪 · 24h -X%
[一句话]

$ZZZ · Binance Alpha · 中性情绪
[一句话]

今日叙事主线：[LLM 提炼，≤20 字]

---

🆕 新上榜：$AAA、$BBB
📉 已下榜：$CCC、$DDD
（无新上榜 / 无已下榜时省略对应行）

---

查看完整社媒热度排行 👉 [Social Hype 链接]
#加密市场热点
```

**Tier 标签规则**：
- Tier 2（Alpha）在代币行显示「Binance Alpha」标签
- Tier 1（期货）不显示标签（主站用户默认熟知）
- Tier 3（meme）不显示标签

### 风格要求
简报式，结构清晰，不需要口语化，不喊单，不预测价格。

### 重跑行为
若当日 09:30 脚本因故失败后手动重跑，检查快照文件的 `date` 字段：若已是今日日期，跳过 diff 逻辑，直接用已存在的快照。避免重复覆盖导致 diff 结果失真。

---

## 五、B 轨 — 热点叙事帖

### 触发逻辑
与 A 轨同时运行评估（09:30），以及 C 轨每次异动检测时也顺带评估。

**LLM 决策框架**：输入 Top 5 代币的全量数据，让 LLM 按以下规则打分：

| 信号 | 权重说明 |
|------|---------|
| `socialSummaryDetail` 有具体事件 / KOL 观点 / 项目进展 | 强正信号 |
| Sentiment 明确 Positive 或 Negative（非 Neutral） | 强正信号 |
| 同一代币/叙事跨链多次出现 | 强正信号 |
| Tier 1 或 Tier 2 代币 | 正信号 |
| 24h 价格变动绝对值 >15% 且情绪方向一致 | 正信号 |
| Summary 内容平淡、无具体事件 | 否决信号 |

**硬规则**：Tier 3 代币若其他信号不足 3 个，不触发 B 轨。

**LLM 输出格式（JSON）**：
```json
{
  "should_post": true,
  "token": "$XXX",
  "reason": "一句话理由",
  "content": "完整帖子正文（含结尾链接）"
}
```

若 `should_post: false`，跳过 B 轨，不发帖。

### 帖子模板

```
我发现 $XXX 今天的热度有点不寻常。

[为什么不寻常：数据 + 社媒异常的具体表现]

社区里有 KOL 在讨论 [...]，角度是 [...]。
我觉得值得关注的点是 [观察，不是结论]。

还在观察中，但热度在这个时间出现挺有意思的。

查看完整社媒热度排行 👉 [Social Hype 链接]
#XXX
```

### 风格要求
第一人称，「我有一个发现」视角，好奇而非断言，不做价格预测，不喊单。

---

## 六、C 轨 — 期货短时异动分析

### 触发逻辑
轮询频率：**每 30 分钟**检测所有 USDT-M 永续合约。

异动判断条件（需同时满足）：
- `volume_1h > 3 × (volume_24h ÷ 24)`，其中 `volume_1h` 取最近 1 根 1h K 线的成交量，`volume_24h` 来自 `/fapi/v1/ticker/24hr` 的 `volume` 字段
- 24h 价格变动绝对值 >5%，取自 `/fapi/v1/ticker/24hr` 的 `priceChangePercent` 字段

### 数据来源（fapi.binance.com）

| 数据 | API | 关键字段 |
|------|-----|--------|
| 1h K 线成交量 | `GET /fapi/v1/klines?symbol=XXXUSDT&interval=1h&limit=2` | 最近完整 K 线的 volume（index=0 为当前未完成，index=1 为上一根完整） |
| 24h 统计 | `GET /fapi/v1/ticker/24hr?symbol=XXXUSDT` | `volume`、`priceChangePercent` |
| 持仓量 | `GET /fapi/v1/openInterest?symbol=XXXUSDT` | `openInterest` |
| 资金费率 | `GET /fapi/v2/premiumIndex?symbol=XXXUSDT` | `lastFundingRate` |
| 全局多空比 | `GET /futures/data/globalLongShortAccountRatio?symbol=XXXUSDT&period=1h` | `longShortRatio` |

**Social Hype 联动**：检查该代币是否出现在当日已拉取的 Social Hype 数据缓存中（缓存在 A 轨拉取后保存，C 轨复用），若有则融入社媒情绪描述。

### 帖子模板

```
$XXX 刚出现了比较明显的异动。

过去一小时成交量是日均的 Nx，持仓量[上涨/下降] X%，
资金费率 X%——[一句话解读，例：这个组合通常意味着有
资金在入场，而不是在轧空]。

[若有 Social Hype 数据]
社媒面上，[一句话概括社区情绪方向]。

多方逻辑是 [...]，需要注意的是 [风险点或反驳信号]。

查看完整社媒热度排行 👉 [Social Hype 链接]
#XXX
```

### 风格要求
KOL 分析师语气，数据融入叙事而非列清单，有明确观察，无买卖建议。

---

## 七、B + C 合并规则

若同一代币在同一评估周期内**同时**触发 B 轨（LLM 判断值得发）和 C 轨（期货异动），合并为一条帖子发布，模板如下：

```
$XXX 今天社媒和盘面都出现了异动。

社媒面：[B 轨叙事内容，2-3 句]

盘面：过去一小时成交量是日均的 Nx，持仓量[↑/↓]，
资金费率 X%——[一句话解读]。

两个信号同时出现，值得关注。[不喊单，不预测价格]

查看完整社媒热度排行 👉 [Social Hype 链接]
#XXX
```

---

## 八、防重复规则

| 规则 | 说明 |
|------|------|
| **同代币 4h 冷却** | 任意轨道发帖后，该代币 4h 内不再触发 B/C 轨 |
| **A 轨不受冷却限制** | 日报固定发出 |
| **A 轨触发 B/C 冷却** | A 轨发出后，日报中出现的代币 4h 内不触发 B/C（避免信息重复） |
| **冷却豁免** | 若 C 轨检测到成交量倍数 >5x（超强异动），忽略 A 轨触发的冷却，允许单独发 C 轨帖 |
| **每日总帖数上限** | 全天最多发 **10 条**；接近上限时优先保留 A 轨（1 条）+ C 轨强异动，B 轨降优先级 |

---

## 九、LLM 集成规范

**使用模型**：Claude claude-sonnet-4-6（主流程）。

**调用方式**：通过 Claude API，结构化 prompt + JSON 输出模式。

**各轨 Prompt 结构**：

```
系统角色：你是一个加密货币市场内容分析师，负责判断是否值得发帖
         以及撰写发帖内容。风格：KOL 分析师，有观点，不喊单，不预测价格。

用户输入：[代币数据 JSON + 明确的任务说明]

输出格式：严格 JSON，字段见各轨定义
```

**B 轨 LLM 失败处理**：若 LLM 调用失败或返回格式错误，跳过本次 B 轨，记录日志，不阻塞 A/C 轨。

**C 轨 LLM**：异动确认后，LLM 仅负责生成帖子文案，判断逻辑由代码硬规则完成（不依赖 LLM 决策是否异动）。

---

## 十、快照格式

昨日榜单快照存储为本地 JSON 文件，路径待定（见第十二节待确认项）。

文件格式：
```json
{
  "date": "2026-03-25",
  "top10": [
    { "symbol": "XXX", "rank": 1, "socialHype": 12345, "tier": 1 },
    { "symbol": "YYY", "rank": 2, "socialHype": 9800, "tier": 3 },
    ...
  ]
}
```

**重跑保护**：脚本启动时检查快照 `date` 字段。若已是今日日期，diff 逻辑跳过，使用现有快照数据。

---

## 十一、错误处理

| 场景 | 处理方式 |
|------|---------|
| Social Hype API 在 09:30 返回异常 | 重试 3 次（间隔 30s），仍失败则跳过当日 A 轨，记录告警日志 |
| Square API 发帖失败（网络错误） | 重试 2 次（间隔 10s），仍失败则记录日志，不再重试 |
| Square API 返回 20002（敏感词） | 不重试，记录完整帖子内容供人工排查 |
| Square API 返回 220009（达到日限制） | 停止当日所有后续发帖，记录告警 |
| Futures API 返回空数据 | 跳过当次 C 轨检测，下一轮正常继续 |
| LLM 调用失败 | B 轨跳过本次；C 轨用固定模板降级生成（不调用 LLM，仅填充数据） |
| Social Hype 链接触发 Square 20041（URL 风险） | 在首次发帖前人工测试链接是否可用，不可用则从帖子中移除该行 |

---

## 十二、语言与合规要求

- **不使用「链上」「DEX」**（面向主站用户，削弱可信度）
- **「Web3」可使用**（已是主流术语，不刻意回避）
- **不喊单**，不预测价格，不使用「必涨」「强烈推荐」等表述
- **Tier 3（普通 meme）**：语气更谨慎，只描述社区热度现象，不做行情判断

---

## 十三、发布时间总览

| 轨道 | 发布时间（UTC+8）| 触发方式 |
|------|----------------|--------|
| A 轨 | 每天 09:30 | 定时 |
| B 轨 | 有热点随时发 | LLM 综合判断 |
| C 轨 | 异动出现时（每 30 分钟检测） | 数据阈值触发 |

---

## 十四、待确认项

- [ ] Social Hype 功能页完整 URL（帖子结尾链接），需测试是否触发 Square 20041
- [ ] Square OpenAPI Key 配置
- [ ] 快照文件存储路径（建议：与现有 `topic_rush_*.py` 同目录）
- [ ] 每日 Square API 发帖上限具体数值（当前假设为 10，需向 Square 侧确认）
- [ ] C 轨轮询是否集成进现有 `topic_rush_monitor.py` 或作为独立进程运行
