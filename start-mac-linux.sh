#!/usr/bin/env bash
# Mac / Linux pe: bash start-mac-linux.sh
cd "$(dirname "$0")" || exit 1
echo
echo "=== Time Tower bot chalu kar rahe hain ==="
echo
python3 -m pip install -r requirements.txt
echo
python3 bot.py
