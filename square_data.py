# ~/Desktop/Cursor/square_data.py
import json
import os
import datetime
import urllib.request
import urllib.parse

from square_config import (
    SOCIAL_HYPE_URL, SOCIAL_HYPE_CHAINS,
    UNIFIED_RANK_URL, FAPI_BASE,
    CACHE_FILE, SNAPSHOT_FILE,
)


# ── 代币分级 ──────────────────────────────────────────

def get_futures_symbols() -> set:
    """从 Binance Futures exchangeInfo 获取所有 USDT-M 合约 symbol。"""
    try:
        url = f"{FAPI_BASE}/fapi/v1/exchangeInfo"
        req = urllib.request.Request(url, headers={"Accept-Encoding": "identity"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read())
        return {s["symbol"] for s in data.get("symbols", []) if s.get("quoteAsset") == "USDT"}
    except Exception as e:
        print(f"[ERROR] Failed to get futures symbols: {e}")
        raise


def get_alpha_symbols() -> set:
    """从 Unified Token Rank (rankType=20) 获取 Alpha 代币 symbol 集合。"""
    try:
        payload = json.dumps({"rankType": 20, "page": 1, "size": 200}).encode()
        req = urllib.request.Request(
            UNIFIED_RANK_URL,
            data=payload,
            headers={"Content-Type": "application/json", "Accept-Encoding": "identity"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read())
        return {t["symbol"].upper() for t in data.get("data", {}).get("tokens", [])}
    except Exception as e:
        print(f"[ERROR] Failed to get alpha symbols: {e}")
        raise


def classify_tier(symbol: str, futures_symbols: set, alpha_symbols: set) -> int:
    """返回代币层级：1=期货, 2=Alpha, 3=meme"""
    if f"{symbol.upper()}USDT" in futures_symbols:
        return 1
    if symbol.upper() in alpha_symbols:
        return 2
    return 3


# ── Social Hype 数据拉取 ──────────────────────────────

def fetch_social_hype(chain_id: str) -> list:
    params = urllib.parse.urlencode({
        "chainId": chain_id,
        "sentiment": "All",
        "socialLanguage": "ALL",
        "targetLanguage": "zh",
        "timeRange": 1,
    })
    url = f"{SOCIAL_HYPE_URL}?{params}"
    req = urllib.request.Request(url, headers={"Accept-Encoding": "identity"})
    with urllib.request.urlopen(req, timeout=10) as resp:
        data = json.loads(resp.read())
    return data.get("data", {}).get("leaderBoardList", [])


def merge_and_sort(tokens: list) -> list:
    """
    合并多链代币，去重（同 symbol 保留 hype 最高的），
    按 socialHype 降序排列，Tier 1 在 <10% 热度差距时优先。
    """
    seen = {}
    for t in tokens:
        sym = t["symbol"]
        if sym not in seen or t["socialHype"] > seen[sym]["socialHype"]:
            seen[sym] = t

    sorted_tokens = sorted(seen.values(), key=lambda x: x["socialHype"], reverse=True)

    # Tier 1 优先：bubble sort pass — Tier 1 可以越过紧邻的非 Tier 1 代币
    # 只要和前一个代币的热度差距 < 10%，Tier 1 就往前挪
    result = list(sorted_tokens)
    changed = True
    while changed:
        changed = False
        for i in range(1, len(result)):
            cur = result[i]
            prev = result[i - 1]
            if cur["tier"] == 1 and prev["tier"] != 1:
                gap = (prev["socialHype"] - cur["socialHype"]) / prev["socialHype"] if prev["socialHype"] > 0 else 1.0
                if gap < 0.10:
                    result[i - 1], result[i] = result[i], result[i - 1]
                    changed = True
    return result


def fetch_all_social_hype(futures_symbols: set, alpha_symbols: set) -> list:
    """拉取三链 Social Hype，分级，合并排序，存缓存，返回列表。"""
    all_tokens = []
    for chain in SOCIAL_HYPE_CHAINS:
        try:
            raw = fetch_social_hype(chain)
            for item in raw:
                sym = item.get("metaInfo", {}).get("symbol", "")
                if not sym:
                    continue
                all_tokens.append({
                    "symbol": sym,
                    "chain": chain,
                    "socialHype": item.get("socialHypeInfo", {}).get("socialHype", 0),
                    "sentiment": item.get("socialHypeInfo", {}).get("sentiment", "Neutral"),
                    "summaryBrief": item.get("socialHypeInfo", {}).get("socialSummaryBriefTranslated") or "",
                    "summaryDetail": item.get("socialHypeInfo", {}).get("socialSummaryDetailTranslated") or "",
                    "priceChange": item.get("marketInfo", {}).get("priceChange", 0),
                    "tier": classify_tier(sym, futures_symbols, alpha_symbols),
                })
        except Exception as e:
            print(f"[WARN] Failed to fetch Social Hype for chain {chain}: {e}")

    merged = merge_and_sort(all_tokens)

    # 存缓存
    cache = {"date": datetime.date.today().isoformat(), "tokens": merged}
    with open(CACHE_FILE, "w") as f:
        json.dump(cache, f, ensure_ascii=False)

    return merged


def load_social_hype_cache() -> list:
    """读取今日 Social Hype 缓存（C 轨使用）。"""
    if not os.path.exists(CACHE_FILE):
        return []
    with open(CACHE_FILE) as f:
        data = json.load(f)
    if data.get("date") != datetime.date.today().isoformat():
        return []
    return data.get("tokens", [])


# ── 快照 Diff ─────────────────────────────────────────

def load_snapshot() -> dict:
    if not os.path.exists(SNAPSHOT_FILE):
        return {}
    with open(SNAPSHOT_FILE) as f:
        return json.load(f)


def save_snapshot(top10: list):
    data = {
        "date": datetime.date.today().isoformat(),
        "top10": [{"symbol": t["symbol"], "rank": i+1, "socialHype": t["socialHype"], "tier": t["tier"]}
                  for i, t in enumerate(top10[:10])],
    }
    with open(SNAPSHOT_FILE, "w") as f:
        json.dump(data, f, ensure_ascii=False)


def compute_diff(current_top10: list, snapshot: dict) -> tuple:
    """返回 (新上榜 symbols, 已下榜 symbols)"""
    yesterday = snapshot.get("top10", [])
    yesterday_symbols = {t["symbol"] for t in yesterday}
    current_symbols = {t["symbol"] for t in current_top10[:10]}
    new_entries = [s for s in current_symbols if s not in yesterday_symbols]
    dropped = [s for s in yesterday_symbols if s not in current_symbols]
    return new_entries, dropped


# ── 期货数据拉取 ──────────────────────────────────────

def fetch_futures_ticker(symbol: str) -> dict:
    try:
        url = f"{FAPI_BASE}/fapi/v1/ticker/24hr?symbol={symbol}"
        req = urllib.request.Request(url, headers={"Accept-Encoding": "identity"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            return json.loads(resp.read())
    except Exception as e:
        print(f"[WARN] fetch_futures_ticker failed for {symbol}: {e}")
        raise


def fetch_klines_1h_volume(symbol: str) -> float:
    """返回最近一根完整 1h K 线的成交量（USDT）。"""
    try:
        url = f"{FAPI_BASE}/fapi/v1/klines?symbol={symbol}&interval=1h&limit=2"
        req = urllib.request.Request(url, headers={"Accept-Encoding": "identity"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            klines = json.loads(resp.read())
        # Binance 返回升序，[-2] 是上一根完整 K 线，[-1] 是当前未完成
        if len(klines) < 2:
            return 0.0
        return float(klines[-2][7])  # index 7 = quote asset volume (USDT)
    except Exception as e:
        print(f"[WARN] fetch_klines_1h_volume failed for {symbol}: {e}")
        raise


def fetch_open_interest(symbol: str) -> float:
    try:
        url = f"{FAPI_BASE}/fapi/v1/openInterest?symbol={symbol}"
        req = urllib.request.Request(url, headers={"Accept-Encoding": "identity"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read())
        return float(data.get("openInterest", 0))
    except Exception as e:
        print(f"[WARN] fetch_open_interest failed for {symbol}: {e}")
        raise


def fetch_funding_rate(symbol: str) -> float:
    try:
        url = f"{FAPI_BASE}/fapi/v2/premiumIndex?symbol={symbol}"
        req = urllib.request.Request(url, headers={"Accept-Encoding": "identity"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read())
        return float(data.get("lastFundingRate", 0))
    except Exception as e:
        print(f"[WARN] fetch_funding_rate failed for {symbol}: {e}")
        raise


def fetch_long_short_ratio(symbol: str) -> float:
    try:
        url = f"{FAPI_BASE}/futures/data/globalLongShortAccountRatio?symbol={symbol}&period=1h&limit=1"
        req = urllib.request.Request(url, headers={"Accept-Encoding": "identity"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read())
        if data:
            return float(data[0].get("longShortRatio", 1.0))
        return 1.0
    except Exception as e:
        print(f"[WARN] fetch_long_short_ratio failed for {symbol}: {e}")
        raise
