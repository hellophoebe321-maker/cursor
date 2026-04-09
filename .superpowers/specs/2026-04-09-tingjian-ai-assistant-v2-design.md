# 听见 AI 助手 v2：需求状态更新 + 跨会议争议追踪

> 扩展 tingjian AI 助手 tab，在现有 Todoist/Jira/Stakeholder 提取基础上，新增两个能力。

## 1. 架构决策

**单次 LLM 调用**：现有 `analyze_meeting()` 的 prompt 扩展，JSON 输出增加两个字段。不增加额外 LLM 调用或按钮。用户点「AI 分析」一次拿到所有结果。

**额外上下文注入**：后端在调用 LLM 前，读取 `requirements.md` 当前内容和 `controversies` 表历史记录，拼入 system prompt 的补充 section。

**JSON 截断防御**：DeepSeek 的 `max_tokens` 是硬上限。如果输出被截断，`json.loads()` 会失败。新增截断恢复逻辑：尝试修复常见的截断模式（缺少闭合括号），若修复后仍无法解析则抛出错误让用户重试。详见 §1.1。

### 1.1 截断恢复策略

`analyze_meeting()` 中 `json.loads()` 失败后，执行以下步骤：

1. **尝试修复截断 JSON**：逐步追加 `]`、`}`，每追加一个字符后尝试 `json.loads()`。最多追加 10 个字符。
2. **如果修复成功**：使用修复后的 JSON，但将缺失的字段填充为空数组/对象。
3. **如果仍然失败**：抛出 `ValueError("LLM 返回格式错误，请重试")`（与现有行为一致）。

这是一个尽力而为的防御措施，不保证恢复所有情况。

## 2. 需求状态自动更新

### 2.1 LLM 输出

`analyze_meeting()` 返回的 JSON 新增 `requirements_updates` 字段：

```json
{
  "requirements_updates": [
    {
      "jira_key": "W3W-37108",
      "field": "eta",
      "old_value": "4/5",
      "new_value": "4/9",
      "source_quote": "Jackson: 目标4/9上线",
      "confidence": "high"
    }
  ]
}
```

字段说明：
- `jira_key`：需求的 Jira key（从 requirements.md 匹配），**不可为 null**（见 §2.1.1）
- `field`：变更字段，枚举 `eta` / `status` / `owner` / `scope` / `priority`
- `old_value`：从 requirements.md 读到的当前值
- `new_value`：会议中提到的新值
- `source_quote`：原文引用
- `confidence`：`high`（明确说了日期/状态）/ `low`（推测性的）

#### 2.1.1 jira_key 为 null 的处理

**设计决策**：`jira_key` 不允许为 null。Prompt 指示 LLM 只输出 `requirements.md` 中已有的需求变更。如果会议中提到的需求不在 requirements.md 中，LLM 不输出该条。原因：

- 新需求没有可写入的目标位置（requirements.md 中的 block 结构复杂，自动创建容易出错）
- 新需求通常会通过 Jira 卡片单独跟进，不需要写入 requirements.md
- 减少 LLM 幻觉风险

### 2.2 Prompt 补充

在 system prompt 末尾追加：

```
---以下是当前需求状态（requirements.md），如果会议中有人提到已有需求的 ETA、状态、负责人等变更，请在 requirements_updates 中输出具体 diff。只输出 requirements.md 中已有 Jira key 的需求，不要输出新需求---
{requirements_md_content}
```

#### 2.2.1 requirements.md 截断策略

requirements.md 内容截断到 4000 字符。截断方式：

1. 按 section 优先级截断：`🔵 开发中` > `🔍 调研中` > `📌 长期 / 战略` > `🟢 已上线` > `⚪ 暂停 / Backlog`
2. 优先保留前面的 section（开发中的需求最相关）
3. 从后往前逐个 section 移除，直到总字符数 ≤ 4000
4. 如果单个 section 就超过 4000 字符，按需求 block 顺序截断（保留前面的 block）

### 2.3 后端 Validation

`assistant.py` 新增 `_validate_requirements_updates()` 函数，与现有 `_validate_todoist()` 等保持一致的防御模式：

```python
def _validate_requirements_updates(items):
    if not isinstance(items, list):
        return []
    valid = []
    for item in items:
        if not isinstance(item, dict):
            continue
        jira_key = (item.get("jira_key") or "").strip()
        field = (item.get("field") or "").strip()
        new_value = (item.get("new_value") or "").strip()
        if not jira_key or not field or not new_value:
            continue
        if field not in ("eta", "status", "owner", "scope", "priority"):
            continue
        valid.append({
            "jira_key": jira_key,
            "field": field,
            "old_value": (item.get("old_value") or "").strip() or None,
            "new_value": new_value,
            "source_quote": item.get("source_quote") or None,
            "confidence": item.get("confidence", "low"),
        })
    return valid
```

### 2.4 后端 Execute API

`POST /api/meetings/{meeting_id}/execute/requirements`

Request body:
```json
{
  "jira_key": "W3W-37108",
  "field": "eta",
  "old_value": "4/5",
  "new_value": "4/9"
}
```

