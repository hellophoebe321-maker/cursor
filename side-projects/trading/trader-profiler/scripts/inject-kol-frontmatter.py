#!/usr/bin/env python3
"""
从 KOL 画像的散文字段自动提取 7 维度值，注入 YAML frontmatter。
幂等：已有 frontmatter 的文件会跳过。

用法: python3 scripts/inject-kol-frontmatter.py
"""

import re
from pathlib import Path

PROFILES_DIR = Path(__file__).resolve().parent.parent / "profiles"

# --- 市场标的映射 ---
MARKET_MAP = {
    "btc": "btc",
    "bitcoin": "btc",
    "eth": "altcoin-cex",
    "ethereum": "altcoin-cex",
    "sol": "altcoin-cex",
    "solana": "altcoin-cex",
    "doge": "altcoin-cex",
    "xrp": "altcoin-cex",
    "xmr": "altcoin-cex",
    "tao": "altcoin-cex",
    "rndr": "altcoin-cex",
    "pengu": "altcoin-cex",
    "zec": "altcoin-cex",
    "fartcoin": "altcoin-cex",
    "sui": "altcoin-cex",
    "avax": "altcoin-cex",
    "ada": "altcoin-cex",
    "link": "altcoin-cex",
    "dot": "altcoin-cex",
    "matic": "altcoin-cex",
    "arb": "altcoin-cex",
    "apt": "altcoin-cex",
    "pepe": "altcoin-cex",
    "wif": "altcoin-cex",
    "bonk": "altcoin-cex",
    "bnb": "altcoin-cex",
    "near": "altcoin-cex",
    "op": "altcoin-cex",
    "ftm": "altcoin-cex",
    "kas": "altcoin-cex",
    "alts": "altcoin-cex",
    "altcoins": "altcoin-cex",
    "spx": "us-stock",
    "spy": "us-stock",
    "nasdaq": "us-stock",
    "qqq": "us-stock",
    "nq": "us-stock",
    "es": "us-stock",
    "ndx": "us-stock",
    "gold": "commodities",
    "silver": "commodities",
    "oil": "commodities",
    "crude": "commodities",
    "xau": "commodities",
    "xag": "commodities",
    "dxy": "us-stock",  # treat as macro/us
}

TIMEFRAME_MAP = {
    "日内": "intraday",
    "波段(天级)": "swing",
    "波段（天级）": "swing",
    "中长线(周级+)": "position",
    "中长线（周级+）": "position",
}

RISK_MAP = {
    "稳健": "moderate",
    "激进": "aggressive",
    "保守": "conservative",
    "undefined": "na",
}


def extract_table_field(text: str, field_name: str) -> str:
    """从 markdown 表格中提取字段值。"""
    pattern = rf"\|\s*{re.escape(field_name)}\s*\|\s*(.*?)\s*\|"
    m = re.search(pattern, text)
    return m.group(1).strip() if m else ""


def extract_h1_handle(text: str) -> str:
    """从 H1 标题提取 @Handle。"""
    m = re.match(r"#\s+@(\S+)", text)
    return m.group(1) if m else ""


def extract_ic(text: str) -> float:
    """提取 IC 值。"""
    m = re.search(r"\*\*量化 IC（30d）\*\*:\s*([-+]?\d+\.?\d*)", text)
    return float(m.group(1)) if m else 0.0


def extract_learn_text(text: str) -> str:
    """提取跟单/学习价值文本。"""
    m = re.search(r"\*\*跟单/学习价值\*\*:\s*(.+)", text)
    return m.group(1).strip() if m else ""


def parse_markets(text: str) -> list[str]:
    """从活跃市场 + 常交易标的提取市场标签。"""
    active = extract_table_field(text, "活跃市场")
    traded = extract_table_field(text, "常交易标的")
    combined = f"{active} {traded}".lower()
    # 清理括号等
    combined = re.sub(r"[（()）]", " ", combined)

    markets = set()
    for token in re.split(r"[,\s/·]+", combined):
        token = token.strip().lower()
        if token in MARKET_MAP:
            markets.add(MARKET_MAP[token])
    return sorted(markets)


