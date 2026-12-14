# Topic Rush 模块数据周报指南

## 数据来源

Topic Rush 模块数据来自两个平台：

| 数据来源 | 文件类型 | 说明 |
|---------|---------|------|
| 神策 Web 端 | `1-TopicRushWeb_*.csv` | Web 端行为数据 |
| 神策 MP 端 | `2-TopicRushMP_*.csv` | 小程序端行为数据 |
| DataWind Source 1 | `TopicRush交易数据_Source1.xlsx`（或 CSV）| MP Flash Buy 交易数据（含 FLASH_SWAP + FLASH_SWAP_SAS） |
| DataWind Source 2 | `TopicRush交易数据_Source2.xlsx`（或 CSV）| Web 交易 + MP 详情页下单（Normal Swap）交易数据 |

---

## 数据块字段对照

### 块1：Topic Rush Web（行为数据）

对应 CSV：`1-TopicRushWeb_*.csv`

| 行标签 | 指标名称 | CSV 字段名 |
|--------|---------|-----------|
| [A] | Topic Rush 渗透率 | Topic Rush 渗透率 penetration |
| [B] | 访问UV | 访问UV |
| [C] | 访问PV | 访问PV |
| [D] | 人均访问次数 | 人均访问次数 Visits per user |
| [E] | Quick Buy | Quick Buy |
| [F] | Quick Buy % | Quick Buy % |
| [G] | Strategy Buy | Strategy Buy |
| [H] | 点击Filter Click | 点击Filter Click |
| [I] | 点击代币详情 Token detail click | 点击代币详情 Token detail click |
| [J] | 点击代币详情 % | 点击代币详情 Token detail click% |

### 块1 续：Topic Rush Web 交易数据（来自 DataWind）

追加在行为数据下方，同属 Web 数据块。

| 行标签 | 指标名称 | 计算方式 |
|--------|---------|---------|
| Total trade | 交易金额（USDT）| WEB_DEX_SPS_SIGN + WEB_DEX_EVENT_ORDER 的 trade_amt_usdt 之和 |
| Trade User | 交易用户数 | WEB_DEX_SPS_SIGN + WEB_DEX_EVENT_ORDER 的 user_id 之和 |
| Trades | 交易笔数 | WEB_DEX_SPS_SIGN + WEB_DEX_EVENT_ORDER 的 order_id 之和 |
| Avg Trading Amount | 平均交易金额 | Total trade / Trade User |
| Avg TXNs | 平均交易笔数 | Trades / Trade User |

### 块1b：Web Signal（新功能，2026-04 起）

对应 CSV：`WebSignal_*.csv`（神策 bookmark 32115）

| 行标签 | 指标名称 | CSV 字段名 |
|--------|---------|-----------|
| [A] | 信号区出现在视口内 | 信号区出现在视口内 |
| [B] | 用户点击信号区 | 用户点击信号区 |
| [C] | 弹窗内点击「交易」 | 弹窗内点击「交易」 |

派生指标（运行时计算）：
- **信号区点击率** = 用户点击信号区 / 信号区出现在视口内
- **交易转化率** = 弹窗内点击「交易」/ 用户点击信号区

### 块1c：Web Funnel CR（详情页穿透数据，2026-04 起）

对应文件：`All Funnel Swap CR Breakdown-*.xlsx`（DataWind Dashboard 54204）

该看板导出一张穿透漏斗表，每行代表一个入口到 Token 详情页的链路。**Topic Rush 只取 `formatted_event` = `Dex Web Token Card Social Rush` 的行。**

| 列名 | JSON 字段 | 说明 |
|------|----------|------|
| event_user_count | click_events | 点击事件总数（从 TR 列表到详情页） |
| event_unique_user_count | click_users | 点击 UV |
| swap_unique_user_count | swap_users | 转化用户数（在详情页完成 Swap） |
| swap_unique_address_count | swap_addresses | 转化地址数 |
| swap_tx_count | swap_txns | 交易笔数 |
| swap_trading_volume | swap_volume | 交易金额（USDT） |
| Swap Conversion Rate | swap_cr | 穿透转化率（= swap_users / click_users） |

**解析规则：**
1. 读取 xlsx，找到 `formatted_event` 列
2. 筛选 `Dex Web Token Card Social Rush` 行
3. 提取上述 6 个字段
4. `swap_cr` 转为百分比字符串（如 `"1.39%"`）
5. `swap_volume` 保留两位小数

### 块2：Topic Rush MP（行为数据）

对应 CSV：`2-TopicRushMP_*.csv`

