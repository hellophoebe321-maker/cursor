# ~/Desktop/Cursor/square_utils.py
import json
import datetime
import os
import time
import urllib.request
import urllib.error

from square_config import (
    SQUARE_API_KEY, SQUARE_POST_URL,
    COOLDOWN_FILE, DAILY_COUNT_FILE,
    COOLDOWN_HOURS, DAILY_POST_LIMIT,
    TRACK_MIN_INTERVAL_SECS, TRACK_TIMESTAMP_FILE,
    ANTHROPIC_API_KEY, LLM_MODEL,
)


# ── 冷却管理 ──────────────────────────────────────────

def _load_json(path: str) -> dict:
    if os.path.exists(path):
        try:
            with open(path) as f:
                return json.load(f)
        except Exception:
            pass
    return {}


def _save_json(path: str, data: dict):
    with open(path, "w") as f:
        json.dump(data, f)


def is_on_cooldown(symbol: str) -> bool:
    data = _load_json(COOLDOWN_FILE)
    if symbol not in data:
        return False
    expiry = datetime.datetime.fromisoformat(data[symbol])
    return datetime.datetime.now() < expiry


def set_cooldown(symbol: str):
    data = _load_json(COOLDOWN_FILE)
    expiry = datetime.datetime.now() + datetime.timedelta(hours=COOLDOWN_HOURS)
    data[symbol] = expiry.isoformat()
    _save_json(COOLDOWN_FILE, data)


# ── 日计数 ────────────────────────────────────────────

def _today_str() -> str:
    return datetime.date.today().isoformat()


def get_daily_count() -> int:
    data = _load_json(DAILY_COUNT_FILE)
    if data.get("date") != _today_str():
        return 0
    return data.get("count", 0)


def increment_daily_count():
    data = _load_json(DAILY_COUNT_FILE)
    if data.get("date") != _today_str():
        data = {"date": _today_str(), "count": 0}
    data["count"] = data.get("count", 0) + 1
    _save_json(DAILY_COUNT_FILE, data)


def is_daily_limit_reached() -> bool:
    return get_daily_count() >= DAILY_POST_LIMIT


# ── 全局发帖间隔（所有轨道共享，1小时最多1条） ────────

def is_track_on_interval(track: str = "") -> bool:
    """检查全局距上次发帖是否不足 TRACK_MIN_INTERVAL_SECS。track 参数保留兼容但不再区分轨道。"""
    data = _load_json(TRACK_TIMESTAMP_FILE)
    last_ts = data.get("_global")
    if last_ts is None:
        return False
    return (time.time() - last_ts) < TRACK_MIN_INTERVAL_SECS


def set_track_posted(track: str = ""):
    """记录全局发帖时间戳。track 参数保留兼容但写入统一 key。"""
    data = _load_json(TRACK_TIMESTAMP_FILE)
    data["_global"] = time.time()
    _save_json(TRACK_TIMESTAMP_FILE, data)


# ── Square 发帖 ───────────────────────────────────────

def post_to_square(content: str, dry_run: bool = False, link: str = None) -> dict:
    """发帖到 Square。dry_run=True 时只打印内容不实际发送。"""
    # 全局频率硬限制：无论什么信号，1小时内不能发第二条
    if not dry_run and is_track_on_interval():
        print("[BLOCK] Global 1h interval not met, skipping post.")
        return {"code": "INTERVAL", "data": {}}

    if dry_run:
        link_info = f"\n[LINK] {link}" if link else ""
        print(f"[DRY RUN] Would post:\n{content}{link_info}\n{'─'*40}")
        return {"code": "000000", "data": {"id": "dry_run"}}

    if is_daily_limit_reached():
        print("[WARN] Daily post limit reached, skipping.")
        return {"code": "LIMIT", "data": {}}

    body = {"bodyTextOnly": content}
    if link:
        body["link"] = link
    payload = json.dumps(body).encode()
    req = urllib.request.Request(
        SQUARE_POST_URL,
        data=payload,
        headers={
            "X-Square-OpenAPI-Key": SQUARE_API_KEY,
            "Content-Type": "application/json",
            "clienttype": "binanceSkill",
        },
        method="POST",
    )

    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                result = json.loads(resp.read())
                if result.get("code") == "000000":
                    increment_daily_count()
                    set_track_posted()  # 发帖成功立即设全局间隔
                    post_id = result.get("data", {}).get("id", "")
                    print(f"[OK] Posted: https://www.binance.com/square/post/{post_id}")
                elif result.get("code") == "20002":
                    print(f"[WARN] Sensitive words detected. Content logged.")
                    _log_failed_post(content, result.get("code"))
                elif result.get("code") == "220009":
                    print("[ERROR] Daily limit hit on Square API side.")
                    _save_json(DAILY_COUNT_FILE, {"date": _today_str(), "count": DAILY_POST_LIMIT})
                return result
        except urllib.error.URLError as e:
            print(f"[WARN] Post attempt {attempt+1} failed: {e}")
            if attempt < 2:
                time.sleep(10)

    print("[ERROR] All post attempts failed.")
    return {"code": "NETWORK_ERROR", "data": {}}


def _log_failed_post(content: str, code: str):
    log_path = os.path.expanduser("~/square_failed_posts.log")
    with open(log_path, "a") as f:
        f.write(f"[{datetime.datetime.now().isoformat()}] code={code}\n{content}\n{'─'*40}\n")


# ── LLM 调用 ──────────────────────────────────────────

def call_llm(prompt: str, system: str = None) -> str:
    """调用 Claude API，返回文本内容。失败时返回空字符串。"""
    try:
        import anthropic
        client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
        messages = [{"role": "user", "content": prompt}]
        kwargs = {"model": LLM_MODEL, "max_tokens": 1024, "messages": messages}
        if system:
            kwargs["system"] = system
        resp = client.messages.create(**kwargs)
        return resp.content[0].text
    except Exception as e:
        print(f"[WARN] LLM call failed: {e}")
        return ""
