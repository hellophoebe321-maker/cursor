#!/usr/bin/env bash
cd "$(dirname "$0")"
pip3 install -q -r requirements.txt 2>/dev/null
python3 monitor.py
