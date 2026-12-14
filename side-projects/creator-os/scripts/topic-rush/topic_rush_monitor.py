#!/usr/bin/env python3
"""
Topic Rush 即时热点监控脚本
用法：python3 topic_rush_monitor.py
后台运行：nohup python3 topic_rush_monitor.py > ~/topic_rush.log 2>&1 &
停止：kill $(cat ~/topic_rush.pid)

触发条件：
  - 1h 净流入 > $3,000
  - 1h 净流入 / ATH 净流入 > 25%（话题还在升温）
  - 同一话题 4 小时内不重复触发
"""

import urllib.request
import json
import time
import datetime
import os
import subprocess

# ── 配置 ──────────────────────────────────────────────
CHAIN_ID = "CT_501"
POLL_INTERVAL_SECS = 300        # 每 5 分钟轮询一次
MIN_1H_INFLOW = 3000            # 1h 净流入门槛（美元）
MIN_1H_ATH_RATIO = 0.25         # 1h / ATH 最低比例
COOLDOWN_HOURS = 4              # 同话题冷却时间（小时）
RANK_TYPES = [20, 30]           # 20=Rising, 30=Viral
SEEN_FILE = os.path.expanduser("~/.topic_rush_seen.json")
PID_FILE = os.path.expanduser("~/topic_rush.pid")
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


def load_seen() -> dict:
    if os.path.exists(SEEN_FILE):
        try:
            with open(SEEN_FILE) as f:
                return json.load(f)
        except Exception:
            pass
    return {}


def save_seen(seen: dict):
    with open(SEEN_FILE, "w") as f:
        json.dump(seen, f)


def is_cooling_down(topic_id: str, seen: dict) -> bool:
    if topic_id not in seen:
        return False
    last = datetime.datetime.fromisoformat(seen[topic_id])
    elapsed = (datetime.datetime.now() - last).total_seconds() / 3600
    return elapsed < COOLDOWN_HOURS


def fmt_usd(val_str) -> str:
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
    tokens = topic.get("tokenList", [])
    if not tokens:
        return None
    return max(tokens, key=lambda t: float(t.get("netInflow1h", 0) or 0))


def mac_notify(title: str, body: str):
    """发送 macOS 右上角通知"""
    script = f'display notification "{body}" with title "{title}" sound name "Glass"'
    try:
        subprocess.run(["osascript", "-e", script], check=False, timeout=5)
    except Exception:
        pass


def build_alert_content(topic: dict) -> tuple[str, str]:
    """返回 (square文案, twitter文案)"""
    name_en = topic.get("name", {}).get("topicNameEn", "")
    name_cn = topic.get("name", {}).get("topicNameCn", "") or name_en
    display_name = name_cn if name_cn and name_cn != name_en else name_en

    ai_summary = topic.get("aiSummary", {})
    summary = ""
    if ai_summary:
        summary = ai_summary.get("cn") or ai_summary.get("en") or ""
    if summary and len(summary) > 80:
        summary = summary[:77] + "…"

    inflow_1h = fmt_usd(topic.get("topicNetInflow1h", "0"))
    inflow_total = fmt_usd(topic.get("topicNetInflow", "0"))

    tok = dominant_token(topic)
    tok_line = ""
    if tok:
        sym = tok.get("symbol", "")
        pc = tok.get("priceChange24h", "0") or "0"
        try:
            pc_fmt = f"+{float(pc):.1f}%" if float(pc) >= 0 else f"{float(pc):.1f}%"
        except (ValueError, TypeError):
            pc_fmt = f"{pc}%"
        tok_1h = fmt_usd(tok.get("netInflow1h", "0"))
        tok_line = f"主力代币：${sym} | 24h涨幅: {pc_fmt} | 1h净流入: {tok_1h}"

    # Square 文案
    square_parts = [
        f"🚨 热点正在爆发：{display_name}",
    ]
    if summary:
        square_parts.append(summary)
    square_parts.append("")
    if tok_line:
        square_parts.append(tok_line)
    square_parts.append(f"话题1h净流入：{inflow_1h} | 累计：{inflow_total}")
    square_parts.append("")
    square_parts.append("⚡ 入场窗口打开 👉 Binance Web3 Wallet Topic Rush")

    square = "\n".join(square_parts)

    # Twitter 文案（简短）
    name_short = name_en[:28] + "…" if len(name_en) > 28 else name_en
    tok_part = ""
    if tok:
        sym = tok.get("symbol", "")
        pc = tok.get("priceChange24h", "0") or "0"
        try:
            pc_fmt = f"+{float(pc):.0f}%" if float(pc) >= 0 else f"{float(pc):.0f}%"
        except (ValueError, TypeError):
            pc_fmt = ""
        tok_part = f" ${sym} {pc_fmt}"
    twitter = (
        f"🚨 {name_short}{tok_part}\n"
        f"1h净流入 {inflow_1h} ↑\n"
        f"#BinanceWeb3 #TopicRush"
    )

    return square, twitter


