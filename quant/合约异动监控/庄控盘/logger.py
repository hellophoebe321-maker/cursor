import json
import os
from datetime import datetime, timezone

LOG_FILE = os.path.join(os.path.dirname(__file__), "signal_log.jsonl")


def log_signal(symbol: str, level: str, price: float,
               funding_rate: float, oi_usdt: float,
               params_snapshot: dict, extra: dict = None):
    """记录每次信号播报，用于后续复盘"""
    entry = {
        "ts": datetime.now(timezone.utc).isoformat(),
        "symbol": symbol,
        "level": level,
        "price": price,
        "funding_rate": funding_rate,
        "oi_usdt": oi_usdt,
        "params": params_snapshot,
        "extra": extra or {},
        # 以下字段后续手动/自动回填
        "outcome_24h_pct": None,
        "outcome_72h_pct": None,
        "hit_tp1": None,
        "hit_tp2": None,
        "hit_sl": None,
    }
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")


def read_recent_signals(n=20):
    """读取最近 n 条信号"""
    if not os.path.exists(LOG_FILE):
        return []
    with open(LOG_FILE, "r", encoding="utf-8") as f:
        lines = f.readlines()
    return [json.loads(l) for l in lines[-n:]]
