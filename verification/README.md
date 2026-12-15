# Computations in the revised manuscript

[Paper](../paper/hypercube-c4.pdf) · [Numerical rows from the PDF](tables.tsv) · [Finite replay](../verify.py) · [Asymptotic replay](../asymptotic/README.md)

## Matching the paper to the data

The [numerical extract](tables.tsv) records the PDF page, table or appendix, row key and values in print order. The [reader](paper_tables.py) checks the SHA-256 digests of both the PDF and the extract. All ordinary replay commands use these files and need no PDF library. To independently extract all 39 rows and check the three archive links printed in the PDF, run `python3 verification/paper_tables.py` in an environment with PyMuPDF installed.

| Reference | Meaning of the values in the extract |
| --- | --- |
| Table 1, p. 2 | The first three rows cover dimensions 1–10. The last row has entries for 7–10. |
| Table 2, p. 7 | For each edge count, the two possible star counts followed by the minimum. |
| Table 3, p. 8 | Each upper bound at 683 edges. Row 1 also gives the coefficient of the difference from 683. |
| Appendix B.8, p. 22 | The six triples of integer maxima, followed by the three loss minima in the order printed. |
| Table 7, p. 22 | For each key, the range, the number of variables and the number of clauses. |
| Table 8, p. 25 | Ten parameters of the density argument, including the rational multiplier. |

