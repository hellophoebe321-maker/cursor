# Phoebe 会议表现复盘

> 在听见（tingjian）会议洞察 tab 中，为 Phoebe 提供个人表现评分和改进建议。

## 背景

Phoebe 参加工作会议后，经常事后复盘才意识到问题：没抓住关键信息、追问不够深、说了但没影响到决策。这三个问题互相关联且难以自我察觉。需要一个「毒舌教练」在每次分析会议后自动给出评价。

## 需求

- AI 读完全部会议对话，理解上下文后，对 Phoebe 的表现进行评估
- 四个评估维度：信息获取、沟通效率、影响力、追问深度
- 逐段扫描但不逐段输出——只点评真正有价值的段落，有就说没有就不说
- 毒舌教练风格：直接、不留情面、但每条批评附带具体改进方案
- 嵌入现有会议洞察 tab，不新增页面或入口

## 技术设计

### 数据流

```
POST /api/meetings/{id}/analyze
  ├── analyze_meeting()           ← 现有 LLM 调用
  ├── review_phoebe(segments)     ← 新增独立 LLM 调用
  └── 合并结果 → analysis_json
```

不新增 API 端点、不新增数据库表/字段。`phoebe_review` 作为 analysis_json 的一个 key 存储。

### Backend: `services/assistant.py`

新增函数 `review_phoebe(segments: list[dict]) -> dict | None`：

1. 从 segments 中识别 Phoebe（speaker_label 包含 "Phoebe"），没找到则返回 None
2. 构建转录文本：所有 segment 保持原序，Phoebe 的发言用 `>>>` 标记
3. 独立 LLM 调用，使用毒舌教练 system prompt
4. 返回结构化 JSON

**Phoebe 识别**：`speaker_label` 包含 "Phoebe"（不区分大小写）。

**System Prompt 核心指令**：

```
你是一个毒舌但真心希望对方进步的会议教练。
直接、犀利、不留情面——但每一条批评都要给出具体的替代方案。

评审原则：
- 读完所有对话，理解每段发言的前因后果和实际效果
- 只点评真正有价值的段落——有就说，没有就不说，不凑数也不压缩
- 一段普通的发言不需要你的评价
- 每条点评必须对她的成长有具体帮助，否则不要输出
- 目的是帮她变成更强的信息工作者，不是展示你的分析能力

四个评估维度：
1. info_capture（信息获取）：是否抓住了会议中的关键信号、数据、决策？
2. communication（沟通效率）：表达是否精准、有结构、不浪费别人时间？
3. influence（影响力）：发言是否实际影响了讨论方向或决策？
4. probing（追问深度）：在关键节点是否追问到了根因/细节/承诺？
```

**Segment ID 映射策略**：LLM 不可靠地输出 UUID，因此使用编号映射。构建 prompt 时为每段编号 `[#1]`、`[#2]`...，LLM 输出中引用编号，代码层面维护 `{编号: segment_id}` 映射表，将 LLM 的编号转换为真实 UUID。

**输入格式示例**：
```
[#1][Allen] 这个方案下周上线
[#2]>>> [Phoebe] 我觉得可以
[#3][Allen] 那就这么定了
```

**输出 JSON**：

```json
{
  "overall_score": 5.5,
  "overall_verdict": "你在场但不在局——信息接收了，但没有转化成影响力。",
  "dimensions": {
    "info_capture":    {"score": 7, "comment": "关键数据记住了，但没追问落地细节"},
    "communication":   {"score": 5, "comment": "废话比有效输出多"},
    "influence":       {"score": 4, "comment": "说了等于没说——没有人因为你的发言改变立场"},
    "probing":         {"score": 6, "comment": "问了问题但浅了一层，差一步到根因"}
  },
  "segment_reviews": [
    {
      "seg_index": 2,
      "tag": "improve",
      "original": "我觉得这个方案还行吧",
      "reason": "立场模糊——'还行吧'在会议中是噪音",
      "suggestion": "直接说：'方案解决了X，但Y没覆盖，我建议补一个Z'",
      "dimension": "influence"
    }
  ]
}
```

