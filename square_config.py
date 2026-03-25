# ~/Desktop/Cursor/square_config.py
import os

# ── Square API ────────────────────────────────────────
SQUARE_API_KEY = os.environ.get("SQUARE_API_KEY", "")
SQUARE_POST_URL = "https://www.binance.com/bapi/composite/v1/public/pgc/openApi/content/add"
SOCIAL_HYPE_LINK = os.environ.get("SOCIAL_HYPE_LINK", "https://web3.binance.com")  # 待产品确认

# ── Anthropic / LLM ──────────────────────────────────
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")
LLM_MODEL = "claude-sonnet-4-6"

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
FUTURES_VOLUME_MULTIPLIER = 3.0   # 1h 成交量倍数阈值（超过触发 C 轨）
FUTURES_STRONG_MULTIPLIER = 5.0   # 超强异动阈值（豁免冷却）
FUTURES_PRICE_CHANGE_MIN = 5.0    # 24h 价格变动最低绝对值 %

# ── 冷却 & 限流 ───────────────────────────────────────
COOLDOWN_HOURS = 4
DAILY_POST_LIMIT = 10
FUTURES_POLL_INTERVAL_SECS = 1800  # 30 分钟

# ── 本地状态文件 ──────────────────────────────────────
import os as _os
_HOME = _os.path.expanduser("~")
SNAPSHOT_FILE = _os.path.join(_HOME, ".square_hype_snapshot.json")
CACHE_FILE     = _os.path.join(_HOME, ".square_social_hype_cache.json")
COOLDOWN_FILE  = _os.path.join(_HOME, ".square_cooldown.json")
DAILY_COUNT_FILE = _os.path.join(_HOME, ".square_daily_count.json")
OI_SNAPSHOT_FILE = _os.path.join(_HOME, ".square_oi_snapshot.json")
