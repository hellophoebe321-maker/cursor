#!/usr/bin/env python3
"""
Topic Rush 历史回溯查询工具

用法：
  python3 topic_rush_lookback.py --date 2026-03-18        # 当天排行榜
  python3 topic_rush_lookback.py --topic "Trump"           # 7 日话题趋势
  python3 topic_rush_lookback.py --compare                 # 今日 vs 昨日 Top 5 对比
"""

import json
import os
import glob
import datetime
import argparse
from typing import List, Tuple

SNAPSHOT_DIR = os.environ.get(
    "TOPIC_RUSH_SNAPSHOT_DIR",
    os.path.expanduser("~/Desktop/Cursor/data-hub/raw-data/topic-rush-snapshots"),
)


# ── 数据加载 ────────────────────────────────────────────

def load_snapshots_for_date(date_str: str) -> List[Tuple[datetime.datetime, list]]:
    """加载某天的所有快照，返回 [(datetime, topics_list), ...]，按时间升序"""
    day_dir = os.path.join(SNAPSHOT_DIR, date_str)
    if not os.path.isdir(day_dir):
        return []
    results = []
    for path in sorted(glob.glob(os.path.join(day_dir, "*.json"))):
        try:
            with open(path, encoding="utf-8") as f:
                snap = json.load(f)
            ts = datetime.datetime.fromisoformat(snap["ts"])
            results.append((ts, snap.get("data", [])))
        except Exception:
            continue
    return results


def load_snapshots_for_range(
    start: datetime.date, end: datetime.date
) -> List[Tuple[datetime.datetime, list]]:
    """加载 [start, end] 日期范围内的所有快照"""
    results = []
    cur = start
    while cur <= end:
        results.extend(load_snapshots_for_date(cur.strftime("%Y-%m-%d")))
        cur += datetime.timedelta(days=1)
    return results


# ── 工具函数 ────────────────────────────────────────────

def fmt_usd(val) -> str:
    try:
        v = float(val or 0)
    except (ValueError, TypeError):
        return "$0"
    if abs(v) >= 1_000_000:
        return f"${v/1_000_000:.2f}M"
    if abs(v) >= 1_000:
        return f"${v/1_000:.1f}K"
    return f"${v:.0f}"


def topic_name(t: dict) -> str:
    cn = t.get("name", {}).get("topicNameCn") or ""
    en = t.get("name", {}).get("topicNameEn") or ""
    if cn and cn != en:
        return f"{cn} ({en})" if en else cn
    return en or cn or t.get("topicId", "unknown")


def build_daily_ranking(snapshots: list[tuple]) -> list[dict]:
    """
    把一天内所有快照聚合成话题排行：
    - 每个话题取当天 peak netInflow
    - 统计出现次数和出现时段
    """
    topic_map: dict[str, dict] = {}

    for ts, topics in snapshots:
        for t in topics:
            tid = t.get("topicId", "")
            if not tid:
                continue
            inflow = float(t.get("topicNetInflow", 0) or 0)
            inflow_1h = float(t.get("topicNetInflow1h", 0) or 0)

            if tid not in topic_map:
                topic_map[tid] = {
                    "name": topic_name(t),
                    "peak_inflow": inflow,
                    "peak_inflow_1h": inflow_1h,
                    "appearances": 1,
                    "first_seen": ts,
                    "last_seen": ts,
                }
            else:
                entry = topic_map[tid]
                entry["peak_inflow"] = max(entry["peak_inflow"], inflow)
                entry["peak_inflow_1h"] = max(entry["peak_inflow_1h"], inflow_1h)
                entry["appearances"] += 1
                entry["first_seen"] = min(entry["first_seen"], ts)
                entry["last_seen"] = max(entry["last_seen"], ts)

    return sorted(topic_map.values(), key=lambda x: x["peak_inflow"], reverse=True)


# ── 功能 A：某天排行榜 ──────────────────────────────────

