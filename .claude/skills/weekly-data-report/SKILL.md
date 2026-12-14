---
name: weekly-data-report
description: 数据周报生成工具，用于处理 Markets 和 Topic Rush 两个业务模块的每周数据汇总与 AI 分析。触发场景：用户说"帮我做数据周报"、"整理这周的数据"、"处理神策数据"、"更新 Markets/Topic Rush 周报"，或上传了神策 CSV 文件和 DataWind Excel 文件。
---

# 数据周报 Skill

本 skill 帮助处理 Markets 和 Topic Rush 两个业务模块的数据周报，**从数据下载到报告生成全流程自动化**。

用户说"做数据周报"→ AI 确认环境 → 自动下载 → 数据处理 → 生成报告。

---

## 整体流程

```
确认环境（VPN + 平台登录）
    ↓
自动下载数据（神策 + DataWind）
    ↓
确认时间范围 + 核查文件完整性
    ↓
数据清理与转置（提取合计行，计算派生指标）
    ↓
追加历史数据文件（data/markets_history.json + topic_rush_history.json）
    ↓
运行 data-hub/generate_reports.py 生成统一 HTML + 更新 xlsx
```

---

## 步骤说明

### 第零步：确认环境 + 自动下载

**触发对话：**
当用户说"做数据周报"、"整理这周数据"，AI 应该先问：
1. "VPN 连了吗？"
2. "Chrome Profile 3 登录了神策和 DataWind 吗？"

用户确认后，AI 自动执行下载：

**神策下载（Playwright 自动化）：**
```bash
# 下载全部（Markets 6 + Topic Rush 2 + Meme Rush 2 + Signal 1 = 11 个看板）
python3 data-hub/sensors_download.py

# 按模块分组下载
python3 data-hub/sensors_download.py --group markets
python3 data-hub/sensors_download.py --group topic-rush
python3 data-hub/sensors_download.py --group meme-rush
python3 data-hub/sensors_download.py --group signal

# 指定日期范围
python3 data-hub/sensors_download.py 2026-04-10 2026-04-16
```

**DataWind 下载（需手动，未来自动化）：**
提醒用户手动从 DataWind 下载以下文件到 `data-hub/raw-data/[周标签]/`：
1. **Swap Source Breakdown**（Dashboard 47304）— 下载两次：Source 1 + Source 2
2. **All Funnel Swap CR Breakdown**（Dashboard 54204）— 下载一次

详细操作见 `references/topic_rush.md` 的 DataWind 下载流程章节。

**前提条件：**
- VPN 已连接
- Chrome Profile 3 已登录神策 + DataWind
- 依赖已安装：`pip3 install browser_cookie3 playwright openpyxl && npx playwright install chromium`

### 第一步：确认时间范围

**时间范围规则：**
- 通常为**上周五至本周四**，共 7 天
- 若在周一整理，则为**上上周五至上周四**
- 确认后，检查所有 CSV 文件的日期行数是否为 7 行（合计行不算）

### 第二步：读取原始文件

下载完成后，所有原始文件自动保存到 `data-hub/raw-data/[周标签]/` 目录。

**各模块所需文件：**
- **Markets**（6 个神策 CSV，自动下载）：`1-Markets整体榜单流量_*.csv`、`2-Markets各个功能的使用量_*.csv`、`3-Trending_*.csv`、`4-SmartMoney_*.csv`、`5-SocialHype_*.csv`、`6-Alpha_*.csv`
- **Topic Rush**（2 个神策 CSV 自动下载 + DataWind xlsx 手动下载）：`1-TopicRushWeb_*.csv`、`2-TopicRushMP_*.csv`、`Swap Source Breakdown-*.xlsx`
- **Web Signal**（1 个神策 CSV，自动下载，2026-04 起）：`WebSignal_*.csv`
- **Web Funnel CR**（1 个 DataWind xlsx，手动下载，2026-04 起）：`All Funnel Swap CR Breakdown-*.xlsx`
- **Meme Rush**（2 个神策 CSV，自动下载，可选）：`[Web] Trenches _ Meme Rush_*.csv`、`[App] Trenches _ Meme Rush_*.csv`

