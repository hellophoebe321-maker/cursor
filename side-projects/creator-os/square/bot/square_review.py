#!/usr/bin/env python3
"""
creator-os/square/bot/square_review.py
每周 Square 帖子复盘报告 — 读取 post-log.md，调 Claude 分析，发送到 Telegram

用法：
  python3 square_review.py            # 正常运行
  python3 square_review.py --dry-run  # 只生成报告，不发 Telegram
"""

import argparse
import os
import re
import sys
import urllib.request
import urllib.parse
import json
from datetime import datetime, timedelta

# ── 配置 ─────────────────────────────────────────────────────

TELEGRAM_BOT_TOKEN = "8756401836:AAGUlRj88XqE1h_O1Yz4YKigsoZxomMv8no"
TELEGRAM_CHAT_ID = "5280575449"

_HERE = os.path.dirname(os.path.abspath(__file__))
POST_LOG_PATH = os.path.join(_HERE, "..", "post-log.md")


# ── 读取 & 解析 post-log.md ────────────────────────────────

def load_post_log(path: str) -> str:
    with open(path, encoding="utf-8") as f:
        return f.read()


def parse_table(content: str) -> list[dict]:
    """解析 markdown 表格，返回非空行的记录列表。"""
    lines = content.splitlines()
    header = []
    rows = []
    in_table = False

    for line in lines:
        line = line.strip()
        if not line.startswith("|"):
            in_table = False
            continue

        cells = [c.strip() for c in line.strip("|").split("|")]

        if not in_table:
            # 第一行是表头
            header = cells
            in_table = True
            continue

        # 跳过分隔行（含 ---）
        if all(re.match(r"^-+$", c) for c in cells if c):
            continue

        # 跳过全空行
        if all(c == "" for c in cells):
            continue

        row = dict(zip(header, cells))
        rows.append(row)

    return rows


def get_this_week_rows(rows: list[dict]) -> list[dict]:
    """取本周（过去7天）数据。"""
    today = datetime.now().date()
    week_ago = today - timedelta(days=7)
    result = []
    for row in rows:
        date_str = row.get("日期", "").strip()
        if not date_str:
            continue
        try:
            # 支持 YYYY-MM-DD 或 MM-DD
            if len(date_str) == 5:
                d = datetime.strptime(f"{today.year}-{date_str}", "%Y-%m-%d").date()
            else:
                d = datetime.strptime(date_str, "%Y-%m-%d").date()
            if week_ago <= d <= today:
                result.append(row)
        except ValueError:
            result.append(row)  # 日期格式不识别，也纳入
    return result or rows  # 无周内数据时返回全部


# ── 调 Claude 生成复盘 ────────────────────────────────────

def call_claude(data_text: str) -> str:
    api_key = os.environ.get("ANTHROPIC_API_KEY", "")
    if not api_key:
        raise RuntimeError("ANTHROPIC_API_KEY 未设置")

    import anthropic
    client = anthropic.Anthropic(api_key=api_key)

    system = """你是 Phoebe 的内容搭档，每周帮她看一眼这周在 Binance Square 发了什么、数据怎样。

说话风格：
- 像朋友发微信，不是写报告
- 直接说结论，不用铺垫，不用"根据数据分析"
- 有话直说，没亮点也直说，不用鼓励
- 禁止用表格、禁止用分析维度标题、禁止用"值得关注"这类废话
- 最多200字，宁短勿长

内容顺序（自然融入，不要当标题用）：
1. 这周表现最好的一条是哪个，为什么好
2. 有没有明显没达到预期的，一句话说原因
3. 下周一个具体的动作建议（不是方向，是"你去做XXX"）

数据不够时直接说"这周数据太少，看不出来什么，先把记录习惯建起来"，不要强行分析。"""

    user_msg = f"以下是本周的帖子数据：\n\n{data_text}\n\n请生成复盘报告。"

    resp = client.messages.create(
        model=os.environ.get("LLM_MODEL", "claude-sonnet-4-6"),
        max_tokens=600,
        system=system,
        messages=[{"role": "user", "content": user_msg}],
    )
    return resp.content[0].text


