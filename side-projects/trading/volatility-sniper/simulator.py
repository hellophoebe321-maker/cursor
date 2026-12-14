"""虚拟持仓引擎 — 开仓、TP/SL 检查、统计、持久化"""

import json
import os
import time
from dataclasses import dataclass, asdict
from typing import Callable, Optional

from strategies import STRATEGIES

TRADES_LOG = os.path.join(os.path.dirname(__file__), "trades.jsonl")


@dataclass
class VirtualTrade:
    strategy_id: str       # "F1", "R2" 等
    symbol: str
    side: str              # "BUY" / "SELL"
    entry_price: float
    entry_time: float      # unix timestamp
    tp_price: float
    sl_price: float
    size_usdt: float
    status: str            # "open" / "tp" / "sl"
    exit_price: float = 0.0
    exit_time: float = 0.0
    pnl_pct: float = 0.0


class Simulator:
    def __init__(self, size_usdt: float = 50.0):
        self.size_usdt = size_usdt
        # strategy_id -> list of VirtualTrade
        self._open: dict[str, list[VirtualTrade]] = {s["id"]: [] for s in STRATEGIES}
        # strategy_id -> list of closed VirtualTrade
        self._closed: dict[str, list[VirtualTrade]] = {s["id"]: [] for s in STRATEGIES}
        self._strategy_map = {s["id"]: s for s in STRATEGIES}
        self._load_log()

    # ── 开仓 ──────────────────────────────────────────────────────────────

    def open_trades(self, symbol: str, price: float, change_pct: float) -> list[VirtualTrade]:
        """触发时，对 6 个策略各创建一笔虚拟交易。返回所有新开仓的交易列表。"""
        trades = []
        for s in STRATEGIES:
            # 判断方向
            if s["direction"] == "follow":
                side = "BUY" if change_pct > 0 else "SELL"
            else:
                side = "SELL" if change_pct > 0 else "BUY"

            # 计算 TP / SL 价格
            if side == "BUY":
                tp_price = price * (1 + s["tp_pct"] / 100)
                sl_price = price * (1 - s["sl_pct"] / 100)
            else:
                tp_price = price * (1 - s["tp_pct"] / 100)
                sl_price = price * (1 + s["sl_pct"] / 100)

            trade = VirtualTrade(
                strategy_id=s["id"],
                symbol=symbol,
                side=side,
                entry_price=price,
                entry_time=time.time(),
                tp_price=tp_price,
                sl_price=sl_price,
                size_usdt=self.size_usdt,
                status="open",
            )
            self._open[s["id"]].append(trade)
            trades.append(trade)

        return trades

    # ── Tick 检查 ─────────────────────────────────────────────────────────

    def tick(self, symbol: str, price: float) -> list[VirtualTrade]:
        """每次收到价格更新时调用。返回本次平仓的交易列表。"""
        closed = []
        for sid, trades in self._open.items():
            still_open = []
            for t in trades:
                if t.symbol != symbol:
                    still_open.append(t)
                    continue

                hit_tp = hit_sl = False
                if t.side == "BUY":
                    hit_tp = price >= t.tp_price
                    hit_sl = price <= t.sl_price
                else:
                    hit_tp = price <= t.tp_price
                    hit_sl = price >= t.sl_price

                if hit_tp or hit_sl:
                    t.status = "tp" if hit_tp else "sl"
                    t.exit_price = price
                    t.exit_time = time.time()
                    if t.side == "BUY":
                        t.pnl_pct = (price - t.entry_price) / t.entry_price * 100
                    else:
                        t.pnl_pct = (t.entry_price - price) / t.entry_price * 100
                    self._closed[sid].append(t)
                    self._append_log(t)
                    closed.append(t)
                else:
                    still_open.append(t)

            self._open[sid] = still_open

        return closed

    # ── 统计 ──────────────────────────────────────────────────────────────

    def get_stats(self) -> dict:
        """返回每个策略的统计：交易次数、胜率、累计盈亏、平均持仓时长"""
        stats = {}
        for s in STRATEGIES:
            sid = s["id"]
            closed = self._closed[sid]
            total = len(closed)
            wins = sum(1 for t in closed if t.status == "tp")
            total_pnl = sum(t.pnl_pct for t in closed)
            avg_hold = (
                sum(t.exit_time - t.entry_time for t in closed) / total
                if total > 0 else 0
            )
            open_count = len(self._open[sid])
            stats[sid] = {
                "label": s["label"],
                "total": total,
                "wins": wins,
                "losses": total - wins,
                "win_rate": wins / total if total > 0 else 0.0,
                "total_pnl_pct": total_pnl,
                "avg_hold_sec": avg_hold,
                "open_count": open_count,
            }
        return stats

    # ── 持久化 ────────────────────────────────────────────────────────────

    def _append_log(self, trade: VirtualTrade):
        with open(TRADES_LOG, "a", encoding="utf-8") as f:
            f.write(json.dumps(asdict(trade), ensure_ascii=False) + "\n")

    def _load_log(self):
        if not os.path.exists(TRADES_LOG):
            return
        with open(TRADES_LOG, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    d = json.loads(line)
                    t = VirtualTrade(**d)
                    sid = t.strategy_id
                    if sid not in self._closed:
                        continue
                    if t.status == "open":
                        self._open[sid].append(t)
                    else:
                        self._closed[sid].append(t)
                except Exception:
                    pass
        total_closed = sum(len(v) for v in self._closed.values())
        total_open = sum(len(v) for v in self._open.values())
        if total_closed + total_open > 0:
            print(f"[simulator] 恢复 {total_closed} 笔已平仓、{total_open} 笔持仓")
