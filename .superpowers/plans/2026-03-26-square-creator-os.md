# Square Creator OS Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 搭建 `creator-os/` 目录，包含所有 markdown 模板 + AI 起草 CLI 脚本，让你5分钟内从信号到草稿。

**Architecture:** 三个独立部分：(1) 静态模板文件（Brand Bible、KOL Profiles、帖子存档、帖子日志）；(2) `draft.py` CLI 脚本，读取 brand-bible.md 注入系统提示词，按格式生成草稿；(3) 手工内容任务清单（KOL 研究 + Brand Bible 填写）。`draft.py` 直接调用 Anthropic SDK，不依赖 `binance-square/` 模块。

**Tech Stack:** Python 3, anthropic SDK, argparse, pytest

**Spec:** `docs/superpowers/specs/2026-03-26-square-creator-os-design.md`

---

## File Structure

```
creator-os/
├── brand-bible.md              # 人设定义，draft.py 读取注入系统提示词
├── post-archive.md             # 好帖存档，手动维护
├── post-log.md                 # 帖子数据记录，手动维护
├── kol-profiles/
│   ├── _template.md            # KOL Profile Card 模板
│   └── (xxx.md per KOL)        # 研究完一个填一个
├── prompts/
│   ├── flash.md                # 数据闪光 格式提示词
│   ├── narrative.md            # 叙事捕捉 格式提示词
│   ├── recap.md                # 交易复盘 格式提示词
│   ├── dissect.md              # 产品解剖 格式提示词
│   └── ai_explore.md           # AI时代探索 格式提示词
├── draft.py                    # AI 起草 CLI 入口
└── tests/
    └── test_draft.py           # draft.py 的单元测试
```

---

## Task 1: 目录结构 + Brand Bible 模板

**Files:**
- Create: `creator-os/brand-bible.md`
- Create: `creator-os/post-archive.md`
- Create: `creator-os/post-log.md`
- Create: `creator-os/kol-profiles/_template.md`

- [ ] **Step 1: 创建 brand-bible.md 模板**

```markdown
# Brand Bible

> 所有内容生产的基准文件。draft.py 会读取此文件注入系统提示词。
> 完成 KOL 研究后填写此文件。

## 身份定位

**定位句（1句话）：**
<!-- 例：985出来的 crypto PM，高频交易者。用数据和产品视角看市场，AI 时代在探索更多可能性。 -->
[待填写]

**三层身份：**
- 学历背景：985商学院毕业
- 职业身份：Crypto Senior PM（在加密行业做产品）
- 市场身份：高频交易者（真实参与市场，观点有成本）

**核心稀缺性（为什么关注我而不是别人）：**
[基于 KOL 研究结论填写]

## 内容支柱

| 支柱 | 比例 | 范围 |
|------|------|------|
| 📊 数据叙事 | 40% | 社媒热度数据、链上数据、情绪/价格背离 |
| ⚡ 交易视角 | 35% | 我的仓位和理由、高频交易发现 |
| 🔧 产品视角 | 25% | 协议机制分析、AI时代探索 |

## 声音风格

**做的：**
- 好奇驱动，发现了什么就直说
- 观点鲜明，不含糊，不两头堵
- 可以喊单，但要给出理由
- 口语、短句、有情绪、有温度
- 偶尔说自己的仓位/错误/困惑（活人感来源）

**不做的：**
- 观点模糊、两面都说
- 像 AI 生成的平铺直叙
- 没有数据支撑的情绪渲染
- 搬运别人帖子不加观点
- 永远只"分析"，从不亮立场

## 标志元素

**钩子公式：**「数字 + 意外感」开头

**结尾签名：**
[你的固定 CTA + 话题标签，填写后保持一致]

**发帖节奏：** 每周 3-4 帖，宁少勿水
```

- [ ] **Step 2: 创建 post-archive.md 模板**

