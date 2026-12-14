# PRD：Social Hype 支持 ETH 链

| | |
|---|---|
| 相关链接 | PRD：[Confluence](https://confluence.toolsfdg.net/pages/viewpage.action?pageId=554730991) / Figma：— / Jira：[W3W-41437](https://jira.toolsfdg.net/browse/W3W-41437) |
| PIC | PM：Phoebe / PD：-- / BE：-- / QA：-- |

## 背景

DEX Web 正在推进 ETH 链支持，目标五一前上线首版（类似 Base 链的支持范围）。Social Hype 作为 Markets 页面的核心 Tab 之一，需同步支持 ETH 链 token 的社交热度数据展示。

当前 Social Hype 已支持 BSC 和 Solana 链。ETH 链上 token 的社交讨论热度数据尚未接入，需要数据侧确认采集状态并完成接入。

## 目标

- Social Hype 榜单支持展示 ETH 链 token 的社交热度排名
- 用户可通过链筛选查看 ETH 链 token 的社交热度数据
- 体验与现有链保持一致，无需用户额外学习

## 需求范围

本期覆盖：
- Web 端 Markets > Social Hype Tab 支持 ETH 链
- ETH 链社交热度数据接入
- 链筛选器增加 ETH 选项
- 排序逻辑适配

不在本期范围：
- ETH 链黑名单机制
- 流动性和市值基础过滤（视排期决定，如需额外开发时间则后续迭代）

## 需求详情

| 功能/模块 | 需求描述 | UI 设计 |
|----------|----------|---------|
| 链筛选 | Social Hype Tab 的链筛选器增加 ETH 选项，用户可筛选查看 ETH 链 token 的社交热度排名 | 复用现有链筛选 UI，新增 ETH 选项 |
| 数据接入 | ETH 链 token 的社交热度数据需接入 Social Hype 榜单：<br>- 上游已有采集：直接接入<br>- 上游未采集：需数据侧新增 ETH 链社交数据采集 | — |
| 排序逻辑 | - Mindshare 指标为跨链通用，不区分链维度<br>- 其余排序指标（交易量、价格变动等）按链维度独立计算<br>- 选择 ETH 链时，仅展示 ETH 链上 token 的链相关指标数据 | — |
| 卡片展示 | ETH 链 token 卡片展示字段与现有链一致，无需降级或隐藏字段 | 复用现有卡片样式 |
| 默认行为 | 用户首次进入时，ETH 链不作为默认选中链；需用户主动切换 | — |

## 依赖确认

| 依赖项 | Owner | 状态 |
|-------|-------|------|
| ETH 链社交热度原始数据采集 | 大数据 | 待确认 |
| Social Hype 后端接口支持 ETH 链筛选 | BE | 待评估 |
| 链筛选器前端适配 | FE | 待评估 |

## 待定事项

- 流动性和市值基础过滤是否纳入本期：取决于开发排期评估，如额外工时过多则移至后续迭代
