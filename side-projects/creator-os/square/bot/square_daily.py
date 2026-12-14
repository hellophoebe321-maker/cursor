#!/usr/bin/env python3
"""
Binance Square 每日自动发帖（A 轨 + B 轨）
用法：python3 square_daily.py
Dry run：python3 square_daily.py --dry-run
定时：crontab -e → 30 1 * * * python3 ~/Desktop/Cursor/square_daily.py  (01:30 UTC = 09:30 UTC+8)
"""
import sys
import time

DRY_RUN = "--dry-run" in sys.argv

from square_data import (
    get_futures_symbols, get_alpha_symbols,
    fetch_all_social_hype, load_snapshot,
    save_snapshot, compute_diff,
)
from square_config import SOCIAL_HYPE_LINK
from square_content import (
    llm_extract_narrative, llm_translate_briefs, format_track_a,
    llm_evaluate_track_b,
)
from square_utils import (
    post_to_square, is_on_cooldown, set_cooldown,
    is_daily_limit_reached,
)


def run():
    print("[INFO] square_daily.py starting...")

    # 1. 拉取代币分级基础数据
    print("[INFO] Fetching futures symbols...")
    try:
        futures_symbols = get_futures_symbols()
    except Exception as e:
        print(f"[WARN] Failed to get futures symbols: {e}. Using empty set.")
        futures_symbols = set()

    print("[INFO] Fetching alpha symbols...")
    try:
        alpha_symbols = get_alpha_symbols()
    except Exception as e:
        print(f"[WARN] Failed to get alpha symbols: {e}. Using empty set.")
        alpha_symbols = set()

    # 2. 拉取 Social Hype（带重试）
    print("[INFO] Fetching Social Hype data...")
    tokens = []
    for attempt in range(3):
        try:
            tokens = fetch_all_social_hype(futures_symbols, alpha_symbols)
            break
        except Exception as e:
            print(f"[WARN] Social Hype fetch attempt {attempt+1} failed: {e}")
            if attempt < 2:
                time.sleep(30)

    if not tokens:
        print("[ERROR] Failed to fetch Social Hype data after 3 attempts. Skipping A and B tracks.")
        return

    # 3. A 轨：快照 diff（save_snapshot 在发帖成功后才调用，避免失败时丢失昨日快照）
    snapshot = load_snapshot()
    new_entries, dropped = compute_diff(tokens, snapshot)

    # 4. A 轨：提炼叙事主线 + 翻译摘要 + 链上热点
    narrative = llm_extract_narrative(tokens[:5])
    onchain_tokens = [t for t in tokens if t.get("tier") == 3][:3]
    briefs_to_translate = tokens[:3] + [t for t in onchain_tokens if t not in tokens[:3]]
    zh_briefs = llm_translate_briefs(briefs_to_translate)

    # 5. A 轨：生成 + 发帖
    if not is_daily_limit_reached():
        content_a = format_track_a(tokens[:3], narrative, new_entries, dropped,
                                   zh_briefs=zh_briefs, onchain_top3=onchain_tokens)
        result = post_to_square(content_a, dry_run=DRY_RUN, link=SOCIAL_HYPE_LINK)
        if result.get("code") == "000000":
            if not DRY_RUN:
                for t in tokens[:3]:
                    set_cooldown(t["symbol"])
                save_snapshot(tokens)   # 发帖成功后才存快照
                print("[INFO] A track posted successfully.")
            else:
                print("[INFO] A track dry run completed.")
        else:
            print(f"[WARN] A track post failed: code={result.get('code')}")
        print("[INFO] A track done.")
    else:
        print("[WARN] Daily limit reached before A track. Skipping.")

    # 6. B 轨：LLM 评估
    print("[INFO] Evaluating B track...")
    b_decision = llm_evaluate_track_b(tokens[:5])

    if b_decision.get("should_post") and not is_daily_limit_reached():
        token_sym = b_decision.get("token", "").lstrip("$")
        if not token_sym:
            print("[WARN] B track: LLM returned empty token symbol. Skipping.")
        elif not is_on_cooldown(token_sym):
            content_b = b_decision.get("content", "")
            if content_b:
                result = post_to_square(content_b, dry_run=DRY_RUN)
                if result.get("code") == "000000":
                    if not DRY_RUN:
                        set_cooldown(token_sym)
                        print(f"[INFO] B track posted for {token_sym}.")
                    else:
                        print(f"[INFO] B track dry run for {token_sym}.")
                else:
                    print(f"[WARN] B track post failed for {token_sym}: code={result.get('code')}")
        else:
            print(f"[INFO] B track skipped: {token_sym} on cooldown.")
    else:
        print("[INFO] B track: LLM decided not to post, or daily limit reached.")

    print("[INFO] square_daily.py done.")


if __name__ == "__main__":
    run()
