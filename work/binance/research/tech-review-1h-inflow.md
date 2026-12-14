# Topic Rush: Total Net Inflow → 1h Inflow 技术评审

## Jira
- MP: [W3W-38939](https://jira.toolsfdg.net/browse/W3W-38939)
- Web: [W3W-38940](https://jira.toolsfdg.net/browse/W3W-38940)

## PRD
- MP: https://confluence.toolsfdg.net/pages/viewpage.action?pageId=543391387
- Web: https://confluence.toolsfdg.net/pages/viewpage.action?pageId=544369556

---

## 需求概述

将 Topic Rush 话题卡片、筛选器、排序中的「Total Net Inflow」替换为「1h Inflow」，提升实时信号质量。通知推文线上已是 1h Inflow，无需变更。

## 改动范围

| 模块 | 改动点 | MP | Web |
|------|--------|:--:|:---:|
| **话题卡片 - Newest** | 固定显示 1h Inflow（排序逻辑不变，仍按创建时间倒序） | ✅ | ✅ |
| **话题卡片 - Trending** | 展示字段随排序选项联动：选 1h Inflow 排序→显示 1h Inflow，选 Total Net Inflow→显示 Total Net Inflow | ✅ | ✅ |
| **筛选器（Filter）** | 「Total Net Inflow」条件替换为「1h Inflow」，阈值档位不变 | ✅（底部弹层） | ✅（侧边栏） |
| **排序选项** | 选项保持不变（仍支持两种切换），**默认值改为 1h Inflow** | ✅ | ✅ |
| **数字格式化** | 沿用现有 K/M 缩写和精度规则，不变 | — | — |
| **通知推文** | 线上已是 1h Inflow，不动 | — | — |
| **Widget** | 不在本次范围，视上线顺序另行决定 | — | Web 侧 |

## 不改的东西（明确排除）

- 排序选项本身（1h Inflow / Total Net Inflow 两个选项都保留）
- Newest 栏排序逻辑（仍按创建时间倒序）
- 数字格式化规则
- 通知推文

---

## FE 工作项

1. **BTS 新增多语言 key**：「1h Inflow」覆盖卡片 label、筛选器选项、排序选项（3处）
2. **Newest 卡片**：字段从 Total Net Inflow 替换为 1h Inflow（固定）
3. **Trending 卡片**：展示字段与排序选项联动（条件渲染）
4. **筛选器**：条件替换，阈值档位不变
5. **默认排序值**：改为 1h Inflow

> MP 和 Web 逻辑一致，代码分别改。

## BE 待确认

1. **1h Inflow 字段是否已在现有 API 返回中？** 通知推文已在用，话题卡片的 API 是否也已包含？
2. 如已包含 → BE 无新增工作，纯前端改动
3. 如未包含 → 需要在话题列表接口中新增该字段
4. **筛选是前端筛选还是后端筛选？** 如果是后端筛选，筛选条件也需改

---

## 评审需对齐的问题

| # | 问题 | 对谁 |
|---|------|------|
| 1 | 1h Inflow 数据在话题列表 API 中是否已返回？ | BE |
| 2 | 筛选逻辑是前端做还是后端做？ | FE + BE |
| 3 | MP / Web 预估工作量？ | FE |
| 4 | 是否需要设计稿？还是直接改字段文案即可？ | FE |
| 5 | Widget 是否需要同步？ | PM（Phoebe）确认 |

## 预期结论

如果 API 已返回 1h Inflow → 这是一个**纯前端需求**，工作量较小（字段替换 + 联动逻辑 + BTS key），预估 MP/Web 各 1-2 天。
