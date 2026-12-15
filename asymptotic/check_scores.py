"""Check the reported profiles and Table 8, assuming the archived catalogue is complete."""
from fractions import Fraction
from hashlib import file_digest, sha256
from pathlib import Path
import json
import os
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile

if not __debug__:
    raise SystemExit("Assertions must be enabled.")
here = Path(__file__).resolve().parent
archive = Path(sys.argv[1] if len(sys.argv) > 1 else ".artifacts/asymptotic-certificate.zip")
with archive.open("rb") as f:
    assert file_digest(f, "sha256").hexdigest() == "d38818acdf55339ec975dd724c90c6fdfec9d15d6ae47f3c0b32935758e58e67"
delta = json.loads((here / "delta.json").read_text())
with TemporaryDirectory() as tmp, ZipFile(archive) as src:
    root = Path(tmp)
    profiles = json.loads(src.read("frontier.json"))
    local = json.loads(src.read("local.json"))
    transfer = json.loads(src.read("transfer.json"))
    src.extract("parent.zip", root)
    with ZipFile(root / "parent.zip") as parent:
        parent.extractall(root)
    high = profiles["profiles"]
    assert len(high) == 192
    assert {g: s for g, s in transfer["scores"].items() if s >= profiles["threshold"]} == high
    data = b"".join(struct.pack("<q", s) + int(key, 16).to_bytes(56, "little")
                    for key, s in high.items())
    (root / "profiles.bin").write_bytes(data)
    def run(name, *args):
        subprocess.run(["g++", "-I.", "-std=c++20", "-O3", "-fopenmp", name+".cpp", "-o", name],
                       cwd=root, check=True)
        subprocess.run(["./"+name, *map(str, args)], cwd=root, check=True,
                       env={**os.environ, "FULL_GRAM_PATH": "gamma-factors.txt"})

    run("rarevalue7", "gamma-factors.txt", "profiles.bin", "recomputed.bin")
    assert (root / "recomputed.bin").read_bytes() == data
    print("PASS all 192 seven-face masks and scores, conditional on catalogue coverage")
    S = 2**46
    B = profiles["threshold"] - 1
    t, s, I = Fraction(transfer["scale"]), local["slope"], delta["inter"]
    assert Fraction(transfer["floor_used"]) == B
    C5, K6 = 10 * (590350 * S // 10**6), 590860 * 120 * S // 10**6
    five = (root / "cert-oracle.bin").read_bytes()
    six = (root / "cert-six.bin").read_bytes()
    q5 = [v for v, _ in struct.iter_unpack("<q16s", five)]
    q6 = [v for v, _ in struct.iter_unpack("<q24s", six)]
    assert len(q5) == 218307 and min(q5) > C5 and min(q6) >= K6
    M5, M6 = max(q5), max(q6)
    run("exact_full_fives", "cert-oracle.bin", "five.bin", "oracle.bin", C5, C5, "gamma-factors.txt")
    assert five == (root / "oracle.bin").read_bytes()
    run("rare_six", "gamma-factors.txt", "cert-six.bin", "six.bin", K6)
    assert [v for v, in struct.iter_unpack("<q", (root / "six.bin").read_bytes())] == [K6] + q6
    print("PASS", len(q5), "five-face records and", len(q6), "six-face records")
    audit = json.loads(src.read("frontier-audit.json"))
    assert audit["total_initial"] == 2592200 and audit["anchor_count"] == 11667
    assert audit["threshold"] == B + 1 and audit["high_types"] == len(high)
    assert audit["unresolved_boards"] == 0 and audit["labelled_emissions"] == 438
    assert src.getinfo("initial.bin").file_size == 232 * audit["total_initial"]
    with src.open("initial.bin") as stream:
        for segment in audit["segments"]:
            chunk = stream.read(segment["initial_bytes"])
            assert sha256(chunk).hexdigest() == segment["initial_sha256"]
        assert not stream.read(1)
    print("PASS archived frontier segment hashes and record counts")
    V5 = -(-delta["incidence"]["exterior_sum"] // 10)
    # The external ceiling is ceil((11 U5 + V5) / 12). The full delta
    # replay bounds the facet histograms. Here we check the printed arithmetic.
    U5 = (12 * I - V5) // 11
    assert (11 * U5 + V5 + 11) // 12 == I
    assert len(local["palette"]) == 2662 and len(local["six_palette"]) == 6323
    rows = {"B": B, "t": t, "s": s, "I": I, "C_5": C5, "M_5": M5,
            "K_6": K6, "M_6": M6, "U_5": U5, "V_5": V5}
    paper = (here.parent / "paper/hypercube-c4-expanded.tex").read_text()
    table = paper.split(r"\label{tab:asymp-parameters}")[1].split(r"\end{tabular}")[0]
    for name, value in rows.items():
        line, = (x for x in table.splitlines() if x.startswith(r"\(" + name + r"\) &"))
        assert line.split("&")[-1].strip() == r"\(" + str(value) + r"\) \\", (line, value)
    assert 2 * M5 + 10 * C5 < K6 and 14 * K6 < B + 1 and M6 + 13 * K6 < B + 1
    bound = (B + t * Fraction(I, 32*S)) / (1680*S - t*s)
    assert bound == Fraction(delta["bound"]) < Fraction(59088405, 10**8)
    print("PASS Table 8 arithmetic and equation (6.4)", bound)
