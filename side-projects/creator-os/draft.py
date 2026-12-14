#!/usr/bin/env python3
"""
creator-os/draft.py
AI 起草 CLI — 从信号到草稿，5分钟完成

用法：
  python3 creator-os/draft.py --platform square --format flash --signal "SUI社媒热度3天涨2倍，价格没动"
  python3 creator-os/draft.py --platform square --format narrative --signal "AI Agent叙事第三轮，Virtuals日活破10万"

格式选项：flash / narrative / recap / dissect / ai_explore
平台选项：square / twitter / xiaohongshu（对应 creator-os/<platform>/ 子目录）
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


def build_system_prompt(brand_bible: str, format_prompt: str, with_images: bool = False) -> str:
    """将 Brand Bible 和格式提示词合并为系统提示词。"""
    image_rule = ""
    if with_images:
        image_rule = """- 帖子会附带截图，截图能展示的数据（价格、盈亏、信号详情）文字不要重复
- 用"图一""图二"指向截图，文字只写截图说不了的：判断逻辑、个人 insight、情绪
- 因为有截图辅助，文字要更短（80字以内），一个 insight 就够
"""
    return f"""你是一个加密市场内容创作者，以下是你的个人品牌定义，你必须完全按照这个风格写作：

{brand_bible}

---

当前任务的写作格式要求：

{format_prompt}

写作规则：
- 用简体中文
- 结尾的 {{{{SIGNATURE}}}} 占位符保留原样，用户会自己替换
- 直接输出帖子正文，不要有任何前言、解释或"以下是..."
- 不知道的数据和细节不要编造，用 [待补] 占位符让用户填
{image_rule}"""


def call_llm(prompt: str, system: str) -> str:
    """调用 Anthropic API 生成文本。"""
    try:
        import anthropic
        api_key = os.environ.get("ANTHROPIC_API_KEY", "")
        if not api_key:
            raise RuntimeError("ANTHROPIC_API_KEY 环境变量未设置")
        base_url = os.environ.get("ANTHROPIC_BASE_URL")
        kwargs = {"api_key": api_key}
        if base_url:
            kwargs["base_url"] = base_url
        client = anthropic.Anthropic(**kwargs)
        resp = client.messages.create(
            model=os.environ.get("LLM_MODEL", "anthropic/claude-sonnet-4.6"),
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
  python3 creator-os/draft.py --platform square --format flash --signal "SUI社媒热度3天涨2倍，价格没动"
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
        "--platform", "-p",
        help="平台名称（如 square / twitter / xiaohongshu），自动指向 creator-os/<platform>/brand-bible.md 和 prompts/",
    )
    parser.add_argument(
        "--with-images",
        action="store_true",
        dest="with_images",
        help="帖子会附带截图，生成更短的文字版本（截图说的事不重复）",
    )
    parser.add_argument(
        "--bible",
        default=None,
        help="Brand Bible 路径（覆盖 --platform 默认值）",
    )
    parser.add_argument(
        "--prompts-dir",
        default=None,
        dest="prompts_dir",
        help="格式提示词目录（覆盖 --platform 默认值）",
    )

    args = parser.parse_args()

    # --platform 快捷参数：自动设置 bible 和 prompts-dir
    if args.platform:
        platform_dir = os.path.join(_HERE, args.platform)
        if args.bible is None:
            args.bible = os.path.join(platform_dir, "brand-bible.md")
        if args.prompts_dir is None:
            args.prompts_dir = os.path.join(platform_dir, "prompts")
    # 未指定 platform 时使用旧默认值（向后兼容）
    if args.bible is None:
        args.bible = DEFAULT_BIBLE_PATH
    if args.prompts_dir is None:
        args.prompts_dir = DEFAULT_PROMPTS_DIR

    # 加载
    print(f"📖 读取 Brand Bible: {args.bible}")
    brand_bible = load_brand_bible(args.bible)

    print(f"📝 格式：{FORMAT_NAMES[args.format]}（{args.format}）")
    format_prompt = load_format_prompt(args.format, args.prompts_dir)

    system_prompt = build_system_prompt(brand_bible, format_prompt, with_images=args.with_images)

    # 生成
    print(f"✍️  生成草稿中...\n{'─' * 50}")
    draft_text = generate_draft(args.signal, system_prompt)

    print(draft_text)
    print(f"{'─' * 50}")
    print("⚠️  记得替换 {{SIGNATURE}} 为你的签名，并加入真实仓位细节。")


if __name__ == "__main__":
    main()
