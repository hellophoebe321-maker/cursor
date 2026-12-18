---
name: session-wrapup
description: >-
  End-of-session wrap-up workflow. Summarizes new discoveries about the user and
  key stakeholders, updates the global user profile (~/.gemini/config/GEMINI.md)
  and relevant workspace project docs in /Users/phoebe/Desktop/Cursor, prepares
  Todoist task updates, and syncs changes to GitHub after user confirmation.
  Trigger when the user says "收尾", "wrap up", "session close", or asks to
  summarize and sync the conversation.
---

# Session Wrap-Up Skill

当用户触发“收尾 / wrap up”时，按以下 4 步执行，**严格遵循“先出变更清单 -> 用户确认 -> 再执行写入、GitHub 同步和 Todoist 更新”**的原则。

## 默认路径与约定
- **全局个人画像（Global Rule）**：`/Users/phoebe/.gemini/config/GEMINI.md`
- **工作区与 GitHub 仓库**：`/Users/phoebe/Desktop/Cursor`（remote: `origin`）
- **Stakeholder 档案**：`/Users/phoebe/Desktop/Cursor/_system/stakeholders.md`（若不存在则按需创建）
- **项目文档目录**：根据本次对话主题，定位 `/Users/phoebe/Desktop/Cursor` 下对应的 `work/`、`side-projects/`、`job-search/`、`learning/` 等目录中的相关文档。
- **Todoist 脚本**：`/Users/phoebe/.gemini/config/skills/session-wrapup/todoist_sync.py`（基于 Todoist `api/v1`，支持 `--project` 别名：`work` = BW Work / `life` = Life Admin / `side` = Side Projects / `growth` = Growth）

---

## Step 1: 复盘本次对话，提炼 4 类变更

梳理当前对话（必要时可结合用户指定的其他对话），整理以下 4 个维度的增量信息（只提炼**新增或有变化**的内容，避免重复堆砌）：

1. **个人画像更新（同步至 `GEMINI.md`）**
   - 新明确的工作偏好、沟通风格、决策标准、关注方向、常用工具或踩坑经验。
2. **关键 Stakeholder 发现（同步至 `_system/stakeholders.md`）**
   - 对话中涉及的关键人物（如面试官、HR、合作方、团队成员、KOL 等）的背景、关注点、沟通风格、关键承诺或后续跟进点。
3. **相关项目文档更新**
   - 本次对话产出的结论、方案、调研数据、进度状态，分别应更新到工作区哪几个具体文件。
4. **Todoist 待办变更**
   - **新增任务**：本次对话产生的明确 Action Items（含建议截止日期与优先级）。
   - **完成/更新任务**：本次对话中已经完成或状态变化的既有任务。

---

## Step 2: 输出《收尾变更清单》并等待用户确认

用简洁的表格/要点形式向用户展示拟执行的全部变更：

- **① 全局画像 (`GEMINI.md`)**：列出具体新增/修改条目（若无则写“无变更”）。
- **② Stakeholder 档案**：列出涉及人物及新增记录（若无则写“无变更”）。
- **③ 项目文档**：列出文件路径 + 拟更新摘要。
- **④ Todoist 变更**：列出拟新增 / 拟勾选完成的任务清单。
- **⑤ GitHub 同步**：列出拟提交的文件范围与建议的 `commit message`。

> **重要**：在用户回复确认（或指出删改意见）之前，**不要**执行写入、`git push` 或调用 Todoist API。

---

## Step 3: 执行更新与同步（用户确认后）

按确认后的清单依次执行：

1. **更新个人画像**：编辑 `/Users/phoebe/.gemini/config/GEMINI.md`，保持结构清晰、精炼。
2. **更新 Stakeholder 与项目文档**：写入或编辑 `/Users/phoebe/Desktop/Cursor` 下的对应文档。
3. **同步到 GitHub**：
   - 在 `/Users/phoebe/Desktop/Cursor` 中检查 `git status`。
   - 仅 `git add` 本次收尾确认要提交的文件（避免误提交无关的未跟踪文件或敏感凭据）。
   - 执行 `git commit -m "<confirmed message>"` 并 `git push origin HEAD`。
4. **更新 Todoist**：
   - 使用 `python3 /Users/phoebe/.gemini/config/skills/session-wrapup/todoist_sync.py` 执行任务新增或完成操作。
   - 若尚未配置 `TODOIST_API_TOKEN`（环境变量或同目录 `.env` 文件），提醒用户配置方式，并将最终待办清单以易复制格式输出。

---

## Step 4: 输出收尾结果汇总

简明汇报每一步的执行结果（含更新的文件链接、Git commit hash / push 状态、Todoist 操作结果）。