**Swap Source Breakdown 交易数据映射：**
- **Web trade** = `WEB_DEX_SPS_SIGN` + `WEB_DEX_EVENT_ORDER`（+ `WEB_DEX_EXTENSION_ORDER` 如有）
- **MP Flash trade** = `QUICK_SHEET_SWAP` + `FLASH_SWAP`（+ `FLASH_SWAP_SAS` 如有）
- **MP Normal trade** = `NORMAL_SWAP`
- 按本周的 W 编号过滤（如 `2026-W13(03/27~04/02)`）

### 第三步：数据清理与转置

对每个 CSV 文件：
1. 读取文件，识别"合计"行（最后一行）
2. 按对应模块的字段对照表提取各指标值
3. 计算派生指标（如 Markets 功能块的筛选排序/下滑用户比；Topic Rush 交易平均值）

**字段对照和计算规则详见：**
- Markets 模块：`references/markets.md`
- Topic Rush 模块：`references/topic_rush.md`

### 第四步：追加历史数据

将本周数据以 JSON 格式追加到历史文件：
- Markets：`data/markets_history.json`
- Topic Rush：`data/topic_rush_history.json`（包含 `meme_rush` 字段，如有数据）

若该周 label 已存在则覆盖更新（幂等）。

### 第五步：运行统一生成脚本

```bash
python3 data-hub/generate_reports.py
```

该脚本从 JSON 历史文件生成：
1. **一个** Markets HTML（`data-hub/weekly-reports/markets-weekly-report.html`）
2. **一个** Topic Rush HTML（`data-hub/weekly-reports/topic-rush-weekly-report.html`）
3. 更新两个 xlsx 累积数据表

**⚠️ 关键规则：每个模块只有一个 HTML 文件，不再每周生成新文件。** HTML 内嵌所有历史 JSON 数据，通过页面顶部的周选择按钮切换显示不同周的数据。切换时客户端 JS 重新渲染 8 周滚动窗口。

---

## HTML 报告结构

### Markets 报告包含：
1. 整体数据（渗透率、UV、PV、人均访问、Token CTR）
2. 功能使用（下滑、详情页、收藏、排序、筛选等）
3. Trending 榜单
4. Smart Money
5. Social Hype
6. Alpha 榜单
7. **Product Director View**（底部总结，详见下方说明）

### Topic Rush 报告包含：
1. Web 行为数据
2. Web Signal（2026-04 起，仅当该周有数据时显示：信号区曝光、点击、交易转化）
3. Web 交易数据
4. Web Funnel CR — Token 详情页穿透（2026-04 起，仅当该周有数据时显示：点击事件、UV、转化用户、交易笔数、金额、穿透转化率）
5. MP 行为数据
6. MP 交易数据（汇总）
7. MP 分渠道交易（Flash Swap vs Normal Swap）
8. **Topic Rush vs Meme Rush 对比**（三个表）：
   - Web 端对比（渗透率、UV、Visits/User、Token CTR、Trade CTR + TR/MR 倍率列）
   - App 端对比（同上，无渗透率）
   - 总计对比（Web + App 汇总，含 UV、PV、人均访问、Token CTR、Trade CTR）
   - 仅当该周有 Meme Rush 数据时显示
9. **Product Director View**（底部总结，详见下方说明）

### Product Director View（底部总结）：
两个报告底部各有一个金色边框的总结区块，**Q&A 问答式**，产品总监视角。

**关键规则：Director View 的判断必须有数据佐证**——每个判断点附带具体数字（周环比百分比 + 绝对值变化），以灰色小字显示在判断文案下方或括号内。

三个固定问题：
- **Q1: 这周整体怎么样？** — 始终显示，一句话定性判断（走强/缩量/平稳/分化等）。若本周有 feature launch 则追加提及。下方附灰色数据行：核心指标的 WoW 变化（如 UV +12.3%（8,230 → 9,243），Token CTR -2.1%）。
- **Q2: 有什么需要我关注的？** — 仅当触发条件满足时显示。每条结论括号内附具体数字。触发条件：4+ 周连续趋势、流量-转化背离、多模块 CTR 同步信号、子模块分化、TR vs MR 格局变动、feature launch 关联效果。
- **Q3: 有没有数据需要排查的？** — 仅当触发条件满足时显示。每条附具体异常数值。触发条件：连续两周数值完全一致、单周 >50% 波动、渗透率 >100%、Flash Swap 突然归零。

底部附加：
- **周度对比**：始终显示，一句话比较上周整体判断与本周整体判断的变化。
- 整个区块支持一键复制纯文本（Q: xxx\nA: xxx 格式）