| 行标签 | 指标名称 | CSV 字段名 |
|--------|---------|-----------|
| — | 访问UV | Topic Rush MP 访问UV |
| — | 访问PV | 访问PV |
| — | 人均访问次数 | 人均访问次数 Visits per user |
| — | Quick Buy | Quick Buy |
| — | Quick Buy % | Quick Buy % |
| — | 点击Filter Click | 点击Filter Click |
| — | 点击Topic详情 | 点击Topic详情 |

### 块2 续：Topic Rush MP 交易数据（来自 DataWind）

追加在 MP 行为数据下方，分为三个子块：**MP 总交易**、**MP 分渠道交易（Flash Swap / Normal Swap）**。

#### MP 总交易（Flash Swap + Normal Swap 合计）

| 行标签 | 指标名称 | 计算方式 |
|--------|---------|---------|
| 交易金额 (USDT) | 总交易金额 | Flash Buy（Source 1）+ Normal Swap（Source 2）的 trade_amt_usdt 之和 |
| 交易用户数 | 总交易用户数 | Flash Buy（Source 1）+ Normal Swap（Source 2）的 user_id 之和 |
| 交易笔数 | 总交易笔数 | Flash Buy（Source 1）+ Normal Swap（Source 2）的 order_id 之和 |
| 平均交易金额 | 平均交易金额 | 总交易金额 / 总交易用户数 |
| 平均交易笔数 | 平均交易笔数 | 总交易笔数 / 总交易用户数 |

#### MP 分渠道交易

同一个表，内部用 section header 分隔 Flash Buy 和 Normal Swap 两段，每段各 5 行指标，各自有独立 WoW badge 和趋势图。

| 渠道 | 行标签 | 指标名称 | 计算方式 |
|------|--------|---------|---------|
| Flash Buy | 交易金额 (USDT) | Flash Buy 交易金额 | Source 1 中 FLASH_SWAP + FLASH_SWAP_SAS 的 trade_amt_usdt 之和 |
| Flash Buy | 交易用户数 | Flash Buy 交易用户数 | Source 1 中 FLASH_SWAP + FLASH_SWAP_SAS 的 user_id 之和 |
| Flash Buy | 交易笔数 | Flash Buy 交易笔数 | Source 1 中 FLASH_SWAP + FLASH_SWAP_SAS 的 order_id 之和 |
| Flash Swap | 平均交易金额 | — | 交易金额 / 交易用户数 |
| Flash Swap | 平均交易笔数 | — | 交易笔数 / 交易用户数 |
| Normal Swap | 交易金额 (USDT) | Normal Swap 交易金额 | Source 2 中 NORMAL_SWAP 的 trade_amt_usdt |
| Normal Swap | 交易用户数 | Normal Swap 交易用户数 | Source 2 中 NORMAL_SWAP 的 user_id |
| Normal Swap | 交易笔数 | Normal Swap 交易笔数 | Source 2 中 NORMAL_SWAP 的 order_id |
| Normal Swap | 平均交易金额 | — | 交易金额 / 交易用户数 |
| Normal Swap | 平均交易笔数 | — | 交易笔数 / 交易用户数 |

---

## DataWind 下载流程

DataWind 平台地址：`datawind.bdp.toolsfdg.net`（需 VPN + 登录）

### Dashboard 1：Swap Source Breakdown（交易数据）

URL: `https://datawind.bdp.toolsfdg.net/bi#/dashboard/47304?appId=1&sheetId=22274`

**下载 1（Flash Swap）：**
- 动态维度：周 `p_date`
- Source 1 筛选：选择 `social_rush`
- 点击下载 → 导出含 `FLASH_SWAP`、`FLASH_SWAP_SAS` 的行

**下载 2（Web Trade + Normal Swap）：**
- 动态维度：周 `p_date`
- Source 2 筛选：选择 `topic-rush-batch-buy`, `topic-rush-quick-buy`, `social_rush`
- 点击下载 → 导出含 Web 交易 + Normal Swap 的行

### Dashboard 2：All funnel swapCR breakdown

URL: `https://datawind.bdp.toolsfdg.net/bi#/dashboard/54204?appId=1&sheetId=38756`

- 选择 `dex web token card social rush` 维度 + 对应日期
- 点击下载 → Topic Rush 导流到 Token 详情页的转化数据

---

## DataWind 数据处理规则

DataWind 导出**两份文件**，字段相同：`p_date`、`source`、`trade_amt_usdt`、`user_id`、`order_id`。

