# Markets 模块数据周报指南

## 数据来源

Markets 模块只关注 **Web 端**流量，所有数据均来自神策（Sensors Analytics）。共 6 个看板，每个看板对应一个 CSV 文件。

| 文件编号 | 文件命名规律 | 对应数据块 |
|---------|------------|----------|
| 1 | `1-Markets整体榜单流量_点击_*.csv` | 整体数据 |
| 2 | `2-Markets各个功能的使用量_*.csv` | 功能使用数据 |
| 3 | `3-Trending_*.csv` | Trending 榜单 |
| 4 | `4-SmartMoney_*.csv` | Smart Money Inflow 榜单 |
| 5 | `5-SocialHype_*.csv` | Social Hype |
| 6 | `6-Alpha_*.csv` | Alpha 榜单 |

---

## 数据块字段对照

### 块1：整体数据

| 行标签 | 指标名称 | CSV 字段名 |
|--------|---------|-----------|
| [A] | 渗透率 | 整体 渗透率 |
| [B] | 访问UV | 访问UV |
| [C] | 访问PV | 访问PV |
| [D] | 人均访问次数 | 人均访问次数 |
| [E] | Token CTR | Token CTR |
| [F] | Token CTR（到Token详情页）| Token CTR(到Token详情页) |

### 块2：功能使用数据

| 行标签 | 指标名称 | CSV 字段名 |
|--------|---------|-----------|
| [A] | 在Market页面下滑的PV | 在Market页面下滑的PV |
| [B] | 在Market页面下滑的UV | 在Market页面下滑的UV |
| [C] | Market点击进入详情页 | Market点击进入详情页 |
| [D] | Market查看token上的元素 | Market查看token上的元素 |
| [E] | 在Market页面使用收藏功能 | 在Market页面使用收藏功能 |
| [F] | 在Market页面使用时间切换控件 | 在Market页面使用时间切换控件 |
| [G] | 在Market页面切换排序方式 | 在Market页面切换排序方式 |
| [H] | 使用筛选 | 使用筛选 |
| [I] | 使用筛选排序功能的用户/下滑用户 | **派生指标**：([F]+[G]+[H]) / [B] |

### 块3：Trending 榜单（产品 Tab：热门）

| 行标签 | 指标名称 | CSV 字段名 |
|--------|---------|-----------|
| [A] | 渗透率 | Trending  渗透率 |
| [B] | 访问UV | 访问UV |
| [C] | 访问PV | 访问PV（取第一个，CSV 中有重复列）|
| [D] | 人均访问次数 | 人均访问次数 |
| [E] | Token CTR | Token CTR（取第一个）|
| [F] | Token CTR（到Token详情页）| Token CTR(到Token详情页) |

### 块4：Smart Money Inflow 榜单（产品 Tab：聪明钱）

| 行标签 | 指标名称 | CSV 字段名 |
|--------|---------|-----------|
| [A] | 渗透率 | 渗透率 |
| [B] | 访问UV | 访问UV |
| [C] | 访问PV | 访问PV |
| [D] | 人均访问次数 | 人均访问次数 |
| [E] | 整体Token CTR | 整体Token CTR |
| [F] | Token CTR（到详情页）| （如有）|
| [G] | Quickbuy/Flashbuy CTR（触发购买）| Quickbuy/Flashbuy CTR（触发购买）|

### 块5：Social Hype（产品 Tab：社交热度）

| 行标签 | 指标名称 | CSV 字段名 |
|--------|---------|-----------|
| [A] | 渗透率 | Social Hype渗透率 |
| [B] | 访问UV | 访问UV |
| [C] | 访问PV | 访问PV |
| [D] | 人均访问次数 | 人均访问次数 |
| [E] | Quickbuy/Flashbuy CTR（触发购买）| Quickbuy/Flashbuy CTR（触发购买）|

### 块6：Alpha 榜单（产品 Tab：Alpha）

| 行标签 | 指标名称 | CSV 字段名 |
|--------|---------|-----------|
| [A] | 渗透率 | Alpha 渗透率 |
| [B] | 访问UV | 访问UV |
| [C] | 访问PV | 访问PV |
| [D] | 人均访问次数 | 人均访问次数 |
| [E] | Token CTR | Token CTR |
| [F] | Token CTR（到Token详情页）| Token CTR(到Token详情页) |

---

## 数据处理流程

### 步骤1：确认时间范围

本周数据范围为**上周五至本周四**，共 7 天。若在周一整理，则为上上周五至上周四。在处理 CSV 前，先确认每个文件的日期范围是否正确（7 行日期数据 + 1 行合计）。SocialHype 文件历史上曾出现时间范围选错的情况，需特别核查。

### 步骤2：提取合计行

每个 CSV 文件的最后一行为"合计"行，包含该周所有指标的汇总值。提取该行数据，忽略日期列。

