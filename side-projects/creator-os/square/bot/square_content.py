# ~/Desktop/Cursor/square_content.py
import json
import re
import datetime
from square_config import LLM_MODEL
from square_utils import call_llm

SYSTEM_PROMPT = (
    "你是一个加密货币市场内容分析师，负责撰写 Binance Square 帖子内容。"
    "风格：KOL 分析师，观点鲜明，可以有倾向性和喊单，但必须有数据或事件依据，不能无中生有。"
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


def llm_translate_briefs(top3: list) -> dict:
    """将 top3 的 summaryBrief（英文）翻译成中文，一次 LLM 调用。
    返回 {symbol: zh_brief}，失败时返回空 dict（调用方使用原文兜底）。
    """
    items = "\n".join(
        [f"{t['symbol']}: {t.get('summaryBrief', '')}" for t in top3 if t.get('summaryBrief')]
    )
    if not items:
        return {}
    prompt = (
        f"将以下加密货币社媒摘要翻译成中文，规则：\n"
        f"1. 每条不超过35字，用顿号连接关键事件\n"
        f"2. 对币圈读者可能不熟悉的人物/机构，在名字后加括号注明身份，例如：\n"
        f"   Eric Trump → Eric Trump（特朗普之子）\n"
        f"   Franklin Templeton → Franklin Templeton（美国资管巨头）\n"
        f"   Michael Saylor → Michael Saylor（MicroStrategy创始人）\n"
        f"   常见币圈人物（Vitalik、CZ、SBF、马斯克）无需注释\n"
        f"3. 只输出翻译结果，格式每行一条 'SYMBOL: 中文摘要'，不加任何其他内容\n\n"
        f"{items}"
    )
    result = call_llm(prompt, system=SYSTEM_PROMPT)
    if not result:
        return {}
    out = {}
    for line in result.strip().splitlines():
        if ":" in line:
            sym, _, zh = line.partition(":")
            out[sym.strip()] = zh.strip()
    return out


def format_track_a(top3: list, narrative: str, new_entries: list, dropped: list,
                   zh_briefs: dict = None, onchain_top3: list = None) -> str:
    if not top3:
        return "📅 今日社媒热度日报\n\n（暂无数据）"

    zh_briefs = zh_briefs or {}
    today = datetime.date.today()
    title = f"📅 {today.month}月{today.day}日社媒热度日报"
    lines = [f"{title}\n", "热度 Top 3：\n"]

    for t in top3[:3]:
        sym = t["symbol"]
        sentiment = _sentiment_label(t["sentiment"])
        price = _price_str(t["priceChange"])
        brief = zh_briefs.get(sym) or t.get("summaryBrief") or ""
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

    # 链上热点（Tier 3 新币）
    if onchain_top3:
        lines.append("🔥 链上热点（新币）：")
        for t in onchain_top3[:3]:
            sym = t["symbol"]
            price = _price_str(t["priceChange"])
            sentiment = _sentiment_label(t["sentiment"])
            brief = zh_briefs.get(sym) or t.get("summaryBrief") or ""
            lines.append(f"${sym} · {sentiment} · 24h {price}")
            if brief:
                lines.append(f"{brief}")
        lines.append("")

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
        "如果值得发，写作规则（严格遵守）：\n"
        "① 开头格式固定：'$TOKEN 今天涨了X% / 跌了X%，Twitter 上关于 TOKEN 的讨论近期[情况]，核心围绕[主题]。'一句话开场，不要分段\n"
        "② 口语化第一人称，像真人在写，不像 AI 在生成\n"
        "③ bullet point 列表前用一句简短自然的引导语（如'总结一下'/'几个重点'/'核心在这里'），不要用冗长的'说几个我认为真正重要的点'之类的表达；bullet 用 • 开头，不用 emoji；每条可以加关键词 label 开头（如'收入增量。''技术升级。'），然后跟具体内容\n"
        "④ 禁止写'Twitter 上有帖子提到'/'Twitter 上有人说'等无具体来源的归因语；直接陈述信息内容，不加这类前缀\n"
        "⑤ 禁止出现：'值得持续观察''本身就是一个信号''耐人寻味''这种撕裂感'等 AI 套话\n"
        "⑥ 禁止使用'这不是X，是Y'的对比句式，直接说是什么就行\n"
        "⑦ 观点要鲜明，可以有倾向性，可以喊单，但必须基于数据和事件给出理由\n"
        "⑧ 结尾不加任何链接\n\n"
        "【输出格式——铁律，不得修改字段名、不得嵌套、不得加字段】\n"
        "只输出以下 JSON，不要加 markdown 代码块，不要加任何其他文字：\n"
        '{"should_post": true, "token": "$XXX", "reason": "一句话理由", "content": "完整帖子正文（纯字符串）"}\n'
        "或：\n"
        '{"should_post": false, "token": null, "reason": "一句话理由", "content": null}'
    )
    raw = call_llm(prompt, system=SYSTEM_PROMPT)
    if not raw:
        return {"should_post": False}
    # Strip markdown code fences if present
    cleaned = re.sub(r"```(?:json)?\s*", "", raw).strip().rstrip("`").strip()
    try:
        return json.loads(cleaned)
    except Exception:
        pass
    # Fallback: extract outermost JSON object by brace counting
    try:
        start = cleaned.index("{")
        depth, end = 0, -1
        for i, ch in enumerate(cleaned[start:], start):
            if ch == "{":
                depth += 1
            elif ch == "}":
                depth -= 1
                if depth == 0:
                    end = i
                    break
        if end != -1:
            return json.loads(cleaned[start:end + 1])
    except Exception:
        pass
    return {"should_post": False}


