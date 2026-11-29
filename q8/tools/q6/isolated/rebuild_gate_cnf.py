"""Rebuild the four additional inputs for the one-sided six-face bound."""

from itertools import combinations

from rebuild_local_cnf import exactly, rebuild


CASES = ('three_full', 'blocked_one', 'four_full_one', 'four_full_two')
FOUR_FULL = (0, 15, 51, 60)
EDGE_IDS = {edge: i for i, edge in enumerate(
    ((u, v) for u, v in combinations(range(64), 2) if (u ^ v).bit_count() == 1), 1)}


def edge(u, v):
    return EDGE_IDS[min(u, v), max(u, v)]


def rebuild_gate(name):
    if name == 'three_full':
        return rebuild(full_roots=(0, 15, 51), hole_count=2)
    if name == 'blocked_one':
        top, clauses = rebuild(special=(0, 1), hole_max=1)
        for a, b in combinations((1 << i for i in range(6)), 2):
            clauses[(edge(a, a | b),)] += 1
            clauses[(edge(b, a | b),)] += 1
        return top, clauses

    count, holes = {'four_full_one': (1, 2), 'four_full_two': (2, 0)}[name]
    top, clauses = rebuild(full_roots=FOUR_FULL, hole_count=holes, min_degree_three=False)
    low = []
    for v in range(64):
        if v.bit_count() % 2 or v in FOUR_FULL:
            continue
        incident = [edge(v, v ^ (1 << i)) for i in range(6)]
        top += 1
        low.append(top)
        # A low vertex has at most two edges. Every other vertex has at least three.
        for group in combinations(incident, 3):
            clauses[tuple(sorted((-top, *(-e for e in group))))] += 1
        for group in combinations(incident, 4):
            clauses[tuple(sorted((top, *group)))] += 1
    counts, top = exactly(low, count, top)
    for row in counts:
        clauses[tuple(sorted(row))] += 1
    return top, clauses
