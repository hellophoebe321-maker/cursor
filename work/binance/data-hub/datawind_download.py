#!/usr/bin/env python3
"""
datawind_download.py — 从 DataWind 自动下载 Topic Rush 交易数据。

用法:
    python3 data-hub/datawind_download.py                        # 自动计算本周范围
    python3 data-hub/datawind_download.py 2026-04-10 2026-04-16  # 指定日期范围

下载内容:
  1. Swap Source Breakdown — Source 1 (Flash Swap): social_rush
  2. Swap Source Breakdown — Source 2 (Web + Normal): topic-rush-batch-buy, topic-rush-quick-buy, social_rush
  3. All funnel swapCR breakdown — TR 导流 Token 详情页数据

前提:
    1. 已连接公司 VPN
    2. Chrome (Profile 3) 已登录 DataWind
    3. pip3 install browser_cookie3 playwright && npx playwright install chromium
"""

import argparse
import json
import os
import sys
import time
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

# DataWind dashboard URLs
SWAP_BREAKDOWN_URL = "https://datawind.bdp.toolsfdg.net/bi#/dashboard/47304?appId=1&sheetId=22274"
FUNNEL_CR_URL = "https://datawind.bdp.toolsfdg.net/bi#/dashboard/54204?appId=1&sheetId=38756"

# Download configurations for Swap Source Breakdown
SWAP_DOWNLOADS = [
    {
        "name": "SwapSource_FlashSwap",
        "description": "Source 1 = social_rush → Flash Swap data",
        "filter_dimension": "source_1",
        "filter_values": ["social_rush"],
    },
    {
        "name": "SwapSource_WebNormal",
        "description": "Source 2 = topic-rush-batch-buy, topic-rush-quick-buy, social_rush → Web trade + Normal Swap",
        "filter_dimension": "source_2",
        "filter_values": ["topic-rush-batch-buy", "topic-rush-quick-buy", "social_rush"],
    },
]


# ──────────────────────────────────────────────
# Date helpers (same as sensors_download.py)
# ──────────────────────────────────────────────

def get_week_range(ref_date=None):
    """Calculate last Friday → this Thursday (7 days)."""
    if ref_date is None:
        ref_date = date.today()
    weekday = ref_date.weekday()
    days_since_thu = (weekday - 3) % 7
    if days_since_thu == 0 and weekday == 3:
        end = ref_date - timedelta(days=7)
    else:
        end = ref_date - timedelta(days=days_since_thu)
    start = end - timedelta(days=6)
    return start, end


def week_label(start, end):
    return f"{start.strftime('%m-%d')}~{end.strftime('%m-%d')}"


# ──────────────────────────────────────────────
# Cookie helpers
# ──────────────────────────────────────────────

def get_datawind_cookies():
    """Read DataWind cookies from Chrome Profile 3."""
    cj = browser_cookie3.chrome(cookie_file=CHROME_COOKIES_PATH)
    pw_cookies = []
    for c in cj:
        if 'toolsfdg' in c.domain or 'datawind' in c.domain:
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
# DataWind download helpers
# ──────────────────────────────────────────────

def wait_for_dashboard_load(page, timeout=60000):
    """Wait for DataWind dashboard to finish loading."""
    # DataWind shows a loading spinner while querying
    try:
        page.wait_for_selector('[class*="loading"]', state="hidden", timeout=timeout)
    except Exception:
        pass
    # Also wait for table/chart content to appear
    time.sleep(3)
    try:
        page.wait_for_load_state("networkidle", timeout=30000)
    except Exception:
        pass


def set_date_dimension(page, dimension_name="周p_date"):
    """Set the dynamic dimension to weekly p_date."""
    # Look for the dimension selector and set it
    # DataWind uses a dropdown for dynamic dimensions
    try:
        # Click the dimension dropdown
        dim_btn = page.locator(f'text={dimension_name}').first
        if dim_btn.is_visible(timeout=5000):
            print(f"    动态维度已选择: {dimension_name}")
            return True
    except Exception:
        pass

    # Try clicking a dimension selector
    try:
        selectors = page.locator('[class*="dimension"], [class*="filter"]')
        count = selectors.count()
        print(f"    Found {count} dimension/filter elements")
    except Exception:
        pass

    return False


def select_filter_values(page, filter_dim, values):
    """Select filter values in the specified filter dimension.

    This is a best-effort automation — DataWind's UI structure may vary.
    The script tries multiple selector strategies.
    """
    print(f"    Setting filter: {filter_dim} = {values}")

    # Strategy: look for filter dropdowns by their label text
    # DataWind filter labels are typically "Source 1", "Source 2" etc.
    filter_label = filter_dim.replace("_", " ").title()

    try:
        # Find the filter container
        filter_container = page.locator(f'text="{filter_label}"').first
        if filter_container.is_visible(timeout=5000):
            filter_container.click()
            time.sleep(1)

            # Clear existing selections
            # Select new values
            for val in values:
                option = page.get_by_text(val, exact=True)
                if option.is_visible(timeout=3000):
                    option.click()
                    time.sleep(0.5)

            # Confirm selection
            confirm = page.get_by_role("button", name="确定")
            if confirm.is_visible(timeout=2000):
                confirm.click()
            time.sleep(2)
            return True
    except Exception as e:
        print(f"    ⚠ Filter selection failed: {e}")

    return False


