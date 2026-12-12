# A computer-assisted proof of ex(Q₈, C₄) = 682

**Working proof for independent review.** The [earlier paper](https://arxiv.org/abs/2611.27284v2) gives the interval 682–683. The new step rules out a 683-edge graph. This directory contains the complete argument and the files for replaying its finite checks. The claim awaits independent review and has no proof-assistant formalization.

**[中文合订本 PDF · 64 页](proof-zh.pdf)**　可直接批注。第 3 页起为总证明，第 8 页起为末步分配。

**中文审阅入口**　请先读[证明正文](global683/SYNTHESIS.md)和[最后两档的分配及覆盖](global683/FIFTH.md)。正文第六节列出各引理的核验入口。建议重点检查各分支的前提、同一面是否可能重复分配，以及每个假想反例能否落入相应公式。下方[复算命令](#verification)中，第一条 Python 命令只做快速检查，带 `all` 的命令重放全部有限证明。

## Reading the argument

The [printable PDF](proof-zh.pdf) collects all 26 Chinese notes with a linked table of contents. Its code links point to the underlying source commit. The links below open the Markdown proofs and generators.

1. **Construction.** The [682-edge witness](v2_diagnosis/control682.edges) is identical to the [original edge list](https://github.com/zhelizhou/hypercube-c4/blob/da9b980eab4ab417d31534ca9fc524025435a31a/q8/witness-682.edges). Of the 1,792 coordinate squares, 301 have one retained edge and 1,491 have three. [A 256-bit potential](global683/lower.py) reproduces every edge. Every 4-cycle in the cube is a coordinate square.
2. **Counting empty squares.** Write $m$ for the number of retained edges. For each missing edge $e$, let $t_e$ count incident empty squares and $b_e$ count incident squares retaining just two opposite edges. A *centre* is a missing edge with both endpoints of degree five and $(t_e,b_e)=(2,3)$. Let $M$ count centres and put $U=\sum_{e:\,t_e=0} b_e$, $m'=M-U$. Sections I–II of the [main proof](global683/SYNTHESIS.md) give nonnegative square and vertex terms satisfying

```math
\sum_{q\text{ empty}} D(q)+4\sum_x V(x)=2m'-4(3m-2048).
```

   Check the [corner payments](global683/INTERVAL.md) and the [integer bounds on four-dimensional faces](global683/caps/PROOF.md). Extending a graph to an inclusion-maximal one first gives $m\le683$. At equality, $M\le7$ and $m'\le6$.

3. **Reduction to two cases.** Review how [shared payments](global683/COALITION.md) are counted when [zero](global683/CLEARED.md) or [one](global683/SPARE.md) unit remains. The [pure case](global683/PURE.md), the [degree restrictions](global683/OUTSIDE.md), the [degree-three exclusion](global683/review/DEGREE_REVIEW.md) and the [component argument](global683/COMPONENT.md) force degrees 4–6, at least one degree-four vertex, and $m'\ge4$. The [last integer bounds](global683/caps/FOUR.md) exclude $m'=6$. The last table is used only once the hypotheses imply a unique degree-four vertex.
4. **Simultaneous allocation.** In the [final argument](global683/FIFTH.md), the unit is rescaled by 30. A centre is active if each of its three opposite missing edges occurs in an empty square. There are $A\ge m'$ active centres. Of these, $a\ge6-m'$ have two empty squares with zero $D$. Under **one common allocation**, the required payments exceed the available amounts in both cases.

| $m'$ | Maximum number of degree-four vertices | Available | Required, including amounts reserved in advance |
|---:|---:|---:|---:|
| 4 | 5 | 120 | $\ge 30A+a\ge122$ |
| 5 | 3 | 180 | $\ge 36A+a\ge181$ |

The [first 144 refutations](global683/foundation.sh) support the reductions. The [last 41](global683/FIFTH.md#对应到反证的清单) test 11 cases for a centre with one deficient square and 30 cases for one with two. These cases may overlap. For validity, **every hypothetical counterexample must extend to a satisfying assignment of at least one formula**. Audit the [normalizations](global683/check_final.py), [assignment argument](global683/FIFTH.md#从反例图到子句赋值) and [payment encoding](global683/fifth.py) alongside the refutations. DRAT replay checks unsatisfiability of the generated formulas. The mathematical reduction supplies the implication from a graph to those formulas.

## Verification

The entire package is under `q8/exact-682/`. It runs offline and needs no files from the other results, earlier releases, SAT solvers or numerical optimizers. A complete checkout includes 185 compressed DRAT files (about 717 MiB).

```sh
git clone --depth 1 --single-branch --branch review/q8-682 https://github.com/zhelizhou/hypercube-c4.git
cd hypercube-c4/q8/exact-682
```

From this directory, **quick checks** need only Python 3.10+ with assertions enabled. They hash the 109 non-trace replay inputs, check the certificate index, verify the witness and run the symmetry and allocation checks. This skips the price computations and DRAT replay.

```sh
python3 -BS verify.py
```

**Full replay** uses Bash, Python, GCC and G++ with C++20 support on Linux. Tested with CPython 3.14.4 and GCC/G++ 15.2. Allow several GiB of RAM and temporary space. The scripts use up to four worker processes and compile the bundled [drat-trim](global683/drat-trim.c) in a temporary directory.

```sh
sha256sum -c SHA256SUMS
python3 -BS verify.py all
```

The second command checks all [294 replay inputs](global683/verified/inputs.txt) and runs [proof.sh](global683/proof.sh). The line `The 683 case remains open.` is the end of the preliminary interval lemma. The complete run covers eight integer price tables and all 185 refutations. Look for the final two lines

```text
All finite checks in SYNTHESIS.md passed.
Verified all 185 DRAT refutations (144 initial and 41 final).
```

For individual checks in the Chinese appendices, work in `global683/`. Replace `/tmp/rsi-drat` in the examples with the path to your own build of `drat-trim.c`, as in [foundation.sh](global683/foundation.sh).

Compare the [uninterrupted run of `python3 -BS verify.py all`](global683/verified/replay.txt) with the [certificate index](global683/verified/certificates.txt). Each certificate passed once in this run. Worker order and timings may vary. To compare the generated DIMACS bytes for the last 41 cases, run the optional diagnostic below. A match produces no diff.

```sh
python3 -BS global683/formula_hashes.py | diff - global683/verified/dimacs.txt
```

To check the two hashes on the PDF cover, run these commands in order from this directory. The first hashes the 26 Markdown entries in the manifest. The second hashes the list of computational inputs.

```sh
grep '  global683/.*[.]md$' SHA256SUMS | sha256sum
sha256sum global683/verified/inputs.txt
```

<details>
<summary>Read the proof and run quick checks without downloading the traces</summary>

In a fresh directory with a recent Git, use a partial clone and sparse checkout.

```sh
git clone --filter=blob:none --no-checkout --single-branch --depth 1 --branch review/q8-682 https://github.com/zhelizhou/hypercube-c4.git
cd hypercube-c4
git sparse-checkout set --no-cone '/.gitattributes' '/q8/exact-682/' '!*.gz'
git checkout
cd q8/exact-682
python3 -BS verify.py
```

For a full replay later, run `git sparse-checkout set --no-cone '/.gitattributes' '/q8/exact-682/'` at the repository root, then use the full commands above.

</details>
