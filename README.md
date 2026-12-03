# C4-free subgraphs of hypercubes

## Current results

Here ex(Qₙ, C₄) is the maximum edge count of a four-cycle-free subgraph of the n-dimensional hypercube.

The [paper (PDF)](paper/hypercube-c4.pdf) ([arXiv:2611.27284](https://arxiv.org/abs/2611.27284)) contains the three proofs and a diagram of their dependencies in Figure 1.

| Case | Result | Verification materials |
| --- | --- | --- |
| Q₇ | ex(Q₇, C₄) = 304 | [Q₇ certificate and replay](q7/) |
| Q₈ | 682 ≤ ex(Q₈, C₄) ≤ 683 | [Q₈ certificate and replay](q8/) |
| Asymptotic | Limiting edge density < 0.59088405 | [Asymptotic certificate and replay](asymptotic/) |

Each result directory identifies the relevant part of the paper and gives replay instructions. Large inputs and proof traces are available in the [Q₇ release](https://github.com/zhelizhou/hypercube-c4/releases/tag/q7-artifacts-v0.1) and the [Q₈ and asymptotic release](https://github.com/zhelizhou/hypercube-c4/releases/tag/q8-asymptotic-artifacts-v0.1).
