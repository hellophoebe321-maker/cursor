"""MarkiRead — a read-only Markdown viewer for local notes."""

import os
import sys

from flask import Flask, jsonify, request, send_from_directory
from markdown import markdown
from pygments.formatters import HtmlFormatter
import bleach

app = Flask(__name__, static_folder="static", template_folder="templates")
BASE_DIR: str = ""
FONTS_DIR: str = ""  # .design-dna/fonts/ path
ALLOWED_ROOTS: list[str] = []  # BASE_DIR + resolved symlink targets

# Dot-directories that should appear in the file tree despite starting with "."
VISIBLE_DOTDIRS: set[str] = {".superpowers"}

ALLOWED_TAGS = list(bleach.ALLOWED_TAGS) + [
    "h1", "h2", "h3", "h4", "h5", "h6",
    "p", "pre", "code", "span", "div",
    "table", "thead", "tbody", "tr", "th", "td",
    "img", "hr", "br", "del", "input",
    "ul", "ol", "li", "dl", "dt", "dd",
    "blockquote", "details", "summary", "sup", "sub",
]
ALLOWED_ATTRS = dict(bleach.ALLOWED_ATTRIBUTES)
ALLOWED_ATTRS.update({
    "code": ["class"],
    "span": ["class"],
    "div": ["class"],
    "img": ["src", "alt", "title"],
    "th": ["align"],
    "td": ["align"],
    "input": ["type", "checked", "disabled"],
    "a": ["href", "title"],
})

MD_EXTENSIONS = [
    "fenced_code",
    "codehilite",
    "tables",
    "toc",
    "sane_lists",
    "nl2br",
    "smarty",
]
MD_EXT_CONFIGS = {
    "codehilite": {"css_class": "highlight", "linenums": False, "guess_lang": False},
    "toc": {"permalink": False},
}


def safe_path(rel: str) -> str | None:
    """Resolve a relative path and verify it stays inside allowed roots."""
    joined = os.path.join(BASE_DIR, rel)
    resolved = os.path.realpath(joined)
    for root in ALLOWED_ROOTS:
        if resolved == root or resolved.startswith(root + os.sep):
            return resolved
    return None


def discover_allowed_roots(base: str) -> list[str]:
    """Find BASE_DIR + all symlink targets reachable from it."""
    roots = [os.path.realpath(base)]
    for dirpath, dirnames, filenames in os.walk(base, followlinks=False):
        for name in dirnames:
            full = os.path.join(dirpath, name)
            if os.path.islink(full):
                target = os.path.realpath(full)
                if target not in roots:
                    roots.append(target)
    return roots


def build_tree(directory: str, prefix: str = "") -> list[dict]:
    """Recursively build a file tree of .md files."""
    entries = []
    try:
        items = sorted(os.listdir(directory), key=lambda x: (not os.path.isdir(os.path.join(directory, x)), x.lower()))
    except PermissionError:
        return entries

    for name in items:
        if name.startswith(".") and name not in VISIBLE_DOTDIRS:
            continue
        full = os.path.join(directory, name)
        rel = os.path.join(prefix, name) if prefix else name

        if os.path.isdir(full):
            children = build_tree(full, rel)
            if children:  # only include dirs that contain .md files
                entries.append({"name": name, "path": rel, "type": "dir", "children": children})
        elif name.lower().endswith(".md"):
            entries.append({"name": name, "path": rel, "type": "file"})

    return entries


@app.route("/")
def index():
    return send_from_directory("templates", "index.html")


@app.route("/api/tree")
def api_tree():
    return jsonify(build_tree(BASE_DIR))


@app.route("/api/read")
def api_read():
    rel = request.args.get("path", "")
    resolved = safe_path(rel)
    if resolved is None or not os.path.isfile(resolved):
        return jsonify({"error": "File not found"}), 404

    with open(resolved, encoding="utf-8", errors="replace") as f:
        raw = f.read()

    html = markdown(raw, extensions=MD_EXTENSIONS, extension_configs=MD_EXT_CONFIGS)
    clean = bleach.clean(html, tags=ALLOWED_TAGS, attributes=ALLOWED_ATTRS, strip=False)
    return jsonify({"html": clean, "raw_length": len(raw)})


