# Phoebe · 个人文档库

这个文件夹是「我自己」的完整档案：工作经历、求职、side projects、学习。
按「人」组织，不按公司或工具组织。

## 目录结构

```
Cursor/
├── work/                  工作经历（历史工作文档，内容保持原样）
│   └── binance/           币安时期：Topic Rush / Meme Rush / Web3 Wallet
│       ├── prd/           产品需求文档
│       ├── research/      技术评审、用户调研
│       ├── prototypes/    Topic Rush、Event Rush 原型 HTML
│       ├── sharing/       分享材料、设计系统、AI pipeline 演示
│       ├── clawbot-skills/ 工作用 AI Skill（Confluence / Jira / Todoist）
│       └── data-hub/      神策 / DataWind 周报数据抓取
│
├── job-search/            求职（进行中，结构保持原样）
│   ├── applications.md / .csv
│   ├── base-resume/       简历正本（HTML + PDF）
│   ├── roles/             按岗位归档：JD、公司调研、面试记录、学习计划
│   │   ├── _template/     新建岗位时复制这个
│   │   ├── 2026-12-*
│   │   └── 2026-06-binance-tradefi/   TradeFi 面试准备（原 Downloads/tradefi）
│   ├── resumes/           针对具体岗位的定制简历
│   ├── learning/          求职期间的学习记录
│   └── archive/           已结束的机会
│
├── side-projects/         自己做的探索项目
│   ├── trading/           交易：策略库、A9 monitor、合约 DCA、futures dashboard、trader profiler
│   ├── tingjian/          听见（会议助手）
│   ├── design-dna/        Design DNA 设计系统探索
│   ├── typefree-private/  Typefree（macOS AI 语音输入）
│   ├── screenshot-tool/   Snapzy 截图工具
│   ├── ios-apps/          ledger / reflect 等 iOS app 的备份与数据
│   ├── ai-study-assistant/
│   ├── creator-os/        Square 创作者工具
│   ├── markiread/
│   ├── opennews-mcp/      News MCP Server
│   ├── opentwitter-mcp/   Twitter/X MCP Server
│   ├── telegram-claude-bot/
│   └── _references/       参考用的 GitHub 项目源码包（未展开）
│
├── learning/              学习
│   ├── ai/                AI 学习计划（Manus 版）、OpenMAIC 逆向、AI 心理咨询论文摘要
│   ├── ai-workflow/       长工作流 Skill（Superpower + GSD）
│   ├── traders/           交易员侧写档案库（SOP 模板 + 个案侧写）
│   └── poker/             德州扑克学习与实战方法论（孔明的打牌方法论与案例库）
│
├── people/                人物档案库（朋友与工作物理隔离）
│   ├── friends/           个人朋友档案（总览表 INDEX.md + 单人 .md 档案）
│   └── work/              职场与行业联系人（stakeholders.md + 可选深度档案）
│
└── _system/               本机工具脚本（Mac 初始化、iOS 重签）
```

## 几个约定

- **工作文档只读归档**：`work/` 下是历史记录，不再修改；新的求职/项目内容不要往这里放。
- **新岗位**：复制 `job-search/roles/_template/` 改名 `YYYY-MM-公司-岗位`，简历定制版放 `job-search/resumes/` 同名目录。
- **新 side project**：直接在 `side-projects/` 下建目录，带上自己的 README。
- **简历正本**：只保留 `job-search/base-resume/` 一份，根目录不再放副本。
- `.superpowers/`（设计与实现 spec）、`.claude/`、`.mcp.json`、`.design-dna` 已迁至 `side-projects/design-dna`，其余是 Claude Code 的本地配置。

## 待办 / 已知问题

- 没找到独立的 ByteDance 工作文档，如果还在别处，补一个 `work/bytedance/`。
- `memory` 软链接指向旧用户名 `/Users/panphoebe/...`，已失效。
- 本目录是 git 仓库，本次重排后 `git status` 会显示大量 rename，尚未提交。