def cmd_date(date_str: str):
    try:
        datetime.date.fromisoformat(date_str)
    except ValueError:
        print(f"❌ 日期格式错误，请用 YYYY-MM-DD，例如：2026-03-18")
        return

    snapshots = load_snapshots_for_date(date_str)
    if not snapshots:
        print(f"❌ 未找到 {date_str} 的快照数据（快照目录：{SNAPSHOT_DIR}）")
        print("   提示：先运行 digest.py 或 collector.py 采集数据")
        return

    ranking = build_daily_ranking(snapshots)[:10]

    print(f"\n📅 {date_str} 热点话题排行（共 {len(snapshots)} 次快照）")
    print("─" * 72)
    print(f"{'排名':<4} {'话题名':<28} {'峰值净流入':<12} {'1h峰值':<10} {'出现次数':<8} {'首次→末次'}")
    print("─" * 72)

    for i, entry in enumerate(ranking, 1):
        first = entry["first_seen"].strftime("%H:%M")
        last = entry["last_seen"].strftime("%H:%M")
        time_range = f"{first}→{last}" if first != last else first
        print(
            f"{i:<4} {entry['name'][:26]:<28} "
            f"{fmt_usd(entry['peak_inflow']):<12} "
            f"{fmt_usd(entry['peak_inflow_1h']):<10} "
            f"{entry['appearances']:<8} {time_range}"
        )
    print()


# ── 功能 B：话题 7 日趋势 ──────────────────────────────

def cmd_topic(keyword: str):
    today = datetime.date.today()
    start = today - datetime.timedelta(days=6)
    snapshots = load_snapshots_for_range(start, today)

    if not snapshots:
        print(f"❌ 过去 7 天（{start} 至 {today}）无任何快照数据")
        return

    keyword_lower = keyword.lower()
    hits: List[Tuple[datetime.datetime, dict]] = []

    for ts, topics in snapshots:
        for t in topics:
            name = topic_name(t)
            en = (t.get("name", {}).get("topicNameEn") or "").lower()
            cn = (t.get("name", {}).get("topicNameCn") or "").lower()
            tid = (t.get("topicId") or "").lower()
            if (
                keyword_lower in en
                or keyword_lower in cn
                or keyword_lower in tid
                or keyword_lower in name.lower()
            ):
                hits.append((ts, t))

    if not hits:
        print(f"❌ 过去 7 天未找到包含「{keyword}」的话题")
        return

    # 找出命中的实际话题名（取最多出现的）
    from collections import Counter
    name_counts = Counter(topic_name(t) for _, t in hits)
    display_name = name_counts.most_common(1)[0][0]

    print(f"\n📊 话题趋势：{display_name}（过去 7 天，关键词：{keyword}）")
    print(f"   共命中 {len(hits)} 次快照记录，时间范围 {start} ~ {today}")
    print("─" * 64)
    print(f"{'时间':<18} {'总净流入':<12} {'1h净流入':<12} {'ATH'}")
    print("─" * 64)

    # 按时间分组，每 2 小时打印一行代表值（取该时间段内峰值）
    buckets: dict[str, list] = {}
    for ts, t in sorted(hits, key=lambda x: x[0]):
        # 2小时粒度
        bucket_key = ts.strftime("%m-%d %H:00").replace(
            ts.strftime("%H"), f"{(ts.hour // 2) * 2:02d}"
        )
        buckets.setdefault(bucket_key, []).append(t)

    for bucket_key in sorted(buckets):
        group = buckets[bucket_key]
        peak = max(group, key=lambda t: float(t.get("topicNetInflow", 0) or 0))
        inflow = fmt_usd(peak.get("topicNetInflow", 0))
        inflow_1h = fmt_usd(peak.get("topicNetInflow1h", 0))
        ath = fmt_usd(peak.get("topicNetInflowAth", 0))
        print(f"{bucket_key:<18} {inflow:<12} {inflow_1h:<12} {ath}")
    print()


