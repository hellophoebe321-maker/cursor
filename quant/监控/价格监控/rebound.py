"""日内反弹监控 — 60 分钟滚动窗口版

触发条件（全部满足）：
  ① 窗口内跌幅 (window_high - window_low) / window_high × 100 ≥ drop_threshold_pct
  ② 当前价从窗口低点反弹 (current - window_low) / window_low × 100 ≥ rebound_pct
  ③ current < window_high（未超越窗口最高价）
  ④ 边沿触发：sym 在 _was_below 中（上轮 rebound_pct < 阈值），本轮首次穿越

设计文档：SPEC-rebound.md
"""

import io
import time
from collections import deque
from datetime import datetime

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.dates as mdates

import api
import notifier
from config import REBOUND

_WIN_MIN      = REBOUND["window_minutes"]
_CHART_MIN    = REBOUND.get("chart_minutes", 120)
_BUFFER_SEC   = (_WIN_MIN + 5) * 60        # 多保留 5 分钟防边界缺数据
_DROP_THR     = REBOUND["drop_threshold_pct"]
_REBOUND_PCT  = REBOUND["rebound_pct"]
_COOLDOWN_SEC = REBOUND["cooldown_sec"]

# { symbol: deque([(timestamp, price), ...]) }
_snapshots: dict[str, deque] = {}

# 等待"首次穿越反弹阈值"的币（drop 条件已满足，rebound 尚未到）
_was_below: set[str] = set()

# { symbol: last_triggered_timestamp }
_cooldown_map: dict[str, float] = {}


def _in_cooldown(sym: str) -> bool:
    return (time.time() - _cooldown_map.get(sym, 0)) < _COOLDOWN_SEC


def _set_cooldown(sym: str):
    _cooldown_map[sym] = time.time()


def _get_window_stats(sym: str) -> tuple[float, float, float] | None:
    """返回 (window_high, window_low, low_ts)；缓冲不足时返回 None。

    缓冲充足判定：最早快照必须早于 window_minutes 分钟前，
    确保启动后前 window_minutes 分钟内不触发。
    """
    buf = _snapshots.get(sym)
    if not buf:
        return None
    cutoff = time.time() - _WIN_MIN * 60
    window = [(ts, price) for ts, price in buf if ts >= cutoff]
    if not window:
        return None
    # 最早快照须早于 cutoff，否则缓冲历史深度不足
    if buf[0][0] > cutoff:
        return None
    window_high = max(p for _, p in window)
    window_low  = min(p for _, p in window)
    low_ts      = next(ts for ts, p in window if p == window_low)
    return window_high, window_low, low_ts


def _make_chart(sym: str, window_high: float, window_low: float, low_ts: float) -> bytes:
    """用 Binance K 线 API 拉 2h 历史数据画图，返回 PNG bytes"""
    klines = api.get_klines(sym, interval="1m", limit=_CHART_MIN)
    if not klines:
        return b""

    now = time.time()
    window_cutoff = now - _WIN_MIN * 60

    times  = [datetime.fromtimestamp(ts) for ts, _ in klines]
    prices = [p for _, p in klines]

    fig, ax = plt.subplots(figsize=(8, 4))
    fig.patch.set_facecolor("#181A20")
    ax.set_facecolor("#1E2026")

    ax.plot(times, prices, color="#C8CAD0", linewidth=1.2, zorder=3)

    # 60min 检测窗口背景
    win_start = datetime.fromtimestamp(window_cutoff)
    if win_start < times[-1]:
        ax.axvspan(win_start, times[-1], alpha=0.10, color="#F0B90B", zorder=1)

    # 低点标记（绿）
    low_dt = datetime.fromtimestamp(low_ts)
    ax.scatter([low_dt], [window_low], color="#0ECB81", s=55, zorder=5)
    ax.annotate(
        f" {window_low:.4g}",
        xy=(low_dt, window_low),
        xytext=(5, -13), textcoords="offset points",
        color="#0ECB81", fontsize=8,
    )

    # 高点标记（红，60min 窗口内）
    win_klines = [(ts, p) for ts, p in klines if ts >= window_cutoff]
    if win_klines:
        high_ts_val, high_p = max(win_klines, key=lambda x: x[1])
        ax.scatter([datetime.fromtimestamp(high_ts_val)], [high_p], color="#F6465D", s=55, zorder=5)
        ax.annotate(
            f" {high_p:.4g}",
            xy=(datetime.fromtimestamp(high_ts_val), high_p),
            xytext=(5, 5), textcoords="offset points",
            color="#F6465D", fontsize=8,
        )

    # 当前价虚线（黄）
    ax.axhline(y=prices[-1], color="#F0B90B", linewidth=0.8, linestyle="--", zorder=4)

    ax.xaxis.set_major_formatter(mdates.DateFormatter("%H:%M"))
    ax.xaxis.set_major_locator(mdates.MinuteLocator(byminute=[0, 30]))
    ax.tick_params(colors="#848E9C", labelsize=8)
    for spine in ax.spines.values():
        spine.set_edgecolor("#2B2F36")
    ax.set_title(f"{sym}  2h", color="#EAECEF", fontsize=10, pad=6)
    ax.set_ylabel("Price", color="#848E9C", fontsize=8)

    plt.tight_layout(pad=0.6)
    buf = io.BytesIO()
    plt.savefig(buf, format="png", dpi=120, facecolor=fig.get_facecolor())
    plt.close(fig)
    buf.seek(0)
    return buf.read()