**Source 1 导出（MP Flash Buy 专用）：**
- 取 `source` 为 `FLASH_SWAP` 或 `FLASH_SWAP_SAS` 的行，合并求和（不区分是否带 SAS）

**Source 2 导出（Web 交易 + MP 详情页下单）：**
- Web 端：取 `source` 为 `WEB_DEX_SPS_SIGN` 或 `WEB_DEX_EVENT_ORDER`（或 `WEB_DEX_EXTENSION_ORDER`）的行，求和
- App 端 Normal Swap：取 `source` 为 `NORMAL_SWAP` 的行（MP 详情页下单路径）

**MP 合计：** Source 1 的 Flash Buy + Source 2 的 Normal Swap 之和

**时间范围过滤：**
取 `p_date` 对应本周的行（格式如 `2026-W09(02/27~03/05)`）。

**聚合：**
按端分别对 `trade_amt_usdt`、`user_id`、`order_id` 求和。

---

## 数据处理流程

### 步骤1：确认时间范围

本周数据范围为**上周五至本周四**，共 7 天。若在周一整理，则为上上周五至上周四。核查两个神策 CSV 文件的日期范围均为 7 天。

### 步骤2：提取神策合计行

每个 CSV 最后一行为"合计"行，按字段对照表提取各指标值。

### 步骤3：处理 DataWind 交易数据

按上方过滤规则，从 DataWind 导出文件中分别计算 Web 端和 App 端的本周交易汇总数据，并计算派生指标（Avg Trading Amount、Avg TXNs / 平均交易金额、平均交易笔数）。

### 步骤4：更新历史数据文件

将本周数据追加到 `data/topic_rush_history.json`，格式见下方。

---

## 数据存储格式

历史数据存储在 `data/topic_rush_history.json`：

```json
{
  "weeks": [
    {
      "label": "02-27~03-05",
      "start": "2026-02-27",
      "end": "2026-03-05",
      "web_behavior": {
        "penetration_rate": "3.06%",
        "uv": 2596,
        "pv": 7100,
        "visits_per_user": 2.73,
        "quick_buy": 92,
        "quick_buy_pct": "3.52%",
        "strategy_buy": 122,
        "filter_click": 148,
        "token_detail_click": 312,
        "token_detail_click_pct": "11.93%"
      },
      "web_trade": {
        "total_trade_usdt": 6749.75,
        "trade_user": 23,
        "trades": 522,
        "avg_trading_amount": 293.47,
        "avg_txns": 22.7
      },
      "mp_behavior": {
        "uv": 14484,
        "pv": 108384,
        "visits_per_user": 7.48,
        "quick_buy": 4892,
        "quick_buy_pct": "33.78%",
        "filter_click": 1272,
        "topic_detail_click": 2996
      },
      "mp_flash_trade": {
        "total_trade_usdt": 7198.95,
        "trade_user": 165,
        "trades": 426,
        "avg_trading_amount": 43.63,
        "avg_txns": 2.58
      },
      "mp_normal_trade": {
        "total_trade_usdt": 39827.49,
        "trade_user": 294,
        "trades": 1615,
        "avg_trading_amount": 135.47,
        "avg_txns": 5.49
      },
      "web_signal": {
        "signal_viewport": 1234,
        "signal_click": 567,
        "signal_trade_click": 89,
        "signal_click_rate": "45.95%",
        "signal_trade_rate": "15.70%"
      },
      "web_funnel_cr": {
        "click_events": 2294,
        "click_users": 288,
        "swap_users": 4,
        "swap_addresses": 4,
        "swap_txns": 35,
        "swap_volume": 216.29,
        "swap_cr": "1.39%"
      }
    }
  ]
}
```