# ── 功能 C：今日 vs 昨日对比 ──────────────────────────

def cmd_compare():
    today = datetime.date.today()
    yesterday = today - datetime.timedelta(days=1)

    snaps_today = load_snapshots_for_date(today.strftime("%Y-%m-%d"))
    snaps_yesterday = load_snapshots_for_date(yesterday.strftime("%Y-%m-%d"))

    if not snaps_today and not snaps_yesterday:
        print("❌ 今天和昨天都没有快照数据，请先运行 collector.py 或 digest.py 采集")
        return

    def get_top5(snapshots) -> list[dict]:
        if not snapshots:
            return []
        ranking = build_daily_ranking(snapshots)
        return ranking[:5]

    top_today = get_top5(snaps_today)
    top_yesterday = get_top5(snaps_yesterday)

    names_today = {e["name"].split(" (")[0]: e for e in top_today}
    names_yesterday = {e["name"].split(" (")[0]: e for e in top_yesterday}

    # 精确匹配：用 topicName 的 EN 部分对比
    def extract_en(name: str) -> str:
        if "(" in name:
            return name.split("(")[-1].rstrip(")").strip().lower()
        return name.lower()

    today_keys = {extract_en(n) for n in names_today}
    yesterday_keys = {extract_en(n) for n in names_yesterday}

    new_entries = [n for n in names_today if extract_en(n) not in yesterday_keys]
    dropped = [n for n in names_yesterday if extract_en(n) not in today_keys]
    persistent = [n for n in names_today if extract_en(n) in yesterday_keys]

    print(f"\n📊 今日 vs 昨日 Top 5 对比")
    print(f"   今天：{today.strftime('%Y-%m-%d')} ({len(snaps_today)} 次快照)")
    print(f"   昨天：{yesterday.strftime('%Y-%m-%d')} ({len(snaps_yesterday)} 次快照)")

    print("\n【今日 Top 5】")
    print("─" * 52)
    if top_today:
        for i, e in enumerate(top_today, 1):
            tag = "🆕 新上榜" if extract_en(e["name"]) not in yesterday_keys else "🔁 持续"
            print(f"  {i}. {e['name'][:26]:<28} {fmt_usd(e['peak_inflow']):<10} {tag}")
    else:
        print("  （今天暂无数据）")

    print("\n【昨日 Top 5】")
    print("─" * 52)
    if top_yesterday:
        for i, e in enumerate(top_yesterday, 1):
            tag = "❌ 已掉落" if extract_en(e["name"]) not in today_keys else "🔁 持续"
            print(f"  {i}. {e['name'][:26]:<28} {fmt_usd(e['peak_inflow']):<10} {tag}")
    else:
        print("  （昨天暂无数据）")

    print(f"\n  🆕 新上榜 {len(new_entries)} 个：{', '.join(new_entries) or '无'}")
    print(f"  ❌ 掉落   {len(dropped)} 个：{', '.join(dropped) or '无'}")
    print(f"  🔁 持续   {len(persistent)} 个：{', '.join(persistent) or '无'}")
    print()


# ── 入口 ────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description="Topic Rush 历史回溯查询",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例：
  python3 topic_rush_lookback.py --date 2026-03-18
  python3 topic_rush_lookback.py --topic "Trump"
  python3 topic_rush_lookback.py --compare
        """,
    )
    parser.add_argument("--date", metavar="YYYY-MM-DD", help="查看某天的热点排行")
    parser.add_argument("--topic", metavar="关键词", help="查看某话题的 7 日趋势")
    parser.add_argument("--compare", action="store_true", help="今日 vs 昨日 Top 5 对比")
    args = parser.parse_args()

    if not (args.date or args.topic or args.compare):
        parser.print_help()
        return

    if args.date:
        cmd_date(args.date)
    if args.topic:
        cmd_topic(args.topic)
    if args.compare:
        cmd_compare()


if __name__ == "__main__":
    main()