# ── 格式化数据为可读文本 ──────────────────────────────────

def format_rows_for_llm(rows: list[dict]) -> str:
    if not rows:
        return "（本周没有记录任何帖子数据）"
    lines = []
    for r in rows:
        parts = []
        for k, v in r.items():
            if v:
                parts.append(f"{k}: {v}")
        lines.append(" | ".join(parts))
    return "\n".join(lines)


# ── 渲染图片 ──────────────────────────────────────────────

def render_image(rows: list[dict], report: str, week_str: str) -> str:
    """用 Playwright 把复盘卡片渲染成 PNG，返回文件路径。"""
    import tempfile
    from playwright.sync_api import sync_playwright

    # 构建帖子数据行
    stat_rows_html = ""
    for r in rows:
        date  = r.get("日期", "")
        topic = r.get("话题", r.get("topic", "-"))
        like  = r.get("点赞", r.get("like", "0"))
        view  = r.get("浏览", r.get("view", "0"))
        cmnt  = r.get("评论", r.get("comment", "0"))
        summary = r.get("摘要", r.get("summary", ""))[:20]
        stat_rows_html += f"""
        <tr>
          <td>{date[5:]}</td>
          <td class="summary">{summary}</td>
          <td class="num">{like}</td>
          <td class="num">{cmnt}</td>
          <td class="num">{view}</td>
        </tr>"""

    # 报告文字：换行转 <br>
    report_html = report.strip().replace("\n\n", "</p><p>").replace("\n", "<br>")
    report_html = f"<p>{report_html}</p>"

    html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    background: #181A20;
    font-family: -apple-system, 'PingFang SC', 'Helvetica Neue', sans-serif;
    padding: 32px;
    width: 520px;
  }}
  .card {{
    background: #1E2026;
    border: 1px solid #2B2F36;
    border-radius: 12px;
    overflow: hidden;
  }}
  .header {{
    background: #1E2026;
    border-bottom: 1px solid #2B2F36;
    padding: 18px 24px 14px;
    display: flex;
    align-items: baseline;
    gap: 10px;
  }}
  .title {{ color: #EAECEF; font-size: 16px; font-weight: 600; }}
  .week  {{ color: #848E9C; font-size: 13px; }}
  .stats-section {{ padding: 16px 24px 0; }}
  table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 12px;
  }}
  th {{
    color: #848E9C;
    font-weight: 500;
    text-align: left;
    padding: 0 0 8px;
    border-bottom: 1px solid #2B2F36;
  }}
  th.num, td.num {{ text-align: right; }}
  td {{
    color: #EAECEF;
    padding: 7px 0;
    border-bottom: 1px solid #2B2F3640;
  }}
  td.summary {{ color: #848E9C; font-size: 11px; max-width: 160px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}
  .num {{ color: #F0B90B; font-variant-numeric: tabular-nums; }}
  .divider {{ height: 1px; background: #2B2F36; margin: 16px 0 0; }}
  .review-section {{
    padding: 16px 24px 20px;
  }}
  .review-section p {{
    color: #EAECEF;
    font-size: 13px;
    line-height: 1.7;
    margin-bottom: 10px;
  }}
  .review-section p:last-child {{ margin-bottom: 0; }}
  .footer {{
    padding: 10px 24px;
    background: #181A20;
    border-top: 1px solid #2B2F36;
    color: #848E9C;
    font-size: 11px;
  }}
</style>
</head>
<body>
<div class="card">
  <div class="header">
    <span class="title">📊 Square 周复盘</span>
    <span class="week">{week_str}</span>
  </div>
  <div class="stats-section">
    <table>
      <thead>
        <tr>
          <th>日期</th>
          <th>摘要</th>
          <th class="num">赞</th>
          <th class="num">评</th>
          <th class="num">浏览</th>
        </tr>
      </thead>
      <tbody>{stat_rows_html}</tbody>
    </table>
  </div>
  <div class="divider"></div>
  <div class="review-section">
    {report_html}
  </div>
  <div class="footer">by Phoebe Square Bot · {datetime.now().strftime("%Y-%m-%d")}</div>
</div>
</body>
</html>"""

    # 写 HTML 到临时文件
    with tempfile.NamedTemporaryFile(suffix=".html", delete=False, mode="w", encoding="utf-8") as f:
        f.write(html)
        html_path = f.name

    # Playwright 截图
    img_path = html_path.replace(".html", ".png")
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 520, "height": 800})
        page.goto(f"file://{html_path}")
        page.wait_for_timeout(300)
        card = page.query_selector(".card")
        card.screenshot(path=img_path)
        browser.close()

    os.unlink(html_path)
    return img_path


# ── 发送图片到 Telegram ───────────────────────────────────

def send_telegram_photo(image_path: str, bot_token: str = TELEGRAM_BOT_TOKEN,
                        chat_id: str = TELEGRAM_CHAT_ID) -> bool:
    import urllib.parse
    url = f"https://api.telegram.org/bot{bot_token}/sendPhoto"
    boundary = "----FormBoundary7MA4YWxkTrZu0gW"
    with open(image_path, "rb") as f:
        img_data = f.read()

    body = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="chat_id"\r\n\r\n'
        f"{chat_id}\r\n"
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="photo"; filename="review.png"\r\n'
        f"Content-Type: image/png\r\n\r\n"
    ).encode() + img_data + f"\r\n--{boundary}--\r\n".encode()

    req = urllib.request.Request(
        url,
        data=body,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            result = json.loads(resp.read())
            return result.get("ok", False)
    except Exception as e:
        print(f"[ERROR] Telegram 发图失败: {e}", file=sys.stderr)
        return False


# ── 主流程 ────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(description="Square 每周复盘报告")
    parser.add_argument("--dry-run", action="store_true", help="只生成报告，不发 Telegram")
    parser.add_argument("--log", default=POST_LOG_PATH, help="post-log.md 路径")
    args = parser.parse_args()

    # 1. 先抓取最新数据，更新 post-log.md
    log_path = os.path.expanduser(args.log)
    if not os.path.exists(log_path):
        print(f"[ERROR] post-log.md 不存在: {log_path}", file=sys.stderr)
        sys.exit(1)

    print("[INFO] 抓取最新帖子数据...")
    try:
        import subprocess
        scraper = os.path.join(os.path.dirname(__file__), "square_scraper.py")
        subprocess.run([sys.executable, scraper, "--log", log_path], check=True)
    except Exception as e:
        print(f"[WARN] 抓取失败，用现有数据继续: {e}", file=sys.stderr)

    content = load_post_log(log_path)
    all_rows = parse_table(content)
    week_rows = get_this_week_rows(all_rows)

    print(f"[INFO] 本周帖子记录: {len(week_rows)} 条（共 {len(all_rows)} 条）")

    # 2. 生成复盘文字
    data_text = format_rows_for_llm(week_rows)
    print("[INFO] 调用 Claude 生成复盘...")
    report = call_claude(data_text)
    week_str = datetime.now().strftime("%Y 第 %W 周")

    print("\n" + "─" * 50)
    print(report)
    print("─" * 50 + "\n")

    # 3. 渲染图片
    print("[INFO] 渲染图片...")
    img_path = render_image(week_rows, report, week_str)
    print(f"[INFO] 图片已生成: {img_path}")

    # 4. 发送
    if args.dry_run:
        print(f"[DRY-RUN] 未发送 Telegram，图片保存在: {img_path}")
    else:
        ok = send_telegram_photo(img_path)
        os.unlink(img_path)
        if ok:
            print("[INFO] 已发送到 Telegram ✓")
        else:
            print("[ERROR] Telegram 发送失败", file=sys.stderr)
            sys.exit(1)


if __name__ == "__main__":
    main()
