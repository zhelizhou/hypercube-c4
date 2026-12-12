#!/usr/bin/env bash
# Rebuild every required instance from the cube and verify all proof files.
set -eu
cd "$(dirname "$0")"
unset PYTHONOPTIMIZE
python3 -BS lower.py
python3 -BS check_final.py
bash foundation.sh
scratch=$(mktemp -d)
trap 'rm -f -- "$scratch/drat"; rmdir "$scratch"' EXIT
src=../../../plugins/hypercube-hamilton/archive/q7-e16/source/research/seven_directions/mu3_hard_first_2026_11_15/PROOF_TOOLS/drat_trim_official_2e3b2dc
if test -f drat-trim.c; then src=.; fi
gcc -O2 "$src/drat-trim.c" -o "$scratch/drat"
bash prelim_final.sh "$scratch/drat"
bash mid_final.sh "$scratch/drat"
bash late_final.sh "$scratch/drat"
bash term_final.sh "$scratch/drat"
bash direct_final.sh "$scratch/drat"
bash far_final.sh "$scratch/drat"
echo 'All finite checks in SYNTHESIS.md passed.'
