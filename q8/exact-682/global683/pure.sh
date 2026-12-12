#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
scratch=$(mktemp -d)
trap 'rm -f -- "$scratch"/{drat,chain,scan}; rmdir "$scratch"' EXIT
src=../../../plugins/hypercube-hamilton/archive/q7-e16/source/research/seven_directions/mu3_hard_first_2026_11_15/PROOF_TOOLS/drat_trim_official_2e3b2dc
if test -f drat-trim.c; then src=.; fi
gcc -O2 "$src/drat-trim.c" -o "$scratch/drat"
g++ -O3 -std=c++20 chain_check.cpp -o "$scratch/chain"
g++ -O3 -std=c++20 caps/scan.cpp -o "$scratch/scan"
python3 -BS interval.py "$scratch/chain" "$scratch/scan"
python3 -BS caps/check.py "$scratch/scan" idleBound
python3 -BS check_axes.py
python3 -BS coalition.py "$scratch/drat" 0
python3 -BS single.py "$scratch/drat" pure3
python3 -BS double.py "$scratch/drat"
python3 -BS some.py "$scratch/drat"
bash share.sh "$scratch/drat"
echo 'All checks for the pure case passed.'
