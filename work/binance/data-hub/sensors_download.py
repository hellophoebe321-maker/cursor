#!/usr/bin/env python3
"""
sensors_download.py — 从神策自动下载周报 CSV 文件。

用法:
    python3 data-hub/sensors_download.py                              # 下载全部 (markets + topic-rush + meme-rush + signal)
    python3 data-hub/sensors_download.py --group markets              # 只下载 Markets
    python3 data-hub/sensors_download.py --group topic-rush           # 只下载 Topic Rush
    python3 data-hub/sensors_download.py --group meme-rush            # 只下载 Meme Rush
    python3 data-hub/sensors_download.py --group signal               # 只下载 Signal
    python3 data-hub/sensors_download.py 2026-04-10 2026-04-16        # 指定日期范围
    python3 data-hub/sensors_download.py --group markets 2026-04-10 2026-04-16

前提:
    1. 已连接公司 VPN
    2. Chrome (Profile 3) 已登录神策
    3. pip3 install browser_cookie3 playwright && npx playwright install chromium
"""

import argparse
import json
import os
import sys
import time
import urllib.parse
from datetime import date, timedelta
from pathlib import Path

import browser_cookie3
from playwright.sync_api import sync_playwright

# ──────────────────────────────────────────────
# Configuration
# ──────────────────────────────────────────────

CHROME_COOKIES_PATH = os.path.expanduser(
    "~/Library/Application Support/Google/Chrome/Profile 3/Cookies"
)

PROJECT_ROOT = Path(__file__).resolve().parent  # data-hub/
RAW_DATA_DIR = PROJECT_ROOT / "raw-data"
TEMPLATES_FILE = PROJECT_ROOT / "sensors_templates.json"

# 神策 base URL
SENSORS_BASE = "https://ss.datasconsole.com/segmentation/?project=binance&product=sensors_analysis#q="

# Dashboard groups: each entry has name (file prefix) and bookmark_id
MARKETS_DASHBOARDS = [
    {"name": "1-Markets整体榜单流量", "bookmark_id": "30939"},
    {"name": "2-Markets各个功能的使用量", "bookmark_id": "30882"},
    {"name": "3-Trending", "bookmark_id": "31372"},
    {"name": "4-SmartMoney", "bookmark_id": "30938"},
    {"name": "5-SocialHype", "bookmark_id": "30940"},
    {"name": "6-Alpha", "bookmark_id": "31002"},
]

TOPIC_RUSH_DASHBOARDS = [
    {"name": "1-TopicRushWeb", "bookmark_id": "31001"},
    {"name": "2-TopicRushMP", "bookmark_id": "31580"},
]

MEME_RUSH_DASHBOARDS = [
    {"name": "[Web] Trenches _ Meme Rush", "bookmark_id": "31376"},
    {"name": "[App] Trenches _ Meme Rush", "bookmark_id": "31982"},
]

SIGNAL_DASHBOARDS = [
    {"name": "WebSignal", "bookmark_id": "32115"},
]

DASHBOARD_GROUPS = {
    "markets": MARKETS_DASHBOARDS,
    "topic-rush": TOPIC_RUSH_DASHBOARDS,
    "meme-rush": MEME_RUSH_DASHBOARDS,
    "signal": SIGNAL_DASHBOARDS,
}

# Load URL query templates from external JSON
def _load_templates():
    with open(TEMPLATES_FILE) as f:
        return json.load(f)

TEMPLATES = _load_templates()


# ──────────────────────────────────────────────
# Date helpers
# ──────────────────────────────────────────────

def get_week_range(ref_date=None):
    """Calculate last Friday → this Thursday (7 days).
    If today is Fri/Sat/Sun/Mon, use the most recent completed week."""
    if ref_date is None:
        ref_date = date.today()
    weekday = ref_date.weekday()  # Mon=0 … Sun=6
    # Find the most recent Thursday (on or before ref_date)
    days_since_thu = (weekday - 3) % 7
    if days_since_thu == 0 and weekday == 3:
        # Today is Thursday — use last week (this week isn't complete yet)
        end = ref_date - timedelta(days=7)
    else:
        end = ref_date - timedelta(days=days_since_thu)
    start = end - timedelta(days=6)  # Friday
    return start, end


