# C₄-Free Subgraphs of Hypercubes: A Density Bound and Exact Turán Numbers for Q₇ and Q₈

[Revised paper (PDF)](paper/hypercube-c4.pdf) · [Proofs and verification by lemma](verification/README.md) · [Earlier preprint](https://arxiv.org/abs/2611.27284v2)

Write `f(n)` for the maximum number of edges in a subgraph of the n-dimensional cube containing no four-cycle. The revised manuscript gives the following results.

| Dimension | Result | Where to check it |
| --- | --- | --- |
| 7 | f(7) = 304 | [Sections 3–4 and Appendix A](q7/) |
| 8 | f(8) = 682 | [Section 5 and Appendix B](q8/) |
| 9 | 1532 ≤ f(9) ≤ 1534 | [Table 1 and the nine-cube graph](bounds/) |
| 10 | 3328 ≤ f(10) ≤ 3410 | [Table 1 and the ten-cube graph](bounds/) |
| Limit | Limiting edge density < 0.59088405 | [Section 6 and Appendix C](asymptotic/) |

Table 1 compares the finite results with bounds derived from other authors' work. Its upper bounds for dimensions 9 and 10 count eight-dimensional faces directly. The [comparison notes](bounds/) give the source and integer evaluation for dimensions 7 through 16.

## Reproduce the finite checks

The [Q₇ archive](q7/q7-304-review.zip) and [Q₈ archive](q8/q8-analytic-v4.zip) are included in this repository. From the repository root on Linux or WSL, use Python 3.11 or later, Bash, GNU tools, GCC and G++ with C++20 support. Keep assertions enabled.

~~~sh
python3 -BS verify.py check
JOBS=2 python3 -BS verify.py finite
~~~

The first command checks the four graphs, the integer bounds in Table 1 and the two archive hashes. It compares the remaining finite outputs with the [numerical rows extracted from the PDF](verification/tables.tsv). Both the PDF and its extracts are checked by SHA-256. The second reruns the six-cube enumeration, all six local price calculations and the eight DRAT checks in a temporary directory. Set `JOBS=1` to check one refutation at a time. Both commands work offline. The [density proof](asymptotic/) uses a separate release asset.

The [verification index](verification/README.md) maps each computational lemma to the corresponding archive, program and output. The checks work with the published PDF alone as the manuscript input.

The earlier finite verification instructions remain available for [Q₇](q7/README-v2.md) and [Q₈](q8/README-v2.md). The revised finite proofs use only the two archives linked above. Independent review of the mathematical reductions is welcome.
