# The one-sided six-face bound (v2)

This note refers to the [earlier paper](https://github.com/zhelizhou/hypercube-c4/blob/da9b980eab4ab417d31534ca9fc524025435a31a/paper/hypercube-c4.pdf). See the [current proof and replay instructions](../README.md) for the revised manuscript.

For a square-free spanning subgraph of Q6, fix one parity side P. Let S be the sum over P of `binom(degree,3)`, L the number of vertices of degree at most two, and c the number of full vertices (degree six). Lemma 5.1 states that `4S+2c ≤ 632+5L`.

Each of the 160 coordinate three-faces contains at most one full three-star on P. Two star centres on that side of a three-face would share two neighbours and complete a square. Hence S≤160, and the number of three-faces without a star on P is 160−S. Call these faces holes. Full vertices on P have pairwise distance at least four. Five such vertices would have total pairwise distance at least 40, whereas each coordinate contributes at most 6, so c≤4. The star contributions at degrees 3, 4, 5, 6 are 1, 4, 10, 20. Thus `S ≡ 32−L+c (mod 3)`.

## Five exclusions

| Exclusion | L | c | Forbidden S | Instances |
| --- | ---: | ---: | --- | ---: |
| (i) | 0 | any | ≥159 | 6 |
| (ii) | 0 | 3 | ≥156 | 1 |
| (iii) | 1 | any | ≥159 | 18 |
| (iv) | 1 | 4 | ≥156 | 1 |
| (v) | 2 | 4 | 160 | 1 |

The encoding uses one bit per ambient edge and a clause forbidding each square. The star bit at a vertex in a coordinate three-face is equivalent to the conjunction of its three incident edges in that face. The face's hole bit is true exactly when all four candidate stars on P are absent. Degree bounds use clauses on incident edges, and cardinality constraints use the sequential counter in Appendix A of the paper. In (iv) and (v), a low indicator is equivalent to degree at most two. With the indicator true, each triple of incident edges has a missing edge. With it false, every four-element subset of incident edges has a retained edge. The counter fixes the number of low indicators. The opposite parity side has only the square constraints.

### Fixed full vertices

After translating a full vertex to zero, the specified parity is even. In a set of at least three full vertices, any two have distance four because an antipodal pair leaves no third vertex far enough from both. The first two nonzero supports meet in two positions. A coordinate permutation thus gives the first three masks `0, 15, 51`. For a fourth full vertex, write the two known weight-four supports as A∪B and A∪C, where A,B,C partition the six axes into pairs. A new four-set meeting both in two must be B∪C, with mask `60` in this normalization.

For (i), the congruence leaves (S,c)=(160,2), (159,1), or (159,4). The two-full case gives `q6_fullstar_d4` and `q6_fullstar_d6` according to their distance. With one full vertex at zero, a hole avoids zero. Permutations classify the hole by the number of its fixed ones, which is one, two, or three. These are `q6_one_hole_b8`, `q6_one_hole_b24`, and `q6_one_hole_b56`. The four-full case gives `q6_star159_c4` with a hole allowed anywhere.

For (ii) and (iv), the congruence gives S=158. The three-full input fixes exactly the normalized three full vertices, requires all others to have degrees 3–5, and requires exactly two holes. The two four-full inputs fix exactly the normalized four full vertices, enforce L=1 and two holes for (iv), and enforce L=2 and no holes for (v).

### One low vertex

For (iii) translate the unique low vertex to zero. At degree zero, add one incident edge. At degree one, choose a pair of directions for which at least one remote square edge is absent and replace the incident star by that pair. The graph remains square-free, since any new square contains both chosen edges at zero. Its other degrees on P and S are unchanged. If no pair is safe, every edge from a singleton to a two-subset is retained. Permute the unique retained direction at zero to the first direction. This gives the one blocked input.

At degree two, normalize the retained pair to {0,1}. The input `q6_one_low_full_r2` imposes S=160. At S=159 the congruence forces c=2. Permutations preserving the pair classify the unique hole by the numbers a of its free directions in the pair, b of its fixed ones in the pair, and u of its fixed ones outside the pair. Their ranges are `0≤a≤2`, `0≤b≤2−a`, `0≤u≤1+a`, giving 16 orbits. Within the pair and within its complement, free, fixed-one, and fixed-zero coordinates can be matched separately. The [cover](../instances/results/q6_low2_hole_orbit_cover.json) lists the representatives; the replay checks their full labelled orbits. These are the 16 `q6_low2_hole_*_six2` inputs.

## Replay and conclusion

The 23 inputs for (i) and the degree-two cases of (iii) are in [instances/results/](../instances/results/). Their traces are in the original Q8 release archive. The four additional inputs and their compressed traces are in [instances/gate/](../instances/gate/).

| Input | Exclusion | Variables | Clauses | RUP additions |
| --- | --- | ---: | ---: | ---: |
| `q6_gate_three_full` | (ii) | 1,624 | 5,346 | 115,805 |
| `q6_gate_blocked_one` | (iii) | 1,151 | 4,577 | 6,530 |
| `q6_gate_four_full_one` | (iv) | 1,679 | 5,977 | 75,796 |
| `q6_gate_four_full_two` | (v) | 1,124 | 5,000 | 1,547 |

The four traces were produced with CaDiCaL 3.0.1, trimmed in RUP-only mode by DRAT-trim, and checked again by the forward replay. The `q6` mode of [verify.py](../verify.py) reconstructs the clause multisets of all 27 inputs and checks every recorded addition, including each empty clause. It needs no solver.

Applying the residue condition with these exclusions gives `2S+c ≤ 316, 317, 321, 322` at L=0,1,2,3 respectively. At L≥4, `2S+c≤324` follows from S≤160 and c≤4. Doubling these bounds proves the lemma.
