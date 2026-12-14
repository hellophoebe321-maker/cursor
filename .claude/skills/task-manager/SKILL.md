# Task Manager

从会议记录、聊天消息或手动输入中提取任务，写入 iCloud Reminders（列表：**Work**）。

## 触发场景

- 用户粘贴会议记录或聊天消息
- 用户说"帮我记一下这个任务"、"加一个待办"
- 用户提到周期性安排

## 提取规则

只记录属于用户自己的任务：
- 用户直接粘贴的文字 → 默认是用户自己的内容
- 聊天记录 → 用户做出承诺（"我来处理"、"我去跟进"、"我来写"、"我会更新"、"我来 review"）
- 会议纪要 → 用户名字后跟承诺动词的行

归属不明确 → 跳过，不猜测。

## 任务格式

每条任务用以下结构输出（字段名英文，内容中文）：

```
Title:    <5–15 字，动宾结构，直接可执行>
Tags:     <1–2 个，来自标签库，英文，# 前缀>
Priority: <High | Medium | None>
Due:      <YYYY-MM-DD | None>
Repeat:   <weekly | biweekly | monthly | daily | None>
Notes:
来源：<会议记录 / 聊天消息 / 手动输入>
背景：<一句话上下文>
```

## 优先级

| 优先级 | 对应 iCloud | 判断标准 |
|--------|------------|----------|
| High | 高优先级 | 硬截止日期 / 阻塞他人 / 跨团队依赖 / 明确紧急信号 |
| Medium | 中优先级 | 常规 PM 工作：评审、确认、跟进 |
| None | 不设置 | 无时间压力，想法类、未来优化类 |

## 标签库

`#Requirement` `#Data` `#Meeting` `#Documentation` `#CrossTeam` `#IssueHandling` `#Research` `#Retrospective`

需要新标签时，先询问用户：
> 我建议新增标签：#[TagName]（原因：……）。是否加入标签库？

## 写入 iCloud Reminders

1. 打开 https://www.icloud.com.cn/reminders/
2. 未登录 → 提示用户登录后继续
3. 进入 **Work** 列表（生活类任务进入对应列表）
4. 点击 "Add new reminder" 按钮，输入标题
5. 点击该行的 "Edit Reminder" 按钮，打开编辑面板（Details）
6. 在编辑面板中逐项设置：

### 6a. 标签（Tags）

在编辑面板的 **Notes** 字段中，**第一行**输入标签，格式为 `#Tag1 #Tag2`（每个标签以 `#` 开头，空格分隔）。iCloud 会自动将 `#hashtag` 识别为系统标签，在列表视图中以蓝色标签文本显示在标题下方。

如有备注内容（来源、背景等），在标签之后**换行**再写：
```
#Meeting #Documentation
来源：会议记录
背景：一句话上下文
```

> **注意**：不要写成 `Tags: #Meeting` 这样的描述性文本，直接写 `#Meeting` 即可。

### 6b. 截止日期与时间

- 开启 **"Remind me on a Day"** 开关
- 设置 **Date**：通过 day/month/year spinbutton 分别输入日期（triple-click 选中再输入覆盖）
- 如需设置时间：勾选 **Time** checkbox，设置 hour 和 minute spinbutton

### 6c. 重复（Repeat）

> **限制**：iCloud web **不支持**在新建提醒时设置 Repeat。Repeat/End 选项仅在已有重复设置的提醒再次编辑时才显示。
>
> 如需周期性提醒，在备注中注明重复需求（如 "每周二重复"），并提示用户在 iPhone/Mac 原生 Reminders app 中手动设置 Weekly repeat。
>
> 另外，iCloud 不支持 "每周二+周四" 合并为一条提醒。需要分别创建两条独立提醒，各自设置到对应的星期几。

### 6d. 优先级（Priority）

点击 **Priority** 当前值，选择：None / Low / Medium / High

### 6e. 列表（List）

确认 List 为目标列表（如 Work）。如需更改可点击切换。

7. 点击 **Save** 保存
8. 全部写入后汇报：已添加 X 条任务，列出标题。

### 字段映射总览

| Reminder 字段 | 来源 | 设置方式 |
|--------------|------|---------|
| 标题 | Title | 行内 Reminder 文本框 |
| 标签 | Tags | Notes 字段第一行，`#Tag1 #Tag2` 格式 |
| 备注 | Notes | Notes 字段（标签行之后） |
| 截止日期 | Due | 编辑面板 → Remind me on a Day → Date |
| 时间 | Due 中的时间部分 | 编辑面板 → Time checkbox → hour/minute |
| 重复 | Repeat | iCloud web 不支持新建时设置，需用户在原生 app 手动设置 |
| 优先级 | Priority | 编辑面板 → Priority 下拉选择 |

## 周期性任务（固定安排，无需每次确认）

| 任务 | Tags | Priority | 时间 | Repeat |
|------|------|----------|------|--------|
| 写周报 + 完成数据周报 | #Documentation | Medium | 每周五 | weekly |
| 查看本周上线功能并更新功能更新周报 | #Documentation | Medium | 每周四 | weekly |
| 周期性进度同步会议 | #Meeting | None | 每周二、四 11:00 | weekly |
| 产品小组会 | #Meeting | None | 每周一、三、五 14:00 | weekly |

> 产品小组会（一三五）：在会前主动看用户近期的聊天/讨论内容，判断是否有值得分享的发现。有 → 提醒用户准备。没有 → 不创建任务，不提醒。

## 原则

- 标题保持动宾结构，不含背景说明
- 从关键词自动判断优先级（紧急、ASAP、今天必须、deadline 等 → High）
- 未找到用户任务时，输出"这段内容里没有找到属于你的待办事项。"，不创建任何 Reminder
