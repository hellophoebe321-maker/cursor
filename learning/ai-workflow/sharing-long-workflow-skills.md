# 长工作流 Skill：Superpower + GSD

## 一、为什么需要长工作流 Skill

**普通 AI 对话是"一次性"的**：每次都要重新交代上下文，复杂任务拆不开、接不上，质量随着对话变长而下降。

长工作流 Skill 解决两件事：

- **探索**：需求模糊时，帮你把"我想做什么"问清楚、设计好
- **规范执行**：把整体的办事步骤和编码流程结构化，AI 不再自由发挥，而是按节点推进

---

## 二、Superpower（Brainstorming Skill）

### 工作流

```
探索项目上下文
    ↓
启动 Visual Companion（浏览器 mockup 协作）
    ↓
逐一提问（每次只问一个）
    ↓
提出 2-3 个方案 + 取舍 + 推荐
    ↓
逐段展示设计，逐段 approve
    ↓
写 Spec 文档 → .superpowers/specs/YYYY-MM-DD-<topic>-design.md
    ↓
Sub-agent Spec Review（自动复检，最多3轮）
    ↓
触发 writing-plans → 生成实现计划 .md
    ↓
触发 executing-plans → sub-agent 执行
```

**Visual Companion 是最大亮点**：AI 在本地起一个 HTTP 服务器，把 mockup、架构图、方案对比实时渲染到浏览器里。你点击选项，选择结果被写入 `.events` 文件，AI 下一轮自动读取。

适合用浏览器的问题：UI 布局选择、架构图、设计方案对比
适合用文字的问题：需求范围确认、技术方案选型、权衡讨论

---

## 三、GSD（Get Shit Done）

### 核心问题：长任务跑着跑着就"跑歪了"

AI 在处理复杂任务时有一个固有缺陷：**任务越长，质量越难保证**。你可能有过这种体验——让 AI 做一个比较大的功能，做到一半它开始忘记前面的约束，或者越写越偏。

GSD 的解法不是修补这个问题，而是**从产品设计上绕过它**：把一个大任务切成一个个有明确完成标准的小任务，每个小任务都在干净的状态下独立完成。所有的上下文、需求、进度，全部写进结构化文件（`PROJECT.md` / `REQUIREMENTS.md` / `STATE.md`）而不是依赖对话记忆。这样即使中途断掉，下次接着跑也不会跑偏。

### 工作流（串行推进，用 `/gsd:next` 自动接力）

```
/gsd:new-project     → 访谈需求，生成项目文档
/gsd:discuss-phase N → 确认实现偏好
/gsd:plan-phase N    → 生成原子任务计划
/gsd:execute-phase N → 按依赖顺序执行，每个 task 立即 git commit
/gsd:verify-work N   → 用户验收，失败自动修复
/gsd:ship N          → 生成 PR
```

每个阶段都有明确的输入和输出，可以随时中断、随时接续。日常只需要用 `/gsd:next`，它会自动判断当前该走哪一步。

执行阶段支持并行：没有依赖关系的任务同时跑，有依赖的按顺序等待，整个过程不需要人工干预。

---

## 四、核心对比与组合使用

### 对比

| | Superpower | GSD |
|---|---|---|
| 起点 | 模糊想法 | 方向明确，要落地 |
| 核心输出 | Spec.md + 实现计划 | 代码 + Git commits + PR |
| 人机协作密度 | 高（每个问题都要回答） | 低（可以全程自动跑） |
| 适合规模 | 中等复杂，需要探索 | 大规模工程，步骤清晰 |

**心智模型**：
- Superpower = 产品顾问："先想清楚再动手"
- GSD = 工程 lead："需求定好，交给我，你只做验收"

### 组合使用

```
[Superpower] 想清楚
  brainstorm → spec.md → implementation-plan.md
                    ↓
[GSD] 做出来
  /gsd:new-project（喂入 spec.md）→ discuss → plan → execute → verify → ship
```

**⚠️ 重要：不要全局安装 GSD**

GSD 安装时，建议**按项目安装**，不要 `-g` 全局安装。GSD 会注入一套 `/gsd:*` slash command，全局安装后所有项目都会载入，容易与已有的 Skill 产生冲突。

```bash
# 在项目目录下按需安装
cd your-project
npx get-shit-done-cc@latest
```
