# Asymptotic density bound

The [paper](../paper/hypercube-c4.pdf) proves π□(C₄) < 0.59088405 in Section 6 and Appendix C. The exact upper bound is

`1343679757496581533352481684378126094658341227 / 2274015964536436467441097889738480438361456640`.

- [delta.json](delta.json) records the refined intercept, the incidence computation, and the final rational bound.
- [proof.md](proof.md) specifies the score, charge, and price lookups and the correspondence between the paper and verifier.
- [tools/](tools/) contains the catalogue replay entry point and the exact five-face compatibility checker.
- The [certificate archive](https://github.com/zhelizhou/hypercube-c4/releases/download/q8-asymptotic-artifacts-v0.1/asymptotic-certificate.zip) contains the high-score catalogue and charge data at its root. The nested `parent.zip` contains `q128.bin`, `gamma-factors.txt`, the other integer scoring inputs, and the supporting enumeration source.

Save the certificate archive as `.artifacts/asymptotic-certificate.zip`. From the repository root, run the following on Linux or WSL with Python 3.12 or later and `g++` with C++20 and OpenMP support:

~~~bash
OMP_NUM_THREADS=3 python3 asymptotic/verify.py all --out .replay/asymptotic
~~~

The full replay rebuilds the small-face catalogues, regenerates and exhausts the seven-face search frontier, checks the charges, and applies the exact five-face refinement. It can take several hours and needs several gigabytes of free disk space, including temporary space in `/var/tmp`. The `flags` mode checks the rooted charges and the intercept before refinement. The `tail` mode replays completion from the archived seven-face starting assignments, and `seven` regenerates those assignments from the archived six-face catalogue. The `delta` mode independently reruns the final refinement against the saved earlier data. Use a new `--out` directory for each run.

For a shorter check using the archived catalogues, run the following from the repository root after downloading the same asset.

~~~bash
OMP_NUM_THREADS=3 python3 -B asymptotic/check_scores.py .artifacts/asymptotic-certificate.zip
~~~

This [supplementary check](check_scores.py) verifies the archive SHA-256 digest, recomputes the archived five-, six- and seven-face scores, checks the hashes of the initial search segments and compares the Table 8 arithmetic with the [numerical rows from the PDF](../verification/tables.tsv). It assumes catalogue coverage. The full replay above establishes coverage by enumeration. GCC may warn about the renamed, unused entry point in the archived file `high5.cpp` when it is included by the scoring programs.