def llm_generate_track_c(symbol: str, price_change_1m: float, oi_change_pct: float,
                          funding_rate: float, ls_ratio: float,
                          current_price: float = 0.0,
                          recent_1h_klines: list = None,
                          hype_token: dict = None) -> str:
    """生成 C 轨期货异动帖子（1m 快照触发版）。

    Args:
        symbol: 代币 symbol（不含 USDT）
        price_change_1m: 1m 快照价格变动 %（正数涨，负数跌）
        oi_change_pct: OI 变化 %
        funding_rate: 资金费率（小数，如 0.0004）
        ls_ratio: 多空比
        current_price: 当前价格
        recent_1h_klines: [(涨跌幅%, 成交量M)] 最近 N 根 1h K线
        hype_token: Social Hype 缓存数据（可为 None）
    """
    direction = "涨幅" if price_change_1m >= 0 else "跌幅"
    p1m_str = "%+.2f%%" % price_change_1m
    oi_desc = ("%+.1f%%" % oi_change_pct) if oi_change_pct >= 0 else ("%.1f%%" % oi_change_pct)
    fr_pct = funding_rate * 100

    # 近期 1h K线描述
    klines_ctx = ""
    if recent_1h_klines:
        klines_ctx = "近期 1h K线（从早到晚）：\n"
        for pct, vol in recent_1h_klines:
            klines_ctx += f"  {pct:+.2f}%  {vol:.1f}M USDT\n"

    # Social Hype 上下文（有才加）
    hype_ctx = ""
    if hype_token:
        sentiment = hype_token.get("sentiment", "")
        summary = hype_token.get("summaryBrief", "") or hype_token.get("summaryDetail", "")
        if sentiment or summary:
            hype_ctx = f"社媒情绪：{sentiment}，摘要：{summary}\n"

    prompt = (
        f"代币 ${symbol} 刚刚出现期货异动。\n"
        f"触发信号：1 分钟{direction} {p1m_str}\n"
        f"当前价格：{current_price}\n"
        f"24h 价格变动：从上下文推断\n"
        f"资金费率：{fr_pct:.4f}%\n"
        f"多空比：{ls_ratio:.2f}\n"
        f"OI 变化（相较上次扫描）：{oi_desc}\n"
        f"{klines_ctx}"
        f"{hype_ctx}"
        "\n"
        "请根据以上数据写一篇 Binance Square 帖子，严格遵守以下格式和规则：\n\n"
        "【格式（一字不差，不得修改结构）】\n"
        "⚠️ 市场异动 · $TOKEN 1 分钟DIRECTION X.XX%\n"
        "\n"
        "[一两句开场白：说明背景，如今天走势、24h 涨跌情况，口语化第一人称]\n"
        "\n"
        "几个重点：\n"
        "\n"
        "• [指标1标题。具体数据说明]\n"
        "\n"
        "• [指标2标题。具体数据说明]\n"
        "\n"
        "• [指标3标题。具体数据说明]\n"
        "\n"
        "我的建议是：[一句具体操作建议，无括号，直接说]\n\n"
        "【写作规则（硬规则，违反则重写）】\n"
        "① 第一行固定格式：⚠️ 市场异动 · $TOKEN 1 分钟涨幅/跌幅 X.XX%（涨幅/跌幅根据正负选择）\n"
        "② 开场白：口语化，像真人在写，结合近期 1h K线走势说背景\n"
        "③ bullet 用 • 开头，每条先写标题（如'持续放量下跌。'），标题后接具体数据\n"
        "④ 社媒信息：只有在有明确事件/叙事时才写，没有信息则不提社媒\n"
        "⑤ 建议结尾：基于数据给出明确倾向（看多/看空/观望/减仓），不绕弯子\n"
        "⑥ 禁止加粗等 Markdown 格式，纯文本\n"
        "⑦ 禁止 AI 套话：值得持续观察、耐人寻味、这不是X是Y、本身就是一个信号\n"
        "⑧ 建议行不加括号\n"
        "⑨ 结尾不加任何链接或标签\n"
        "⑩ 总字数 250 字以内\n\n"
        "【建议参考场景（匹配最符合的一种）】\n"
        "- 单边下跌+资金费率正+无支撑 → 不碰。有多单的逢高减仓\n"
        "- 超跌+开始缩量+支撑附近 → 超跌反弹机会，轻仓短线可以试，止损放前低\n"
        "- 消息面利好+资金流入 → 方向偏多，有仓位的继续拿，没仓位的等回踩再进\n"
        "- 多空信号混乱+方向不明 → 目前多空都不好做，等缩量止跌或有效突破再看\n"
        "- 破位下跌+无支撑 → 结构偏空，有仓位的止损出局，不追多\n"
        "- 有利润+阻力位附近 → 有浮盈的先兑现一半，剩余移动止损保护利润\n"
        "- 关键位置+等确认 → 关注能否守住关键支撑，守住看多，破了不接刀\n"
        "- 叙事强+涨幅已大 → 叙事没问题，但这里不追高，等回踩再看\n"
    )
    prompt = (prompt
        .replace("TOKEN", symbol)
        .replace("DIRECTION", direction)
        .replace("X.XX%", "%.2f%%" % abs(price_change_1m))
    )

    result = call_llm(prompt, system=SYSTEM_PROMPT)
    if not result:
        return (
            f"⚠️ 市场异动 · ${symbol} 1 分钟{direction} {p1m_str}\n\n"
            f"• 资金费率：{fr_pct:.4f}%\n"
            f"• 多空比：{ls_ratio:.2f}\n"
            f"• OI 变化：{oi_desc}\n\n"
            f"我的建议是：数据获取中，请关注后续走势。"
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
        "请将以上信息整合成一篇 Binance Square 帖子，"
        "两个信号都要提到，观点鲜明，可以有倾向性，但必须基于数据给出理由。\n"
        "硬规则：总长度150字以内；禁止 **加粗** 等任何 Markdown 格式，纯文本输出；结尾不加任何链接。"
        f"\n#{symbol}"
    )
    result = call_llm(prompt, system=SYSTEM_PROMPT)
    if not result:
        return (
            f"${symbol} 今天社媒和盘面都出现了异动。\n\n"
            f"社媒面：{b_content[:150]}\n\n"
            f"盘面：过去一小时成交量是日均的{vol_multiplier:.1f}倍，"
            f"持仓量{oi_dir}，资金费率{funding_rate*100:.4f}%。\n\n"
            f"#{symbol}"
        )
    return result