逻辑：
1. **获取写锁**：使用模块级 `threading.Lock()`（`_requirements_file_lock`），确保同一时间只有一个请求修改 requirements.md
2. 读取 `REQUIREMENTS_MD_PATH`（config.py 新增，指向 memory 目录下的 `product/requirements.md`）
3. 查找包含 `jira_key` 的需求 block
4. **乐观锁校验**：在该需求 block 中找到 `field` 对应的当前值，与请求中的 `old_value` 比较。如果不匹配，返回 `409 Conflict`：`{"error": "文件已被修改", "current_value": "..."}`
5. 替换为 `new_value`
6. 写回文件
7. 释放锁
8. 返回 `{ "ok": true, "diff": "..." }`（diff 是修改前后的文本差异）

错误码：
- `404`：jira_key 未找到
- `409`：old_value 与当前文件值不匹配（并发修改）
- `500`：文件读写错误

### 2.5 Undo API

`DELETE /api/meetings/{meeting_id}/undo/requirements`

Request body:
```json
{
  "jira_key": "W3W-37108",
  "field": "eta",
  "old_value": "4/5",
  "new_value": "4/9"
}
```

逻辑：与 execute 相同，但方向反转（将 `new_value` 替换回 `old_value`）。同样使用写锁和乐观锁校验（校验当前值 == `new_value`）。

**Undo 深度**：单层。只能撤销最近一次 execute。如果用户执行了 A→B 再执行 B→C，undo 只能 C→B，不能直接回到 A。这是可接受的简化——用户可以手动编辑 requirements.md 进行深层恢复。

### 2.6 前端卡片

在 AI 助手 tab 中，requirements_updates 渲染为独立卡片区域（在 Todoist 卡片下方）：

- badge 标签：`需求更新`（区别于 Todoist badge）
- 显示：jira_key + field + `old → new` + 来源引用
- 按钮：「执行更新」→ 弹出 `appConfirm()` 确认对话框（显示 diff 预览）→ 确认后调 API → 「已更新 ✓」+ 撤销按钮
- confidence=low 的卡片带虚线边框提示
- **409 处理**：如果 execute 返回 409，在卡片上显示「文件已变更，当前值: xxx」，隐藏执行按钮

## 3. 跨会议争议追踪

### 3.1 数据模型

新增 `controversies` 表：

| 字段 | 类型 | 说明 |
|------|------|------|
| id | TEXT (UUID) | 主键 |
| topic | TEXT | 争议主题（一句话概括） |
| sides_json | TEXT | JSON array，各方立场（历史累计） |
| resolved | BOOLEAN | 是否已解决 |
| resolution | TEXT | 解决方案（resolved=true 时填写） |
| meeting_ids_json | TEXT | JSON array，关联的会议 ID |
| first_seen | DATETIME | 首次出现时间 |
| last_seen | DATETIME | 最近出现时间 |

### 3.2 LLM 输出

`analyze_meeting()` 返回的 JSON 新增 `controversy_tracker` 字段：

```json
{
  "controversy_tracker": [
    {
      "topic": "Topic Rush 重心放 INFRA 还是直接业务指标",
      "sides": ["Jackson 认为应该先做 INFRA", "Phoebe 认为应该直接看商业数据"],
      "resolved": false,
      "matches_existing_id": "a1b2c3d4-..."
    }
  ]
}
```

**匹配策略**（解决 reviewer #5）：

- LLM 通过 `matches_existing_id` 返回匹配的争议 UUID（不是 topic 字符串）
- 注入 prompt 时，每条争议带 `id` 字段（见 §3.3）
- LLM 根据语义判断是否匹配，如果匹配则填写对应 `id`；不匹配填 `null`
- Python 后处理通过 UUID 精确查找 DB 记录，避免字符串模糊匹配

### 3.3 Prompt 补充

在 system prompt 末尾追加：

```
---以下是历史未解决争议列表，如果本次会议讨论到相同话题请在 matches_existing_id 中填写对应 id，否则填 null---
id: a1b2c3d4-... | topic: Topic Rush 方向之争 | sides: Jackson-INFRA vs Phoebe-商业数据 | 首次: 2026-03-15 | 持续: 3周
id: e5f6g7h8-... | topic: 代币详情页改版优先级 | sides: PM-紧急 vs FE-排期不够 | 首次: 2026-04-01 | 持续: 1周
```

controversies_list 截断到 1000 字符。最多注入 20 条未解决争议。

### 3.4 后端 Validation

`assistant.py` 新增 `_validate_controversy_tracker()` 函数：

```python
def _validate_controversy_tracker(items):
    if not isinstance(items, list):
        return []
    valid = []
    for item in items:
        if not isinstance(item, dict):
            continue
        topic = (item.get("topic") or "").strip()
        if not topic:
            continue
        valid.append({
            "topic": topic,
            "sides": item.get("sides", []) if isinstance(item.get("sides"), list) else [],
            "resolved": bool(item.get("resolved")),
            "matches_existing_id": (item.get("matches_existing_id") or "").strip() or None,
        })
    return valid
```

