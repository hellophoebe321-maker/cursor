#!/usr/bin/env python3
"""
Binance Square 热门帖趋势分析
用法：python3 square_trending_digest.py [--no-claude]
输出：creator-os/square/trending-log/YYYY-MM-DD_HH.md
"""

import asyncio
import json
import os
import re
import sys
import datetime
import argparse
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]  # ~/Desktop/Cursor/
LOG_DIR = BASE_DIR / "creator-os" / "square" / "trending-log"
ARCHIVE_FILE = BASE_DIR / "creator-os" / "post-archive.md"
URL = "https://www.binance.com/zh-CN/square/trending"


# ── 1. 抓取 ───────────────────────────────────────────────

async def scrape_trending(headless=True) -> list[dict]:
    """用 Playwright 抓取热门帖，返回 post 列表"""
    from playwright.async_api import async_playwright

    posts = []
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=headless)
        ctx = await browser.new_context(
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
            locale="zh-CN",
        )
        page = await ctx.new_page()
        await page.goto(URL, timeout=30000)
        await page.wait_for_timeout(4000)  # 等 JS 渲染

        # 滚动加载更多
        for _ in range(3):
            await page.keyboard.press("End")
            await page.wait_for_timeout(1500)

        # ─ 解析帖子节点 ─
        # Binance Square 用 data-testid 或 class 定位帖子
        post_nodes = await page.query_selector_all(".feed-buzz-card-base-view")

        if not post_nodes:
            # fallback：抓整页 text 给 Claude 分析
            body_text = await page.inner_text("body")
            await browser.close()
            return [{"raw_page_text": body_text[:8000]}]

        for node in post_nodes[:20]:
            try:
                # 作者：直接取 .nick
                nick_el = await node.query_selector(".nick")
                author = (await nick_el.inner_text()).strip() if nick_el else ""
                if not author:
                    continue  # 跳过无作者的空卡（ghost 节点）

                # 正文
                content_el = await node.query_selector(".card__description, .feed-content-text")
                content = (await content_el.inner_text()).strip()[:500] if content_el else ""

                # 话题标签（$TOKEN 形式直接在正文里）
                tags = re.findall(r'\$[A-Z]{2,10}', content)

                # 互动数：footer 顺序为 评论 / 转发 / 点赞 / 浏览
                footer_el = await node.query_selector(".card__ft")
                footer_txt = (await footer_el.inner_text()).strip() if footer_el else ""
                parts = [p.strip() for p in footer_txt.split("\n") if p.strip()]
                comments = parts[0] if len(parts) > 0 else "0"
                shares   = parts[1] if len(parts) > 1 else "0"
                likes    = parts[2] if len(parts) > 2 else "0"

                posts.append({
                    "author": author,
                    "content": content,
                    "tags": tags,
                    "metrics": {"comments": comments, "likes": likes, "shares": shares},
                })
            except Exception:
                continue

        await browser.close()
    return posts


# ── 2. Claude 分析 ────────────────────────────────────────

SYSTEM_PROMPT = """你在帮一个有交易背景的产品经理分析今天 Binance Square 的热门帖，目的是帮她决定今天发什么。
说人话，不要写得像报告或广告。直接讲重点，短句，不用堆形容词。"""

ANALYSIS_TEMPLATE = """今天 Binance Square 热门帖数据：

{posts_json}

按以下顺序输出，格式不要变：

## 今天发什么
给1-2个具体选题。要符合「有交易经验的产品经理」人设——不喊单，有判断，有自己的视角。每个选题直接给一句可以用的开头或角度，不要只说"可以写XX方向"。

## 今日关键词
今天流量最集中在哪几个词/话题上，5个以内，一行列完。

## 今天热的是什么
3-5条，每条说清楚：热在哪、能热多久。一两句话，不用展开。

## 什么格式最容易有互动
从今天的帖子里，找1-2个具体例子说明哪种写法效果好，为什么。注意：CZ、Richard Teng 这类官方大V的互动数据是身份驱动的，不算数，不要引用他们来推导格式结论。

## 不要碰的
今天哪些话题/格式已经烂大街了，发了也没用。"""


def call_claude(posts: list[dict]) -> str:
    import anthropic

    posts_json = json.dumps(posts, ensure_ascii=False, indent=2)
    kwargs = {}
    base_url = os.environ.get("ANTHROPIC_BASE_URL")
    if base_url:
        kwargs["base_url"] = base_url
    client = anthropic.Anthropic(**kwargs)
    model = os.environ.get("LLM_MODEL", "anthropic/claude-sonnet-4.6")
    msg = client.messages.create(
        model=model,
        max_tokens=1500,
        system=SYSTEM_PROMPT,
        messages=[{
            "role": "user",
            "content": ANALYSIS_TEMPLATE.format(posts_json=posts_json[:6000])
        }]
    )
    return msg.content[0].text


# ── 3. 保存 ───────────────────────────────────────────────

def save_digest(posts: list[dict], analysis: str, ts: datetime.datetime):
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    fname = ts.strftime("%Y-%m-%d_%H%M") + ".md"
    out = LOG_DIR / fname

    session = "早盘" if ts.hour < 14 else "晚盘"
    lines = [
        f"# Square 热门帖分析 {ts.strftime('%Y-%m-%d')} {session}",
        "",
        analysis,
        "",
        "---",
        "",
        "## 原始帖子数据",
        "",
    ]
    for i, p in enumerate(posts[:10], 1):
        if "raw_page_text" in p:
            lines.append("（fallback：整页文本，见下）")
            break
        tags_str = " ".join(p.get("tags", []))
        m = p.get("metrics", {})
        metrics_str = f"评论{m.get('comments','?')} 点赞{m.get('likes','?')} 转发{m.get('shares','?')}"
        lines.append(f"**{i}. @{p['author']}**  {metrics_str}")
        if tags_str:
            lines.append(f"标签：{tags_str}")
        lines.append(f"> {p['content'][:200]}")
        lines.append("")

    out.write_text("\n".join(lines), encoding="utf-8")
    print(f"✅ 已保存：{out}")
    return out


