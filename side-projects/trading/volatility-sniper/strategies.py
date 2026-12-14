"""6 个策略定义 — 顺势组 + 逆势组"""

STRATEGIES = [
    # 顺势组：动量延续，让利润跑
    {"id": "F1", "direction": "follow",  "tp_pct": 3.0, "sl_pct": 2.0, "label": "顺势-保守"},
    {"id": "F2", "direction": "follow",  "tp_pct": 5.0, "sl_pct": 2.0, "label": "顺势-均衡"},
    {"id": "F3", "direction": "follow",  "tp_pct": 8.0, "sl_pct": 3.0, "label": "顺势-激进"},
    # 逆势组：均值回归，吃反弹
    {"id": "R1", "direction": "reverse", "tp_pct": 2.0, "sl_pct": 3.0, "label": "逆势-保守"},
    {"id": "R2", "direction": "reverse", "tp_pct": 3.0, "sl_pct": 5.0, "label": "逆势-均衡"},
    {"id": "R3", "direction": "reverse", "tp_pct": 5.0, "sl_pct": 8.0, "label": "逆势-激进"},
]