def run_once():
    """采集快照 + 检测反弹，供主循环调用"""
    now = time.time()
    prices = api.get_all_futures_prices()
    if not prices:
        print(f"[{datetime.now():%H:%M:%S}] [rebound] 未获取到价格数据，跳过")
        return

    triggered_count = 0

    for sym, price in prices.items():
        # 1. 更新缓冲区
        if sym not in _snapshots:
            _snapshots[sym] = deque()
        buf = _snapshots[sym]
        buf.append((now, price))
        while buf and (now - buf[0][0]) > _BUFFER_SEC:
            buf.popleft()

        # 2. 缓冲不足，跳过
        stats = _get_window_stats(sym)
        if stats is None:
            continue
        window_high, window_low, low_ts = stats
        if window_low == 0:
            continue

        # 3. 计算指标
        drop_pct    = (window_high - window_low) / window_high * 100
        rebound_pct = (price - window_low) / window_low * 100

        # 4. 状态机
        if _in_cooldown(sym):
            pass  # 冷却中：跳过，不更新 _was_below

        elif drop_pct >= _DROP_THR and price < window_high and rebound_pct < _REBOUND_PCT:
            _was_below.add(sym)

        elif drop_pct >= _DROP_THR and price < window_high and rebound_pct >= _REBOUND_PCT and sym in _was_below:
            # 边沿触发
            w = _WIN_MIN
            minutes_since_low = (now - low_ts) / 60
            caption = (
                f"🟢 <b>日内反弹</b>\n"
                f"币种：{sym}\n"
                f"当前价：{price:.6g}\n"
                f"{w}min 低点：{window_low:.6g}（已反弹 <b>{rebound_pct:+.2f}%</b>）\n"
                f"低点出现于：<b>{minutes_since_low:.0f} 分钟前</b>\n"
                f"{w}min 跌幅：<b>-{drop_pct:.2f}%</b>（高点 {window_high:.6g}）"
            )
            print(f"[{datetime.now():%H:%M:%S}] 日内反弹 {sym}  "
                  f"跌{drop_pct:.1f}% 反弹{rebound_pct:.1f}%  低点{minutes_since_low:.0f}min前")
            chart_png = _make_chart(sym, window_high, window_low, low_ts)
            if chart_png:
                notifier.send_photo(chart_png, caption)
            else:
                notifier.send(caption)
            _was_below.discard(sym)
            _set_cooldown(sym)
            triggered_count += 1

        else:
            # drop 条件不满足，或价格超越窗口高点：清除监听
            _was_below.discard(sym)

    print(
        f"[{datetime.now():%H:%M:%S}] [rebound] 扫描 {len(prices)} 个合约"
        f"  监听 {len(_was_below)} 币  触发 {triggered_count} 条告警"
    )
