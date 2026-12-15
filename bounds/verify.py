"""Check Table 1 by integer arithmetic and verify the supplied cube graphs."""
from collections import Counter
from itertools import combinations
from math import comb
from pathlib import Path
from hashlib import sha256
import json
import re

ROOT = Path(__file__).resolve().parents[1]
PAPER = ROOT / "paper/hypercube-c4-expanded.tex"


def chung(n):
    # Chung (1992), Lemmas 4 and 5, counting three-stars.
    cost = [4 * comb(d, 3) for d in range(n + 1)]
    changes = [y - x for x, y in zip(cost, cost[1:])]
    assert changes == sorted(changes)
    ceiling = comb(n, 3)
    k, = [j for j in range(n) if cost[j] <= ceiling < cost[j+1]]
    slope = changes[k]
    assert all(cost[d] >= cost[k] + slope * (d - k) for d in range(n + 1))
    return ((1 << (n-1)) * (k * slope + ceiling - cost[k])) // slope


def eight_faces(n):
    count = comb(n, 8) * 2**(n-8)
    multiplicity = comb(n-1, 7)
    assert 1024 * count == multiplicity * n * 2**(n-1)
    return 682 * count // multiplicity


def witness(n, edges):
    def pair(u, v):
        return (min(u, v), max(u, v))

    graph = {pair(u, v) for u, v in edges}
    assert len(graph) == len(edges)
    assert all(0 <= u < v < 2**n and (u ^ v).bit_count() == 1 for u, v in graph)
    squares = Counter()
    for i, j in combinations([1 << bit for bit in range(n)], 2):
        for x in range(2**n):
            if x & (i | j):
                continue
            y, z, w = x + i, x + j, x + i + j
            squares[sum(edge in graph for edge in [(x, y), (x, z), (y, w), (z, w)])] += 1
    assert sum(squares.values()) == comb(n, 2) * 2**(n-2) and not squares[4]
    print(f"Q{n}: {len(graph)} edges, {sum(squares.values())} squares, by size {dict(sorted(squares.items()))}")
    return len(graph)


def main():
    if not __debug__:
        raise SystemExit("Please run without -O.")
    q9 = ROOT / "bounds/witnesses/edges_q9_1532.txt"
    assert sha256(q9.read_bytes()).hexdigest() == "d701bd189b9c79466089a2a1f8601c2fcbf82833f0a7c717938c35da1f52a8b1"
    lows = [witness(7, json.loads((ROOT / "q7/witness-304.json").read_text())["edges"])]
    for n, f in [(8, ROOT / "q8/witness-682.edges"), (9, q9), (10, ROOT / "bounds/witnesses/edges_q10_3328.txt")]:
        lows.append(witness(n, [tuple(map(int, line.split())) for line in f.read_text().splitlines()]))
    assert lows == [304, 682, 1532, 3328]
    table = PAPER.read_text().split(r"\label{tab:extremal-values}")[1].split(r"\end{tabular}")[0]

    def row(name):
        line, = [x for x in table.splitlines() if x.startswith(name + " ")]
        return [int(z) for z in re.findall(r"\d+", line.split("&", 1)[1])]

    exact = [1, 3, 9, 24, 56, 132]
    assert row("Dimension") == list(range(1, 11))
    assert row("Previous upper bound") == exact + [chung(n) for n in (7, 8, 9, 10)]
    assert row("Known lower bound") == exact + lows
    assert row("Upper bound (this work)") == [304, 682, eight_faces(9), eight_faces(10)]
    for n in range(7, 17):
        print(f"n={n}, Chung (integer degrees) {chung(n)}, direct Q8 {eight_faces(n) if n >= 8 else '-'}")
    assert [n for n in range(9, 17) if eight_faces(n) < chung(n)] == [9, 10]
    print("PASS Table 1 and the comparison for dimensions 9 through 16")


if __name__ == "__main__":
    main()