```markdown
# 好帖存档

> 记录值得学习的帖子（自己的 + 竞品的）。打标签方便后续分析。
> 格式：| 日期 | 博主 | 链接/截图 | 格式类型 | 话题 | 钩子类型 | 为什么值得记 |

## 存档

| 日期 | 博主 | 内容摘要 | 格式 | 话题 | 钩子 | 学到什么 |
|------|------|---------|------|------|------|---------|
| | | | | | | |

## 钩子类型参考

- **数字冲击**：开头放一个意外的具体数字
- **反直觉**：说出和大多数人预期相反的东西
- **我做了/我发现了**：第一人称揭示
- **时间紧迫**：这个信号只有现在有效
- **疑问**：提出一个读者自己也想知道答案的问题
```

- [ ] **Step 3: 创建 post-log.md 模板**

```markdown
# 帖子数据记录

> 每帖发出后，分别在 1h 和 24h 后记录数据。
> 每周日复盘：哪帖最好？哪帖低于预期？下周测试什么？

## 记录表

| 日期 | 格式 | 话题关键词 | 1h点赞 | 1h评论 | 1h收藏 | 24h点赞 | 24h评论 | 24h收藏 | 24h涨粉 | 备注 |
|------|------|-----------|--------|--------|--------|---------|---------|---------|---------|------|
| | | | | | | | | | | |

## 重点指标参考

- **收藏/点赞比** → 内容实用价值（高于 0.3 算好）
- **评论/点赞比** → 争议/共鸣程度（高于 0.15 说明触动了人）
- **涨粉/24h点赞比** → 转化效率

## 周复盘记录

### YYYY-WW周
- 最佳帖：
- 低于预期：
- 下周测试：
```

- [ ] **Step 4: 创建 KOL Profile 模板**

```markdown
# @username — 一句话定位

**基础信息**

| 项目 | 内容 |
|------|------|
| 粉丝数 | |
| 日均发帖 | |
| 主要语言 | |
| 活跃时间段 | |

**内容支柱**
<!-- 他/她主要写什么话题，3个左右 -->
-
-
-

**常用格式**
<!-- 列表型/散文型/数据图/问答型 -->
-

**钩子风格**
<!-- 如何开头？举1-2个例子 -->
-

**标志句式**
<!-- 重复出现的句型或用语 -->
-

**高互动帖规律**
<!-- 观察他/她点赞最多的5帖，共同特征是什么？ -->
-

**可借鉴**
-

**刻意差异化**
<!-- 他/她做的我不想做，或我能做得更好的 -->
-

**代表帖存档**
<!-- 贴链接或截图描述，最多3条 -->
1.
2.
3.
```

- [ ] **Step 5: 提交**

```bash
git add creator-os/
git commit -m "feat: add creator-os templates (brand-bible, post-log, kol-profile)"
```

---

## Task 2: 格式提示词模板

**Files:**
- Create: `creator-os/prompts/flash.md`
- Create: `creator-os/prompts/narrative.md`
- Create: `creator-os/prompts/recap.md`
- Create: `creator-os/prompts/dissect.md`
- Create: `creator-os/prompts/ai_explore.md`

- [ ] **Step 1: 创建 flash.md（数据闪光）**

```markdown
# 数据闪光 格式提示词

## 格式结构
1. 开头：一个意外的数字 + 意外感（1句，直接开始，不要"我发现"这种废话开头）
2. 我的解读：为什么这个数字意外？背后说明什么？（2-3句）
3. 我的仓位或行动：我怎么做的，为什么（1-2句，要具体，不要模糊）
4. 结尾签名：{{SIGNATURE}}

## 风格要求
- 短句，口语，不超过200字
- 数字必须在第一句出现
- 必须亮出自己的立场，不能两头堵
- 禁止用"需要关注"、"建议结合风险承受能力"此类废话

## 示例
$SUI 社媒热度3天涨了2倍，价格没动。

这种背离我见过好几次——通常是大资金在吸筹，散户情绪先到位，但价格还没跟上。历史上这种背离持续不超过72小时。

我加仓了。错了我认。

{{SIGNATURE}}
```

- [ ] **Step 2: 创建 narrative.md（叙事捕捉）**

