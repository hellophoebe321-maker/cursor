"""价格监控 — 全局配置"""

POLL_INTERVAL_SEC = 30          # 轮询间隔（秒）
COOLDOWN_SEC = 3600             # 静态阈值告警冷却时间（秒）
BINANCE_BASE = "https://api.binance.com"
BINANCE_FUTURES_BASE = "https://fapi.binance.com"
ALERTS_FILE = "alerts.json"     # 静态阈值告警定义文件

# 日内反弹监控参数
REBOUND = {
    "window_minutes": 60,         # 滚动窗口时长（分钟）；缓冲保留 window_minutes+5 分钟
    "drop_threshold_pct": 15.0,   # 窗口内高低差须达到此跌幅
    "rebound_pct": 5.0,           # 从窗口低点反弹此幅度触发
    "cooldown_sec": 3600,         # 同币 1 小时内不重复推送
}

# 波动监控参数
VOLATILITY = {
    "poll_interval_sec": 30,        # 快照采集间隔（秒）
    "buffer_minutes": 15,           # 内存缓冲保留时长（分钟，需 ≥ consecutive 窗口的 2 倍）
    "windows": [
        {"minutes": 1, "threshold_pct": 3.0, "label": "极端波动"},
        # consecutive=True：要求连续两个 5min 区间同向涨/跌，threshold 对 10min 总幅度
        {"minutes": 5, "threshold_pct": 7.5, "label": "剧烈波动", "consecutive": True},
    ],
    "cooldown_sec": 600,            # 同币同窗口 10 分钟内不重复推送
}
