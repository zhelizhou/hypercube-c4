#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
scratch=$(mktemp -d)
trap 'rm -f -- "$scratch/chain" "$scratch/scan"; rmdir "$scratch"' EXIT
g++ -O3 -std=c++20 chain_check.cpp -o "$scratch/chain"
g++ -O3 -std=c++20 caps/scan.cpp -o "$scratch/scan"
python3 -BS interval.py "$scratch/chain" "$scratch/scan"
