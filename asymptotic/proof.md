# Exact data for the asymptotic density bound

This note specifies the finite functions used in Section 6 and Appendix C of the [paper](../paper/hypercube-c4.pdf). In the paths below, `parent.zip:` means a file inside the nested archive of [asymptotic-certificate.zip](https://github.com/zhelizhou/hypercube-c4/releases/download/q8-asymptotic-artifacts-v0.1/asymptotic-certificate.zip). Unprefixed data paths start at the root of the release asset.

## Masks and the score Γ

For a coordinate root Qk, encode a vertex as a binary integer. In `kernel.json`, `basis.json`, `frontier.json` and the keys of `local.json`'s `direct_four` and `cover`, edge masks order edges by direction and then by the increasing lower endpoint. The extension letter is a pair of masks `(matching, opposite)`. The matching mask uses the bits of the root vertices and the opposite mask uses the root edge order. An isometry permutes both masks and the root edges at the same time.

The packed four-face catalogue `parent.zip:full_masks.bin` uses a different order. Its first eight bits join the two layers in direction zero, followed by the twelve edges of the bit-one layer and the twelve edges of the bit-zero layer, using direction order within each layer. Its unsigned 32-bit masks are least masks under the 384 isometries in that packing. Catalogue indices start at zero. The conversion from the direction order to this packing is `packed_positions()` in `parent.zip:verify_fourroots.py`.

The three functions f₀, f₁ and f₂ use `parent.zip:q128.bin`, `parent.zip:q128-first.bin` and `parent.zip:q128-second.bin`, respectively. Each is a sum of the edge density and two kernel averages. The first average is over the 24 root squares and the common labellings taking a square to its canonical root mask. The second is over the 16 root vertices and the three partitions of the directions into pairs. The evaluated entry uses the two extensions in that common frame. `parent.zip:exact.cpp` specifies the block and flag ordering, reads the integer matrices at scale 2⁶², checks their reconstruction from the factor and cubic data, and outputs the ceiling of 2⁴⁶ fᵢ for every packed mask. The companion factor files are `factors.bin`, `factors-first.bin`, and `factors-second.bin` in the same archive, with the copositive and cubic rules in `cop_terms_general.txt` and `cubic_terms.txt`.

For a three-face R of a four-face F, the vector b_(R,F) uses `parent.zip:arm_factors.txt`. The file starts with `ARM_FACTORS_V1 99`. For each canonical square-free Q3 mask in increasing order it provides a rank, then 256 rows in matching-mask order. Use the row at the least matching mask among isometries taking R to its canonical root. This vector uses no opposite-face bits. The exact lookup and squared gaps are in `parent.zip:arms.hpp` and `parent.zip:arm_integer.cpp`.

The vector v_(R,F) uses `parent.zip:gamma-factors.txt`. Its header gives the three mixture parameters a,b,d, the rank 18, and the number of rows. The next line gives the 18 nonnegative weights for the inner product. Each row gives a key `(root << 20) | (matching << 12) | opposite` and an 18-entry integer vector. The key uses the order of the three-face edges and vertex bits above. All isometric copies of a marked row have the same vector, and extensions outside these classes use zero. This is the lookup in `parent.zip:rare_scorer.hpp`.

Appendix C.1 defines the integer five-face score γ₅ from these functions and vectors, including the direction-independent rounding. Its seven-face sum is Γ(J) = 2 Σ γ₅(J[F]), over the 84 coordinate five-faces of J. The factor two is the number of six-facets containing any one of these five-faces. The score can be evaluated without the high-score catalogue. `parent.zip:rarevalue7.cpp` evaluates it directly on a given seven-face mask. The `all` replay rebuilds the high-score catalogue and matches it to `frontier.json`. [`verify_deeper_transfer.py`](tools/verify_deeper_transfer.py) dispatches the original enumeration through `parent.zip:verify_gamma.py`.

## Pointwise charge and root bounds

Each row of `kernel.json` is `[k, canonical-root-mask, sorted-letter-list, weight]`. To evaluate a root with distinct letters, minimize the sorted list over the transports to the least root mask. Use its stored weight or zero if the key is missing. Roots with a repeated letter contribute zero. For k=1,…,5, average these weights over the coordinate k-faces of J. Add the average of the `direct_four` fees in `local.json` over its 280 coordinate four-faces, using the least direction-order mask of each restriction and defaulting to zero. This defines the charge A(J). `direct_charges` in [verify_deeper_transfer.py](tools/verify_deeper_transfer.py) reconstructs these rational values and tests Γ(J) ≤ B + tA(J) on the high-score catalogue.

For the mean charge, fix a canonical root b of dimension k, let q=7−k, and use the same frame for all its extension letters. Consider the hyperedges E consisting of q distinct letters that carry a positive weight in this frame, including their simultaneous root-stabilizer images. Join two letters if they occur together in such a term. The simplex reduction in Appendix C.3 bounds the root polynomial by considering maximal cliques of this graph. `parent.zip:marked_flags.py` reconstructs these hyperedges and cliques from `basis.json`, `local.json:weights`, and `local.json:permitted`. The independently counted kernel in the replay must agree with `kernel.json`.

Here is the finite rule for pₖ(b), the upper price of the root polynomial. On a clique of r letters, set D=q!/q^q and L=q! binom(r,q)/r^q. Write wᵢ for the weights on its terms. A common level a≥0 gives the bound

    L a + D max(max_i (w_i−a)_+, (1/2) sum_i (w_i−a)_+).

The verifier takes the minimum over 0, the weights, and the breakpoints of the two piecewise linear remainder bounds. A listed grouping can also give a smaller bound. Each group comprises terms appearing in a product of q disjoint class masses, hence their probabilities sum to at most D. Groups come from terms sharing q−1 letters or from transversal terms of a partition into q classes. The latter groups are generated by `partite_groups` in `parent.zip:marked_flags.py`. The `group_charges` field supplies a common level and nonnegative amounts g_j for these groups, indexed by dimension, root mask, and the lexicographically ordered support clique. Replace each remainder by `(w_i−a−Σ_{j:i∈group_j} g_j)_+` and add `D Σ g_j` to the bound. This decomposition is an upper bound even when groups overlap. Take the smaller valid bound on each clique, then the maximum over the cliques. Roots with no terms have price zero. All these operations use rational arithmetic.

## Four-face price and compatibility

The nonnegative lookup `local.json:cover` spreads a five-root price over its four-facets. The verifier checks that the sum of the ten `cover` entries on each charged five-root is at least ten times p₅ of that root. The direct fees and cover use canonical masks in direction order, with zero defaults. The four-face function U is the sum of:

1. The mean of the ceilings of p₁ on the 32 edges.
2. The mean over the eight three-facets of the ceiling of p₃ plus the average p₂ on its six squares, with that average inside the ceiling.
3. The ceiling of p₄, the direct fee and the cover entry at the four-face itself.

The refined integer price is h/(32S₀) = U + λ₀ ceiling(S₀ f₂)/S₀ − (s+λ₀)e/32 + Σ cⱼ, with the parameters and scaling in Appendix C.3. The `coeff` field of `local.json` gives λ₀ and the zero coefficient of the unused mixed score. The correction functions cⱼ are specified by the following fields. Each yields an integer value for the packed four-face mask, in the same units as U.

| Field | Evaluation in the release archive |
| --- | --- |
| `primary_blocks` | `parent.zip:build_primary_components.py` builds the seven signed component tables. The contribution of a coefficient k and its rounded component x is `ceil(k*x/S₀)`. The seven tables separate the six root blocks and the cubic term. |
| `vertex_moments` | `parent.zip:vertex_moments.py` evaluates the falling-factorial polynomials at the four local incident directions. |
| `edge_triplets` | `parent.zip:edge_triplets.py` checks the eight-direction histograms, and `edge_triplets.cpp` evaluates the three-direction terms. |
| `square_cuts`, `labelled_square` | `parent.zip:square_moments.py`, `shared_square.py`, and `square_moments.cpp` evaluate the unordered and labelled square terms. |
| `corner_pairs`, `tree_cuts` | `parent.zip:corner_cuts.py`, `corner_pairs.cpp`, `tree_four_cuts.py`, and `tree_four.cpp` evaluate the rooted corner and tree terms. |
| `edge_link` | `parent.zip:edge_link_prices.py`, `edge_link_views.cpp`, and `edge_link_cost.cpp` evaluate the retained- and missing-edge adjacency corrections. |

The sum of these integer corrections contributes to h/(32S₀) in the same units as U. [verify_full_four_exact.py](tools/verify_full_four_exact.py) implements the formula and writes the unrounded h values as signed 128-bit integers in packed-catalogue order. The `delta` replay checks that vector against `delta.json` and uses it to evaluate the six-face price bound in Appendix C.3.

The distinguished four-face types are the 2,662 zero-based indices in `local.json:palette`. Order the other types by decreasing h, breaking ties by increasing catalogue index. The rank-129 price is the first value below the budget of 128 base types, counting positions starting at one. It is a valid bound on the prices of all unscanned bases past that budget. For a fixed base outside the palette, the other eight adjacent four-faces share the same joining matching. [five_exterior_matching.cpp](tools/five_exterior_matching.cpp) evaluates this common-matching bound using the mask and matching keys in [facet_matching_keys.hpp](tools/facet_matching_keys.hpp).

The selected five-face list is `local.json:six_palette`. Its entries are one-based indices in the sorted list of distinct histograms of four-facet types of five-faces wholly in the palette. `fast-local/verify_face_palette.py` reconstructs that list and supplies the selected labelled seeds. `parent.zip:verify_six_palette.cpp` enumerates the compatible six-face histograms over those seeds. A six-face with a five-facet outside the list is bounded using one V₅ and eleven U₅ contributions; a six-face wholly in the list is checked by the histogram enumeration. In either case every coordinate four-face is counted twice in the twelve five-facet sums.
