#!/usr/bin/env bash
set -e
cd -- "$(dirname -- "$0")"
if [ ! -x .venv/bin/python ]; then
  python3 -m venv .venv
fi
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python check_project.py || echo '[NOTICE] See missing files or dependencies above.'
echo '[DONE] Run: bash 02_run_mac.sh'
