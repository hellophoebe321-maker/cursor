# config.py
# 所有可调参数集中在此，修改参数只需改这个文件

PARAMS = {
    # 扫描过滤条件
    "scan": {
        "volume_24h_min_usdt": 5_000_000,
        "volume_24h_max_usdt": 500_000_000,
        "price_change_24h_min_pct": 5.0,
        "price_change_24h_max_pct": 50.0,
        "oi_growth_1h_pct": 3.0,
    },
    # 做多入场信号（L2）
    "long_entry": {
        "oi_growth_2h_pct": 6.0,
        "oi_ahead_ratio": 1.2,
        "funding_rate_max": 0.0003,
        "volume_vs_avg_ratio": 1.3,
    },
    # 做空入场信号（L3/L4）
    "short_entry": {
        "funding_extreme_negative": -0.0005,
        "funding_recovery_delta": 0.00005,
        "oi_big_change_pct": 5.0,  # OI 出现大幅变化（增或减）的阈值（%），配合资金费率回升使用
        "price_rise_from_launch_pct": 80.0,  # 价格从底部启动点涨幅需超过（%），确认已充分拉盘
    },
    # 仓位止损止盈（仅用于播报提示，不自动交易）
    "exit": {
        "long_stop_loss_pct": 8.0,
        "long_tp1_pct": 20.0,
        "long_tp2_pct": 35.0,
        "short_stop_loss_pct": 8.0,
        "short_tp1_pct": 15.0,
        "short_tp2_pct": 30.0,
    },
    # 运行配置
    "runtime": {
        "scan_interval_minutes": 15,
        "monitor_interval_minutes": 5,
        "watchlist_max_size": 30,
        "watchlist_ttl_hours": 48,
    }
}
