#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
python3 -BS check_cover.py
python3 -BS check_fifth.py
python3 -BS share_check.py "$1" 0 D15R0 D15C60 D15C61 D15C70 D15C71 D15M40 D15M43 N13M60 N13M61 N13M62 N13M63
python3 -BS share_check.py "$1" 0 D05R2 D05R6 D05R7 D05C60 D05C61 D05C71 D05M40 D05M43 YR2 YR6 YR7 YC60 YC61 YC71
