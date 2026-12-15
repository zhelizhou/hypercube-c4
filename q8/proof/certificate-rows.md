# The eight-cube separation certificate (v2)

This note refers to the [earlier paper](https://github.com/zhelizhou/hypercube-c4/blob/da9b980eab4ab417d31534ca9fc524025435a31a/paper/hypercube-c4.pdf). See the [current proof and replay instructions](../README.md) for the revised manuscript.

This note specifies the rows in Table 6 of that version. The variables describe three samples from one inclusion-maximal square-free graph on Q8. Run `verify.py reconstruct` to assemble the stored rows and multipliers into the two published four-face query files. The `quick` mode separately enumerates the parity profiles, root-edge histogram orbits, and connector count vectors.

## Local coefficient conventions

Number the vertices of a square 0, 1, 2, 3 in binary order. The edge-bit order is 01, 02, 13, 23. A square-rooted extension has four matching bits in vertex order followed by four translated-square edge bits. The root masks are 0, 1, 3, 6, 7. In each block the states are the legal extension masks in increasing order. Apply a common root isometry to both extensions and average over the stabilizer of the canonical mask.

For symmetric kernels Q on those five blocks, define the local functional on a four-cube K by

    T_Q(K) = (1/288) sum over its 24 squares R of
             [10 Qbar(i,j) + Qbar(i,i) + Qbar(j,j)],

where i,j are the two extensions of R and Qbar denotes the simultaneous stabilizer average. This weights distinct sampled directions by 5/6 and coincident ones by 1/6 for a six-direction root. A uniform four-face containing the root supplies a uniform pair of directions, so the expectation of T_Q is the expectation of the full six-direction quadratic form divided by 36.

For a marked vertex, reduce a square's mask by the swap of its two axes. The nine state representatives are 0, 1, 3, 4, 5, 6, 7, 12, 13. In the vertex block, define T_Q by summing Q on the six square states at each of the 16 vertices of K. A pair of distinct squares contributes 720 if their directions are disjoint and 144 if they overlap in one direction. Each coincident square contributes 24. Divide the sum by 64,512. These weights give the law of independent direction pairs in Q8, whose overlap probabilities are 15/28, 12/28, and 1/28.

In both conventions the folded upper coefficient c(b,i,j) of K is the contribution to Q(i,j) after multiplying by 64,512. A folded off-diagonal entry already includes both orders. The sum of coefficients is 64,512 over the five square-rooted blocks and 64,512 over the vertex block. The complete specification, including transport of the masks, is in [finite_flags.py](../tools/finite8_flags/finite_flags.py).

## The three distributions

- λ is uniform on the 1,120 coordinate four-face restrictions, with multiplicity. Write h_j(K) for the number of local degree-j vertices.
- α puts equal mass on the actual parity profiles, counted with multiplicity. Write n_d for the number of degree-d vertices in a profile. The graph has 2 Eα n_d vertices of degree d.
- β is uniform on the 1,024 ambient edges. A state records its retention bit r and the seven-count histogram x of the three-bit flags (first endpoint connector, second endpoint connector, translated root edge). Use both endpoint orientations together. Retained roots exclude flag 7. Each missing root must have flag 7 at least once by maximality. At a retained edge incident to a leaf, all flags are 6 if the leaf is the first endpoint and 5 if it is the second. Reversal swaps flag labels 1↔2 and 5↔6. There are 1,716 missing and 1,486 retained histograms before identifying reversal pairs, and 1,751 combined orbits afterwards.

The leaf conditions follow by considering the square in the leaf's retained direction and any other direction. Maximality forces both remote edges of this square to be present.

## Equality rows in certificate order

**Rows 0–1.** The sums of λ and α are each one.

**Rows 2–6.** For j = 0,…,4, the row is

    Eλ h_j(K)/16 − Eα sum_d n_d binom(d,j) binom(8−d,4−j)/8960 = 0.

This is the law of a degree after selecting four of the eight directions uniformly. The denominator on the right is 128 binom(8,4).

**Rows 7–70.** For each root bit r use the upper entries of the second-moment matrix. A local ambient edge of K has three external directions with count vector z. Its local matrix is `(3zzᵀ − 2 diag(z))/21`. Average it over all 32 local ambient edges, contributing zero to the block for the other root bit, and over both orientations. This equals the mean under β of `(xxᵀ + (Px)(Px)ᵀ)/98` in the same root block, where P reverses endpoints. Distinct directions enter the local triple with probability 3·2/(7·6) and a repeated direction with probability 3/7. These two inclusion probabilities give the estimator above.

To lift the local matrix to the five square-rooted blocks, fix a root square R and an edge e in R. Let b be the flag of e in the remaining direction of R and a(i) its flag in the square extension i. Put `v(i) = 6 e_a(i) + e_b`, where e_s is the unit vector of flag s. If Qbar is the endpoint-averaged edge kernel, set

    P_R(i,j) = sum over the four edges e of R of v(i)ᵀ Qbar_r v(j) / 196.

For a fixed local ambient edge, sum the three choices of square containing it. For a base flag b and other flags a,c, expanding the local functional gives `30 Q(a,c) + 6 Q(a,b) + 6 Q(c,b) + 3 Q(a,a) + 3 Q(c,c) + Q(b,b)` over a common denominator 24·196. Summing over the three choices of b gives 42 per unordered cross term and 7 per diagonal. The resulting 1/672 times `[6 sum_{a<b} Q(a,b) + sum_a Q(a,a)]` per local ambient edge is exactly the three-direction estimator. See [lift.py](../tools/finite8_edge_flags/lift.py) for the integer numerator. A dual vector on true upper entries supplies twice its diagonal and its off-diagonal to the symmetric kernel, with overall factor 1/2.

**Rows 71–88.** For each r and degree d, the mean number of degree-d endpoints at a root of retention r is `d Eα n_d / 512` when r=1, and `(8−d) Eα n_d / 512` when r=0. The endpoint degrees of a histogram (r,x) are r plus the sum of the corresponding connector bits over its seven flags.

**Rows 89–124.** At a vertex let v_i count squares of marked state i. Let C(r,d,i) count the marked square incidences of state i across endpoints of degree d when the root bit is r, and be zero when the root bit differs. Each external flag gives one marked square at each endpoint, using the root edge and the connector of that endpoint as the two edges incident to the mark. For i in {1,4,5,8}, exactly one edge from the mark is retained. The row is `Eβ [C(1,d,i) − C(0,d,i)] / 7 = 0`, since the two root choices from the mark give one incidence of each kind.

**Rows 125–151.** Let I_0={0,3,7}, I_1={1,4,5,8}, I_2={2,6} group vertex states by the number g of retained edges at the mark. Write `F_g(d) = binom(8−d,2), d(8−d), binom(d,2)`, respectively, and `B(g,i) = sum_d F_g(d) sum_r C(r,d,i)`. Let M_ij be the true entry in the vertex-block moment defined above. The row is

    7 Eλ sum_{j in I_g} M_ij − Eβ B(g,i)/56 = 0.

Each square at a vertex is seen from two root directions, so Eβ B is half the uniform vertex mean of `v_i F_g(d)`. The vertex moment is the same mean divided by 28². Thus Eβ B is 392 times the moment sum. A packed selector uses twice the diagonal and one off-diagonal coordinate to decode true entries from the folded coefficients, with an overall factor 1/2.

**Rows 152–355.** For each root bit and three-count z, let L_z count the local ambient edges of K with this three-count, in both orientations. Let H_z count the triples of distinct directions of a global root that induce this count, again in both orientations. Sampling a four-face and then a local edge is the same as sampling an ambient edge and three other directions. The row is `Eλ L_z/64 − Eβ H_z/70 = 0`. There are 120 counts for r=0 and 84 for r=1.

For the packed lift define A_z(i,j) on a root square R by counting, for each of its four edges, both orientations for which the base flag and the two external flags from i,j have count z and the required root bit. Each local ambient edge is seen in three root squares, so `L_z = sum_R A_z(i,j)/3`. Define `K_z(i,j) = 12 A_z(i,j) − A_z(i,i) − A_z(j,j)`. The weighted sum of its cross and coincident values is `10 K_z(i,j)+K_z(i,i)+K_z(j,j)=120 A_z(i,j)`. Hence `T_(K_z)=(5/4)L_z` and the row uses `T_(K_z)/80`.

## The 83 active inequalities

The rows and positive weights are in [B684_ACTIVE_83_PARAMETERS.json](../instances/pricing/B684_ACTIVE_83_PARAMETERS.json). The following signs use a nonnegative slack. The paper writes Ax ≤ 0, so A uses the negative of each slack.

- **19 square kernels.** Use Q=qqᵀ in a square-rooted block. The six-direction quadratic form is a square.
- **49 finite-frequency kernels.** For the stored integer vector q and threshold u, put `Q_ij = 36 q_i q_j − 3(2u+1)(q_i+q_j) + u(u+1)`. For a six-count x, its quadratic value is `36(q·x−u)(q·x−u−1)`, which is nonnegative.
- **Eight connector kernels.** Their 16 states are the four matching bits of an extension. Use the recorded 16×16 integer matrix pulled back by the connector-state map. Each is checked over all 54,264 integer histograms of total six by [check_geometry.py](../tools/check_geometry.py), with the same sampling rule as for the square kernels.
- **One maximal leaf inequality.** Use `Eα(n_8−n_1) ≥ 0`. Each leaf has a degree-eight neighbor by maximality. Two leaves cannot share that neighbor, since the closure forced by the missing edge in the other leaf's direction gives a second edge at that leaf.
- **Five degree-capacity inequalities.** For the specified degree d, count at each retained root the opposite-endpoint degree for each endpoint of degree d. Its β mean is J_d. The slack is `([8d−binom(d,2)] Eα n_d / 512 − J_d)/16`. At a degree-d vertex, each pair of retained directions forces a distinct missing incidence at the neighbors, giving the capacity bound.
- **One conditional vertex identity used as a slack.** Let u be the indicator that at least one of the two edges through the mark is retained. The vertex kernel is `10^6(2uuᵀ−11ᵀ)`. Its value on a global marked-vertex histogram of degree d is `10^6(2[28−binom(8−d,2)]²−784)`. The stored profile bias is its negative for each d≥1, averaged using α and divided by 128·784. There is no degree-zero vertex in the maximal graph.

The applicable extra normalization of each kernel is given by its positive `positive_power2_normalization` in the parameter list. All coefficients and normalizations used by the replay are assembled in [reconstruct_exact_dual.py](../tools/finite8_root_checks/reconstruct_exact_dual.py).
