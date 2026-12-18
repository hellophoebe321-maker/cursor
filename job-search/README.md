# Job Search Workspace

用于管理岗位投递、简历版本、公司研究、学习计划和面试记录。

## 目录

- `applications.md` — 主投递跟踪表（唯一维护入口，需要表格时再导出 csv）
- `roles/` — 当前在推进的岗位，每个岗位一个文件夹，推荐极简 3 件套：`jd.md`、`面试准备.md`、`面试记录.md`（有专项调研再加专题 md）
- `resumes/` — 简历版本与修改笔记：`base/` 是主简历，`公司-岗位/` 是定制版（含 `resume-notes.md`）
- `learning/` — 可跨岗位复用的学习笔记（TradFi、DEX、AI、指标体系等）
- `archive/` — 已结束 / 历史岗位归档

## 工作流

1. 看到岗位 → 在 `roles/` 下新建文件夹：`YYYY-MM-公司-岗位`
2. 复制 `roles/_template/` 里的文件，填 `jd.md` 和 `company-research.md`
3. 在 `applications.md` 加一行，状态先写 `Wishlist` 或 `Preparing`
4. 需要定制简历 → 复制 `resumes/base/` 到 `resumes/公司-岗位/`，按 `resume-notes.md` 改
5. 需要补课 → 在 `learning-plan.md` 列 gap；可复用的内容放 `learning/`
6. 投递后更新状态；面试后填 `interview-log.md`
7. 结束后把岗位文件夹移到 `archive/`

## 状态

`Wishlist` → `Preparing` → `Applied` → `Screen` → `Interview` → `Offer` / `Rejected` / `Closed`

## 命名

- 岗位文件夹：`2026-12-公司-岗位`
- 简历文件：`Phoebe Pan - 公司 - 岗位.pdf`
- 学习笔记：`主题.md`（如 `dex-mechanics.md`）
