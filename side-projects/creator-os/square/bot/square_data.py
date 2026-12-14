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

SPOT_BASE = "https://api.binance.com"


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


# ── Binance 实时 24h 涨跌幅 ───────────────────────────

def fetch_real_24h_changes(symbols: list, futures_symbols: set) -> dict:
    """批量从 Binance 拉取 24h priceChangePercent，返回 {symbol: float}。
    Tier 1（有期货合约）用 Futures API，其余用 Spot API。
    失败时静默跳过，调用方使用 Social Hype 原始值作 fallback。
    """
    result = {}
    fut_syms = {s for s in symbols if f"{s.upper()}USDT" in futures_symbols}
    spot_syms = [s for s in symbols if s not in fut_syms]

    # Futures 批量（一次返回全量，filter 需要的）
    if fut_syms:
        try:
            url = f"{FAPI_BASE}/fapi/v1/ticker/24hr"
            req = urllib.request.Request(url, headers={"Accept-Encoding": "identity"})
            with urllib.request.urlopen(req, timeout=10) as resp:
                data = json.loads(resp.read())
            for item in data:
                raw = item.get("symbol", "")
                if raw.endswith("USDT"):
                    sym = raw[:-4]
                    if sym in fut_syms:
                        result[sym] = float(item.get("priceChangePercent", 0))
        except Exception as e:
            print(f"[WARN] fetch_real_24h_changes futures failed: {e}")

    # Spot 批量
    if spot_syms:
        try:
            url = f"{SPOT_BASE}/api/v3/ticker/24hr"
            req = urllib.request.Request(url, headers={"Accept-Encoding": "identity"})
            with urllib.request.urlopen(req, timeout=10) as resp:
                data = json.loads(resp.read())
            spot_map = {}
            for item in data:
                raw = item.get("symbol", "")
                if raw.endswith("USDT"):
                    spot_map[raw[:-4]] = float(item.get("priceChangePercent", 0))
            for sym in spot_syms:
                if sym in spot_map:
                    result[sym] = spot_map[sym]
        except Exception as e:
            print(f"[WARN] fetch_real_24h_changes spot failed: {e}")

    return result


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
                    "summaryBrief": (item.get("socialHypeInfo", {}).get("socialSummaryBriefTranslated")
                                     or item.get("socialHypeInfo", {}).get("socialSummaryBrief") or ""),
                    "summaryDetail": (item.get("socialHypeInfo", {}).get("socialSummaryDetailTranslated")
                                      or item.get("socialHypeInfo", {}).get("socialSummaryDetail") or ""),
                    "priceChange": item.get("marketInfo", {}).get("priceChange", 0),
                    "tier": classify_tier(sym, futures_symbols, alpha_symbols),
                })
        except Exception as e:
            print(f"[WARN] Failed to fetch Social Hype for chain {chain}: {e}")

    merged = merge_and_sort(all_tokens)

    # 用 Binance 实时 24h 涨跌幅覆盖 Social Hype 的 priceChange
    symbols = [t["symbol"] for t in merged]
    real_changes = fetch_real_24h_changes(symbols, futures_symbols)
    for t in merged:
        if t["symbol"] in real_changes:
            t["priceChange"] = real_changes[t["symbol"]]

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

def get_all_futures_prices() -> dict:
    """一次拉取全市场 U 本位合约价格，返回 {symbol: float}。用于快照缓冲。"""
    try:
        url = f"{FAPI_BASE}/fapi/v1/ticker/price"
        req = urllib.request.Request(url, headers={"Accept-Encoding": "identity"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read())
        return {item["symbol"]: float(item["price"]) for item in data}
    except Exception as e:
        print(f"[WARN] get_all_futures_prices failed: {e}")
        return {}


def fetch_klines_15m_volume(symbol: str) -> tuple:
    """返回 (15m成交量USDT, 日均15m成交量USDT, 倍数)。用于 C 轨成交量过滤。"""
    try:
        url = f"{FAPI_BASE}/fapi/v1/klines?symbol={symbol}&interval=15m&limit=2"
        req = urllib.request.Request(url, headers={"Accept-Encoding": "identity"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            klines = json.loads(resp.read())
        vol_15m = float(klines[-2][7]) if len(klines) >= 2 else 0.0

        ticker_url = f"{FAPI_BASE}/fapi/v1/ticker/24hr?symbol={symbol}"
        req2 = urllib.request.Request(ticker_url, headers={"Accept-Encoding": "identity"})
        with urllib.request.urlopen(req2, timeout=10) as resp2:
            ticker = json.loads(resp2.read())
        vol_24h = float(ticker.get("quoteVolume", 0))
        avg_15m = vol_24h / 96 if vol_24h > 0 else 0
        multiplier = vol_15m / avg_15m if avg_15m > 0 else 0.0
        return vol_15m, avg_15m, multiplier
    except Exception as e:
        print(f"[WARN] fetch_klines_15m_volume failed for {symbol}: {e}")
        raise


def fetch_recent_1h_klines(symbol: str, limit: int = 6) -> list:
    """返回最近 N 根完整 1h K线，每根为 (涨跌幅%, 成交量USDT)。"""
    try:
        url = f"{FAPI_BASE}/fapi/v1/klines?symbol={symbol}&interval=1h&limit={limit + 1}"
        req = urllib.request.Request(url, headers={"Accept-Encoding": "identity"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            klines = json.loads(resp.read())
        result = []
        for k in klines[:-1]:  # 去掉最后一根未收盘的
            o, c = float(k[1]), float(k[4])
            pct = (c - o) / o * 100 if o else 0.0
            vol = float(k[7])
            result.append((round(pct, 2), round(vol / 1e6, 1)))
        return result
    except Exception as e:
        print(f"[WARN] fetch_recent_1h_klines failed for {symbol}: {e}")
        return []


def fetch_futures_ticker(symbol: str) -> dict:
    try:
        url = f"{FAPI_BASE}/fapi/v1/ticker/24hr?symbol={symbol}"
        req = urllib.request.Request(url, headers={"Accept-Encoding": "identity"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            return json.loads(resp.read())
    except Exception as e:
        print(f"[WARN] fetch_futures_ticker failed for {symbol}: {e}")
        raise


def fetch_klines_1h(symbol: str) -> tuple:
    """返回最近一根完整 1h K 线的 (成交量USDT, 1h涨跌幅%)。"""
    try:
        url = f"{FAPI_BASE}/fapi/v1/klines?symbol={symbol}&interval=1h&limit=2"
        req = urllib.request.Request(url, headers={"Accept-Encoding": "identity"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            klines = json.loads(resp.read())
        if len(klines) < 2:
            return 0.0, 0.0
        k = klines[-2]
        volume = float(k[7])  # index 7 = quote asset volume (USDT)
        open_price = float(k[1])
        close_price = float(k[4])
        price_change_pct = (close_price - open_price) / open_price * 100 if open_price else 0.0
        return volume, price_change_pct
    except Exception as e:
        print(f"[WARN] fetch_klines_1h failed for {symbol}: {e}")
        raise


def fetch_klines_1h_volume(symbol: str) -> float:
    """返回最近一根完整 1h K 线的成交量（USDT）。"""
    volume, _ = fetch_klines_1h(symbol)
    return volume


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
        url = f"{FAPI_BASE}/fapi/v1/premiumIndex?symbol={symbol}"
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