```markdown
# 叙事捕捉 格式提示词

## 格式结构
1. 开头：直接点名这个叙事是什么（1句）
2. 为什么是现在：触发这个叙事的具体事件或数据（2-3句）
3. 这次和上次有什么不同：避免"又一次炒作"的质疑（1-2句）
4. 我看到的机会：具体说，不含糊（1-2句）
5. 结尾签名：{{SIGNATURE}}

## 风格要求
- 不超过250字
- 必须说清楚"为什么是现在"，不能只是"xxx叙事来了"
- 要有自己的判断，不是复述新闻

## 示例
AI Agent叙事第三轮启动了，这次不一样。

前两次靠概念推，没有真实用户。这次 Virtuals 日活破10万，$ai16z 的 agent 框架有1000+开发者在用——这是实际使用量，不是 NFT 地址数。

和前两轮最大的区别：这次有留存。用户用了之后还在用。

我在布局 $VIRTUAL 和 $ARC。不是追，是认为这个叙事现在才到中段。

{{SIGNATURE}}
```

- [ ] **Step 3: 创建 recap.md（交易复盘）**

```markdown
# 交易复盘 格式提示词

## 格式结构
1. 开头：我做了什么，结果是什么（1句，直接说，不铺垫）
2. 当时的逻辑：为什么这么做（2-3句）
3. 错在哪里 / 对在哪里：复盘（2-3句）
4. 我学到了什么：可以迁移的一条经验（1句）
5. 结尾签名：{{SIGNATURE}}

## 风格要求
- 不超过200字
- 认错帖要真实，不要"其实我早就知道会这样"
- 对了也要说清楚对在哪里，不是炫耀
- 这个格式最忌讳：做错了但说"市场太难预测"来推卸

## 示例
ETH 这把我错了，亏了不少。

我的逻辑是 ETF 资金流入会支撑价格，加上链上数据没有大额出逃。但我低估了宏观压力——美债收益率这周大幅上行，风险资产全面承压，ETH 没有理由独善其身。

错在：把链上数据当成唯一信号，忽视了宏观相关性。ETH 在机构化之后，宏观敏感度跟以前不一样了。

学到：宏观周期里，链上数据是滞后指标，不能用来对抗宏观趋势。

{{SIGNATURE}}
```

- [ ] **Step 4: 创建 dissect.md（产品解剖）**

```markdown
# 产品解剖 格式提示词

## 格式结构
1. 开头：这个产品/协议做了一件什么事（1句，具体）
2. 机制亮点：从 PM 视角看设计上有意思的地方（2-3句）
3. 风险或局限：不能只说好的（1-2句）
4. 这对用户/交易者意味着什么：落地一下（1-2句）
5. 结尾签名：{{SIGNATURE}}

## 风格要求
- 不超过300字
- 要有 PM 视角，不是翻白皮书
- 必须有一个"我觉得这个设计有意思是因为..."的判断
- 风险要具体，不是"存在智能合约风险"这种废话

## 示例
42.space 做了一件有意思的事：把预测市场的结算机制套进了 Bonding Curve。

传统预测市场是对赌，有人赢就有人输，零和。42.space 用 Power Curve 定价——早进的人拿到更多筹码，等事件结算时按比例分配奖池。本质上还是预测市场，但早期参与者的激励更强，因为进场越早越便宜。

风险在于事件选题质量。如果大量事件结果模糊或者争议性高，Oracle 结算会很难搞，用户体验会崩。这是我看这个项目最大的顾虑。

对交易者来说：这是一种做 Event-driven 仓位的新方式，风险比直接开合约小，上行收益更结构化。值得关注但别重仓早期。

{{SIGNATURE}}
```

- [ ] **Step 5: 创建 ai_explore.md（AI时代探索）**

```markdown
# AI时代探索 格式提示词

## 格式结构
1. 开头：我在用 AI 做什么 / 发现了什么（1句，具体）
2. 我怎么做的：过程（2-3句，要有细节，不是"用了AI"就结束）
3. 效果或发现：结果怎么样，有什么意外（1-2句）
4. 这对 crypto 从业者意味着什么：扩展一下（1-2句）
5. 结尾签名：{{SIGNATURE}}

## 风格要求
- 不超过250字
- 要有具体的工具/方法，不是"AI很厉害"
- 分享真实探索过程，包括踩坑
- 这是建立"AI时代探索者"人设的核心格式，要让读者感觉在跟着你一起探索

## 示例
我用 Claude 搭了一个自动监控 Topic Rush 数据的脚本，每天早上给我推3个社媒热度在涨但价格还没动的 token。

花了两个晚上，主要难点是 API 权限和数据清洗。最后跑起来了，第一天推给我 $SUI，我去看了一眼确实热度飙升，加了一点仓，24小时后价格跟上来了。

这只是一个小实验，但让我意识到：对 crypto 从业者来说，能不能把数据转化成可执行的信号，现在是可以用 AI 搭的。不需要会写代码，需要的是知道要监控什么。

{{SIGNATURE}}
```

