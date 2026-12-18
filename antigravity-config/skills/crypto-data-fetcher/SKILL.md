---
name: crypto-data-fetcher
description: Fetch live on-chain and market metrics (TVL, DEX volume, fees, Meme token pairs, Perp OI & funding rates) via zero-dependency Python scripts using DefiLlama, DexScreener, and Hyperliquid public APIs. Use when gathering real-time crypto data for competitor research, market monitoring, or strategy analysis.
---

# Crypto Data Fetcher

Use the bundled zero-dependency Python script at `scripts/fetch_crypto_data.py` to pull live data from public APIs (no API keys required).

## Available Commands

Run via `run_command` (requires network access if sandbox blocks outbound HTTP):

### 1. DefiLlama (Protocol TVL, DEX Volume, Fees)
- **Top DEXs by 24h Volume**:
  ```bash
  python3 ~/.gemini/config/skills/crypto-data-fetcher/scripts/fetch_crypto_data.py defillama-dexs --limit 15
  ```
- **Top Protocols by 24h Fees / Revenue**:
  ```bash
  python3 ~/.gemini/config/skills/crypto-data-fetcher/scripts/fetch_crypto_data.py defillama-fees --limit 15
  ```
- **Single Protocol TVL & Chain Breakdown** (use DefiLlama slug, e.g. `hyperliquid`, `uniswap`, `raydium`, `jupiter`):
  ```bash
  python3 ~/.gemini/config/skills/crypto-data-fetcher/scripts/fetch_crypto_data.py defillama-protocol --slug hyperliquid
  ```

### 2. DexScreener (Meme / On-chain Token Pairs)
- **Search by ticker, name, or contract address (CA)**:
  ```bash
  python3 ~/.gemini/config/skills/crypto-data-fetcher/scripts/fetch_crypto_data.py dexscreener --query PEPE --limit 10
  ```

### 3. Hyperliquid (Perp Markets: OI, Funding Rate, 24h Volume)
- **Top Perp markets sorted by Open Interest or 24h Volume**:
  ```bash
  python3 ~/.gemini/config/skills/crypto-data-fetcher/scripts/fetch_crypto_data.py hyperliquid-perps --sort oi --limit 15
  ```
  (`--sort` supports `oi`, `volume`, `funding`)

### 4. Binance (CEX Spot & USD-M Perps, No API Key)
- **Top Spot USDT pairs by 24h Volume (or single symbol)**:
  ```bash
  python3 ~/.gemini/config/skills/crypto-data-fetcher/scripts/fetch_crypto_data.py binance-spot --limit 15
  python3 ~/.gemini/config/skills/crypto-data-fetcher/scripts/fetch_crypto_data.py binance-spot --symbol SOL
  ```
- **Top USD-M Perp markets by 24h Volume or Funding Rate**:
  ```bash
  python3 ~/.gemini/config/skills/crypto-data-fetcher/scripts/fetch_crypto_data.py binance-perp --sort volume --limit 15
  python3 ~/.gemini/config/skills/crypto-data-fetcher/scripts/fetch_crypto_data.py binance-perp --sort funding --limit 15
  ```

### 5. GMGN (Meme / Smart Money / KOL / Wallet PnL — Read-Only via `gmgn-cli`)
For deep Meme analytics (Smart Money, KOL trades, rat traders, top holders, wallet PnL on Solana/BSC/Base), use the official `gmgn-cli` (from `GMGNAI/gmgn-skills`).
- **One-time install**: `npm install -g gmgn-cli` and verify with `gmgn-cli config --check`.
- **Read-only scope rule**: Only invoke read-only data commands (`market`, `track`, `portfolio`). Never execute `swap` or `cooking` order commands unless the user explicitly asks to trade and confirms parameters.

## Output Guidelines
- Always present fetched results in clean Markdown tables with human-readable units (`$1.23B`, `$45.6M`, `0.0100%`).
- Explicitly note the data source and timestamp in the summary.
- If a script fails due to network/sandbox restrictions, retry with `BypassSandbox: true` or report the network error clearly.