# ── 4. Telegram 推送 ──────────────────────────────────────

TG_BOT_TOKEN = "8756401836:AAGGWcVE_mAVu8QOoJPRDaszMWixJN0urH4"
TG_CHAT_ID = "5280575449"


def markdown_to_html(md: str) -> str:
    """把分析文本转成带样式的 HTML，用于截图。"""
    import re
    lines = md.split("\n")
    html_lines = []
    for line in lines:
        if line.startswith("## "):
            html_lines.append(f'<h2>{line[3:]}</h2>')
        elif line.startswith("# "):
            html_lines.append(f'<h1>{line[2:]}</h1>')
        elif line.startswith("- ") or line.startswith("- ❌"):
            content = line[2:]
            content = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', content)
            html_lines.append(f'<li>{content}</li>')
        elif line.strip() == "---":
            pass  # 不渲染分割线
        elif line.strip() == "":
            html_lines.append('<br>')
        else:
            content = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', line)
            html_lines.append(f'<p>{content}</p>')

    body = "\n".join(html_lines)
    return f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    background: #181A20;
    color: #EAECEF;
    font-family: -apple-system, 'PingFang SC', 'Helvetica Neue', sans-serif;
    font-size: 15px;
    line-height: 1.7;
    padding: 28px 32px 36px;
    width: 680px;
  }}
  h1 {{
    font-size: 16px;
    color: #848E9C;
    font-weight: 400;
    margin-bottom: 20px;
  }}
  h2 {{
    font-size: 17px;
    font-weight: 600;
    color: #F0B90B;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    margin: 14px 0 1px;
  }}
  p {{ margin: 1px 0; }}
  li {{
    margin: 1px 0 1px 16px;
    list-style: disc;
  }}
  strong {{ color: #EAECEF; font-weight: 600; }}
  hr {{
    border: none;
    border-top: 1px solid #2B2F36;
    margin: 8px 0;
  }}
  br {{ display: block; margin: 1px 0; }}
</style>
</head>
<body>
{body}
</body>
</html>"""


async def render_to_image(analysis: str, title: str) -> str:
    """把分析文本渲染成图片，返回临时文件路径。"""
    import tempfile
    from playwright.async_api import async_playwright

    full_md = f"# {title}\n\n{analysis}"
    html = markdown_to_html(full_md)

    with tempfile.NamedTemporaryFile(suffix=".html", delete=False, mode="w", encoding="utf-8") as f:
        f.write(html)
        html_path = f.name

    img_path = html_path.replace(".html", ".png")

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page(viewport={"width": 680, "height": 800})
        await page.goto(f"file://{html_path}")
        await page.wait_for_timeout(300)
        # 截整页高度
        body_height = await page.evaluate("document.body.scrollHeight")
        await page.set_viewport_size({"width": 680, "height": body_height})
        await page.screenshot(path=img_path, full_page=True)
        await browser.close()

    import os
    os.unlink(html_path)
    return img_path


def send_telegram_photo(img_path: str) -> bool:
    import urllib.request
    import mimetypes

    url = f"https://api.telegram.org/bot{TG_BOT_TOKEN}/sendPhoto"
    boundary = "----FormBoundary7MA4YWxkTrZu0gW"

    with open(img_path, "rb") as f:
        img_data = f.read()

    body = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="chat_id"\r\n\r\n'
        f"{TG_CHAT_ID}\r\n"
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="photo"; filename="digest.png"\r\n'
        f"Content-Type: image/png\r\n\r\n"
    ).encode() + img_data + f"\r\n--{boundary}--\r\n".encode()

    try:
        req = urllib.request.Request(
            url, data=body,
            headers={"Content-Type": f"multipart/form-data; boundary={boundary}"}
        )
        urllib.request.urlopen(req, timeout=30)
        print("📨 已发送图片至 PhoebeSquareBot")
        import os; os.unlink(img_path)
        return True
    except Exception as e:
        print(f"⚠️  Telegram 图片发送失败：{e}")
        return False


# ── 5. 入口 ───────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-claude", action="store_true", help="跳过 Claude 分析，只抓原始数据")
    parser.add_argument("--show", action="store_true", help="有界面模式（调试用）")
    args = parser.parse_args()

    ts = datetime.datetime.now()
    print(f"🔍 抓取 Binance Square 热门帖... {ts.strftime('%Y-%m-%d %H:%M')}")

    posts = asyncio.run(scrape_trending(headless=not args.show))

    if not posts:
        print("❌ 未抓到帖子，退出")
        sys.exit(1)

    print(f"📦 抓到 {len(posts)} 条帖子")

    if args.no_claude:
        analysis = "（跳过 Claude 分析）\n\n原始数据见下方。"
    else:
        print("🤖 调用 Claude 分析中...")
        analysis = call_claude(posts)

    save_digest(posts, analysis, ts)

    session = "早盘" if ts.hour < 14 else "晚盘"
    title = f"Square 热门帖分析 {ts.strftime('%Y-%m-%d')} {session}"
    print("🎨 渲染图片中...")
    img_path = asyncio.run(render_to_image(analysis, title))
    send_telegram_photo(img_path)


if __name__ == "__main__":
    main()