**字段说明：**
- `mp_flash_trade`：来自 Source 1 的 `FLASH_SWAP` + `FLASH_SWAP_SAS`，对应 MP Flash Buy 路径发起的交易（SAS 与非 SAS 合并统计）
- `mp_normal_trade`：来自 Source 2 的 `NORMAL_SWAP`，对应 MP 详情页下单路径发起的交易
- 历史数据中旧字段 `mp_trade`（仅含旧 Quick Sheet）已重命名为 `mp_flash_trade`，并补录了 `mp_normal_trade`
- 报告生成时，**MP 总交易** = flash + normal 合计（运行时计算，不另存字段）
```

---

## 输出格式

处理完成后，输出一个 **HTML 文件**，命名格式：`output/topic-rush-weekly-report-[周标签].html`。

**HTML 报告结构：**
1. Web 行为、Web 交易、MP 行为、MP 交易四个数据块，横向展示最近 8 周数据
2. 倒数第二列：周环比百分比，带颜色 badge（上升绿 / 下降红 / 持平灰）
3. 倒数第一列：SVG 迷你折线趋势图（行内嵌入，颜色与环比方向一致）
4. 每张表下方一句简短总结
5. 页面底部 **Insights 折叠区块**（点击按钮展示/隐藏）

---

## 模块总结写作风格

每个数据块表格下方的简短总结，遵循以下规则：

1. **每块一句话，最多两句**，不超过 30 字
2. **优先给判断，不重复表格里的数字**——用方向词（回升 / 走弱 / 走低 / 平稳 / 逆势）代替具体数值
3. **有里程碑时必须点出**（"上线以来最高" / "近期最低" / "连续 N 周回调"）
4. **有因果能解释时就补一句**（如"UV 下降但 PV 增长——留存用户浏览深度显著提升"）
5. **没有特别可说的板块**，一句"趋势平稳，各项指标与上周基本持平"即可
6. **禁止把 WoW % 写进总结**——百分比已在表格的 badge 里了，总结只讲"结论"

**示例（正确风格）：**
- Web 行为：UV 下降但 PV 和各功能使用量逆势增长——留存用户浏览深度提升，整体参与质量走好。
- Web 交易：交易额创上线以来新高，但交易笔数下降——本周由少数大额用户贡献，集中度偏高。
- MP 行为：UV 创上线以来新高，各项指标全面增长，是本周最强的板块。
- MP 交易：交易额增幅大于 UV 增幅，交易转化效果走好；但人均金额持续低位，单笔体量偏小。

---

## AI 分析规范

分析应简洁，聚焦重点，不汇报常规微小波动。

**必须包含：**
- 异常波动（环比变化超过 ±20% 的指标，需标注并给出可能原因假设）
- Web 与 App 端的对比分析（两端趋势是否一致，若背离需重点说明）
- 行为数据与交易数据的联动分析（如 Quick Buy 点击量与交易笔数的关系）
- 连续趋势（若某指标已连续 3 周以上单向变化，作为特殊发现提出）

**Insights 区块输出结构：**
```
异常波动
[仅列出环比 ±20% 以上的指标，无则省略]

Web vs App 对比
[本周 vs 上周的双端对比表，包含交易金额、用户数、笔数、人均金额、人均笔数]

指标联动
[行为数据与交易数据的关联分析，以及 Web/MP 背离分析]

