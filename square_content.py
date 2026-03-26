# ~/Desktop/Cursor/square_content.py
import json
import re
from square_config import SOCIAL_HYPE_LINK, LLM_MODEL
from square_utils import call_llm

SYSTEM_PROMPT = (
    "你是一个加密货币市场内容分析师，负责撰写 Binance Square 帖子内容。"
    "风格：KOL 分析师，有观点，不喊单，不预测价格，不建议买卖。"
    "语言：简体中文。禁止使用「链上」「DEX」。"
)


def _sentiment_label(sentiment: str) -> str:
    return {"Positive": "正面情绪", "Negative": "负面情绪"}.get(sentiment, "中性情绪")


def _price_str(change) -> str:
    v = float(change)
    return f"+{v:.1f}%" if v >= 0 else f"{v:.1f}%"


def llm_extract_narrative(top5: list) -> str:
    """让 LLM 从 Top 5 代币的 summaryDetail 中提炼今日叙事主线（≤20字）。"""
    summaries = "\n".join(
        [f"${t['symbol']}: {t.get('summaryDetail', t.get('summaryBrief', ''))}"
         for t in top5[:5]]
    )
    prompt = (
        f"以下是今日社媒热度最高的5个加密代币的社区摘要：\n{summaries}\n\n"
        "请用不超过20个汉字，提炼出今日整体叙事主线（一句话，不要列举代币名）。"
        "直接输出那句话，不要有任何其他内容。"
    )
    result = call_llm(prompt, system=SYSTEM_PROMPT)
    return result.strip() if result else "市场情绪分化，多方向热点并存"


def format_track_a(top3: list, narrative: str, new_entries: list, dropped: list) -> str:
    if not top3:
        return "📅 今日社媒热度日报\n\n（暂无数据）"

    lines = ["📅 今日社媒热度日报\n", "热度 Top 3：\n"]

    for t in top3[:3]:
        sym = t["symbol"]
        sentiment = _sentiment_label(t["sentiment"])
        price = _price_str(t["priceChange"])
        brief = t.get("summaryBrief") or ""
        tier_tag = " · Binance Alpha" if t.get("tier", 3) == 2 else ""
        lines.append(f"${sym}{tier_tag} · {sentiment} · 24h {price}")
        lines.append(f"{brief}\n")

    lines.append(f"今日叙事主线：{narrative}\n")
    lines.append("─" * 20)

    if new_entries:
        lines.append(f"🆕 新上榜：{'、'.join('$' + s for s in new_entries)}")
    if dropped:
        lines.append(f"📉 已下榜：{'、'.join('$' + s for s in dropped)}")

    if new_entries or dropped:
        lines.append("─" * 20)

    lines.append(f"\n查看完整社媒热度排行 👉 {SOCIAL_HYPE_LINK}")
    lines.append("#加密市场热点")

    return "\n".join(lines)


def llm_evaluate_track_b(top5: list) -> dict:
    """LLM 评估是否发 B 轨帖。返回 {should_post, token, reason, content}"""
    tokens_json = json.dumps(
        [{"symbol": t["symbol"], "tier": t["tier"], "sentiment": t["sentiment"],
          "priceChange": t["priceChange"], "summaryDetail": t.get("summaryDetail", ""),
          "summaryBrief": t.get("summaryBrief", "")}
         for t in top5[:5]],
        ensure_ascii=False
    )
    prompt = (
        f"以下是今日社媒热度 Top 5 代币数据（JSON）：\n{tokens_json}\n\n"
        "请判断是否有一个代币值得单独发一篇 Binance Square 分析帖。"
        "判断标准：summaryDetail 有具体事件/KOL观点/项目进展（强正信号）；"
        "情绪明确 Positive 或 Negative（强正信号）；Tier 1/2 代币（正信号）；"
        "价格变动绝对值>15%且情绪一致（正信号）；内容平淡无具体事件（否决）。"
        "硬规则：Tier 3 代币若正信号不足3个，should_post 必须为 false。\n\n"
        "如果值得发，帖子风格：第一人称，'我发现...'开头，好奇语气，不喊单，不预测价格，"
        f"结尾加：查看完整社媒热度排行 👉 {SOCIAL_HYPE_LINK}\n\n"
        "严格按此 JSON 格式输出（不要有其他内容）：\n"
        '{"should_post": true/false, "token": "$XXX", "reason": "一句话理由", "content": "完整帖子正文"}'
    )
    raw = call_llm(prompt, system=SYSTEM_PROMPT)
    if not raw:
        return {"should_post": False}
    try:
        # Try direct JSON parse first
        return json.loads(raw.strip())
    except Exception:
        pass
    try:
        # Extract JSON object from response (handles prose + code fences)
        m = re.search(r'\{.*?"should_post".*?\}', raw, re.DOTALL)
        if m:
            return json.loads(m.group())
    except Exception:
        pass
    return {"should_post": False}