**Feature Launch 关联**：`data/feature_launches.json` 记录功能上线日历，格式：`{"week": "周标签", "module": "markets/topic_rush/all", "name": "功能名", "block": "关联数据块"}`。Q1 提及本周上线功能，Q2 检查上线功能对对应数据块的影响。

### Block Summary（数据块总结）：
每个数据块下方的简短总结，**禁止罗列任何数据/百分比**——表格已经展示了所有数字，总结的价值是纯定性判断。
- 只给出方向性判断（走强/回落/平稳/分化等）
- 可标注连续趋势（"连续 N 周"）
- 可做交叉解读（"UV 涨但 CTR 降"），但不附数字
- 用于直接复制到数据周报，因此措辞要能脱离表格独立阅读
- 每条总结前有复制按钮

### 通用 UI 规范：
- **周选择器**：页面顶部，每周一个按钮，点击切换显示对应周的 8 周滚动窗口
- **8 周横向数据表**：每张表最后两列为 WoW 环比 badge（绿涨/红跌/灰持平）+ SVG 迷你趋势图
- **SVG 趋势图 Tooltip**：hover 显示周标签和具体数值
- **总结切换**：右上角按钮隐藏/显示每块数据的简短总结
- **总结覆盖范围**：每个数据块都必须有 summary，包括行为数据、交易数据、分渠道交易、TR vs MR 对比。无一例外。
- **渗透率上下文**：仅用于行为数据块。当 UV/PV 下滑但渗透率上升时，补充"渗透率逆势上升，跌幅小于大盘"。交易数据块只跟自己上周比，不引用渗透率。
- **TR vs MR 对比 summary**：Web 端、App 端、总计三张表各自下方独立输出。**始终以 Topic Rush 为主语**（如"Topic Rush 领先项：UV、Token CTR，落后项：Trade CTR"），不用中性视角。
- **主题切换**：右上角明/暗主题按钮
- **表格斑马纹**：交替行背景色

---

## xlsx 累积数据表

**Markets xlsx**（`data-hub/spreadsheets/markets-data.xlsx`）：6 个 Sheet（Overall、Features、Trending、Smart Money、Social Hype、Alpha），A 列为指标名，每周追加一列。

**Topic Rush xlsx**（`data-hub/spreadsheets/topic-rush-data.xlsx`）：6 个 Sheet（Web Behavior、Web Signal、Web Funnel CR、Web Trade、MP Behavior、MP Trade），格式同上。

---

## 目录结构

```
项目根目录/
├── .claude/skills/weekly-data-report/
│   ├── SKILL.md
│   ├── references/
│   │   ├── markets.md
│   │   └── topic_rush.md
│   └── data/
│       ├── markets_history.json
│       ├── topic_rush_history.json
│       └── feature_launches.json
│
└── data-hub/
    ├── sensors_download.py               # 神策自动下载脚本（Playwright）
    ├── sensors_templates.json            # 11 个神策看板查询模板
    ├── datawind_download.py              # DataWind 自动下载脚本（骨架，待校准）
    ├── generate_reports.py               # 统一生成脚本（从 JSON → HTML + xlsx）
    ├── raw-data/
    │   └── MM-DD~MM-DD/                  # 按周标签，两个模块放一起
    ├── weekly-reports/
    │   ├── markets-weekly-report.html    # 唯一文件，含全部历史周
    │   └── topic-rush-weekly-report.html # 唯一文件，含全部历史周
    └── spreadsheets/
        ├── markets-data.xlsx
        └── topic-rush-data.xlsx
```

---

## 注意事项

- SocialHype 和 Topic Rush Web CSV 历史上出现过时间范围选错，处理前须核查日期行数 = 7
- Swap Source Breakdown 按 W 编号筛选本周数据
- Markets 不涉及交易数据，Topic Rush 才有
- Meme Rush 数据存入 `topic_rush_history.json` 的 `meme_rush` 字段
- All Funnel Swap CR Breakdown 只取 `Dex Web Token Card Social Rush` 行
- xlsx 写入依赖 openpyxl（`pip3 install openpyxl`）
- 神策自动下载依赖 browser_cookie3 + playwright（Chrome Profile 3 需已登录）
- DataWind 下载目前手动（skeleton script 在 `datawind_download.py`，待 UI 校准后自动化）
- 神策下载每个看板约 3 分钟（查询 60-120s + 文件生成 60-90s），11 个看板约 30 分钟