The paper links to the [seven-cube ZIP](../q7/q7-304-review.zip) on page 7 and the [eight-cube ZIP](../q8/q8-analytic-v4.zip) on page 20. Both files match the copies at [the revision cited by the paper](https://github.com/zhelizhou/hypercube-c4/tree/fd026ea41dec35bbe1c370c269fed697a97a6aa7). The [density certificate](https://github.com/zhelizhou/hypercube-c4/releases/download/q8-asymptotic-artifacts-v0.1/asymptotic-certificate.zip) on page 24 is a separate release asset.

## Finite proofs

Run `python3 -BS verify.py check` from the repository root to compare the published numerical rows with recorded outputs. Run `JOBS=2 python3 -BS verify.py finite` for a fresh finite replay. This extracts the two fixed archives into a temporary directory, runs the checks below and compares the new outputs with the manuscript. See the [seven-cube](../q7/) and [eight-cube](../q8/) instructions for individual checks.

| Paper | Input and computation | Recorded result |
| --- | --- | --- |
| Section 1, Table 1 | [Integer bounds and square checks](../bounds/verify.py) with [Q₇](../q7/witness-304.json), [Q₈](../q8/witness-682.edges), [Q₉ and Q₁₀](../bounds/witnesses/) | [Four graphs and dimensions 7–16](table1.txt) |
| Lemma 4.1, Table 2, Appendix A | `q7-304/slice.cpp` enumerates both recursions. `compare.py` checks the orbits and labelled counts. `lower.py` checks Minamoto's graph. | [Enumeration](run.txt) and [checks](q7.txt). Minimum 80, attained at (130,155) and (132,158). |
| Lemma 5.2, Table 3, Appendix B.8 | `analytic/compact/prices.sh` runs the integer maximizations and `analytic/prices.py` checks the losses. | [Six rows and loss comparisons](prices.txt) |
| Lemma 5.5, Table 7, Appendix B.9 | B, `EXa` | [One reconstructed formula and refutation](drat.txt) |
| Lemma 5.6, Table 7, Appendix B.9 | C, `L50R`, `M`, `UT`, `H`, `Zbs` | [Five reconstructed formulas and refutations](drat.txt) |
| Lemma 5.7, Table 7, Appendix B.9 | D, `J1`, `J2u` | [Two reconstructed formulas and refutations](drat.txt) |

Inside the [Q₈ archive](../q8/q8-analytic-v4.zip), the six JSON files in `hypercube-c4-review/q8/exact-682/global683/caps/` are named as follows. The triples are the three maxima printed in Appendix B.8. The last column gives the value at 683 edges.

| Table 3 row | Coefficient file | Maxima | Upper bound |
| ---: | --- | --- | ---: |
| 1 | `folded.json` | 379, 135, 172 | 7.796055390 |
| 2 | `idleBound.json` | 366, 144, 62 | 6.907910037 |
| 3 | `idleD24.json` | 222, 144, 552 | 7.248453302 |
| 4 | `idleOne.json` | 326, 26, 103 | 6.523516753 |
| 5 | `idleTop.json` | 194, 62, 204 | 7.631380864 |
| 6 | `idleFinish.json` | 252, 16, 111 | 6.305668488 |

Each computation considers 90,179 pairs and 13,150,453 marked completions. In `analytic/compact/`, `income.py` constructs the eight formulas using the definitions in `global683/`. The [manifest](manifest.tsv) uses the same keys as Table 7. Match rows by key, since the order in the archive differs from the printed order. The manifest gives the variable count, clause count, CNF hash, compressed size and proof hash for each key. The replay compares each formula with that manifest before invoking the bundled `drat-trim`. The auxiliary `coverage.py` checks the coordinate choices and finite counts. The mathematical reduction to the encoded necessary conditions is in Appendix B.9. The following names locate each case in `analytic/compact/income.py`. Each key has one trace named `analytic/compact/proofs/pay-<key>.bin.gz`.

| Lemma | Table 7 key | Formula constructor | Condition tested |
| --- | --- | --- | --- |
| 5.5 | `EXa` | `small()` | Type 00 below 9 |
| 5.6 | `L50R` | `fifth("L50R")` | Type 00 with an R-request |
| 5.6 | `M` | `fifth("M")` | Ordinary requests, endpoint degrees at least five |
| 5.6 | `UT` | `direct_low()` | Ordinary requests, a degree-four endpoint |
| 5.6 | `H` | `fifth("H")` | Type 01 below 6 when m′ = 5 |
| 5.6 | `Zbs` | `four_low()` | Equality when m′ = 4 |
| 5.7 | `J1` | `pure("J1")` | An L member below 5 |
| 5.7 | `J2u` | `pure("J2u")` | An H member below 16 or failure of the equality condition |

Lemmas 5.1, 5.3, 5.4 and 5.8 have mathematical proofs, using the computed estimates where indicated in Section 5. Table 4 specifies the sharing rules. Tables 5 and 6 give the corner calculations in Appendix B. These tables require no additional SAT instances.

## Density proof

Use the [original certificate and commands](../asymptotic/README.md) for Theorem 1.3. The [score and indexing notes](../asymptotic/proof.md) describe the two mask orders and the input files. The proof uses the same release asset as the preceding manuscript.

| Paper | Material and replay | Checks performed for this revision |
| --- | --- | --- |
| Lemma 6.1, Appendices C.1–C.2 | `parent.zip`, `initial.bin`, `frontier.json`. Mode `all` rebuilds and exhausts the search. | [Rescored](scores.txt) the archived 218,307 five-face records, 37,528 six-face records and 192 exceptional seven-face types. Checked the initial segment hashes and counts. The completeness search was not rerun. |
| Lemma 6.2, Appendix C.3 | `basis.json`, `kernel.json`, `transfer.json`. Mode `flags`. | [Root labellings, charges and the pre-refinement bound](flags.txt) |
| Lemma 6.3, Appendix C.3 | `local.json` and [delta.json](../asymptotic/delta.json). Mode `delta`. | [Exact refinement](delta.txt) over 3,212,821 four-face types, 72,135 five-face rows and 2,965 six-face rows |
| Table 8 and equation (6.4) | [check_scores.py](../asymptotic/check_scores.py) and the certificate archive | [Integer arithmetic and the final rational bound](scores.txt) |

The [earlier audit summaries](2026-11-28/) record the November 28 reconstruction of the five- and six-face catalogues, the comparison of 2,592,200 starting assignments, and the completed seven-face enumeration over 1,293,460,712 nodes. They are historical records. In the six-face comparison the labelled mask sets agreed and the files were not byte-identical.

On December 16, 2026, the finite replay, the archived score check and the `flags` and `delta` modes all exited successfully. The new `flags` and `delta` outputs were byte-identical to [flags.txt](flags.txt) and [delta.txt](delta.txt). This resolves the earlier uncertainty about their exit status. The seven-face completeness search remains covered by the November 28 audit. To regenerate the full catalogue, use the `all` command in [asymptotic/](../asymptotic/).

All of these computations rely on the reductions and coverage arguments in the paper. The logs document what was computed. They do not constitute independent peer review.
