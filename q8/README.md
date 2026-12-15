# The eight-cube

Theorem 1.2 of the [paper](../paper/hypercube-c4.pdf) gives f(8) = 682. The [proof archive](q8-analytic-v4.zip) contains the integer prices, formula generators, eight compressed refutations, a DRAT checker, the lower-bound graph and supporting notes. The English reductions and formula descriptions are in Section 5 and Appendix B. The additional notes in the archive are in Chinese.

Use Linux or WSL with Python 3.11 or later, Bash, GNU tools, GCC and G++ supporting C++20. No SAT solver or third-party Python packages are required. From the repository root, use a new extraction directory.

~~~bash
set -e
python3 -m zipfile -e q8/q8-analytic-v4.zip .replay/q8-current
cd .replay/q8-current
JOBS=2 bash analytic/compact/replay.sh
~~~

To check individual parts, run the following commands from the extraction directory.

| Claim in the paper | Command |
| --- | --- |
| Lemma 5.2, Table 3 and Appendix B.8 | `bash analytic/compact/replay.sh prices` |
| Lemma 5.5, range B | `bash analytic/compact/replay.sh drat EXa` |
| Lemma 5.6, range C | `JOBS=2 bash analytic/compact/replay.sh drat L50R M UT H Zbs` |
| Lemma 5.7, range D | `JOBS=2 bash analytic/compact/replay.sh drat J1 J2u` |

Each DRAT command reconstructs the requested formulas, checks their SHA-256 digests against `analytic/compact/manifest.tsv` and verifies the corresponding refutations. The `cnf` mode stops after reconstructing the formulas. The mathematical implications from counterexamples to satisfying assignments are in Appendix B.9. See the [verification index](../verification/README.md) for the row names and reference outputs.

The graph [witness-682.edges](witness-682.edges) has 301 squares with one edge and 1,491 with three. Page 13 calls this file `control682.edges`. Its full path in the archive is `hypercube-c4-review/q8/exact-682/v2_diagnosis/control682.edges`. The top-level verifier checks that the two copies are byte-identical.

The [earlier instructions](README-v2.md) cover `q8/verify.py` and the former upper bound of 683. The current proof is self-contained in the linked ZIP.