def download_sheet(page, output_dir, file_prefix, timeout=120):
    """Click the download button and save the exported file.

    DataWind export flow (to be calibrated during first run):
    1. Find and click the download/export button
    2. Select export format (xlsx or csv)
    3. Wait for file generation
    4. Save the downloaded file
    """
    print(f"    Downloading {file_prefix}...")

    # Strategy 1: Look for download icon/button
    download_selectors = [
        '[class*="download"]',
        '[class*="export"]',
        'button:has-text("下载")',
        'button:has-text("导出")',
        '[aria-label*="download"]',
        '[aria-label*="export"]',
        '[class*="icon-download"]',
    ]

    clicked = False
    for sel in download_selectors:
        try:
            btn = page.locator(sel).first
            if btn.is_visible(timeout=2000):
                with page.expect_download(timeout=timeout * 1000) as download_info:
                    btn.click()
                download = download_info.value
                orig_name = download.suggested_filename
                save_path = output_dir / f"{file_prefix}_{orig_name}"
                download.save_as(str(save_path))
                print(f"    > Saved: {save_path.name}")
                clicked = True
                break
        except Exception:
            continue

    if not clicked:
        # Take screenshot for debugging
        debug_path = output_dir / f"debug_datawind_{file_prefix}.png"
        page.screenshot(path=str(debug_path))
        print(f"    ✗ Could not find download button. Debug screenshot: {debug_path.name}")
        print(f"    → DataWind UI 可能需要手动校准下载按钮的选择器")
        return None

    return save_path


def run_downloads(from_date, to_date):
    """Main DataWind download orchestrator."""
    label = week_label(from_date, to_date)
    output_dir = RAW_DATA_DIR / label
    output_dir.mkdir(parents=True, exist_ok=True)

    print(f"\n{'='*50}")
    print(f"DataWind 交易数据下载")
    print(f"日期范围: {from_date} → {to_date} ({label})")
    print(f"保存目录: {output_dir}")
    print(f"{'='*50}\n")

    # Get cookies
    cookies = get_datawind_cookies()
    dw_cookies = [c for c in cookies if 'datawind' in c.get('domain', '')]
    if len(dw_cookies) < 3:
        print(f"⚠ 只找到 {len(dw_cookies)} 个 DataWind cookies，可能未登录。请先在 Chrome 登录 DataWind。")
        sys.exit(1)
    print(f"已读取 {len(cookies)} 个 cookies（其中 {len(dw_cookies)} 个 DataWind）")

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

        # ── Dashboard 1: Swap Source Breakdown ──
        print(f"\n[Dashboard 1: Swap Source Breakdown]")
        for cfg in SWAP_DOWNLOADS:
            name = cfg["name"]
            desc = cfg["description"]
            try:
                print(f"\n  [{name}] {desc}")
                # Navigate to blank first (SPA hash workaround)
                page.goto("about:blank", wait_until="load")
                time.sleep(1)
                page.goto(SWAP_BREAKDOWN_URL, timeout=60000)
                time.sleep(3)
                wait_for_dashboard_load(page)

                # Set dimension and filter
                set_date_dimension(page)
                select_filter_values(page, cfg["filter_dimension"], cfg["filter_values"])

                # Wait for data refresh
                wait_for_dashboard_load(page)

                # Download
                path = download_sheet(page, output_dir, name)
                if path:
                    downloaded.append(path)
                else:
                    failed.append(name)
            except Exception as e:
                print(f"  ✗ 失败: {e}")
                page.screenshot(path=str(output_dir / f"debug_{name}.png"))
                failed.append(name)

        # ── Dashboard 2: All funnel swapCR breakdown ──
        print(f"\n[Dashboard 2: All funnel swapCR breakdown]")
        try:
            page.goto("about:blank", wait_until="load")
            time.sleep(1)
            page.goto(FUNNEL_CR_URL, timeout=60000)
            time.sleep(3)
            wait_for_dashboard_load(page)

            # This dashboard needs date selection and "dex web token card social rush" filter
            # Exact UI interaction TBD — take screenshot for manual calibration
            path = download_sheet(page, output_dir, "FunnelCR_TR_TokenDetail")
            if path:
                downloaded.append(path)
            else:
                failed.append("FunnelCR_TR_TokenDetail")
        except Exception as e:
            print(f"  ✗ 失败: {e}")
            page.screenshot(path=str(output_dir / f"debug_FunnelCR.png"))
            failed.append("FunnelCR_TR_TokenDetail")

        browser.close()

    # Summary
    print(f"\n{'='*50}")
    print(f"完成! 成功: {len(downloaded)}, 失败: {len(failed)}")
    if failed:
        print(f"失败: {', '.join(failed)}")
        print(f"\n💡 DataWind 的 UI 选择器可能需要校准。")
        print(f"   运行脚本时请观察浏览器，记录下载按钮的位置和 DOM 结构。")
        print(f"   调试截图已保存到 {output_dir}")
    print(f"文件保存在: {output_dir}")
    print(f"{'='*50}")

    return downloaded, failed


# ──────────────────────────────────────────────
# CLI
# ──────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="从 DataWind 自动下载 Topic Rush 交易数据")
    parser.add_argument("dates", nargs="*", help="日期范围: FROM_DATE TO_DATE (YYYY-MM-DD)")
    args = parser.parse_args()

    if len(args.dates) == 2:
        from_date = date.fromisoformat(args.dates[0])
        to_date = date.fromisoformat(args.dates[1])
    elif len(args.dates) == 0:
        from_date, to_date = get_week_range()
    else:
        parser.error("请提供两个日期 (FROM_DATE TO_DATE) 或不提供自动计算")

    print(f"计算的日期范围: {from_date} → {to_date}")
    run_downloads(from_date, to_date)


if __name__ == "__main__":
    main()