def week_label(start, end):
    """Generate MM-DD~MM-DD label."""
    return f"{start.strftime('%m-%d')}~{end.strftime('%m-%d')}"


# ──────────────────────────────────────────────
# Cookie helpers
# ──────────────────────────────────────────────

def get_sensors_cookies():
    """Read Sensors cookies from Chrome Profile 3."""
    cj = browser_cookie3.chrome(cookie_file=CHROME_COOKIES_PATH)
    pw_cookies = []
    for c in cj:
        if 'datasconsole' in c.domain or 'sensorsdata' in c.domain:
            cookie = {
                "name": c.name,
                "value": c.value,
                "domain": c.domain,
                "path": c.path or "/",
            }
            if c.secure:
                cookie["secure"] = True
            if c.expires and c.expires > 0:
                cookie["expires"] = c.expires
            pw_cookies.append(cookie)
    return pw_cookies


# ──────────────────────────────────────────────
# URL builder
# ──────────────────────────────────────────────

def build_url(bookmark_id, from_date, to_date):
    """Build full Sensors URL with dates injected into the template."""
    template_obj = TEMPLATES[bookmark_id]
    # Serialize to compact JSON, then replace date placeholders
    template_str = json.dumps(template_obj, ensure_ascii=False, separators=(',', ':'))
    query_json = template_str.replace('"__FROM__"', f'"{from_date}"').replace('"__TO__"', f'"{to_date}"')
    encoded = urllib.parse.quote(query_json, safe='')
    return SENSORS_BASE + encoded


# ──────────────────────────────────────────────
# Download logic
# ──────────────────────────────────────────────

def download_csv(page, dashboard_name, output_dir, timeout=180):
    """Click download icon and save the exported CSV.

    Tested flow (2026-04-18):
      1. Wait for "查询中" spinner to disappear (query can take 60-120s)
      2. Click download icon at fixed coordinate (1359, 123) — opens "导出文件" dialog
      3. Wait for "文件生成成功" / "下载文件" button (generation takes 60-90s)
      4. Click green "下载文件" button to trigger download
    """
    print(f"  Downloading {dashboard_name}...")

    # Step 1: Wait for query to complete — "查询中" spinner disappears
    print(f"    Waiting for query to complete...")
    try:
        page.wait_for_selector("text=查询中", state="hidden", timeout=120000)
    except Exception:
        # Query might already be done or text never appeared
        pass
    time.sleep(2)

    # Dismiss any lingering notifications from previous downloads
    try:
        dismiss = page.get_by_text("已知晓")
        if dismiss.is_visible(timeout=1000):
            dismiss.click()
            time.sleep(1)
    except Exception:
        pass

    # Step 2: Click the download icon at known coordinate
    print(f"    Clicking download icon...")
    page.mouse.click(1359, 123)
    time.sleep(3)

    # Step 3: Wait for file generation to complete
    # The dialog shows "正在生成文件..." then changes to "文件生成成功！" with "下载文件" button
    print(f"    Waiting for file generation (up to {timeout}s)...")
    download_btn = page.get_by_role("button", name="下载文件")
    download_btn.wait_for(state="visible", timeout=timeout * 1000)

    # Step 4: Click "下载文件" and capture the download
    print(f"    Downloading file...")
    with page.expect_download(timeout=60000) as download_info:
        download_btn.click()
    download = download_info.value

    # Save to output directory with dashboard prefix
    orig_name = download.suggested_filename
    save_path = output_dir / f"{dashboard_name}_{orig_name}"
    download.save_as(str(save_path))
    print(f"    > Saved: {save_path.name}")

    # Close the export dialog if still open (click X or press Escape)
    try:
        close_btn = page.locator('.ant-modal-close, [class*="modal"] [class*="close"]').first
        if close_btn.is_visible(timeout=2000):
            close_btn.click()
    except Exception:
        page.keyboard.press("Escape")
    time.sleep(1)

    # Also dismiss the right-side notification ("已知晓") if present
    try:
        dismiss = page.get_by_text("已知晓")
        if dismiss.is_visible(timeout=2000):
            dismiss.click()
    except Exception:
        pass

    return save_path