- [ ] **Step 6: 提交**

```bash
git add creator-os/prompts/
git commit -m "feat: add post format prompt templates (5 formats)"
```

---

## Task 3: draft.py — AI 起草 CLI

**Files:**
- Create: `creator-os/draft.py`
- Create: `creator-os/tests/test_draft.py`

- [ ] **Step 1: 写失败测试**

创建 `creator-os/tests/test_draft.py`：

```python
import sys
import os
import json
from unittest.mock import patch, MagicMock

# 让测试能 import creator-os 下的模块
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import draft

# ── 测试：brand bible 加载 ─────────────────────────────

def test_load_brand_bible_returns_content(tmp_path):
    bible = tmp_path / "brand-bible.md"
    bible.write_text("# Brand Bible\n\n定位：crypto PM")
    result = draft.load_brand_bible(str(bible))
    assert "crypto PM" in result


def test_load_brand_bible_missing_file_raises():
    try:
        draft.load_brand_bible("/nonexistent/path.md")
        assert False, "should have raised"
    except FileNotFoundError:
        pass


# ── 测试：格式提示词加载 ───────────────────────────────

def test_load_format_prompt_flash(tmp_path):
    prompts_dir = tmp_path / "prompts"
    prompts_dir.mkdir()
    (prompts_dir / "flash.md").write_text("# 数据闪光\n格式要求...")
    result = draft.load_format_prompt("flash", str(prompts_dir))
    assert "数据闪光" in result


def test_load_format_prompt_unknown_raises(tmp_path):
    try:
        draft.load_format_prompt("unknown_format", str(tmp_path))
        assert False, "should have raised"
    except ValueError:
        pass


VALID_FORMATS = ["flash", "narrative", "recap", "dissect", "ai_explore"]

def test_all_formats_accepted(tmp_path):
    prompts_dir = tmp_path / "prompts"
    prompts_dir.mkdir()
    for fmt in VALID_FORMATS:
        (prompts_dir / f"{fmt}.md").write_text(f"# {fmt}")
    for fmt in VALID_FORMATS:
        result = draft.load_format_prompt(fmt, str(prompts_dir))
        assert fmt in result


# ── 测试：系统提示词构建 ──────────────────────────────

def test_build_system_prompt_contains_bible_and_format():
    bible = "你是一个加密分析师"
    fmt_prompt = "写法：短句，有观点"
    result = draft.build_system_prompt(bible, fmt_prompt)
    assert "加密分析师" in result
    assert "短句，有观点" in result


# ── 测试：生成草稿（mock LLM）────────────────────────

def test_generate_draft_calls_llm_and_returns_text():
    with patch("draft.call_llm") as mock_llm:
        mock_llm.return_value = "这是一篇测试草稿"
        result = draft.generate_draft(
            signal="SUI热度涨了3倍",
            system_prompt="你是分析师",
        )
    assert result == "这是一篇测试草稿"
    mock_llm.assert_called_once()


def test_generate_draft_raises_on_empty_llm_response():
    with patch("draft.call_llm") as mock_llm:
        mock_llm.return_value = ""
        try:
            draft.generate_draft(signal="test", system_prompt="test")
            assert False, "should have raised"
        except RuntimeError:
            pass
```

- [ ] **Step 2: 运行测试，确认全部失败**

```bash
cd /Users/panphoebe/Desktop/Cursor
python3 -m pytest creator-os/tests/test_draft.py -v
```

预期：`ModuleNotFoundError: No module named 'draft'`（还没写）

- [ ] **Step 3: 实现 draft.py**