@app.route("/api/search")
def api_search():
    q = request.args.get("q", "").strip()
    if not q or len(q) < 2:
        return jsonify([])

    results = []
    q_lower = q.lower()

    for root, _, files in os.walk(BASE_DIR):
        for fname in files:
            if not fname.lower().endswith(".md"):
                continue
            full = os.path.join(root, fname)
            rel = os.path.relpath(full, BASE_DIR)
            try:
                with open(full, encoding="utf-8", errors="replace") as f:
                    content = f.read()
            except (PermissionError, OSError):
                continue

            idx = content.lower().find(q_lower)
            if idx == -1:
                continue

            start = max(0, idx - 40)
            end = min(len(content), idx + len(q) + 40)
            snippet = content[start:end].replace("\n", " ")
            if start > 0:
                snippet = "..." + snippet
            if end < len(content):
                snippet = snippet + "..."

            results.append({"path": rel, "name": fname, "snippet": snippet})
            if len(results) >= 50:
                return jsonify(results)

    return jsonify(results)


@app.route("/api/image")
def api_image():
    """Serve images referenced in markdown files via relative paths."""
    rel = request.args.get("path", "")
    resolved = safe_path(rel)
    if resolved is None or not os.path.isfile(resolved):
        return jsonify({"error": "Not found"}), 404
    directory = os.path.dirname(resolved)
    filename = os.path.basename(resolved)
    return send_from_directory(directory, filename)


@app.route("/api/fonts")
def api_fonts():
    """Return font index from .design-dna/fonts/index.json."""
    index_path = os.path.join(FONTS_DIR, "index.json") if FONTS_DIR else ""
    if not FONTS_DIR or not os.path.isfile(index_path):
        return jsonify({"fonts": []})
    with open(index_path, encoding="utf-8") as f:
        import json
        data = json.load(f)
    # Read each font meta to get family info
    fonts = [{"id": "system", "name": "System Default", "family": ""}]
    for entry in data.get("fonts", []):
        meta_path = os.path.join(FONTS_DIR, entry["file"])
        if os.path.isfile(meta_path):
            with open(meta_path, encoding="utf-8") as mf:
                meta = json.load(mf)
            fonts.append({
                "id": meta["id"],
                "name": entry["name"],
                "family": meta.get("family", ""),
                "files": meta.get("files", []),
            })
    return jsonify({"fonts": fonts})


@app.route("/api/font-file/<path:filename>")
def api_font_file(filename):
    """Serve .ttf font files from .design-dna/fonts/ttf/."""
    if not FONTS_DIR:
        return jsonify({"error": "No fonts directory"}), 404
    ttf_dir = os.path.join(FONTS_DIR, "ttf")
    full = os.path.realpath(os.path.join(ttf_dir, filename))
    if not full.startswith(os.path.realpath(ttf_dir) + os.sep):
        return jsonify({"error": "Not found"}), 404
    if not os.path.isfile(full):
        return jsonify({"error": "Not found"}), 404
    return send_from_directory(ttf_dir, filename)


@app.route("/api/pygments.css")
def pygments_css():
    dark = HtmlFormatter(style="monokai")
    light = HtmlFormatter(style="default")
    css = dark.get_style_defs('[data-theme="binance"] .highlight')
    css += "\n" + light.get_style_defs('[data-theme="botanical"] .highlight')
    css += "\n" + light.get_style_defs('[data-theme="sage"] .highlight')
    return css, 200, {"Content-Type": "text/css"}


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python main.py <notes-directory>")
        print("Example: python main.py ~/notes")
        sys.exit(1)

    target = os.path.expanduser(sys.argv[1])
    if not os.path.isdir(target):
        print(f"Error: '{target}' is not a directory")
        sys.exit(1)

    BASE_DIR = os.path.realpath(target)
    ALLOWED_ROOTS.extend(discover_allowed_roots(target))

    # Discover .design-dna/fonts/ directory
    fonts_candidate = os.path.join(BASE_DIR, ".design-dna", "fonts")
    if os.path.isdir(fonts_candidate):
        FONTS_DIR = fonts_candidate
        print(f"Fonts directory found: {FONTS_DIR}")

    print(f"MarkiRead — serving '{BASE_DIR}'")
    print(f"Open http://127.0.0.1:5001")
    app.run(host="127.0.0.1", port=5001, debug=False)