def run_downloads(from_date, to_date, dashboards=None):
    """Main download orchestrator."""
    label = week_label(from_date, to_date)
    output_dir = RAW_DATA_DIR / label
    output_dir.mkdir(parents=True, exist_ok=True)

    if dashboards is None:
        # Download all groups
        dashboards = (
            MARKETS_DASHBOARDS
            + TOPIC_RUSH_DASHBOARDS
            + MEME_RUSH_DASHBOARDS
            + SIGNAL_DASHBOARDS
        )

    print(f"\n{'='*50}")
    print(f"神策数据下载")
    print(f"日期范围: {from_date} → {to_date} ({label})")
    print(f"看板数量: {len(dashboards)}")
    print(f"保存目录: {output_dir}")
    print(f"{'='*50}\n")

    # Get cookies
    cookies = get_sensors_cookies()
    if len(cookies) < 5:
        print(f"⚠ 只找到 {len(cookies)} 个 cookies，可能未登录。请先在 Chrome 登录神策。")
        sys.exit(1)
    print(f"已读取 {len(cookies)} 个 cookies")

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(
            viewport={"width": 1440, "height": 900},
            accept_downloads=True,
        )
        context.add_cookies(cookies)
        page = context.new_page()

        downloaded = []
        failed = []

        for dash in dashboards:
            name = dash["name"]
            bid = dash["bookmark_id"]

            try:
                url = build_url(bid, from_date, to_date)
                print(f"\n[{name}]")
                print(f"  加载页面...")
                # Navigate to blank first to force full reload (hash-only changes don't trigger SPA reload)
                page.goto("about:blank", wait_until="load")
                time.sleep(1)
                page.goto(url, timeout=60000)
                time.sleep(5)
                page.wait_for_load_state("networkidle", timeout=60000)

                path = download_csv(page, name, output_dir)
                downloaded.append(path)
            except Exception as e:
                print(f"  ✗ 失败: {e}")
                # Take debug screenshot
                page.screenshot(path=str(output_dir / f"debug_{name}.png"))
                failed.append(name)

        browser.close()

    # Summary
    print(f"\n{'='*50}")
    print(f"完成! 成功: {len(downloaded)}, 失败: {len(failed)}")
    if failed:
        print(f"失败的看板: {', '.join(failed)}")
    print(f"文件保存在: {output_dir}")
    print(f"{'='*50}")

    return downloaded, failed


# ──────────────────────────────────────────────
# CLI
# ──────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="从神策自动下载周报 CSV 文件")
    parser.add_argument("dates", nargs="*", help="日期范围: FROM_DATE TO_DATE (YYYY-MM-DD)")
    parser.add_argument(
        "--group", "-g",
        choices=list(DASHBOARD_GROUPS.keys()) + ["all"],
        default="all",
        help="下载哪组看板 (default: all)",
    )
    args = parser.parse_args()

    if len(args.dates) == 2:
        from_date = date.fromisoformat(args.dates[0])
        to_date = date.fromisoformat(args.dates[1])
    elif len(args.dates) == 0:
        from_date, to_date = get_week_range()
    else:
        parser.error("请提供两个日期 (FROM_DATE TO_DATE) 或不提供自动计算")

    if args.group == "all":
        dashboards = None  # run_downloads defaults to all
    else:
        dashboards = DASHBOARD_GROUPS[args.group]

    print(f"计算的日期范围: {from_date} → {to_date}")
    run_downloads(from_date, to_date, dashboards)


if __name__ == "__main__":
    main()