### 3.5 后端 Post-process

LLM 返回 `controversy_tracker` 后，Python 代码在 `analyze_meeting()` 中做后处理：

1. 对每条争议：
   - 如果 `matches_existing_id` 非空：
     - 通过 UUID 查询 `controversies` 表
     - 如果找到：追加当前 meeting_id 到 `meeting_ids_json`，更新 `last_seen`
     - **sides 合并策略**：将新 `sides` 数组 append 到现有 `sides_json` 数组末尾，保留历史立场的时间线。不去重——同一个人在不同会议的立场可能有微妙变化，保留全部有助于看演变。
     - 如果 UUID 查不到（LLM 幻觉了一个 ID）：视为新争议，走 insert 路径
   - 如果 `matches_existing_id` 为空：插入新记录（生成新 UUID）
2. 对每条经过后处理的争议，在返回给前端的数据中附加 `controversy_id`（DB 中的 UUID），用于前端渲染历史 badge

**返回给前端的 controversy_tracker 格式**（post-process 后）：

```json
{
  "controversy_tracker": [
    {
      "controversy_id": "a1b2c3d4-...",
      "topic": "...",
      "sides": ["..."],
      "resolved": false,
      "is_recurring": true,
      "weeks_active": 3,
      "first_seen": "2026-03-15"
    }
  ]
}
```

### 3.6 analysis_json 存储

`controversy_tracker`（post-process 后的版本，含 `controversy_id`）存储在 `analysis_json` 中，与 todoist/insights 并列。

**为什么同时存 analysis_json 和 controversies 表**：

- `controversies` 表：跨会议的持久化存储，用于注入 prompt 和争议管理
- `analysis_json.controversy_tracker`：记录本次会议识别出哪些争议、当时的 sides 是什么、`controversy_id` 是什么。重新加载会议详情时，前端从 `analysis_json` 读取本次会议的争议，通过 `controversy_id` 关联到 DB 获取最新的 `weeks_active` / `resolved` 状态

### 3.7 前端展示

在**洞察 tab**（不是 AI 助手 tab）的争议 section 增强：

- 现有的 `insights.controversy` 仍然展示单次会议的争议
- 在每条争议下方，使用 `controversy_id` 查询争议详情（通过 `analysis_json.controversy_tracker` 中预存的 `is_recurring` 和 `weeks_active`），如果 `is_recurring=true`，显示标签：`🔥 持续 N 周未解决`
- 争议卡片右上角增加「已解决」按钮 → 点击弹出 `appPrompt("请输入解决方案")` 对话框 → 调 API 更新 resolved=true + resolution
- 已解决的争议灰色展示，不显示🔥标签

**数据关联方式**（解决 reviewer #11）：

加载洞察 tab 时，前端从 `analysis_json` 读取 `controversy_tracker`，其中每条已有 `controversy_id`、`is_recurring`、`weeks_active`。不需要额外 API 调用或模糊匹配。如果用户点了「已解决」，POST 到 `/api/controversies/{id}/resolve`，成功后本地更新 UI 状态。

**向后兼容**：如果 `analysis_json` 中不存在 `controversy_tracker`（v2 上线前分析的旧会议），跳过持续追踪 badge，仅展示 `insights.controversy` 原始列表。

API：
- `POST /api/controversies/{id}/resolve` — body: `{"resolution": "..."}`，标记已解决
- `GET /api/controversies?resolved=false&limit=50` — 获取未解决争议列表（带分页上限，供洞察 tab 查询和 prompt 注入）

### 3.8 Token 预算

当前 `max_tokens=3000`，新增两个字段后预估需要 4000-4500。调整为 `max_tokens=4500`。

注入的额外上下文（requirements.md ≤4000 chars + controversies ≤1000 chars）约增加 2000 input tokens。

截断防御见 §1.1。

## 4. 文件变更清单

| 文件 | 变更 |
|------|------|
| `models/controversy.py` | 新建 — Controversy SQLAlchemy model |
| `database.py` | import Controversy model（auto-create table） |
| `config.py` | 新增 `REQUIREMENTS_MD_PATH` |
| `services/assistant.py` | 扩展 prompt + `max_tokens` 3000→4500 + 新增 `_validate_requirements_updates()` / `_validate_controversy_tracker()` + post-process controversy matching + 截断恢复逻辑 |
| `routers/meetings.py` | 新增 execute/requirements + undo/requirements endpoints（含写锁 + 乐观锁） |
| `routers/controversies.py` | 新建 — resolve + list endpoints |
| `main.py` | 注册 controversies router |
| `static/index.html` | AI 助手 tab 渲染 requirements 卡片（含 409 处理）；洞察 tab 争议增强（`appPrompt` 替代 `window.prompt`） |

## 5. 不变的部分

- 现有 todoist/stakeholder/jira/insights 输出格式不变
- AI 助手 tab 仍以 Todoist 卡片为主体
- 一次 LLM 调用，不增加额外按钮
- 洞察 tab 现有的发言分布/时间轴/金句等 section 不变
