"""Compare finite proof inputs and outputs to the paper, optionally rerunning the proofs."""
import argparse
import csv
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from verification.paper_tables import load_tables

ROOT = Path(__file__).resolve().parent
TABLES = load_tables()
RECORDS = ROOT / "verification"
ARCHIVES = {
    "q7/q7-304-review.zip": "addd0aed876aa91ca5bd88588c10f666241b731e7e9adedc94e46160a82c0e0f",
    "q8/q8-analytic-v4.zip": "44f4ef94683a0b6ab88d582bc72083a23d21f37a49fb100e7617ab0833f44d43",
}


def compute(folder, *args):
    print("+", *args, flush=True)
    result = subprocess.run(args, cwd=folder, stdout=subprocess.PIPE, text=True, check=True)
    print(result.stdout, end="", flush=True)
    return result.stdout


def seven(folder, replay):
    match = re.search(r'bytes\.fromhex\("""([0-9a-f\s]+)"""\)', (folder / "lower.py").read_text())
    masks = bytes.fromhex(match[1])
    even = [x for x in range(128) if x.bit_count() % 2 == 0]
    edges = {tuple(sorted((x, x ^ (1 << i)))) for x, m in zip(even, masks, strict=True)
             for i in range(7) if m >> i & 1}
    graph = json.loads((ROOT / "q7/witness-304.json").read_text())
    assert edges == {tuple(sorted(e)) for e in graph["edges"]}
    if replay:
        compute(folder, "g++", "-std=c++20", "-O3", "-march=native", "slice.cpp", "-o", "slice")
        log = compute(folder, "./slice", "--dump", "generated.bin")
        (folder / "run.log").write_text(log)
        detail = compute(folder, sys.executable, "-BS", "compare.py", "generated.bin", "--log", "run.log")
        detail += compute(folder, sys.executable, "-BS", "lower.py")
        assert detail == (RECORDS / "q7.txt").read_text()
    else:
        log = (RECORDS / "run.txt").read_text()
    assert log.splitlines() == [x for x in (folder / "table.log").read_text().splitlines()
                                if not x.startswith("mode 0 ")]
    scores = {}
    for m, h in re.findall(r"^spectrum \d+ (\d+) (\d+)", log, re.M):
        scores.setdefault(int(m), set()).add(int(h))
    expected = {str(m): [*map(str, sorted(h)), str(3*m-2*max(h))] for m, h in scores.items()}
    assert expected == TABLES["2"]
    assert min(3*m-2*max(h) for m, h in scores.items()) == 80
    print("PASS Lemma 4.1 and Table 2")


def eight(folder, replay):
    witness = folder / "hypercube-c4-review/q8/exact-682/v2_diagnosis/control682.edges"
    assert witness.read_bytes() == (ROOT / "q8/witness-682.edges").read_bytes()
    compact = folder / "analytic/compact"
    if replay:
        prices = compute(folder, "bash", "analytic/compact/replay.sh", "prices")
        drat = compute(folder, "bash", "analytic/compact/replay.sh", "drat")
    else:
        prices = (RECORDS / "prices.txt").read_text()
        drat = (RECORDS / "drat.txt").read_text()
    assert prices.endswith((compact / "prices.log").read_text())
    coefficients = witness.parents[1] / "global683/caps"
    caps = ["folded", "idleBound", "idleD24", "idleOne", "idleTop", "idleFinish"]
    for idx, key in enumerate(caps, 1):
        match = re.search(rf"^{key} .*?maxima (\d+) (\d+) (\d+) .*?counts 90179 13150453 upper ([0-9/]+)",
                          prices, re.M)
        assert match and list(match.groups()[:3]) == TABLES["B.8"][key], key
        val = Fraction(match[4]) * (10**9 if idx <= 2 else 1)
        assert val.denominator == 1
        printed = TABLES["3"][str(idx)]
        assert Fraction(printed[0]) == val / 10**9, key
        if idx == 1:
            data = json.loads((coefficients / "folded.json").read_text())
            assert Fraction(printed[1]) == -Fraction(data["base"][1], data["scale"])
    two = re.search(r"^two loss minima \[([\d, ]+)\]$", prices, re.M)
    seven_minimum = re.search(r"^seven balanced minimum (\d+)$", prices, re.M)
    losses = list(map(int, two[1].split(", ")))
    assert TABLES["B.8"]["loss minima"] == [str(min(losses)), str(losses[2]), seven_minimum[1]]
    print("PASS Lemma 5.2, six price rows in Table 3 and Appendix B.8")
    assert (compact / "manifest.tsv").read_bytes() == (RECORDS / "manifest.tsv").read_bytes()
    with (compact / "manifest.tsv").open() as f:
        manifest = list(csv.DictReader(f, delimiter="\t"))
    keys = list(TABLES["7"])
    assert [TABLES["7"][k][0] for k in keys] == list("BCCCCCDD")
    assert keys == ["EXa", "L50R", "M", "UT", "H", "Zbs", "J1", "J2u"]
    assert sorted(keys) == sorted(row["key"] for row in manifest)
    for row in manifest:
        key = row["key"]
        proof = (compact / "proofs" / f"pay-{key}.bin.gz").read_bytes()
        assert str(len(proof)) == row["bytes"] and sha256(proof).hexdigest() == row["proof_sha256"]
        assert TABLES["7"][key][1:] == [row["variables"], row["clauses"]], key
        assert f"{key} CNF matched {row['cnf_sha256']}" in drat.splitlines()
        assert f"{key} DRAT verified {row['bytes']}" in drat.splitlines()
    print("PASS Lemmas 5.5–5.7, eight manifest entries in Table 7")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["check", "finite"],
                        help="check uses saved logs. finite rebuilds and replays all Q7 and Q8 computations.")
    args = parser.parse_args()
    if not __debug__:
        parser.error("Please run with assertions enabled.")
    fresh = args.mode == "finite"
    if not fresh:
        print("Checking the paper against saved finite outputs. Use finite for a fresh replay.")
    compute(ROOT, sys.executable, "-BS", "bounds/verify.py")
    with TemporaryDirectory() as temp:
        root = Path(temp)
        for name, digest in ARCHIVES.items():
            path = ROOT / name
            assert sha256(path.read_bytes()).hexdigest() == digest, name
            with ZipFile(path) as archive:
                archive.extractall(root)
        seven(root / "q7-304", fresh)
        eight(root, fresh)
    print("PASS finite replay" if fresh else "PASS saved-output comparison")


if __name__ == "__main__":
    main()