深度分析
[占位，供用户补充原因假设和建议关注点]
```

---

## Meme Rush 对比板块（可选）

当 `raw-data/[周标签]/` 中存在 Meme Rush CSV 文件时，在 Topic Rush 周报中自动生成对比板块。

### 数据来源

| 数据来源 | 文件名模式 | 说明 |
|---------|-----------|------|
| 神策 Web 端 | `[Web] Trenches _ Meme Rush_*.csv` | Meme Rush Web 行为数据 |
| 神策 MP 端 | `[App] Trenches _ Meme Rush_*.csv` | Meme Rush MP 行为数据 |

**⚠️ 文件选择规则：** 同一周可能有多个同名类似文件（如 `[App] Trenches _ Meme Rank` 和 `[App] Trenches _ Meme Rush`），**按文件创建/修改时间取最新的**。

### CSV 字段对照

Meme Rush Web CSV 有两种格式（取决于使用的 Sensors bookmark）。处理时先检测列名判断格式。

#### 格式 A（旧，bookmark 无编号，≤ 03-20~03-26）

| CSV 字段名 | 说明 |
|-----------|------|
| UV | 访问独立用户数 |
| Visits / User | 人均访问次数 |
| CTR (TDP / Trade) | 综合点击率（Token Detail Page + Trade） |
| Clicks / User | 人均点击次数 |
| Token CTR | Token 详情点击率（= Topic Rush 的 Token Detail Click %） |
| Token Clicks / User | 人均 Token 点击次数 |
| Trade CTR | 交易点击率（= Topic Rush 的 Quick Buy %） |
| Trade Clicks / User | 人均交易点击次数 |

#### 格式 B（新，bookmark 31376，03-27~04-02 起）

| CSV 字段名 | 说明 |
|-----------|------|
| Meme 渗透率 | 渗透率（可直接使用，无需反推） |
| 访问UV | 访问独立用户数 |
| 访问PV | 访问页面次数 |
| 人均访问次数 | 人均访问次数 |
| Token CTR | 合并点击数（token detail + trade button 的 OR 逻辑 unique count） |
| Token CTR % | 合并点击率 = Token CTR / UV |
| Token CTR(到Token详情页) | 纯 Token 详情页点击率 |

**⚠️ 格式 B 的 "Token CTR %" 实际是 token + trade 的合并指标**，不是纯 Token CTR。

**Trade CTR 推导公式：**
```
Trade CTR = Token CTR % − Token CTR(到Token详情页)
```
重叠用户（同时点了 token detail 和 trade button）最多等于较小的那个（Token CTR(到Token详情页) 通常 <0.5%），误差可忽略。

**格式 B → JSON 字段映射：**
| CSV 字段 | JSON 字段 | 取值方式 |
|----------|----------|---------|
| Meme 渗透率 | penetration_rate | 直接取合计行（格式 A 无此字段，需反推） |
| 访问UV | uv | 直接取合计行 |
| 人均访问次数 | visits_per_user | 直接取合计行 |
| Token CTR(到Token详情页) | token_ctr | 直接取合计行（纯 token 详情） |
| 推导 | trade_ctr | Token CTR % − Token CTR(到Token详情页) |

#### 格式判断规则

检测合计行的列名：
- 含 `Trade CTR` 列 → 格式 A
- 含 `Token CTR(到Token详情页)` 列 → 格式 B

### 口径对齐

| Topic Rush 指标 | Meme Rush 对应指标（格式 A） | Meme Rush 对应指标（格式 B） |
|----------------|---------------------------|---------------------------|
| Quick Buy % | Trade CTR | Token CTR % − Token CTR(到Token详情页) |
| Token Detail Click % | Token CTR | Token CTR(到Token详情页) |
| 访问UV | UV | 访问UV |
| 人均访问次数 | Visits / User | 人均访问次数 |

### 对比表结构

在 Topic Rush 数据块之后、Insights 折叠区块之前，插入一个 `block-title` 为 **"Topic Rush vs Meme Rush 对比"** 的表格：

| 指标 | Topic Rush Web | Meme Rush Web | Topic Rush MP | Meme Rush MP |
|------|---------------|---------------|---------------|--------------|
| 渗透率 | 直接取值 | = MR Web UV / (TR Web UV / TR Web 渗透率) | — | — |
| UV | 直接取值 | 直接取值 | 直接取值 | 直接取值 |
| Visits / User | 直接取值 | 直接取值 | 直接取值 | 直接取值 |
| Token CTR | Token Detail Click % | Token CTR | topic_detail_click / UV（计算） | Token CTR |
| Trade CTR | Quick Buy % | Trade CTR | Quick Buy % | Trade CTR |

**渗透率计算**：Meme Rush Web 渗透率通过 Topic Rush Web 数据反推总基数计算（总基数 = TR Web UV / TR Web 渗透率），MP 端无渗透率数据，显示 "—"。

### 对比 Insights 写作规范

表格下方附带一段 Insights，覆盖以下维度：
1. **用户规模**：两端 UV 的倍数关系
2. **浏览深度**：Visits/User 的差异及 Web vs MP 的反转情况
3. **Token 探索**：Token CTR 对比
4. **交易转化**：Trade CTR 对比
5. **关键差异**：一句话总结两个产品的定位互补关系

有 WoW 数据时（第二周起），额外加入环比变化趋势对比。

### JSON 历史存储

Meme Rush 数据追加到 `data/topic_rush_history.json` 的每周对象中，新增 `meme_rush` 字段：

```json
{
  "label": "03-20~03-26",
  "meme_rush": {
    "web": {
      "penetration_rate": "18.97%",
      "uv": 4775,
      "visits_per_user": 26.36,
      "token_ctr": "29.53%",
      "trade_ctr": "3.87%"
    },
    "mp": {
      "uv": 53747,
      "visits_per_user": 4.53,
      "token_ctr": "22.45%",
      "trade_ctr": "12.94%"
    }
  }
}
```

**字段说明：**
- `penetration_rate`：格式 B 直接从 CSV 取值；格式 A 无此字段，用反推公式（MR UV / 总基数）
- `token_ctr`：纯 Token 详情点击率（格式 A 直接取 `Token CTR`；格式 B 取 `Token CTR(到Token详情页)`）
- `trade_ctr`：交易按钮点击率（格式 A 直接取 `Trade CTR`；格式 B 推导 = `Token CTR %` − `Token CTR(到Token详情页)`）

若本周无 Meme Rush 文件，`meme_rush` 字段不写入，对比板块不生成。
