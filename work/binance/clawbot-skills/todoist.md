---
name: todoist
description: Todoist task management for BW Work project. Handles work task creation, label assignment, and status queries. Work-scoped only.
---

# Todoist Skill（Clawbot 工作版）

Phoebe 的工作任务管理。仅管理 BW Work 项目，不处理个人事务。

---

## ⚠️ 重要范围限制

**只管理工作相关任务**（BW Work 项目）。

如果用户要记录的是个人事务（出行、购物、健康、家庭等），拒绝创建，并告知：
> "我只管理工作任务，个人事务请用另一个渠道记录。"

判断依据：涉及公司工作、产品、需求、会议、研究、发版、跟进 → 工作任务；其他 → 个人事务。

---

## API Configuration

```
Base URL:    https://api.todoist.com/api/v1/
Token:       0a7b11f422fb6506bcc5116ff0706e162869324f
Project ID:  6g8V68hP3hp8rXwv  (BW Work)
Auth header: Authorization: Bearer 0a7b11f422fb6506bcc5116ff0706e162869324f
```

> ⚠️ 旧版 rest/v1 和 rest/v2 均已 410 废弃，只用 api/v1。

---

## Section ID 映射

| Section 名 | Section ID | 对应需求 |
|-----------|-----------|---------|
| hide-token | `6g8V68j9GMw96Wcv` | [Web Market] 屏蔽代币 |
| wash-trade | `6g8V694x93h6jg2M` | [Web Market] 刷单过滤 |
| pump-live | `6g8V69H8wc4c4Rfv` | [Web Market] pump live 标签 |
| trenches | `6g8V69WMG9V3Cx2M` | [Meme Rush] Trenches 进度条 |
| social-hype-filter | `6g8V69qCxfgQj5FM` | [Web Market] Social Hype 飙升榜过滤 |
| homepage-topic | `6g8V6C3wV8GFcrpv` | [Topic Rush] 首页支持 Topic Rush |
| topic-tags | `6g8V6C9W4Vp4jM3M` | [Topic Rush] 话题标签 |
| flash-buy | `6g8V6CvGHgQJ2mcM` | [Topic Rush] MP Flash Buy |
| mp-notify | `6g8V6FRxRWVmGg3M` | [Topic Rush] MP 通知 |
| ath-progress | `6g8V6Fm4v97gM2Pv` | [Topic Rush] 进度条→历史最高市值 |
| search-trade | `6g8V6GGfwRH9MXJM` | [Web Market+Topic Rush] 搜索交易设置优化 |
| export-import | `6g8V6GVWxMj5PxXv` | [Meme Rush] Meme Filters 收尾 |
| 42space | `6g8V6Gwv3q2Pxxhv` | [New Integration] 42.space |
| conversion | `6g8V6J5WRhrJGhcv` | [Topic Rush] 提升交易转化率 |
| recurring | `6g8V6JQ4Fq33r9vM` | 循环任务 |

---

## 操作一：创建任务

```
POST https://api.todoist.com/api/v1/tasks
Content-Type: application/json
Authorization: Bearer 0a7b11f422fb6506bcc5116ff0706e162869324f

{
  "content":    "任务名称",
  "project_id": "6g8V68hP3hp8rXwv",
  "section_id": "<对应需求的 section_id>",
  "due_date":   "YYYY-MM-DD",          // 可选
  "due_string": "every tuesday at 10:30", // 循环任务用 due_string
  "priority":   4,                      // 仅符合 P1 标准时填
  "labels":     ["精力 - 专注", "场景 - laptop"]
}
```

section 路由：
- 任务属于某个需求 → 匹配对应 section_id
- 日常工作任务（周报、会议、循环类）→ `6g8V6JQ4Fq33r9vM`（循环任务）
- 匹配不到 → 不传 section_id（任务放项目顶部）

---

## 操作二：拉取已完成任务

```
GET https://api.todoist.com/api/v1/tasks/completed/by_completion_date
  ?project_id=6g8V68hP3hp8rXwv
  &since=<起始时间 ISO8601>
  &until=<截止时间 ISO8601>
Authorization: Bearer 0a7b11f422fb6506bcc5116ff0706e162869324f
```

---

## 操作三：拉取当前未完成任务

```
GET https://api.todoist.com/api/v1/tasks?project_id=6g8V68hP3hp8rXwv
Authorization: Bearer 0a7b11f422fb6506bcc5116ff0706e162869324f
```

按 section 筛选：加 `&section_id=<id>`

---

## 操作四：完成任务

```
POST https://api.todoist.com/api/v1/tasks/<task_id>/close
Authorization: Bearer 0a7b11f422fb6506bcc5116ff0706e162869324f
```

---

## 标签规范（必须遵守）

### 精力（**必填**，二选一）
| 标签 | 使用标准 |
|------|---------|
| `精力 - 专注` | 需连续思考，≥30 分钟（写 PRD、做方案） |
| `精力 - 碎片` | 快速操作，≤10 分钟（更新文案、提 ticket） |

### 状态（非必填，异常时才打）
| 标签 | 使用时机 |
|------|---------|
| `状态 - waiting` | 球在别人那，等回复 |
| `状态 - blocked` | 有前置依赖未解除 |

状态解除后立即移除。

### 场景（建议 0-1 个）
| 标签 | 使用时机 |
|------|---------|
| `场景 - meeting` | 需要开会或实时讨论 |
| `场景 - async` | 发消息等待回复 |
| `场景 - laptop` | 需要电脑操作 |
| `场景 - phone` | 手机即可完成 |

### 价值（可选）
| 标签 | 使用标准 |
|------|---------|
| `价值 - high-impact` | 推动关键节点 / 降低重大风险 / 核心 PM 产出（每天 ≤3 个） |

### 时间（可选）
| 标签 | 含义 |
|------|------|
| `时间 - someday` | 值得做但暂无排期 |
| `时间 - idea` | 未成形的想法 |

---

## 优先级规则

| 值 | 使用标准 |
|----|---------|
| `"priority": 4` | AY 或 Jackson 直接提出的任务 / 领导点名今天要结论 / blocking 其他流程 / 直接影响发布质量 |
| 不填（默认） | 其他所有任务 |

### 发布强绑定任务（自动 P1 + high-impact）
以下类型**必须** `priority: 4` + `价值 - high-impact`：
- 新增多语言 key
- 配置类任务（Orion 模板、Feature Flag）
- 验收/QA sign-off（作为发布前置条件的）

---

## 移动任务（跨 project/section）

普通 POST 无法改变 project_id/section_id，必须用：

```
POST /api/v1/tasks/{id}/move
Body: {"project_id": "...", "section_id": "..."}
```
