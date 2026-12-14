# server.py
import json
import time
import threading
from flask import Flask, Response, jsonify, request
import api

app = Flask(__name__, static_folder=".", static_url_path="")

# ── Symbol cache ──────────────────────────────────────────────
_symbols = []          # list of USDT perp symbol strings
_symbols_lock = threading.Lock()

def _load_symbols():
    global _symbols
    try:
        syms = api.get_symbols()
        with _symbols_lock:
            _symbols = syms
    except Exception as e:
        print(f"[warn] failed to load symbols: {e}")

# Load at startup (non-blocking)
threading.Thread(target=_load_symbols, daemon=True).start()


@app.route("/api/symbols")
def symbols():
    q = request.args.get("q", "").upper()
    with _symbols_lock:
        result = [s for s in _symbols if s.startswith(q)] if q else list(_symbols)
    return jsonify(result)


PERIOD_LIMIT_MAP = {"5m": 60, "15m": 60, "1h": 48, "4h": 30}

@app.route("/api/history/<symbol>")
def history(symbol):
    period = request.args.get("period", "5m")
    limit = PERIOD_LIMIT_MAP.get(period, 60)
    try:
        oi = api.get_oi_history(symbol, period=period, limit=limit)
        ls = api.get_ls_history(symbol, period=period, limit=24)
    except Exception as e:
        return jsonify({"error": str(e)}), 502
    return jsonify({"oi_hist": oi, **ls})


def _sse_generator(symbol):
    """Poll loop: yields SSE events. Runs inside a streaming response."""
    # Per-symbol cache for slow-updating fields
    cache = {
        "ls_top_position": {"ratio": None, "long_pct": None, "short_pct": None},
        "ls_top_account":  {"ratio": None, "long_pct": None, "short_pct": None},
        "ls_global":       {"ratio": None, "long_pct": None, "short_pct": None},
        "taker_buy_ratio": None,
        "chg_pct": None,   # 24h price change percent — refreshed every 30s
    }
    last_ls = 0.0
    last_taker = 0.0

    # Validate symbol exists
    with _symbols_lock:
        known = symbol in _symbols
    if not known and _symbols:   # only reject when list is populated
        yield f"data: {json.dumps({'error': 'symbol_not_found'})}\n\n"
        return

    while True:
        now = time.time()
        stale = False

        # --- 3s: OI + price/funding/basis ---
        try:
            snap = api.get_realtime_snapshot(symbol)
        except Exception:
            stale = True
            snap = {}

        # --- 30s: L/S ratios + 24h change ---
        if now - last_ls >= 30:
            try:
                cache["ls_top_position"] = api.get_ls_top_position(symbol)
                cache["ls_top_account"]  = api.get_ls_top_account(symbol)
                cache["ls_global"]       = api.get_ls_global(symbol)
                cache["chg_pct"]         = api.get_ticker_24h(symbol)
                last_ls = now
            except Exception:
                pass

        # --- 60s: taker volume ---
        if now - last_taker >= 60:
            try:
                cache["taker_buy_ratio"] = api.get_taker_buy_ratio(symbol)
                last_taker = now
            except Exception:
                pass

        payload = {**snap, **cache, "stale": stale}
        yield f"data: {json.dumps(payload)}\n\n"
        time.sleep(3)


@app.route("/stream/<symbol>")
def stream(symbol):
    return Response(
        _sse_generator(symbol.upper()),
        content_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@app.route("/")
def index():
    return app.send_static_file("dashboard.html")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5050, debug=False, threaded=True)
