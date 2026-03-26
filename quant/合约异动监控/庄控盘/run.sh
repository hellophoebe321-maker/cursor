#!/bin/bash
cd "$(dirname "$0")"
echo "启动合约异动监控..."
python3 monitor.py