```python
#!/usr/bin/env python3
"""
creator-os/draft.py
AI 起草 CLI — 从信号到草稿，5分钟完成

用法：
  python3 creator-os/draft.py --format flash --signal "SUI社媒热度3天涨2倍，价格没动"
  python3 creator-os/draft.py --format narrative --signal "AI Agent叙事第三轮，Virtuals日活破10万"

格式选项：flash / narrative / recap / dissect / ai_explore
"""

import argparse
import os
import sys

# ── 路径配置 ─────────────────────────────────────────

_HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_BIBLE_PATH = os.path.join(_HERE, "brand-bible.md")
DEFAULT_PROMPTS_DIR = os.path.join(_HERE, "prompts")

VALID_FORMATS = ["flash", "narrative", "recap", "dissect", "ai_explore"]

FORMAT_NAMES = {
    "flash": "数据闪光",
    "narrative": "叙事捕捉",
    "recap": "交易复盘",
    "dissect": "产品解剖",
    "ai_explore": "AI时代探索",
}

# ── 核心函数 ─────────────────────────────────────────

def load_brand_bible(path: str = DEFAULT_BIBLE_PATH) -> str:
    """读取 brand-bible.md 内容。文件不存在则抛出 FileNotFoundError。"""
    if not os.path.exists(path):
        raise FileNotFoundError(f"Brand Bible not found: {path}\n请先填写 creator-os/brand-bible.md")
    with open(path, encoding="utf-8") as f:
        return f.read()


def load_format_prompt(fmt: str, prompts_dir: str = DEFAULT_PROMPTS_DIR) -> str:
    """读取格式提示词文件。格式不存在则抛出 ValueError。"""
    if fmt not in VALID_FORMATS:
        raise ValueError(f"未知格式: {fmt}。有效格式: {', '.join(VALID_FORMATS)}")
    path = os.path.join(prompts_dir, f"{fmt}.md")
    if not os.path.exists(path):
        raise FileNotFoundError(f"格式模板不存在: {path}")
    with open(path, encoding="utf-8") as f:
        return f.read()


def build_system_prompt(brand_bible: str, format_prompt: str) -> str:
    """将 Brand Bible 和格式提示词合并为系统提示词。"""
    return f"""你是一个加密市场内容创作者，以下是你的个人品牌定义，你必须完全按照这个风格写作：

{brand_bible}

---

当前任务的写作格式要求：

{format_prompt}

写作规则：
- 用简体中文
- 结尾的 {{{{SIGNATURE}}}} 占位符保留原样，用户会自己替换
- 直接输出帖子正文，不要有任何前言、解释或"以下是..."
"""


def call_llm(prompt: str, system: str) -> str:
    """调用 Anthropic API 生成文本。"""
    try:
        import anthropic
        api_key = os.environ.get("ANTHROPIC_API_KEY", "")
        if not api_key:
            raise RuntimeError("ANTHROPIC_API_KEY 环境变量未设置")
        client = anthropic.Anthropic(api_key=api_key)
        resp = client.messages.create(
            model=os.environ.get("LLM_MODEL", "claude-sonnet-4-6"),
            max_tokens=1024,
            system=system,
            messages=[{"role": "user", "content": prompt}],
        )
        return resp.content[0].text
    except Exception as e:
        print(f"[WARN] LLM call failed: {e}", file=sys.stderr)
        return ""


def generate_draft(signal: str, system_prompt: str) -> str:
    """生成帖子草稿。LLM 返回空内容时抛出 RuntimeError。"""
    prompt = f"信号/素材：{signal}\n\n请按上述格式写一篇帖子。"
    result = call_llm(prompt, system=system_prompt)
    if not result:
        raise RuntimeError("LLM 返回空内容，请检查 API Key 和网络")
    return result


# ── CLI 入口 ─────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="Square Creator OS — AI 起草帖子",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
格式选项：
  flash       数据闪光（意外数据点 + 我的解读 + 我的仓位）
  narrative   叙事捕捉（叙事正在形成 + 为什么现在 + 我的机会）
  recap       交易复盘（做对/做错 + 当时逻辑 + 我学到了什么）
  dissect     产品解剖（协议机制 + PM视角亮点 + 风险）
  ai_explore  AI时代探索（我在用AI做什么 + 过程 + 发现）

示例：
  python3 creator-os/draft.py --format flash --signal "SUI社媒热度3天涨2倍，价格没动"
        """,
    )
    parser.add_argument(
        "--format", "-f",
        required=True,
        choices=VALID_FORMATS,
        help=f"帖子格式：{' / '.join(VALID_FORMATS)}",
    )
    parser.add_argument(
        "--signal", "-s",
        required=True,
        help="信号或素材描述（一句话说清楚你看到了什么）",
    )
    parser.add_argument(
        "--bible",
        default=DEFAULT_BIBLE_PATH,
        help=f"Brand Bible 路径（默认：{DEFAULT_BIBLE_PATH}）",
    )
    parser.add_argument(
        "--prompts-dir",
        default=DEFAULT_PROMPTS_DIR,
        help=f"格式提示词目录（默认：{DEFAULT_PROMPTS_DIR}）",
    )

    args = parser.parse_args()

    # 加载
    print(f"📖 读取 Brand Bible: {args.bible}")
    brand_bible = load_brand_bible(args.bible)

    print(f"📝 格式：{FORMAT_NAMES[args.format]}（{args.format}）")
    format_prompt = load_format_prompt(args.format, args.prompts_dir)

    system_prompt = build_system_prompt(brand_bible, format_prompt)

    # 生成
    print(f"✍️  生成草稿中...\n{'─' * 50}")
    draft_text = generate_draft(args.signal, system_prompt)

    print(draft_text)
    print(f"{'─' * 50}")
    print("⚠️  记得替换 {{SIGNATURE}} 为你的签名，并加入真实仓位细节。")


if __name__ == "__main__":
    main()
```

