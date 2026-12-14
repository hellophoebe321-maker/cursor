# ~/Desktop/Cursor/square_config.py
import os

# ── 本地状态文件 ──────────────────────────────────────
_HOME = os.path.expanduser("~")
SNAPSHOT_FILE    = os.path.join(_HOME, ".square_hype_snapshot.json")
CACHE_FILE       = os.path.join(_HOME, ".square_social_hype_cache.json")
COOLDOWN_FILE    = os.path.join(_HOME, ".square_cooldown.json")
DAILY_COUNT_FILE = os.path.join(_HOME, ".square_daily_count.json")
OI_SNAPSHOT_FILE = os.path.join(_HOME, ".square_oi_snapshot.json")

# ── Square API ────────────────────────────────────────
SQUARE_API_KEY = os.environ.get("SQUARE_API_KEY", "")
SQUARE_POST_URL = "https://www.binance.com/bapi/composite/v1/public/pgc/openApi/content/add"
SOCIAL_HYPE_LINK = os.environ.get("SOCIAL_HYPE_LINK", "https://web3.binance.com/zh-CN/markets/social-hype?chain=bsc&ref=BFA3CJY5&utm_source=pp&utm_medium=social&utm_campaign=organic_w3w_social-hype-daily")

# ── Anthropic / LLM ──────────────────────────────────
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")
LLM_MODEL = os.environ.get("LLM_MODEL", "anthropic/claude-sonnet-4.6")

# ── Social Hype ───────────────────────────────────────
SOCIAL_HYPE_URL = (
    "https://web3.binance.com/bapi/defi/v1/public/wallet-direct/buw/"
    "wallet/market/token/pulse/social/hype/rank/leaderboard"
)
SOCIAL_HYPE_CHAINS = ["56", "8453", "CT_501"]  # BSC, Base, Solana

# ── Unified Token Rank (Alpha check) ─────────────────
UNIFIED_RANK_URL = (
    "https://web3.binance.com/bapi/defi/v1/public/wallet-direct/buw/"
    "wallet/market/token/pulse/unified/rank/list"
)

# ── Futures API ──────────────────────────────────────
FAPI_BASE = "https://fapi.binance.com"
FUTURES_PRICE_CHANGE_1M = 4.0     # 1m 快照价格变动触发阈值（绝对值 %）
FUTURES_VOLUME_15M_MULT = 10.0    # 15m 成交量必须 > 日均 15m 成交量的 N 倍
FUTURES_STRONG_MULTIPLIER = 15.0  # 超强异动阈值（豁免冷却）

# ── 冷却 & 限流 ───────────────────────────────────────
COOLDOWN_HOURS = 6
DAILY_POST_LIMIT = 100
TRACK_MIN_INTERVAL_SECS = 3600  # C/D 轨同轨发帖最小间隔（秒）
TRACK_TIMESTAMP_FILE = os.path.join(_HOME, ".square_track_last_post.json")
FUTURES_POLL_INTERVAL_SECS = 30   # 30 秒（与价格播报对齐）
SNAPSHOT_BUFFER_MINUTES = 5       # 快照缓冲保留时长（分钟）
