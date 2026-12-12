#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
python3 -BS edge_far.py "$1" 0 E72eu
python3 -BS edge_far.py "$1" 0 E73eu
python3 -BS edge_far.py "$1" 0 E144eu
python3 -BS edge_far.py "$1" 0 E145eu
python3 -BS edge_far.py "$1" 0 E160eu
python3 -BS edge_far.py "$1" 0 E161eu