def check_once(seen: dict) -> list[dict]:
    """轮询一次，返回触发的话题列表"""
    triggered = []
    seen_ids_this_round = set()

    for rt in RANK_TYPES:
        try:
            topics = fetch_topics(rt)
        except Exception as e:
            print(f"  ⚠️  拉取 rankType={rt} 失败: {e}")
            continue

        for t in topics:
            tid = t.get("topicId", "")
            if not tid or tid in seen_ids_this_round:
                continue
            seen_ids_this_round.add(tid)

            inflow_1h = float(t.get("topicNetInflow1h", 0) or 0)
            inflow_ath = float(t.get("topicNetInflowAth", 0) or 0)

            if inflow_1h < MIN_1H_INFLOW:
                continue
            if inflow_ath <= 0:
                continue
            if inflow_1h / inflow_ath < MIN_1H_ATH_RATIO:
                continue
            if is_cooling_down(tid, seen):
                continue

            triggered.append(t)

    return triggered


def main():
    # 写入 PID 方便 kill
    with open(PID_FILE, "w") as f:
        f.write(str(os.getpid()))

    print(f"🚀 Topic Rush 监控已启动（PID {os.getpid()}）")
    print(f"   轮询间隔: {POLL_INTERVAL_SECS}s | 1h门槛: ${MIN_1H_INFLOW:,} | ATH比: {MIN_1H_ATH_RATIO*100:.0f}% | 冷却: {COOLDOWN_HOURS}h")
    print(f"   按 Ctrl+C 停止\n")

    while True:
        now = datetime.datetime.now().strftime("%H:%M:%S")
        print(f"[{now}] 轮询中...", end=" ", flush=True)

        seen = load_seen()
        triggered = check_once(seen)

        if not triggered:
            print("无新热点")
        else:
            print(f"🔥 发现 {len(triggered)} 个热点！")
            for t in triggered:
                name_en = t.get("name", {}).get("topicNameEn", "未知话题")
                inflow_1h = fmt_usd(t.get("topicNetInflow1h", "0"))
                inflow_ath = fmt_usd(t.get("topicNetInflowAth", "0"))

                square_post, twitter_post = build_alert_content(t)

                # Mac 通知
                mac_notify(
                    f"🚨 Topic Rush 热点：{name_en[:30]}",
                    f"1h净流入 {inflow_1h}，ATH {inflow_ath}"
                )

                print("\n" + "=" * 60)
                print(f"⚡ 话题：{name_en}")
                print(f"   1h净流入: {inflow_1h} | ATH: {inflow_ath}")
                print()
                print("【Square 文案】")
                print("-" * 40)
                print(square_post)
                print()
                print("【推特文案】")
                print("-" * 40)
                print(twitter_post)
                print("=" * 60 + "\n")

                # 记录已发送
                seen[t["topicId"]] = datetime.datetime.now().isoformat()

            save_seen(seen)

        time.sleep(POLL_INTERVAL_SECS)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⏹ 监控已停止")
        if os.path.exists(PID_FILE):
            os.remove(PID_FILE)
