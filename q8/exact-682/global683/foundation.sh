#!/usr/bin/env bash
# Rebuild the interval and the degree and centre reductions for a hypothetical 683-edge graph.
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
python3 -BS caps/check.py "$scratch/scan" idleBound waveN
python3 -BS review/mixed_owner.py
python3 -BS good_equal.py "$scratch/drat" --full
python3 -BS check_axes.py
python3 -BS coalition.py "$scratch/drat" 0
python3 -BS review/degree_three.py "$scratch/drat"
python3 -BS review/four_zero.py "$scratch/drat"
python3 -BS review/four_zero.py "$scratch/drat" --shared
python3 -BS review/four_margin.py "$scratch/drat"
python3 -BS coalition.py "$scratch/drat" 0 --contact 413 415 421 423 425 426 613 614 623
python3 -BS coalition.py "$scratch/drat" 0 --narrow one 411 416 611 617 621 624 627
python3 -BS neutral.py "$scratch/drat" 0
python3 -BS exceptional.py "$scratch/drat" 0
python3 -BS cleared.py "$scratch/drat"
python3 -BS single.py "$scratch/drat"
python3 -BS double.py "$scratch/drat"
python3 -BS some.py "$scratch/drat"
bash share.sh "$scratch/drat"
python3 -BS caps/incident.py
python3 -BS caps/valence.py
python3 -BS caps/outside.py
python3 -BS share_check.py "$scratch/drat" 0 W6 W9 W12 L3 L0
python3 -BS caps/tilt.py "$scratch/scan"
bash three.sh "$scratch/drat"
python3 -BS caps/new_four.py "$scratch/scan"
python3 -BS caps/six.py "$scratch/scan"
echo 'Verified reductions to M-U equal to four or five.'
