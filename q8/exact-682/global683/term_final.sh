#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
python3 -BS share_check.py "$1" 0 X19T067bg
python3 -BS supplement.py "$1" 0 Z34
