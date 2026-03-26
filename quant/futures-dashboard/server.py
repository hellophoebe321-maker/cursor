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


@app.route("/")
def index():
    return app.send_static_file("dashboard.html")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5050, debug=False, threaded=True)
