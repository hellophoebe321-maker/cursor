import time
from config import MAX_POSITIONS, COOLDOWN_SECONDS, BLACKLIST, MIN_QUOTE_VOLUME_24H

_cooldowns = {}  # type: dict
_open_position_count = 0


def update_position_count(count: int):
    global _open_position_count
    _open_position_count = count


def can_trade(symbol: str, quote_volume_24h: float) -> tuple[bool, str]:
    if symbol in BLACKLIST:
        return False, "blacklisted"

    if quote_volume_24h < MIN_QUOTE_VOLUME_24H:
        return False, f"volume {quote_volume_24h/1e6:.0f}M < {MIN_QUOTE_VOLUME_24H/1e6:.0f}M"

    if _open_position_count >= MAX_POSITIONS:
        return False, f"max positions ({MAX_POSITIONS})"

    now = time.time()
    cooldown_until = _cooldowns.get(symbol, 0)
    if now < cooldown_until:
        remaining = int(cooldown_until - now)
        return False, f"cooldown ({remaining}s left)"

    return True, "ok"


def record_trade(symbol: str):
    _cooldowns[symbol] = time.time() + COOLDOWN_SECONDS
