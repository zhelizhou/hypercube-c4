# C4-free subgraphs of hypercubes

## Q₈ proof for review

This branch contains a [computer-assisted proof of ex(Q₈, C₄) = 682](q8/exact-682/). The new argument rules out 683 edges. The [printable Chinese proof](q8/exact-682/proof-zh.pdf), [Markdown text](q8/exact-682/global683/SYNTHESIS.md), [last case split](q8/exact-682/global683/FIFTH.md) and [replay instructions](q8/exact-682/#verification) are available for independent review.

## Results in the existing paper

Here ex(Qₙ, C₄) is the maximum edge count of a four-cycle-free subgraph of the n-dimensional hypercube.

The [paper (PDF)](paper/hypercube-c4.pdf) ([arXiv:2611.27284](https://arxiv.org/abs/2611.27284)) contains the three proofs and a diagram of their dependencies in Figure 1.

| Case | Result | Verification materials |
| --- | --- | --- |
| Q₇ | ex(Q₇, C₄) = 304 | [Q₇ certificate and replay](q7/) |
| Q₈ | 682 ≤ ex(Q₈, C₄) ≤ 683 | [Q₈ certificate and replay](q8/) |
| Asymptotic | Limiting edge density < 0.59088405 | [Asymptotic certificate and replay](asymptotic/) |

Each result directory identifies the relevant part of the paper and gives replay instructions. Large inputs and proof traces are available in the [Q₇ release](https://github.com/zhelizhou/hypercube-c4/releases/tag/q7-artifacts-v0.1) and the [Q₈ and asymptotic release](https://github.com/zhelizhou/hypercube-c4/releases/tag/q8-asymptotic-artifacts-v0.1).
