from collections import Counter
from fractions import Fraction
from itertools import combinations_with_replacement, product
from math import comb
from pathlib import Path
from sys import argv
import json


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def profiles(scope):
    low = [sum(comb(d, j) * comb(8 - d, 6 - j)
               for j in range(min(d, 2) + 1)) for d in range(9)]
    c = [(40 * comb(d, 3) + 2 * comb(d, 6) - 5 * low[d] - 402 * d + 1610) // 2
         for d in range(9)]
    b = [comb(d, 3) - 10 * d + 40 for d in range(9)]
    assert c == [735, 534, 333, 177, 66, 0, 0, 105, 345]
    assert b == [40, 30, 20, 11, 4, 0, 0, 5, 16]
    other_degrees = [1, 2, 3, 4, 7, 8]
    rows = {}
    for m in range(684, 689):
        budget = 138432 - 201 * m
        for values in product(*(range(budget // c[d] + 1) for d in other_degrees)):
            n = [0] * 9
            for d, count in zip(other_degrees, values):
                n[d] = count
            n[5] = 6 * (128 - sum(n)) - (m - sum(d * n[d] for d in range(9)))
            n[6] = 128 - sum(n)
            c_used = sum(v * k for v, k in zip(c, n))
            b_used = sum(v * k for v, k in zip(b, n))
            if min(n) >= 0 and c_used <= budget and b_used <= 6912 - 10 * m:
                rows[(m, tuple(n))] = (c_used, b_used)
    frozen = read(scope / "PROFILE_SNAPSHOT.json")["remaining"]
    assert len(frozen) == len(rows) == 645
    assert rows == {(p["m"], tuple(p["degrees"])): (p["C"], p["b"]) for p in frozen}
    counts = Counter(m for m, _ in rows)
    assert [counts[m] for m in range(684, 689)] == [385, 170, 66, 20, 4]
    return dict(sorted(counts.items()))


def edge_histograms(scope):
    missing = {tuple(w.count(j) for j in range(8))
               for w in combinations_with_replacement(range(8), 7) if 7 in w}
    retained = set()
    for w in combinations_with_replacement(range(7), 7):
        left_degree = 1 + sum(j & 1 for j in w)
        right_degree = 1 + sum((j >> 1) & 1 for j in w)
        if (left_degree == 1 and w != (6,) * 7) or (right_degree == 1 and w != (5,) * 7):
            continue
        retained.add(tuple(w.count(j) for j in range(8)))
    assert (len(missing), len(retained)) == (1716, 1486)
    raw = read(scope / "GENERATOR_HISTOGRAMS.json")
    groups = read(scope / "GENERATOR_DEDUPLICATION.json")["groups"]
    decoded = [(row["root_retained"], tuple(row["counts"]) + (0,) * row["root_retained"])
               for row in raw]
    forward = (0, 2, 1, 3, 4, 6, 5, 7)
    key = lambda h: min(h, tuple(h[j] for j in forward))
    expected = {(r, key(h)) for r, rows in enumerate((missing, retained)) for h in rows}
    observed = set()
    originals = []
    for group in groups:
        actual = [decoded[j] for j in group]
        assert len(set(actual)) == len(actual)
        assert len({(r, key(h)) for r, h in actual}) == 1
        assert (actual[0][0], key(actual[0][1])) not in observed
        observed.add((actual[0][0], key(actual[0][1])))
        originals.extend(actual)
    assert observed == expected and len(expected) == 1751
    assert len(originals) == 3202
    assert set(originals) == {(r, h) for r, rows in enumerate((missing, retained)) for h in rows}
    return {"missing": len(missing), "retained": len(retained), "orbits": len(expected)}


def selected_parameters(scope):
    record = read(scope / "B684_ACTIVE_83_PARAMETERS.json")
    active = [entry["full_metadata_row"] for entry in record["rows"]]
    counts = Counter(row["kind"] for row in active)
    assert len(active) == 83
    assert all(Fraction(entry["positive_weight"]) > 0 for entry in record["rows"])
    assert counts["PSD"] == 19
    assert counts["INTEGER_ROUNDING"] == 49
    assert all(row["n"] == 6 for row in active if row["kind"] == "INTEGER_ROUNDING")
    assert counts["GLOBAL_MAXIMAL_LEAF"] == 1
    neighbors = [row["degree"] for row in active if row["kind"] == "RETAINED_NEIGHBOR_DEGREE_CAPACITY"]
    assert sorted(neighbors) == [1, 2, 3, 7, 8]
    conditional, = [row for row in active if row["kind"].startswith("CONDITIONAL_VERTEX")]
    document = read(scope / conditional["source"])
    indicator = [int(i in {1, 2, 4, 5, 6, 8}) for i in range(9)]
    assert document["integer_Q"] == [[10**6 * (2 * a * b - 1) for b in indicator]
                                      for a in indicator]
    assert document["degree_bias_raw"][1:] == [
        10**6 * (28**2 - 2 * (28 - comb(8 - d, 2))**2) for d in range(1, 9)]
    connector_minima = []
    count = comb(21, 6)
    for row in active:
        if not row["kind"].startswith("CONNECTOR_FINITE6"):
            continue
        data = read(scope / row["source"])
        if row["kind"] == "CONNECTOR_FINITE6":
            data = next(c for c in data["cuts"] if c["block"] == row["block"])
        q = data.get("connector_Q") or data["integer_connector_Q"]
        assert len(q) == 16 and all(len(line) == 16 for line in q)
        assert all(q[i][j] == q[j][i] for i in range(16) for j in range(16))
        values = [sum(q[i][j] for i in letters for j in letters)
                  for letters in combinations_with_replacement(range(16), 6)]
        assert len(values) == count and min(values) >= 0
        connector_minima.append(min(values))
    assert connector_minima == [240, 240, 112, 176, 56, 104, 66, 128]
    return {"row_counts": counts, "connector_count_per_row": count, "minima": connector_minima}


scope = Path(argv[1])
result = {
    "parity_profiles": profiles(scope),
    "ambient_edge_histograms": edge_histograms(scope),
    "selected_parameters": selected_parameters(scope),
}
print(json.dumps(result, indent=2))
