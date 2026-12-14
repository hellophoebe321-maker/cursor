import os
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))

# ── 运行模式 ──────────────────────────────────────────────
DRY_RUN = os.getenv("DRY_RUN", "true").lower() == "true"

# ── Binance API ───────────────────────────────────────────
API_KEY = os.getenv("BINANCE_API_KEY", "")
API_SECRET = os.getenv("BINANCE_API_SECRET", "")
BASE_URL = os.getenv("BASE_URL", "https://fapi.binance.com")
WS_URL = "wss://fstream.binance.com/ws/!miniTicker@arr"

# ── 触发条件 ──────────────────────────────────────────────
WINDOW_SECONDS = int(os.getenv("WINDOW_SECONDS", "60"))
THRESHOLD_PCT = float(os.getenv("THRESHOLD_PCT", "8.0"))
DIRECTION = os.getenv("DIRECTION", "reverse")  # "follow" = 顺势, "reverse" = 逆势

# ── 仓位管理 ──────────────────────────────────────────────
LEVERAGE = int(os.getenv("LEVERAGE", "5"))
POSITION_SIZE_USDT = float(os.getenv("POSITION_SIZE_USDT", "50"))
MAX_POSITIONS = int(os.getenv("MAX_POSITIONS", "5"))
COOLDOWN_SECONDS = int(os.getenv("COOLDOWN_SECONDS", "300"))

# ── 止盈止损 ──────────────────────────────────────────────
TP_PCT = float(os.getenv("TP_PCT", "3.0"))
SL_PCT = float(os.getenv("SL_PCT", "5.0"))

# ── 过滤 ─────────────────────────────────────────────────
MIN_QUOTE_VOLUME_24H = float(os.getenv("MIN_QUOTE_VOLUME_24H", "1500000"))
BLACKLIST = [s.strip() for s in os.getenv("BLACKLIST", "BTCDOMUSDT,DEFIUSDT").split(",") if s.strip()]

# ── Telegram ──────────────────────────────────────────────
TG_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
TG_CHAT_ID = os.getenv("TG_CHAT_SNIPER", "")

# ── WebSocket ─────────────────────────────────────────────
RECONNECT_DELAY_SEC = 5

# ── Arena 竞技场 ───────────────────────────────────────────
SUMMARY_INTERVAL_SEC = int(os.getenv("SUMMARY_INTERVAL_SEC", "3600"))  # 汇总推送间隔（秒）