def parse_timeframe(text: str) -> list[str]:
    """提取时间框架。"""
    raw = extract_table_field(text, "时间框架")
    if not raw:
        # 从 H1 标题获取
        m = re.match(r"#\s+@\S+\s+—\s+\S+\s+·\s+(.+?)\s+·", text)
        raw = m.group(1) if m else ""

    timeframes = []
    for key, val in TIMEFRAME_MAP.items():
        if key in raw:
            timeframes.append(val)
    return timeframes if timeframes else ["swing"]  # 默认 swing


def parse_risk(text: str) -> str:
    """提取风险偏好。"""
    raw = extract_table_field(text, "风险偏好")
    return RISK_MAP.get(raw.strip(), "na")


def parse_role(text: str) -> list[str]:
    """判断角色。"""
    roles = ["trader"]  # 所有 KOL 默认为 trader
    active = extract_table_field(text, "活跃市场").lower()
    genre = extract_table_field(text, "流派").lower()

    if "链上" in genre or "onchain" in genre or "on-chain" in genre:
        roles.append("researcher")
    if "宏观" in genre or "macro" in genre:
        roles.append("researcher")
    if "教学" in genre or "教育" in genre:
        roles.append("educator")
    return roles


def ic_to_follow(ic: float) -> int:
    """IC 值转跟单价值。"""
    if abs(ic) > 0.10:
        return 2
    if abs(ic) > 0.03:
        return 1
    return 0


def learn_text_to_value(text: str) -> int:
    """学习价值文本转数值。"""
    if "高" in text:
        return 3
    if "中" in text:
        return 2
    return 1


def build_frontmatter(data: dict) -> str:
    """生成 YAML frontmatter 字符串。"""
    lines = ["---"]
    lines.append(f"id: {data['id']}")
    lines.append(f"name: {data['name']}")
    lines.append(f"market: [{', '.join(data['market'])}]")
    lines.append(f"role: [{', '.join(data['role'])}]")
    lines.append(f"timeframe: [{', '.join(data['timeframe'])}]")
    lines.append(f"lang: {data['lang']}")
    lines.append(f"follow_value: {data['follow_value']}")
    lines.append(f"learn_value: {data['learn_value']}")
    lines.append(f"risk: {data['risk']}")
    lines.append(f"depth: {data['depth']}")
    lines.append("---")
    return "\n".join(lines)


def process_file(path: Path) -> bool:
    """处理单个 KOL 画像文件。返回是否有修改。"""
    text = path.read_text(encoding="utf-8")

    # 幂等：已有 frontmatter 则跳过
    if text.startswith("---"):
        return False

    handle = extract_h1_handle(text)
    if not handle:
        print(f"  SKIP {path.name}: no H1 handle found")
        return False

    file_id = path.stem.removeprefix("kol-")

    data = {
        "id": file_id,
        "name": f"@{handle}",
        "market": parse_markets(text),
        "role": parse_role(text),
        "timeframe": parse_timeframe(text),
        "lang": "en",
        "follow_value": ic_to_follow(extract_ic(text)),
        "learn_value": learn_text_to_value(extract_learn_text(text)),
        "risk": parse_risk(text),
        "depth": "lite",
    }

    frontmatter = build_frontmatter(data)
    new_text = frontmatter + "\n\n" + text
    path.write_text(new_text, encoding="utf-8")
    return True


def main():
    kol_dir = PROFILES_DIR / "kol"
    files = sorted(kol_dir.glob("kol-*.md"))
    files = [f for f in files if f.name != "kol-index.md"]

    modified = 0
    skipped = 0
    for f in files:
        if process_file(f):
            modified += 1
        else:
            skipped += 1

    print(f"Done: {modified} injected, {skipped} skipped (already had frontmatter)")


if __name__ == "__main__":
    main()
