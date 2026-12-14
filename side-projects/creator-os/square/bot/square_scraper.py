#!/usr/bin/env python3
"""
creator-os/square/bot/square_scraper.py
用 Playwright 抓取 Binance Square 个人帖子数据，自动更新 post-log.md

可抓字段（无需登录）：日期、内容摘要、评论数、转发数、点赞数、浏览数
无法抓取（需登录）：收藏数、涨粉数

用法：
  python3 square_scraper.py             # 抓取并更新 post-log.md
  python3 square_scraper.py --dry-run   # 只抓取，打印结果，不写文件
"""

import argparse
import os
import re
import sys
from datetime import datetime

PROFILE_URL = "https://www.binance.com/zh-CN/square/profile/square-creator-33936c45680e"

_HERE = os.path.dirname(os.path.abspath(__file__))
POST_LOG_PATH = os.path.join(_HERE, "..", "post-log.md")


# ── 格式推断 ──────────────────────────────────────────────

FORMAT_KEYWORDS = {
    "flash":     ["社媒热度", "热度", "资金费率", "数据", "涨了", "跌了", "链上", "数字"],
    "narrative": ["叙事", "narrative", "来了", "开启", "第三轮", "布局"],
    "recap":     ["复盘", "做错", "做对", "亏了", "赚了", "错了", "对了"],
    "dissect":   ["机制", "协议", "产品", "设计", "解剖", "原理", "bonding"],
    "日报":      ["日报", "Top 3", "热度 Top"],
    "ai_explore":["Claude", "AI", "脚本", "自动化", "探索"],
}

def infer_format(content: str) -> str:
    content_lower = content.lower()
    for fmt, keywords in FORMAT_KEYWORDS.items():
        if any(kw.lower() in content_lower for kw in keywords):
            return fmt
    return "-"


# ── Playwright 抓取 ───────────────────────────────────────

def scrape_posts() -> list[dict]:
    from playwright.sync_api import sync_playwright

    posts = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1440, "height": 900})

        print(f"[INFO] 打开 {PROFILE_URL}")
        page.goto(PROFILE_URL, timeout=30000)
        page.wait_for_timeout(3000)

        # 关掉可能出现的弹窗
        try:
            ok_btn = page.locator('button:has-text("好的")')
            if ok_btn.count() > 0:
                ok_btn.first.click()
                page.wait_for_timeout(500)
        except Exception:
            pass

        # 等帖子加载
        page.wait_for_selector(".FeedBuzzBaseView_FeedBuzzBaseViewRoot__1sC8Q", timeout=10000)
        page.wait_for_timeout(1500)

        cards = page.query_selector_all(".FeedBuzzBaseView_FeedBuzzBaseViewRoot__1sC8Q")
        print(f"[INFO] 找到 {len(cards)} 个帖子")

        for card in cards:
            try:
                post = _parse_card(card)
                if post:
                    posts.append(post)
            except Exception as e:
                print(f"[WARN] 解析帖子失败: {e}", file=sys.stderr)

        browser.close()

    return posts


