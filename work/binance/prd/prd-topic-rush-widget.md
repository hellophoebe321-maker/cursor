# Topic Rush Widget

## 相关链接 & PIC

| | |
|---|---|
| **相关链接** | PRD: [Topic Rush Widget](https://confluence.toolsfdg.net/display/WW/Topic+Rush+Widget) <br> Figma: [Web-Tracker #7765-40525](https://www.figma.com/design/FiDI8ShcocBFChloI3zkJV/Web-Tracker?node-id=7765-40525) <br> Jira: W3W-34694 |
| **PIC** | PM: Phoebe <br> PD: Jul <br> FE: Lucifer <br> BE: Magic（无改动） <br> QA: Mia |

## 背景

Topic Rush 目前仅在 Trenches 页面有独立入口。用户在浏览 Markets、Trade 等页面时，如果想查看话题信号，需要手动切换页面，打断当前操作流程。

需要将 Topic Rush 以 Widget（浮窗）形式嵌入底部菜单栏，让用户在任意页面一键打开、快速浏览话题并交易，无需离开当前页面。

## 目标

- 在不离开当前页面的前提下，让用户随时访问 Topic Rush 信号
- 缩短从「发现话题」到「完成交易」的操作链路
- 保持与 Topic Rush 全页一致的核心功能

## 需求范围

- 端: Web
- 入口: 底部菜单栏（Footer）
- 组件形态: 侧边浮窗 Widget + 话题详情 Modal

## 需求详情

### 1. 入口

| 功能 | 需求描述 | UI |
|------|----------|-----|
| 底部菜单栏入口 | - 在底部菜单栏末尾新增「Topic Rush」入口 <br> - Icon 复用现有 Tracker 风格 <br> - 点击后在页面左侧弹出 Widget 浮窗 <br> - 再次点击或点击关闭按钮可收起 <br> - 小屏幕下遵从全局自适应规则 | 见设计稿 |

### 2. Widget 浮窗

| 功能 | 需求描述 | UI |
|------|----------|-----|
| 浮窗容器 | - 位于页面左侧，浮窗覆盖（非推挤式布局），不影响主页面操作 <br> - 顶部: 拖拽 icon + 标题「Topic Rush」+ 关闭按钮 | 见设计稿 |
| Tab 切换 | - Early / Rising 两个 Tab <br> - 默认展示 Early | 见设计稿 |
| 工具栏 | - Early Tab: 编辑按钮 + 筛选按钮 <br> - Rising Tab: 编辑按钮 + 筛选按钮 + 排序按钮 | 见设计稿 |
| 展示数量 | - 每个 Tab 最多展示 10 条话题（主页面为 30 条，Widget 缩减以控制性能开销） | -- |

### 3. 快速交易设置栏

| 功能 | 需求描述 | UI |
|------|----------|-----|
| 复用主页面设置 | - Widget 的快捷购买设置与主页面共用，保持联动 | -- |
| 链筛选 | - 位于 Tab 下方 <br> - 支持按链切换（如 P1 / P2 / P3） | 见设计稿 |
| Quick Buy 金额 | - 闪电 icon + 预设金额 <br> - 支持切换金额档位 | 见设计稿 |
| 滑点 | - 显示当前滑点值 + 下拉选择 | 见设计稿 |
| 支付代币 | - 默认 SOL / BNB（根据所选链） <br> - 支持切换 | 见设计稿 |
| 止盈/止损 | - 开关控件 + 点击进入详细设置 | 见设计稿 |

### 4. 话题卡片

| 功能 | 需求描述 | UI |
|------|----------|-----|
| 卡片 Header | - 话题标题（# 前缀，截断显示） <br> - 复制按钮 <br> - X(Twitter) 外链 <br> - 话题生成时间（如 10s / 5m / 1h） <br> - 收藏按钮 | 见设计稿 |
| AI Summary | - AI 标签 + 摘要文字（单行截断） | 见设计稿 |
| 标签展示 | - 知名实体标签（头像形式）+ 关联数量 badge <br> - 标签做缩略展示，与 MP 端一致 | 见设计稿 |
| 迁移进度条 & 净流入 | - 迁移进度条 <br> - 净流入金额 | 见设计稿 |
| 关联代币列表 | 表头: Token / MC / Net Inflow <br> 每行展示: <br> - Token logo + 名称 + 链标识 + 热度标记 + X 外链 <br> - 创建时间 + Holders + DEX 标记 <br> - Market Cap + 24h 涨跌幅 <br> - 净流入迷你柱状图 + 金额 <br> - 默认展示 Top 2，底部「X More」展开 <br><br> 注意: Widget 卡片不展示 Distribution 和 1h Traders/Txns 字段（仅在详情 Modal 中展示） | 见设计稿 |
| 快速买入按钮 | - 代币行悬浮时出现闪电按钮（悬浮式，非行内长条） <br> - 点击触发 Quick Buy <br> - 买入中: 按钮变为进度态 + 金额显示 <br> - 使用主页面 Quick Buy 设置（联动） | 见设计稿 |
| 点击展开详情 | - 用户点击卡片顶部区域（标题 / AI Summary / 标签），弹出话题详情 Modal | 见设计稿 |

### 5. 收藏

| 功能 | 需求描述 | UI |
|------|----------|-----|
| 收藏 | - 后端驱动，Widget 与主页面双向联动 <br> - 逻辑与主页面一致 | 见设计稿 |

### 6. 话题详情 Modal

| 功能 | 需求描述 | UI |
|------|----------|-----|
| 整体 | - 复用现有话题详情 Modal，无改动 <br> - 展示在 Widget 右侧 | 见设计稿 |
| 相比 Widget 卡片新增字段 | - Distribution（Sell / Buy / 其他占比） <br> - 1h Traders \| Txns | 见设计稿 |
| 底部链接 | - 「View More on Topic Rush」跳转全页 | 见设计稿 |

### 7. 排序（Rising Tab）

| 功能 | 需求描述 | UI |
|------|----------|-----|
| 排序 | - Rising Tab 工具栏右侧排序按钮 <br> - 点击切换升序 / 降序 <br> - 默认按 1h Net Inflow 降序 | 见设计稿 |

### 8. 筛选

| 功能 | 需求描述 | UI |
|------|----------|-----|
| 筛选 | - 工具栏筛选 icon，点击展开筛选面板 <br> - 已筛选时 icon 切换为已筛选状态 <br> - 复用 Topic Rush 全页筛选逻辑和维度 | 见设计稿 |

## 性能说明

- Widget 在所有页面加载，需订阅话题 WS 数据
- 当前其他页面仅订阅「新话题」通知；加载 Widget 后需订阅完整话题列表
- 通过限制展示数量（10 条/Tab）控制性能开销
- FE 需评估对整体页面性能的影响

## 复用 & 差异说明

**复用主页面逻辑:**
- 话题卡片数据结构
- 收藏逻辑（后端联动）
- Quick Buy 设置（共用主页面配置）
- Filter 筛选逻辑
- WS 实时推送
- 话题详情 Modal（完全复用，无改动）

**与主页面差异（FE 需独立实现）:**
- Widget 卡片组件需重写（交互、字号、布局差异过多，不走配置）
- Quick Buy 按钮: 行内长条 → 悬浮式
- Quick Buy 设置: 复用主页面（联动）
- 卡片展示字段: 不含 Distribution、1h Traders/Txns
- 标签: 缩略展示（同 MP）

## 数据追踪

| 事件 | 触发条件 |
|------|----------|
| `topic_widget_entry_impression` | Widget 入口在底部菜单栏中曝光（视口内可见） |
| `topic_widget_open` | 用户点击入口打开 Widget |
| `topic_widget_close` | 用户关闭 Widget |
| `topic_widget_tab_switch` | 用户切换 Tab（参数：`tab` = Early / Rising） |
| `topic_widget_filter_click` | 用户点击筛选按钮 |
| `topic_widget_sort_click` | 用户点击排序按钮（Rising Tab） |
| `topic_widget_card_click` | 用户点击话题卡片，打开详情 Modal |
| `topic_widget_bookmark_click` | 用户点击收藏按钮（参数：`action` = add / remove） |
| `topic_widget_copy_click` | 用户点击话题标题复制按钮 |
| `topic_widget_x_link_click` | 用户点击 X(Twitter) 外链 |
| `topic_widget_token_expand` | 用户点击 "X More" 展开更多代币 |
| `topic_widget_quick_buy_click` | 用户点击闪电快速买入按钮（参数：`token`, `chain`） |
| `topic_widget_quick_buy_result` | 买入请求返回结果（参数：`token`, `chain`, `amount`, `status` = success / fail） |
| `topic_widget_detail_view_more` | 用户点击详情 Modal「View More on Topic Rush」链接 |
| `topic_widget_chain_switch` | 用户切换链（参数：`chain`） |
| `topic_widget_settings_change` | 用户修改 Quick Buy 设置（参数：`field` = amount / slippage / token / tpsl） |

## 待确认项

- Lucifer 评估排期及性能影响
- Mia 与交易 QA 对齐回归范围
