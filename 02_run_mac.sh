#!/usr/bin/env bash
set -e
cd -- "$(dirname -- "$0")"
if [ ! -x .venv/bin/python ]; then
  echo 'Run bash 01_install_mac.sh first.'
  exit 1
fi
.venv/bin/python -c 'import pandas,numpy'
.venv/bin/python check_project.py || true
echo 'Open http://localhost:8510 in your browser. Keep this window open.'
exec .venv/bin/python website.py
