#!/usr/bin/env python3
"""
Topic Rush 每日盘点脚本
用法：python3 topic_rush_digest.py
早盘（09:30 前）自动标"早盘"，晚盘（12:00 后）标"晚盘"
"""

import urllib.request
import json
import datetime

try:
    from topic_rush_collector import save_snapshot
    _SNAPSHOT_ENABLED = True
except ImportError:
    _SNAPSHOT_ENABLED = False

# ── 配置 ──────────────────────────────────────────────
CHAIN_ID = "CT_501"          # Solana
MIN_NET_INFLOW = 5000        # 话题净流入门槛（美元）
TOP_N = 3                    # 每次取 Top N 条
RANK_TYPES = [20, 30]        # 20=Rising, 30=Viral
# ──────────────────────────────────────────────────────


def fetch_topics(rank_type: int) -> list:
    url = (
        f"https://web3.binance.com/bapi/defi/v1/public/wallet-direct/buw/wallet/"
        f"market/token/social-rush/rank/list"
        f"?chainId={CHAIN_ID}&rankType={rank_type}&sort=20&asc=false"
    )
    req = urllib.request.Request(url, headers={"Accept-Encoding": "identity"})
    with urllib.request.urlopen(req, timeout=10) as resp:
        return json.loads(resp.read()).get("data", [])


def fmt_usd(val_str: str) -> str:
    """把字符串金额格式化成 $XXK / $X.XM"""
    try:
        v = float(val_str)
    except (ValueError, TypeError):
        return "$0"
    if abs(v) >= 1_000_000:
        return f"${v/1_000_000:.1f}M"
    if abs(v) >= 1_000:
        return f"${v/1_000:.1f}K"
    return f"${v:.0f}"


def dominant_token(topic: dict):
    """找净流入最高的代币"""
    tokens = topic.get("tokenList", [])
    if not tokens:
        return None
    return max(tokens, key=lambda t: float(t.get("netInflow", 0) or 0))


def get_session() -> str:
    hour = datetime.datetime.now().hour
    return "早盘" if hour < 14 else "晚盘"


def build_square_post(topics: list) -> str:
    date_str = datetime.datetime.now().strftime("%-m/%-d")
    session = get_session()
    lines = [f"🔥 Topic Rush 热点盘点｜{session} {date_str}\n"]

    emojis = ["1️⃣", "2️⃣", "3️⃣"]
    for i, t in enumerate(topics):
        name_en = t.get("name", {}).get("topicNameEn", "")
        name_cn = t.get("name", {}).get("topicNameCn", "") or name_en
        display_name = name_cn if name_cn and name_cn != name_en else name_en

        ai_summary = t.get("aiSummary", {})
        summary = ""
        if ai_summary:
            summary = ai_summary.get("cn") or ai_summary.get("en") or ""
        if summary and len(summary) > 60:
            summary = summary[:57] + "…"

        inflow = fmt_usd(t.get("topicNetInflow", "0"))
        tok = dominant_token(t)

        tok_line = ""
        if tok:
            sym = tok.get("symbol", "")
            pc = tok.get("priceChange24h", "0") or "0"
            try:
                pc_fmt = f"+{float(pc):.1f}%" if float(pc) >= 0 else f"{float(pc):.1f}%"
            except (ValueError, TypeError):
                pc_fmt = f"{pc}%"
            tok_inflow = fmt_usd(tok.get("netInflow", "0"))
            tok_line = f"主力代币：${sym} | 24h: {pc_fmt} | 代币净流入: {tok_inflow}"

        block = [f"{emojis[i]} {display_name}"]
        if tok_line:
            block.append(tok_line)
        if summary:
            block.append(f"▸ {summary}")
        lines.append("\n".join(block))

    lines.append("\n👉 立即前往 Binance Web3 Wallet，Topic Rush 实时追踪热点")
    return "\n\n".join(lines)


def build_twitter_post(topics: list) -> str:
    date_str = datetime.datetime.now().strftime("%-m/%-d")
    session = get_session()
    lines = [f"🔥 Topic Rush {date_str} {session}"]

    emojis = ["1️⃣", "2️⃣", "3️⃣"]
    for i, t in enumerate(topics):
        name_en = t.get("name", {}).get("topicNameEn", "")
        inflow = fmt_usd(t.get("topicNetInflow", "0"))
        tok = dominant_token(t)

        tok_part = ""
        if tok:
            sym = tok.get("symbol", "")
            pc = tok.get("priceChange24h", "0") or "0"
            try:
                pc_fmt = f"+{float(pc):.1f}%" if float(pc) >= 0 else f"{float(pc):.1f}%"
            except (ValueError, TypeError):
                pc_fmt = f"{pc}%"
            tok_part = f" → ${sym} {pc_fmt} 净流↑{inflow}"

        # 截断话题名避免超长
        name_short = name_en[:30] + "…" if len(name_en) > 30 else name_en
        lines.append(f"{emojis[i]} {name_short}{tok_part}")

    lines.append("\n#BinanceWeb3 #TopicRush #Solana")
    return "\n".join(lines)


def main():
    print("📡 正在拉取 Topic Rush 数据...\n")

    all_topics = []
    for rt in RANK_TYPES:
        try:
            topics = fetch_topics(rt)
            all_topics.extend(topics)
        except Exception as e:
            print(f"  ⚠️  rankType={rt} 拉取失败: {e}")

    # 自动存快照（全量，未过滤）
    if _SNAPSHOT_ENABLED and all_topics:
        saved = save_snapshot(all_topics)
        if saved:
            print(f"  💾 快照已保存 → {saved}\n")

    # 过滤 + 去重（同一话题可能出现在多个 rankType）
    seen_ids = set()
    filtered = []
    for t in all_topics:
        tid = t.get("topicId", "")
        inflow = float(t.get("topicNetInflow", 0) or 0)
        if tid in seen_ids:
            continue
        if inflow < MIN_NET_INFLOW:
            continue
        seen_ids.add(tid)
        filtered.append(t)

    # 按总净流入降序取 Top N
    filtered.sort(key=lambda t: float(t.get("topicNetInflow", 0) or 0), reverse=True)
    top_topics = filtered[:TOP_N]

    if not top_topics:
        print("❌ 当前没有符合条件的话题（净流入 < $5K）")
        return

    print(f"✅ 找到 {len(filtered)} 个符合条件的话题，取 Top {len(top_topics)}\n")
    print("=" * 60)

    square_post = build_square_post(top_topics)
    twitter_post = build_twitter_post(top_topics)

    print("【Binance Square 文案】")
    print("-" * 60)
    print(square_post)
    print()
    print("=" * 60)
    print("【推特文案（手动发）】")
    print("-" * 60)
    print(twitter_post)
    print()
    print(f"字数：{len(twitter_post)} 字符（推特限制 280）")


if __name__ == "__main__":
    main()
