#!/bin/bash
# Double-click to open the photo library.
cd "$(dirname "$0")" || exit 1
for p in venv/bin/python; do [ -x "$p" ] && exec "$p" library.py; done
echo "First run: python3 -m venv venv && venv/bin/pip install pillow pillow-heif"