def llm_generate_track_c(symbol: str, vol_multiplier: float, oi_change_pct: float,
                          funding_rate: float, ls_ratio: float,
                          price_change_pct: float, hype_token: dict = None) -> str:
    """生成 C 轨期货异动帖子。hype_token 为 Social Hype 缓存数据（可为 None）。"""
    hype_ctx = ""
    if hype_token:
        hype_ctx = (
            f"社媒数据：情绪={hype_token.get('sentiment')}，"
            f"摘要={hype_token.get('summaryBrief', '')}"
        )

    oi_dir = "上涨" if oi_change_pct >= 0 else "下降"
    prompt = (
        f"代币 ${symbol} 期货市场数据：\n"
        f"- 过去 1 小时成交量是日均的 {vol_multiplier:.1f} 倍\n"
        f"- 持仓量变化：{oi_dir} {abs(oi_change_pct):.1f}%\n"
        f"- 资金费率：{funding_rate*100:.4f}%\n"
        f"- 多空比：{ls_ratio:.2f}\n"
        f"- 24h 价格变动：{price_change_pct:+.1f}%\n"
        f"{hype_ctx}\n\n"
        "请写一篇 Binance Square 帖子分析这个异动。"
        "格式：直接描述异动数据（数据融入叙事，不要列清单），"
        "给出多空双方各自的逻辑（2-3句），不喊单，不预测价格方向。"
        f"结尾加：查看完整社媒热度排行 👉 {SOCIAL_HYPE_LINK}\n#{symbol}"
    )
    result = call_llm(prompt, system=SYSTEM_PROMPT)
    if not result:
        # 降级模板
        return (
            f"${symbol} 刚出现了比较明显的异动。\n\n"
            f"过去一小时成交量是日均的 {vol_multiplier:.1f} 倍，"
            f"持仓量{oi_dir} {abs(oi_change_pct):.1f}%，"
            f"资金费率 {funding_rate*100:.4f}%。\n\n"
            f"查看完整社媒热度排行 👉 {SOCIAL_HYPE_LINK}\n#{symbol}"
        )
    return result


def llm_generate_track_bc_merged(symbol: str, b_content: str,
                                  vol_multiplier: float, oi_change_pct: float,
                                  funding_rate: float) -> str:
    """生成 B+C 合并帖子。"""
    oi_dir = "↑" if oi_change_pct >= 0 else "↓"
    prompt = (
        f"${symbol} 今天社媒和盘面都出现了异动。\n\n"
        f"社媒面背景：{b_content[:200]}\n\n"
        f"盘面数据：过去1小时成交量是日均的{vol_multiplier:.1f}倍，"
        f"持仓量{oi_dir}{abs(oi_change_pct):.1f}%，资金费率{funding_rate*100:.4f}%。\n\n"
        "请将以上信息整合成一篇自然流畅的 Binance Square 帖子，"
        "两个信号都要提到，不喊单，不预测价格。"
        f"结尾加：查看完整社媒热度排行 👉 {SOCIAL_HYPE_LINK}\n#{symbol}"
    )
    result = call_llm(prompt, system=SYSTEM_PROMPT)
    if not result:
        return (
            f"${symbol} 今天社媒和盘面都出现了异动。\n\n"
            f"社媒面：{b_content[:150]}\n\n"
            f"盘面：过去一小时成交量是日均的{vol_multiplier:.1f}倍，"
            f"持仓量{oi_dir}，资金费率{funding_rate*100:.4f}%。\n\n"
            f"两个信号同时出现，值得关注。\n\n"
            f"查看完整社媒热度排行 👉 {SOCIAL_HYPE_LINK}\n#{symbol}"
        )
    return result
