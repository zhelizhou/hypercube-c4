#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
python3 -BS near_corner.py "$1" 0 U35
