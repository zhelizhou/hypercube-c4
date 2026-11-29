#!/usr/bin/env bash
set -euo pipefail
AUDIT_DIR=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
cd -- "$AUDIT_DIR"
export PYTHONDONTWRITEBYTECODE=1
g++ -std=c++17 -O2 isolated/check_rup_cached.cpp -o isolated/check_rup_cached
python3 run_audit.py > replay.stdout.log 2> replay.stderr.log
