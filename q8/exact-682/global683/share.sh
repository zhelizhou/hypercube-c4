#!/usr/bin/env bash
# Replay the sixteen local proof files for the common allocation.
set -eu
cd "$(dirname "$0")"
python3 -BS share_check.py "$1" 0 S14 S16 C06 C16 C17 IC07 A2R2 A2R6 A2R7u A0R2 A0R6 A0R7u A0C60 A0C61 A0C71 A0C70u
