# scanner.py
import json
import os
import time
from datetime import datetime, timezone, timedelta
import api
from signals import check_scan_filter
from config import PARAMS

WATCHLIST_FILE = os.path.join(os.path.dirname(__file__), "watchlist.json")


def compute_oi_growth(oi_history: list) -> float:
    """计算 OI 增长率（最新 vs 最早，%）"""
    if len(oi_history) < 2:
        return 0.0
    old = float(oi_history[0]["sumOpenInterest"])
    new = float(oi_history[-1]["sumOpenInterest"])
    if old == 0:
        return 0.0
    return (new - old) / old * 100


def load_watchlist(path=WATCHLIST_FILE) -> list:
    if not os.path.exists(path):
        return []
    with open(path, "r") as f:
        return json.load(f)


def save_watchlist(watchlist: list, path=WATCHLIST_FILE):
    with open(path, "w") as f:
        json.dump(watchlist, f, ensure_ascii=False, indent=2)


def prune_watchlist(watchlist: list) -> list:
    """移除超过 TTL 的候选币"""
    ttl_hours = PARAMS["runtime"]["watchlist_ttl_hours"]
    cutoff = datetime.now(timezone.utc) - timedelta(hours=ttl_hours)
    return [
        w for w in watchlist
        if datetime.fromisoformat(w["added_ts"]) > cutoff
    ]


def run_scan() -> list:
    """全市场扫描，返回新增进观察列表的币"""
    print(f"[scanner] 开始全市场扫描 {datetime.now().strftime('%H:%M:%S')}")
    tickers = api.get_all_tickers()
    watchlist = prune_watchlist(load_watchlist())
    existing_symbols = {w["symbol"] for w in watchlist}
    new_entries = []

    # 按成交量降序，只扫描前200个（节省API调用）
    tickers_sorted = sorted(tickers, key=lambda x: float(x["quoteVolume"]), reverse=True)
    candidates = [t for t in tickers_sorted if t["symbol"] not in existing_symbols][:200]

    for ticker in candidates:
        symbol = ticker["symbol"]
        try:
            oi_hist = api.get_oi_history(symbol, period="1h", limit=2)
            oi_growth_1h = compute_oi_growth(oi_hist)

            if check_scan_filter(ticker, oi_growth_1h, PARAMS):
                entry = {
                    "symbol": symbol,
                    "added_ts": datetime.now(timezone.utc).isoformat(),
                    "price_at_add": float(ticker["lastPrice"]),
                    "oi_growth_1h": oi_growth_1h,
                    "price_change_24h": float(ticker["priceChangePercent"]),
                }
                watchlist.append(entry)
                new_entries.append(entry)
                print(f"  [+] {symbol} 入池 | OI+{oi_growth_1h:.1f}% | 价格+{ticker['priceChangePercent']}%")
            time.sleep(0.1)  # 避免触发频率限制
        except Exception as e:
            print(f"  [!] {symbol} 扫描出错: {e}")
            continue

    # 限制观察列表大小
    max_size = PARAMS["runtime"]["watchlist_max_size"]
    watchlist = watchlist[-max_size:]
    save_watchlist(watchlist)
    print(f"[scanner] 完成，观察列表 {len(watchlist)} 个，新增 {len(new_entries)} 个")
    return new_entries
