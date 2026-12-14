# PRD：Topic Rush Web 端曝光增强

| PRD | Figma | Jira | PIC |
|-----|-------|------|-----|
| [Confluence](https://confluence.toolsfdg.net/pages/viewpage.action?pageId=541295742) | — | [W3W-37108](https://jira.toolsfdg.net/browse/W3W-37108) | Phoebe（PM） |

## 背景

Topic Rush 目前是 BW DEX Web 端的核心差异化功能，但曝光主要依赖用户主动进入 Topic Rush 页面。在 Markets 和 Trenches 这两个高流量页面，用户对 Topic Rush 的感知几乎为零。

核心问题：用户已经在看市场数据，但没有任何路径感知到当前最值得关注的话题信号，错失转化机会。

## 目标

- 在 Markets 和 Trenches 高流量页面增加 Topic Rush 信号曝光
- 将"话题发现"融入用户的正常浏览路径，降低进入 Topic Rush 的认知门槛

## 需求范围

本期覆盖：
- Web 端自选栏（Watchlist Bar）右侧信号区，吸顶常驻，天然覆盖 Markets 全部 Tab 及 Trenches

不在本期范围：
- 移动端 App 的 Topic Rush 曝光
- Topic Rush 页面本身的内容改版
- 个性化推荐（本期使用统一规则）

## 需求详情

| 功能/模块 | 需求描述 | UI 设计 |
|----------|----------|---------|
| 信号区触发条件 | 展示满足以下全部条件的话题：<br>- 话题带有「知名人士」标签（KOL 相关话题）<br>- 当前话题净流入 > $0<br><br>展示数量：<br>- 符合条件 ≥2 条：按时间从新到旧取最新 2 条，自动轮播，间隔 5 秒，底部小圆点指示当前位置<br>- 符合条件 1 条：静态展示<br>- 无符合条件话题：信号区不展示 | 详见设计稿 |
| 数据刷新 | 前端每 3 秒轮询一次，刷新信号区展示内容 | — |
| 信号区展示字段 | 单行紧凑布局，包含：<br>- 脉冲指示点 + "TR" 标签（标识信号来源）<br>- KOL 头像（圆形）<br>- KOL 名称<br>- 话题名称<br>- 龙一代币名称（话题下市值最高的代币）<br>- 龙一代币 1 小时涨跌幅<br>- 右箭头（提示可点击） | 详见设计稿 |
| 点击交互 | 用户点击信号区 → 就地弹出话题详情 Modal，无需离开当前页面 | 详见设计稿 |
| Modal 内容 | - 话题标题<br>- KOL 标签<br>- AI Summary<br>- 话题标签列表<br>- 净流入进度条<br>- 相关代币列表，字段：<br>　- 代币名称<br>　- 持有者<br>　- 市值<br>　- 代币分布<br>　- 1 小时交易人数<br>　- 净流入<br>- "去 Topic Rush 查看完整话题"跳转链接 | 详见设计稿 |
| 快捷交易 | Modal 内支持快捷交易，复用 Watchlist 栏目设置的快捷交易配置：<br>- 用户**未登录**：点击交易时提示登录<br>- 用户**已登录但未设置**快捷交易：跳转至快捷交易设置页<br>- 用户**已登录且已设置**：直接发起快捷交易 | 详见设计稿 |

## 关联 Bug Fix（方案 B 前置依赖，方案 C 不依赖）

现状：从外部跳转到 Topic Rush 页面时（如携带 topicId 参数），页面不会自动打开对应话题的详情弹窗。

期望行为：URL 包含 `topicId` 参数时，页面加载完成后自动触发对应话题的详情弹窗。

影响：方案 B 依赖此 fix；同时影响运营推文、活动页等外部直链场景。方案 C 不依赖此 fix。

## 数据追踪

| 事件 | 触发条件 |
|------|----------|
| `topic_watchlist_signal_impression` | 信号区出现在视口内 |
| `topic_watchlist_signal_click` | 用户点击信号区 |
| `topic_watchlist_signal_modal_open` | 点击后弹窗打开 |
| `topic_banner_trade_click` | 弹窗内点击"去交易" |

## 待定事项

- 方案 C 是否与后续 Banner 方案叠加：作为全局补充同时存在，或单独落地，待后续评估

## 原型

原型已完成，覆盖：
- Markets 热门 Tab、社交热度 Tab、Trenches 页面
- 自选栏信号区常驻展示，点击弹出话题详情 Modal
- 方案 A / B / C 可通过原型顶部下拉切换对比（方案 C 已选定）
