#!/bin/bash
# A+B 轨每日自动发帖 — 由 crontab 在 09:30 UTC+8 调用
export ANTHROPIC_BASE_URL="https://litellm.safuapi.prod.secfdg.net"
export ANTHROPIC_API_KEY="sk-5vUXgr6XvXcMtP3LISfz9w"
export LLM_MODEL="anthropic/claude-sonnet-4.6"
export SQUARE_API_KEY="c8c41da995524d32bd4b07067e9157d5"
export SOCIAL_HYPE_LINK="https://web3.binance.com/zh-CN/markets/social-hype?chain=bsc&ref=BFA3CJY5&utm_source=pp&utm_medium=social&utm_campaign=organic_w3w_social-hype-daily"

cd /Users/panphoebe/Desktop/Cursor/creator-os/square/bot
/usr/bin/python3 square_daily.py >> ~/square_daily.log 2>&1
