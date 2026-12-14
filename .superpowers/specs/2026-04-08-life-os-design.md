# Life OS - 人生操作系统设计

## 目标

把散落的心智模型收敛为一套极简的根本原则，覆盖认知与行动。大道至简是过程不是起点——系统支持长期探索和精炼。

## 核心文件

**新建文件**：`memory/knowledge/os.md`

### 结构

```
根（Root）：1 句话，所有原则的出发点/世界观锚点

一级原则：上限 10 条
  ├── 一句话陈述
  ├── Why：为什么它从根自然延伸出来
  ├── 展开：链接到 mental-models/ 的具体文档
  └── 反例日志：违反此原则的真实 case（日期 + 一句话 case + 违反哪条 + 后果）

二级原则（可选）：当一级到案例跨度太大时增加
  └── 每条一级下上限 3 条
  └── 结构与一级相同（陈述 / Why / 展开 / 反例日志）

未归位区：暂时无法归入任何原则的洞察
  └── 积累到 3 条时 AI 在当次对话中主动提醒回顾
```

### 约束规则

- 一级上限 10 条，超过触发合并回顾
- 二级可选，每条一级下上限 3 条
- 二级超过 3 条说明一级太宽，应拆分或重新定义

### 种子内容

```
根：面对现实，从现实出发迭代逼近真相

1. 直面现实
   - 拒绝自欺，主动寻找反面证据
   - 展开：scientific-method.md, first-principles.md

2. 奥卡姆剃刀
   - 同等解释力选最简；同等效果选最少动作
   - 展开：occams-razor.md

3. 系统化决策
   - 把判断变成可检验的模型，用反馈校准
   - 展开：judgment-as-model-accuracy.md
```

## 与现有系统的关系

| 文件 | 变化 | 理由 |
|------|------|------|
| `os.md`（新） | 宪法，根 + 一级/二级原则 | 核心文件 |
| `mental-models/*.md` | 保留不动，被 os.md 引用为展开/判例 | 具体知识不该删，只是不再平级 |
| `me/principles.md` | 保留，定位不变：工作场景操作准则 | os.md 在工作域的具体实例化 |
| `_map.md` | 补 os.md 节点在顶部 | 知识地图反映实际结构 |
| `INDEX.md` | 加一行指向 os.md | 索引更新 |

**定位区分**：
- `os.md`：你信什么（少数、根本、跨域）
- `principles.md`：工作中怎么做（多条、具体、领域内）
- `mental-models/`：每个模型的完整知识文档（学习材料）

## AI 行为规则

### 主动关联（日常触发）
- 当事件/决策/踩坑可归纳到 os.md 某条原则时，点一句关联，不长篇大论
- 用户不回应就不追

### 反例捕获
- 用户决策后果不好且可归因到违反某原则时，主动提议写入反例日志
- 格式：`日期 + 一句话 case + 违反哪条 + 后果`（与结构定义中反例日志格式一致）

### 未归位积累
- 有价值但归不进去的洞察写入「未归位」区
- 积累到 3 条时提醒回顾

### 定期回顾（用户说"回顾 OS"时启动）
- 哪些原则被频繁引用（活的）
- 哪些原则从未被引用（可能是伪原则）
- 未归位区清理
- 是否需要合并或拆分

### 不做的事
- 不在每次对话都强行关联
- 不替用户决定原则内容，只提供 case 和归纳建议
- 不把 os.md 当教条，它随时可以改

## 实施步骤

1. 创建 `memory/knowledge/os.md`，写入种子内容（含未归位区）
2. 更新 `memory/knowledge/_map.md`，思维框架区顶部加 os.md 节点，格式：`os.md → first-principles, scientific-method, occams-razor, judgment-as-model-accuracy`
3. 更新 `memory/knowledge/INDEX.md`，心智模型索引上方加一行：`- [os.md](./os.md) — 人生操作系统：根 + 一级原则 + 未归位区`
4. 更新 `memory/MEMORY.md`，在 Knowledge Base 小节加一条：`- **⚠️ AI 行为规则**：日常对话中主动关联 os.md 原则（点到即止）；捕获反例写入反例日志；未归位区满 3 条时提醒回顾；用户说"回顾 OS"时启动全面回顾`
5. 将 `pyramid-principle`（金字塔原理，已有文件 mental-models/pyramid-principle.md）和 `taste-as-scarcity`（品味即稀缺，已有文件 mental-models/taste-as-scarcity.md）写入 os.md 未归位区

**注**：所有引用的 mental-models/ 文件均已存在：scientific-method.md, first-principles.md, occams-razor.md, judgment-as-model-accuracy.md, pyramid-principle.md, taste-as-scarcity.md
