---
name: task-recorder
description: Screenshot-based task extraction tool. Automatically recognizes text from chat screenshots, group messages, or task lists using OCR and image understanding, then extracts structured work to-do items and saves to Todoist BW Work project.
---

# Task Recorder（Clawbot 工作版）

从截图或转发消息中自动提取工作任务，保存到 Todoist BW Work 项目。

---

## ⚠️ 范围限制

只提取和创建**工作相关任务**。个人事务（出行、购物、健康等）不处理，提取时直接跳过。

---

## 触发场景

- 用户转发截图（群聊消息、会议纪要、白板照片）并说"帮我记一下"
- 用户说"提取任务"、"记任务"、"截图里有 action item"
- 任何包含 action item 的截图场景

---

## 执行步骤

1. **接收截图**（PNG/JPG/WebP）
2. **OCR + 理解内容**，识别其中的 action items
3. **区分归属**：哪些是 Phoebe 要做的，哪些是别人的
4. **展示提取结果**，让用户确认
5. **确认后**，调用 Todoist API 批量创建"我的任务"

---

## 判断树

```
用户发截图 →
  ├─ 群聊消息 → 按人提取 action items
  ├─ 任务列表 / 看板 → 直接解析条目
  ├─ 白板 / 手写 → OCR 识别
  └─ 内容不清 → 向用户确认
```

---

## 输出格式（确认用）

```markdown
## 提取到的任务

### 我的任务（需要 Phoebe 行动）
- [ ] 🔴 [任务描述] | 截止：[日期，如有]
- [ ] 🟡 [任务描述]

### 他人任务（仅供参考，不创建）
- [ ] @[姓名] — [任务描述] | 截止：[日期，如有]
```

---

## 任务归属判断

| 截图中的信号 | 归属 |
|-------------|------|
| "我需要..." / "我来..." / 直接提到 Phoebe | 我的任务 |
| "@XXX 请..." / "XX 来处理" | 他人任务 |
| 指向不明确 | 向用户确认 |

---

## 优先级判断

| 优先级 | 判断依据 |
|--------|---------|
| 🔴 高 | 有明确截止日 / 紧急关键词 / blocking 他人 |
| 🟡 中 | 重要但无硬截止 |
| 🟢 低 | 可推迟，无时间压力 |

---

## Todoist 创建规则

- **只创建我的任务**，他人任务仅展示不写入
- API Token: `0a7b11f422fb6506bcc5116ff0706e162869324f`
- Project ID: `6g8V68hP3hp8rXwv`（BW Work）
- 端点: `POST https://api.todoist.com/api/v1/tasks`
- 默认标签: `精力 - 碎片`（任务明显需要深度思考则用 `精力 - 专注`）
- 有截止日期 → 设 `due_date` 或 `due_string`
- 标签规范详见 `todoist.md`（同目录）
- **创建前先展示确认列表，用户确认后再批量调用 API**

---

## 注意事项

- 保留截图中的原文语言（中文/英文）
- 手写不清晰时，在任务内容后标注"?"
- 不捏造截图中没有的任务细节