- [ ] **Step 4: 运行测试，确认通过**

```bash
cd /Users/panphoebe/Desktop/Cursor
python3 -m pytest creator-os/tests/test_draft.py -v
```

预期：所有测试 PASS

- [ ] **Step 5: 冒烟测试（需要 ANTHROPIC_API_KEY）**

```bash
cd /Users/panphoebe/Desktop/Cursor
python3 creator-os/draft.py --format flash --signal "SUI社媒热度3天涨2倍，价格没动，我加仓了"
```

预期：输出一段草稿，结尾包含 `{{SIGNATURE}}`

- [ ] **Step 6: 提交**

```bash
git add creator-os/draft.py creator-os/tests/
git commit -m "feat: add draft.py AI drafting CLI with tests"
```

---

## Task 4: KOL 研究（手工任务清单）

> 这是内容任务，不是代码任务。完成后填写 `creator-os/brand-bible.md` 最终版。

- [ ] **Step 1: 确定6-8个目标 KOL**

在 Binance Square 搜索关键词"社媒热度"、"链上数据"、"叙事"、"做多"，找符合以下条件的博主：
- 粉丝 10k+
- 最近30天有活跃发帖
- 主打数据分析或趋势判断

记录到 `creator-os/kol-profiles/` 下各自的 md 文件（用 `_template.md` 为模板）。

- [ ] **Step 2: 深读每人最近30帖**

用 `creator-os/kol-profiles/_template.md` 模板填写每个 KOL 的 Profile Card。

重点关注：
- 高互动帖（赞+评论前5名）有什么共同特征？
- 他们的钩子是什么类型的？
- 什么话题最容易出圈？
- 有没有没人做的空白？

- [ ] **Step 3: 提炼洞察，更新 brand-bible.md**

基于 KOL 研究结论：
- 填写"核心稀缺性"字段
- 确认或调整"内容支柱"比例
- 填写"结尾签名"固定内容
- 最终确定"定位句"

- [ ] **Step 4: 提交 KOL profiles 和最终版 brand-bible.md**

```bash
git add creator-os/kol-profiles/ creator-os/brand-bible.md
git commit -m "docs: add KOL profiles and finalize brand-bible"
```

---

## 快速使用参考

```bash
# 生成数据闪光帖
python3 creator-os/draft.py -f flash -s "SUI社媒热度3天涨2倍，价格没动"

# 生成叙事捕捉帖
python3 creator-os/draft.py -f narrative -s "AI Agent叙事第三轮，Virtuals日活破10万"

# 生成交易复盘帖
python3 creator-os/draft.py -f recap -s "ETH这把做错了，宏观压力低估"

# 跑测试
python3 -m pytest creator-os/tests/ -v
```
