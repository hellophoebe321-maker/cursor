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


@app.route("/")
def index():
    return app.send_static_file("dashboard.html")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5050, debug=False, threaded=True)
