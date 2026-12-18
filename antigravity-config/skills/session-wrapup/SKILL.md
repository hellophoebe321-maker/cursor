---
name: session-wrapup
description: >-
  End-of-session wrap-up workflow. Captures user preferences expressed or
  revealed during the conversation (explicit statements, corrections, rejected
  suggestions, repeated patterns) and writes them to the global profile
  (GEMINI.md) or the relevant skill; also syncs work stakeholders, project docs
  in the Cursor workspace, Todoist tasks, and GitHub after user confirmation.
  Trigger when the user says "收尾", "wrap up", "wrapup", "session close",
  "总结一下这次对话", "同步一下", or asks to summarize and sync the conversation.
---

# Session Wrap-Up Skill

当用户说「收尾 / wrap up」时，**直接执行本流程，不要反问“收尾哪个 skill / 哪件事”**。
核心原则：**先出变更清单 → 用户确认 → 再写入、同步 GitHub、更新 Todoist**。

## 默认路径与约定

| 用途 | 路径 |
|---|---|
| **全局个人画像（源文件，git 跟踪）** | `/Users/phoebe/Desktop/cursor/antigravity-config/GEMINI.md`（软链到 `~/.gemini/config/GEMINI.md`，**永远编辑源文件**） |
| **工作区 / GitHub 仓库** | `/Users/phoebe/Desktop/cursor`（remote: `origin`） |
| **工作 Stakeholder** | `people/work/stakeholders.md`（只记职场/求职/行业联系人，严禁混入 `people/friends/`） |
| **朋友档案** | `people/friends/`（由 `friend-profiler` skill 管理，收尾时只做增量同步） |
| **Skills** | 全局：`antigravity-config/skills/<name>/SKILL.md`；工作区：`.agents/skills/<name>/SKILL.md` |
| **项目文档** | 按主题定位 `work/`、`side-projects/`、`job-search/`、`learning/` 下的相关文件 |
| **Todoist 脚本** | 本 skill 目录下的 `todoist_sync.py`（Todoist `api/v1`，`--project` 别名：`work` = BW Work / `life` = Life Admin / `side` = Side Projects / `growth` = Growth） |

---

## Step 0: 环境自检（10 秒）

- 检查 `~/.gemini/config/GEMINI.md` 和 `~/.gemini/config/skills/session-wrapup` 是否为指向工作区的软链。
- 若缺失 → 在变更清单里提示运行 `bash antigravity-config/setup-new-mac.sh`（否则全局画像与自定义 skill 不会被加载）。

---

## Step 1: 复盘对话，提炼 5 类增量

只提炼**新增或有变化**的内容；已在目标文件中存在的不重复写。
若当前对话几乎没有内容，先读 `git status` 查看今天未提交的产出，并询问是否需要结合其他对话。

### 1.1 偏好捕捉（最重要，逐条扫描）

按以下信号逐轮扫描用户消息：

| 信号类型 | 识别方式 | 示例 | 置信度 |
|---|---|---|---|
| **明确声明** | 「我喜欢 / 不要 / 以后都 / 默认 / 记住」 | 「以后表格优先」 | 高 → 直接列入 |
| **纠正** | 用户否定或改写了 Agent 的做法 | 「不是这个意思，我是想…」 | 高 → 提炼成通用规则 |
| **拒绝 / 删改建议** | 用户拒绝方案、删掉某部分 | 「这段不用写」 | 中 → 列入并标注语境 |
| **重复模式** | 同类要求在对话中出现 ≥ 2 次 | 多次要求先给结论 | 中 → 列入 |
| **行为推断** | 只从用户行为中推断出来，用户没说过 | 指令都很短 | 低 → 标「待确认」，不确认不写 |

**偏好落点分流：**

| 偏好性质 | 写入位置 |
|---|---|
| 跨任务通用（沟通风格、输出格式、决策标准、工具习惯、踩坑经验） | `GEMINI.md` 对应小节 |
| 只适用于某个 skill 的流程 | 该 skill 的 `SKILL.md`（相应步骤或「用户偏好」小节） |
| 只适用于某个项目 | 该项目目录下的 README 或相关文档 |

**写入规则：**
- 与已有条目冲突时，**改写旧条目**，不追加矛盾条目；必要时注明「(YYYY-MM 更新)」。
- 每条都要可执行、一句话，例如「复杂任务先给方案再执行」，不要写「用户比较注重效率」这种空话。
- 用户在对话中**已明确要求立刻记住**、且已当场写入的偏好，清单里标「✅ 已写入」，不再重复。

### 1.2 工作 Stakeholder
面试官、HR、合作方、同事、KOL 的背景、关注点、沟通风格、承诺与跟进点 → `people/work/stakeholders.md`。

### 1.3 朋友档案
对话中出现的朋友新事实 → 交给 `friend-profiler` 的规则增量写入 `people/friends/`。

### 1.4 项目文档
本次产出的结论、方案、调研数据、进度 → 具体到文件路径。

### 1.5 Todoist
新增 Action Items（含建议截止日期与优先级），以及已完成或状态有变化的任务。

---

## Step 2: 输出《收尾变更清单》并等待确认

用**一张总表**展示，每类没有变更就写「无变更」：

| # | 类别 | 目标文件 | 拟变更 | 依据（对话原话 / 信号类型） |
|---|---|---|---|---|
| ① | 偏好 → 全局画像 | `GEMINI.md` § 小节 | 新增 / 改写条目 | 「…」/ 纠正 |
| ② | 偏好 → Skill | `xxx/SKILL.md` | | |
| ③ | Stakeholder | `people/work/stakeholders.md` | | |
| ④ | 朋友档案 | `people/friends/xx.md` | | |
| ⑤ | 项目文档 | 路径 | | |
| ⑥ | Todoist | 项目别名 | 新增 / 完成 | |
| ⑦ | GitHub | 文件范围 | commit message | |

- 低置信度（行为推断）的偏好单独列为「待确认」，让用户逐条勾选。
- **隐私检查**：若提交范围包含 `people/friends/` 或联系方式，需提醒仓库是否 private，或建议加入 `.gitignore`。

> **重要**：用户确认（或给出删改意见）之前，**不要**写文件、`git push` 或调用 Todoist API。用户回复「确认 / ok / 可以」即视为全部通过；回复部分编号则只执行这些编号。

---

## Step 3: 执行（确认后）

1. **偏好**：编辑 `antigravity-config/GEMINI.md` 和相关 `SKILL.md`，保持原有结构，精炼不膨胀。
2. **Stakeholder / 朋友档案 / 项目文档**：写入对应文件。
3. **GitHub**：
   - `git status` 查看改动；
   - 只 `git add` 确认过的文件，不提交无关文件或凭据；
   - `git commit -m "<confirmed message>"` 后执行 `git push origin HEAD`。
4. **Todoist**：执行 `python3 <本 skill 目录>/todoist_sync.py ...`；若未配置 `TODOIST_API_TOKEN`（环境变量或同目录 `.env`），提醒配置方式，并把待办清单以易复制的格式输出。

---

## Step 4: 结果汇报

用一张表汇报每项结果：文件链接、commit hash / push 状态、Todoist 结果。偏好类变更要列出**写入后的原文**，方便用户核对措辞。