def _parse_card(card) -> dict | None:
    full_text = card.inner_text().strip()
    lines = [l.strip() for l in full_text.splitlines() if l.strip()]
    if not lines:
        return None

    # ── 时间戳（第二元素：· 1小时 / · 3月26日 / · 2天前）──
    time_str = ""
    date_str = ""
    for line in lines[:4]:
        if re.match(r"^\d+小时$", line):
            time_str = line
            date_str = datetime.now().strftime("%Y-%m-%d")
            break
        if re.match(r"^\d+天前$", line):
            days = int(re.findall(r"\d+", line)[0])
            from datetime import timedelta
            date_str = (datetime.now() - timedelta(days=days)).strftime("%Y-%m-%d")
            time_str = line
            break
        if re.match(r"^\d+月\d+日$", line):
            m, d = re.findall(r"\d+", line)
            date_str = f"{datetime.now().year}-{int(m):02d}-{int(d):02d}"
            time_str = line
            break

    if not date_str:
        return None

    # ── 内容摘要（去掉时间/token行，取前80字）──
    skip = {"Miki永赚", time_str, "查看更多", "·"}
    content_lines = [l for l in lines if l not in skip and not re.match(r"^[A-Z]{2,6}$", l) and not re.match(r"^[+-]\d+\.\d+%$", l)]
    content = " ".join(content_lines[:3])[:80]

    # ── 互动数（footer: 评论 转发 点赞 浏览，从末尾反向找）──
    stat_nums = []
    for line in reversed(lines):
        if re.match(r"^\d+(\.\d+)?[kK万]?$", line):
            stat_nums.append(line)
        elif stat_nums:
            break  # 遇到非数字停止

    stat_nums.reverse()

    def parse_num(s: str) -> str:
        s = s.strip()
        if re.match(r"^\d+k$", s, re.I):
            return str(int(float(s[:-1]) * 1000))
        if re.match(r"^\d+(\.\d+)?k$", s, re.I):
            return str(int(float(s[:-1]) * 1000))
        if "万" in s:
            return str(int(float(s.replace("万", "")) * 10000))
        return s

    if len(stat_nums) >= 4:
        comment, repost, like, view = [parse_num(x) for x in stat_nums[-4:]]
    elif len(stat_nums) == 2:
        comment, repost = "0", "0"
        like, view = [parse_num(x) for x in stat_nums]
    elif len(stat_nums) == 1:
        comment, repost, like = "0", "0", "0"
        view = parse_num(stat_nums[0])
    else:
        comment, repost, like, view = "0", "0", "0", "0"

    fmt = infer_format(content)

    # 话题关键词：第一个 $XXX 或 #XXX
    topics = re.findall(r"[\$#][A-Z\u4e00-\u9fa5a-z_]+", full_text)
    topic = topics[0] if topics else "-"

    return {
        "date": date_str,
        "format": fmt,
        "topic": topic,
        "comment": comment,
        "repost": repost,
        "like": like,
        "view": view,
        "summary": content[:40],
    }


# ── 更新 post-log.md ─────────────────────────────────────

def update_post_log(posts: list[dict], log_path: str):
    """把新帖子追加到 post-log.md，已存在的（按日期+摘要匹配）更新数据。"""

    # 读取现有内容
    with open(log_path, encoding="utf-8") as f:
        content = f.read()

    # 新格式表头（替换旧的繁琐表头）
    new_header = "| 日期 | 格式 | 话题 | 评论 | 转发 | 点赞 | 浏览 | 摘要 |"
    sep_line   = "|------|------|------|------|------|------|------|------|"

    rows_to_write = []
    for p in posts:
        row = f"| {p['date']} | {p['format']} | {p['topic']} | {p['comment']} | {p['repost']} | {p['like']} | {p['view']} | {p['summary']} |"
        rows_to_write.append(row)

    # 找到表格位置并替换
    table_pattern = re.compile(r"\| 日期.*?\n(\|[-| ]+\|\n)(.*?)(?=\n##|\Z)", re.DOTALL)
    table_body = "\n".join(rows_to_write)
    new_table = f"{new_header}\n{sep_line}\n{table_body}\n"

    if table_pattern.search(content):
        new_content = table_pattern.sub(new_table, content)
    else:
        # 找到 ## 记录表 后插入
        new_content = re.sub(
            r"(## 记录表\n\n)",
            f"\\1{new_table}\n",
            content
        )

    with open(log_path, "w", encoding="utf-8") as f:
        f.write(new_content)

    print(f"[INFO] post-log.md 已更新，共 {len(posts)} 条记录")


# ── 主流程 ────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="Square 帖子数据自动抓取")
    parser.add_argument("--dry-run", action="store_true", help="只打印结果，不更新文件")
    parser.add_argument("--log", default=POST_LOG_PATH, help="post-log.md 路径")
    args = parser.parse_args()

    posts = scrape_posts()

    if not posts:
        print("[WARN] 没有抓到帖子数据", file=sys.stderr)
        sys.exit(1)

    print("\n抓取结果：")
    print(f"{'日期':<12} {'格式':<10} {'评论':>4} {'转发':>4} {'点赞':>5} {'浏览':>6}  摘要")
    print("─" * 70)
    for p in posts:
        print(f"{p['date']:<12} {p['format']:<10} {p['comment']:>4} {p['repost']:>4} {p['like']:>5} {p['view']:>6}  {p['summary'][:30]}")

    if args.dry_run:
        print("\n[DRY-RUN] 未更新 post-log.md")
    else:
        log_path = os.path.expanduser(args.log)
        update_post_log(posts, log_path)


if __name__ == "__main__":
    main()
