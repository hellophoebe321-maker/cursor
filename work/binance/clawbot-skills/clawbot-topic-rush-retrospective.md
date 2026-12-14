# Topic Rush 每日热点回溯 — Clawbot 任务说明

## 任务目标

每天定时执行两件事：
1. **数据采集**：把当天 Topic Rush 热点话题的实时数据存到本地（作为历史记录）
2. **回溯分析**：用昨天积累的数据生成"昨日热点复盘"，供 Phoebe 快速了解昨日热度分布

> 社媒发布是第二阶段的事，本阶段只做数据采集 + 回溯报告输出。

---

## 执行环境

- **机器**：Phoebe 的 Mac（本地运行）
- **语言**：Python 3.9
- **工作目录**：`~/Desktop/Cursor/`
- **数据存储目录**：`~/Desktop/Cursor/data-hub/raw-data/topic-rush-snapshots/`

---

## 脚本说明

### 1. `topic_rush_collector.py` — 数据采集

**作用**：拉取当前全量 Topic Rush 话题，存为 JSON 快照。

**运行命令**：
```bash
python3 ~/Desktop/Cursor/topic_rush_collector.py
```

**输出示例**：
```
[2026-03-18 09:30] 📡 拉取 Topic Rush 全量数据...
  ✅ 已保存 60 条话题 → .../2026-03-18/09-30.json
```

**快照文件格式**（每次快照一个文件）：
```
~/Desktop/Cursor/data-hub/raw-data/topic-rush-snapshots/
  YYYY-MM-DD/
    HH-MM.json   ← 包含当时全量话题数据
```

**注意**：同一分钟内多次运行是幂等的（不会重复写文件）。

---

### 2. `topic_rush_lookback.py` — 回溯查询

**功能 A：查某天完整排行**
```bash
python3 ~/Desktop/Cursor/topic_rush_lookback.py --date YYYY-MM-DD
```
输出：当天 Top 10 话题 + 峰值净流入 + 1h 峰值 + 出现次数 + 首末时段

**功能 B：查某话题 7 日趋势**
```bash
python3 ~/Desktop/Cursor/topic_rush_lookback.py --topic "关键词"
```
输出：过去 7 天中该话题每个 2h 时间段的净流入 / 1h净流入 / ATH

**功能 C：今日 vs 昨日 Top 5 对比**
```bash
python3 ~/Desktop/Cursor/topic_rush_lookback.py --compare
```
输出：今日 Top 5 vs 昨日 Top 5，标注新上榜 / 掉落 / 持续热度

---

## 每日执行计划

| 时间 | 任务 | 命令 |
|------|------|------|
| 09:30 | 早盘数据快照 | `python3 ~/Desktop/Cursor/topic_rush_collector.py` |
| 12:00 | 午间数据快照 | `python3 ~/Desktop/Cursor/topic_rush_collector.py` |
| 18:30 | 晚盘数据快照 | `python3 ~/Desktop/Cursor/topic_rush_collector.py` |
| 22:00 | 生成昨日/当日回溯报告 | 见下方"回溯报告流程" |

> 采集频率不需要太高，目标是覆盖早盘、午盘、晚盘三个时间窗口即可。
> 如果当天 digest.py 也有跑（Phoebe 手动生成文案时），也会自动存一次快照，可以不重复采集。

---

## 回溯报告流程（22:00 执行）

执行以下命令，把输出整理成结构化报告发给 Phoebe：

```bash
# Step 1：当日排行
python3 ~/Desktop/Cursor/topic_rush_lookback.py --date $(date +%Y-%m-%d)

# Step 2：今日 vs 昨日对比
python3 ~/Desktop/Cursor/topic_rush_lookback.py --compare
```

**报告格式（发给 Phoebe 的内容）**：

```
📊 Topic Rush 今日复盘 · YYYY-MM-DD

【今日 Top 5 话题】
1. {话题名}  峰值净流入 {金额}  （{出现次数}次，{首次→末次时段}）
2. ...

【今日 vs 昨日变化】
🆕 新上榜：{话题名列表}
❌ 掉落：{话题名列表}
🔁 持续热度：{话题名列表}

【今日快照数量】{N} 次
```

---

## 数据来源

- **API**：`https://web3.binance.com/bapi/defi/v1/public/wallet-direct/buw/wallet/market/token/social-rush/rank/list`
- **参数**：`chainId=CT_501`（Solana）、`rankType=20`（Rising）/ `rankType=30`（Viral）
- **公开接口，无需鉴权**
- **关键字段**：
  - `topicId`：话题唯一 ID
  - `name.topicNameCn` / `name.topicNameEn`：话题名
  - `topicNetInflow`：总净流入（美元）
  - `topicNetInflow1h`：近 1h 净流入
  - `topicNetInflowAth`：历史峰值净流入
  - `aiSummary.cn`：AI 生成的中文摘要
  - `tokenList[]`：关联代币列表

---

## 依赖检查

运行前确认：
```bash
python3 --version  # 需要 >= 3.9
# 无额外依赖，只用标准库（urllib, json, datetime, os, glob, argparse）
```

如果出现 `ModuleNotFoundError`，检查是否在正确目录下运行（`~/Desktop/Cursor/`）。

---

## 异常处理指引

| 问题 | 可能原因 | 处理方式 |
|------|----------|----------|
| API 拉取失败 / 超时 | 网络问题或接口变更 | 打印警告，跳过本次采集，下次再试 |
| 快照文件为空 / 0 条话题 | API 返回异常 | 报告给 Phoebe，不生成回溯报告 |
| `--date` 无数据 | 当天没有运行过 collector | 提示：当天无快照，建议先运行 collector |
| `--topic` 无匹配 | 关键词不在过去 7 天的快照里 | 提示：未找到匹配，建议换关键词 |

---

## 未来扩展（第二阶段，暂不执行）

- 回溯报告自动生成 Binance Square / 推特文案
- 接入 Memory Dashboard 做可视化时间轴
- 支持多链（目前只有 Solana CT_501）
- V2 API 接入（当前用 V1 老接口）
