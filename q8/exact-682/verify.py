#!/usr/bin/env python3
"""Run the Q8 exact-value checks from an unpacked review directory."""
import argparse
from collections import Counter
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
PROOF = ROOT / "global683"
RECORDS = PROOF / "verified"
GROUPS = dict(foundation=144, prelim_final=25, mid_final=5, late_final=2,
              term_final=2, direct_final=1, far_final=6)


def require(ok, reason):
    if not ok:
        raise SystemExit(reason)


def inputs(full):
    lines = (RECORDS / "inputs.txt").read_text().splitlines()
    frozen = {line[66:]: line[:64] for line in lines}
    require(len(frozen) == len(lines) == 294, "Unexpected input manifest")
    traces = {p for p in frozen if p.endswith(".gz")}
    require(len(traces) == 185, "Wrong number of compressed certificates")
    for p, digest in frozen.items():
        if full or p not in traces:
            require(sha256((ROOT / p).read_bytes()).hexdigest() == digest,
                    "Input hash mismatch for " + p)
    groups, lengths = Counter(), {}
    for line in (RECORDS / "certificates.txt").read_text().splitlines()[1:]:
        group, path, size, digest = line.split("\t")
        require(path in traces and frozen[path] == digest, "Unmatched proof " + path)
        traces.remove(path)
        require(int(size) not in lengths, "Ambiguous recorded byte count")
        if full:
            require((ROOT / path).stat().st_size == int(size), "Incorrect size for " + path)
        lengths[int(size)] = path
        groups[group] += 1
    require(not traces and groups == GROUPS, "Incomplete proof index")
    print("Matched 294 input records and 185 index entries. Checked hashes of",
          294 if full else 109, "files.", flush=True)
    return lengths


def witness():
    rows = (ROOT / "v2_diagnosis/control682.edges").read_text().splitlines()
    edges = {tuple(sorted(map(int, line.split()))) for line in rows}
    require(len(rows) == len(edges) == 682, "Expected 682 distinct edges")
    for x, y in edges:
        require(0 <= x < y < 256 and (x ^ y).bit_count() == 1, "Invalid cube edge")
    counts = Counter()
    for a, b in combinations((1 << i for i in range(8)), 2):
        for x in range(256):
            if x & (a | b):
                continue
            cycle = [(x, x+a), (x, x+b), (x+a, x+a+b), (x+b, x+a+b)]
            counts[sum(e in edges for e in cycle)] += 1
    require(counts == {1: 301, 3: 1491}, "Unexpected square counts")
    print("Verified 682 edges and 1,792 squares (301 singletons, 1,491 triples).", flush=True)


def run(name):
    subprocess.run([sys.executable, "-BS", name], cwd=PROOF, check=True)


def replay(lengths):
    # The original programs report compressed byte counts, which are all
    # different in this snapshot. Use them only to check transcript coverage.
    # drat-trim checks the logical refutations against the rebuilt CNFs.
    with subprocess.Popen(["bash", "proof.sh"], cwd=PROOF, text=True,
                          stdout=subprocess.PIPE) as proc:
        seen = []
        last = ""
        for line in proc.stdout:
            print(line, end="", flush=True)
            last = line.rstrip()
            if "DRAT verified" in line:
                row = line.split()
                seen.append(int(row[5] if len(row) >= 6 else row[-1]))
        require(proc.wait() == 0, "The replay failed")
    require(last == "All finite checks in SYNTHESIS.md passed.", "Incomplete transcript")
    require(sorted(seen) == sorted(lengths), "Missing or repeated refutation")
    print("Verified all 185 DRAT refutations (144 initial and 41 final).")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", nargs="?", default="quick", choices=["quick", "all"])
    full = parser.parse_args().mode == "all"
    require(__debug__, "Run with Python assertions enabled")
    lengths = inputs(full)
    witness()
    if full:
        replay(lengths)
    else:
        for name in ("lower.py", "check_axes.py", "check_cover.py",
                     "check_fifth.py", "check_final.py"):
            run(name)
        print("Quick checks passed. Use all for integer pricing and DRAT replay.")


if __name__ == "__main__":
    main()