- `seg_index`：LLM 输出编号，代码层将其转换为 `segment_id`
- `tag` 枚举：`good`（值得强化）/ `improve`（需要改进）/ `missed`（错失机会——本该说话但没说）
- `dimension`：该段主要关联的维度

**验证函数 `_validate_phoebe_review(data, index_to_id)`**：
- 校验 `overall_score` 为 0-10 的数字
- 校验 `dimensions` 四个 key 都存在且 score 为数字
- 校验 `segment_reviews` 中的 `seg_index` 在映射表中存在，转换为 `segment_id`
- 无效的 `seg_index` 条目静默丢弃
- `tag` 不在枚举中则默认 `improve`

### `analyze_meeting_endpoint` 集成

在 `analyze_meeting()` 调用之后：

```python
# Build segments with IDs for Phoebe review
seg_with_ids = [
    {"id": s.id, "text": s.edited_text or s.raw_text,
     "speaker_label": s.speaker_label, "start_time": s.start_time}
    for s in segments
]
from services.assistant import review_phoebe
phoebe = review_phoebe(seg_with_ids)
if phoebe:
    result["phoebe_review"] = phoebe
```

注意：现有 `seg_dicts` 不含 `id`/`start_time`，需要另建带完整字段的列表传给 `review_phoebe`。

### Frontend: 会议洞察 tab

在 `loadInsights()` 函数中，所有现有 section 之后，新增 Phoebe 复盘 section。

**渲染逻辑**：
- 从 `lastAnalysisData.phoebe_review` 读取
- 没有数据时不渲染（静默跳过）
- 总评分：大号字体 + 颜色（≤4 红、5-7 黄、≥8 绿）
- 四维度：横排 grid，每个维度一个 card（分数 + 一句话评价）
- 段落点评：卡片列表，颜色编码（🟢 good / 🟡 improve / 🔴 missed）
- 点击段落卡片 → 左侧转录跳转到对应 segment

**UI 结构**：

```html
<div class="insights-section">
  <h4 class="insights-title">
    <i data-lucide="target"></i> Phoebe 复盘
  </h4>
  <!-- 总评分 + 总评语 -->
  <div class="review-overall">
    <span class="review-score review-score-{color}">5.5</span>
    <span class="review-verdict">"你在场但不在局..."</span>
  </div>
  <!-- 四维度 grid -->
  <div class="review-dimensions">
    <div class="review-dim">信息获取 7/10 ...</div>
    <div class="review-dim">沟通效率 5/10 ...</div>
    <div class="review-dim">影响力 4/10 ...</div>
    <div class="review-dim">追问深度 6/10 ...</div>
  </div>
  <!-- 段落点评 -->
  <div class="review-segments">
    <div class="review-seg review-tag-improve" data-seg-id="...">
      <div class="review-seg-header">🟡 03:24</div>
      <div class="review-seg-original">"原话..."</div>
      <div class="review-seg-reason">→ 点评原因</div>
      <div class="review-seg-suggestion">💡 建议...</div>
    </div>
  </div>
</div>
```

### CSS

添加到 `style.css`（实际被 index.html 加载的样式文件）：
- `.review-overall` — 总评分区域
- `.review-score` — 大号分数，三档颜色
- `.review-verdict` — 总评语，斜体
- `.review-dimensions` — 4列 grid
- `.review-dim` — 维度卡片
- `.review-seg` — 段落点评卡片，左边框颜色编码
- `.review-tag-good/improve/missed` — tag 对应的颜色

## 边界条件

- Phoebe 不在会议中（speaker_label 没有匹配）→ 不生成 review，前端不渲染
- 会议太短（Phoebe 发言 < 3 个 segment，基于合并后 seg_dicts 计数）→ 返回 null，不做无意义评价
- LLM 调用失败 → 记 warning log，不影响其他分析结果
- segment_reviews 为空（没有值得点评的）→ 只显示总评分和维度，不显示段落区域

## 不做的事

- 不新增数据库表或字段
- 不新增 API 端点
- 不新增前端页面或 tab
- 不对其他参会者做表现评估
- 不做历史趋势追踪（后续迭代考虑）
