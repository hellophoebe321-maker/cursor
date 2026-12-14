# PRD：热点雷达 — 支持按发射台筛选

| PRD | Figma | Jira | PIC |
|-----|-------|------|-----|
| — | [Web-Tracker #22204-624399](https://www.figma.com/design/FiDI8ShcocBFChloI3zkJV/Web-Tracker?node-id=22204-624399) | — | Phoebe（PM） |

## 背景

热点雷达目前仅支持按话题标签筛选（Topic Filter），缺少 Token 维度的筛选能力。用户在实际交易中，往往关注特定发射台（如 Pump.Fun、Four.meme）的代币，需要快速过滤掉不关注的协议来源，减少噪音。

## 目标

- 在热点雷达筛选器中新增 Token Filter，支持按发射台/协议筛选代币
- 提供 Market Cap、Inflow、Traders、Txns 等 Token 维度的数值筛选

## 需求范围

- 端: Web
- 页面: 热点雷达（Topic Rush — 热点雷达 Tab）
- 组件: Filters 弹窗 → 新增 Token Filter Tab

## 需求详情

### 1. 筛选器入口

| 功能 | 需求描述 | UI |
|------|----------|-----|
| Tab 扩展 | - 现有 Filters 弹窗新增「Token Filter」Tab，与「Topic Filter」并列 <br> - Token Filter Tab 带 new badge 标识（首次上线期间展示） <br> - 两个 Tab 的筛选条件独立生效，组合应用于雷达结果 | 见设计稿 |

### 2. Select Protocol（发射台筛选）

| 功能 | 需求描述 | UI |
|------|----------|-----|
| 协议多选 | - 以 chip 形式展示支持的发射台/协议列表 <br> - 支持多选，选中态高亮（带协议 icon + 名称） <br> - 未选中态为灰色 | 见设计稿 |
| 支持的协议 | 协议列表按链区分，用户切换链时动态更新：<br><br> **BSC (P1)**：Four.meme、Four.Meme 代理、Flap <br><br> **Solana (P2)**：Pump.fun、LaunchLab、Bonk、Dynamic BC、Jupiter Studio、Moonshot、Believe、Raydium、Meteora、Orca、Bags | 见设计稿 |
| 默认状态 | - 默认全选（不筛选 = 展示所有协议的代币） | — |
| 可扩展性 | - 协议列表应支持后端配置下发，后续新增协议无需前端发版 | — |

### 3. 数值筛选

| 功能 | 需求描述 | UI |
|------|----------|-----|
| Market Cap | - Min / Max 两个输入框 <br> - 单位: K（千美元） <br> - 留空表示不限 | 见设计稿 |
| Inflow | - Min / Max 两个输入框 <br> - 单位: K <br> - 带 info tooltip 解释净流入计算口径 <br> - 留空表示不限 | 见设计稿 |
| Traders | - 时间窗口下拉选择（默认 1h，可选 5m / 15m / 1h / 6h / 24h） <br> - Min / Max 两个输入框，单位 K <br> - 留空表示不限 | 见设计稿 |
| Txns | - 时间窗口下拉选择（默认 5m，可选 5m / 15m / 1h / 6h / 24h） <br> - Min / Max 两个输入框，单位 K <br> - 留空表示不限 | 见设计稿 |

### 4. 操作

| 功能 | 需求描述 | UI |
|------|----------|-----|
| Save | - 保存当前 Token Filter 配置 <br> - 应用到雷达列表，立即刷新结果 <br> - 配置持久化（用户下次进入保留上次设置） | 见设计稿 |
| Cancel | - 放弃本次修改，恢复上次保存的配置 | 见设计稿 |
| Reset | - 清空所有 Token Filter 条件，恢复默认状态（全选协议、数值清空） | 见设计稿 |

### 5. 筛选逻辑

| 规则 | 描述 |
|------|------|
| Topic Filter + Token Filter 关系 | AND 关系：两个 Tab 的条件同时生效。例如选了「Elon Tweet」标签 + 「Pump.Fun」协议，则只展示 Elon Tweet 话题下通过 Pump.Fun 发射的代币 |
| 协议筛选应用范围 | 仅影响话题卡片内的代币列表，不影响话题本身的展示。即话题仍展示，但其下关联代币按协议过滤 |
| 空结果处理 | 若筛选后某话题下无代币命中，该话题卡片仍展示但代币区域显示空状态提示 |
| 数值筛选精度 | 输入值为整数，单位 K，后端按 ×1000 换算 |

## 数据追踪

| 事件 | 触发条件 |
|------|----------|
| `radar_token_filter_open` | 用户切换到 Token Filter Tab |
| `radar_protocol_select` | 用户选择/取消选择协议 chip，参数: protocol_name, is_selected |
| `radar_token_filter_save` | 用户点击 Save |
| `radar_token_filter_reset` | 用户点击 Reset |

## 待定事项

- Traders / Txns 的时间窗口选项需与后端确认可支持的粒度
- Inflow tooltip 的具体文案待定
- 协议列表是否需要支持搜索（当前协议数量 <20，暂不需要）