### 步骤3：转置并对齐字段

将合计行按上方字段对照表的顺序提取各指标值，形成一列数据（行=指标，值=本周合计）。

### 步骤4：计算派生指标

功能使用数据块的 [I] 指标需单独计算：

```
[I] = ([F]时间切换控件PV + [G]切换排序方式PV + [H]使用筛选PV) / [B]下滑UV
```

### 步骤5：生成周列标题

格式：`MM-DD~MM-DD`，例如 `02-27~03-05`。

### 步骤6：更新历史数据文件

将本周数据追加到历史数据 JSON 文件（`data/markets_history.json`），格式见下方数据存储规范。

---

## 数据存储格式

历史数据存储在 `data/markets_history.json`，结构如下：

```json
{
  "weeks": [
    {
      "label": "02-27~03-05",
      "start": "2026-02-27",
      "end": "2026-03-05",
      "overall": {
        "penetration_rate": "37.45%",
        "uv": 25805,
        "pv": 128099,
        "visits_per_user": 4.48,
        "token_ctr": "10.30%",
        "token_ctr_detail": "9.02%"
      },
      "features": {
        "scroll_pv": 45870,
        "scroll_uv": 1538,
        "click_detail": 2394,
        "view_token_elements": 2164,
        "use_favorite": 73,
        "use_time_switch": 15,
        "use_sort": 844,
        "use_filter": 20,
        "filter_sort_ratio": "57.15%"
      },
      "trending": { "penetration_rate": "...", "uv": 0, "pv": 0, "visits_per_user": 0, "token_ctr": "...", "token_ctr_detail": "..." },
      "smart_money": { "penetration_rate": "...", "uv": 0, "pv": 0, "visits_per_user": 0, "token_ctr": "...", "token_ctr_detail": "...", "quickbuy_ctr": "..." },
      "social_hype": { "penetration_rate": "...", "uv": 0, "pv": 0, "visits_per_user": 0, "quickbuy_ctr": "..." },
      "alpha": { "penetration_rate": "...", "uv": 0, "pv": 0, "visits_per_user": 0, "token_ctr": "...", "token_ctr_detail": "..." }
    }
  ]
}
```

---

## 输出格式

处理完成后，输出一个 **HTML 文件**，命名格式：`output/markets-weekly-report-[周标签].html`。

**HTML 报告结构：**
1. 各数据块横向展示最近 8 周数据（历史不足 8 周时有多少展示多少）
2. 倒数第二列：周环比百分比，带颜色 badge（上升绿 / 下降红 / 持平灰）
3. 倒数第一列：SVG 迷你折线趋势图（行内嵌入，颜色与环比方向一致）
4. 每张表下方一句简短总结
5. 页面底部 **Insights 折叠区块**（点击按钮展示/隐藏）

---

## 模块总结写作风格

每个数据块表格下方的简短总结，遵循以下规则：

1. **每块一句话，最多两句**，不超过 30 字
2. **优先给判断，不重复表格里的数字**——用方向词（回升 / 走弱 / 走低 / 平稳 / 逆势）代替具体数值
3. **有里程碑时必须点出**（"近期最低" / "1 月以来高位" / "连续 N 周回调"）
4. **有因果能解释时就补一句**（如"UV 增加的是低转化用户，整体转化效果走弱"）
5. **没有特别可说的板块**，一句"趋势与整体一致，平稳回升/回调"即可
6. **禁止把 WoW % 写进总结**——百分比已在表格的 badge 里了，总结只讲"结论"

**示例（正确风格）：**
- 整体：流量回升，但 Token CTR 同步下降——UV 增加的是低转化意图的用户，整体转化效果走弱。
- 功能使用：用户浏览深度下降，下滑 PV 大幅减少；收藏等高意图行为小幅回升，功能使用格局无明显变化。
- Trending：趋势与整体一致，平稳回升。
- Smart Money：访问量继续从 1 月高峰回调，整体热度偏弱。
- Social Hype：各指标小幅回升，是本周最稳的板块。
- Alpha：渗透率持续低位，但 Token CTR 尚可，访客质量优于整体。

---

## AI 分析规范

分析应简洁，聚焦重点，不汇报常规微小波动。

**必须包含：**
- 异常波动（环比变化超过 ±20% 的指标，需标注并给出可能原因假设）
- 指标联动（两个指标同向或反向异常变化时，分析其关联性）
- 连续趋势（若某指标已连续 3 周以上单向变化，作为特殊发现提出）

**Insights 区块输出结构：**
```
异常波动
[仅列出环比 ±20% 以上的指标，无则省略]

持续趋势
[连续 3 周以上单向变化的指标，无则省略]

指标联动
[相关指标协同或背离分析]

深度分析
[占位，供用户补充原因假设和建议关注点]
```
