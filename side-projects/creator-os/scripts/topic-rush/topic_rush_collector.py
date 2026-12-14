#!/usr/bin/env python3
"""
Topic Rush 快照收集器
- 每次运行拉取全量话题数据（不过滤 Top 3）并落盘
- 快照路径：~/Desktop/Cursor/data-hub/raw-data/topic-rush-snapshots/YYYY-MM-DD/HH-MM.json
- 同一分钟内幂等（已存在则跳过）

用法：
  python3 topic_rush_collector.py           # 手动跑一次
  # 或加入 cron（每 30 分钟，工作日白天段）：
  # */30 9-22 * * 1-5 /usr/bin/python3 ~/Desktop/Cursor/topic_rush_collector.py >> ~/Desktop/Cursor/collector.log 2>&1
"""

import urllib.request
import json
import datetime
import os
from typing import List, Optional

# ── 配置 ──────────────────────────────────────────────
CHAIN_ID = "CT_501"          # Solana
RANK_TYPES = [20, 30]        # 20=Rising, 30=Viral
SNAPSHOT_DIR = os.environ.get(
    "TOPIC_RUSH_SNAPSHOT_DIR",
    os.path.expanduser("~/Desktop/Cursor/data-hub/raw-data/topic-rush-snapshots"),
)
# 同步目标：Clawbot 沙箱路径（存在则同步，不存在则跳过）
CLAWBOT_SYNC_DIR = os.environ.get(
    "CLAWBOT_SYNC_DIR",
    "/app/workspace/data-hub/raw-data/topic-rush-snapshots",
)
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


def save_snapshot(all_topics: List[dict], chain_id: str = CHAIN_ID) -> Optional[str]:
    """
    将 all_topics 保存为带时间戳的 JSON 快照。
    返回写入路径，若同分钟已存在则返回 None（跳过）。
    """
    now = datetime.datetime.now().astimezone()
    date_str = now.strftime("%Y-%m-%d")
    time_str = now.strftime("%H-%M")

    day_dir = os.path.join(SNAPSHOT_DIR, date_str)
    os.makedirs(day_dir, exist_ok=True)

    file_path = os.path.join(day_dir, f"{time_str}.json")
    if os.path.exists(file_path):
        return None  # 幂等：同一分钟已存在，跳过

    payload = {
        "ts": now.isoformat(),
        "chainId": chain_id,
        "data": all_topics,
    }
    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, separators=(",", ":"))

    return file_path


def main():
    now_str = datetime.datetime.now().strftime("%Y-%m-%d %H:%M")
    print(f"[{now_str}] 📡 拉取 Topic Rush 全量数据...")

    all_topics = []
    seen_ids = set()

    for rt in RANK_TYPES:
        try:
            topics = fetch_topics(rt)
            for t in topics:
                tid = t.get("topicId", "")
                if tid and tid not in seen_ids:
                    seen_ids.add(tid)
                    all_topics.append(t)
        except Exception as e:
            print(f"  ⚠️  rankType={rt} 拉取失败: {e}")

    if not all_topics:
        print("  ❌ 未获取到任何数据，跳过保存")
        return

    saved_path = save_snapshot(all_topics)
    if saved_path:
        print(f"  ✅ 已保存 {len(all_topics)} 条话题 → {saved_path}")
        # 同步到 Clawbot 沙箱（仅当 /app/workspace 可写时执行）
        if os.path.isdir("/app/workspace"):
            import shutil
            rel = os.path.relpath(saved_path, SNAPSHOT_DIR)  # e.g. "2026-03-19/14-30.json"
            dest = os.path.join(CLAWBOT_SYNC_DIR, rel)
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            shutil.copy2(saved_path, dest)
            print(f"  🔄 已同步至 Clawbot → {dest}")
    else:
        print(f"  ℹ️  本分钟快照已存在，跳过")


if __name__ == "__main__":
    main()
