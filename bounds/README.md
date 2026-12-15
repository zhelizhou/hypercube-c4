# Table 1

For n ≤ 6 the published exact values and references are given in Section 1. For n = 7, 8, 9, 10 the comparison row uses the count of three-stars in [F. R. K. Chung, *Subgraphs of a hypercube containing no small even cycles*, Lemmas 4 and 5, pp. 280–281](https://fanchung.ucsd.edu/mypaps/fanpap/140hypercubecycles.pdf#page=8). We computed the integers below from that count. They are a specified literature comparison, without a claim of priority or optimality among all published estimates.

In a square-free graph each three-face has at most two full three-stars. Each such star is counted once. Put $h(d)=4\binom d3$ and $c=\binom n3$. The mean of $h(d_v)$ is at most $c$. Choose $k$ with $h(k)\le c<h(k+1)$. Because the successive differences of $h$ are nondecreasing, the line through its values at $k$ and $k+1$ lies below $h$ at every integer degree. The comparison bound is

$$
\left\lfloor 2^{n-1}\left(k+\frac{c-h(k)}{h(k+1)-h(k)}\right)\right\rfloor.
$$

Counting incidences with all eight-faces gives $\binom{n-1}{7}f(n)\le 682\binom n8 2^{n-8}$. The direct estimate in the last column uses a single floor after this division.

| n | Chung, evaluated at integer degrees | Direct count of eight-faces |
| ---: | ---: | ---: |
| 7 | 306 | — |
| 8 | 691 | 682 (Theorem 1.2) |
| 9 | 1553 | 1534 |
| 10 | 3413 | 3410 |
| 11 | 7472 | 7502 |
| 12 | 16286 | 16368 |
| 13 | 35035 | 35464 |
| 14 | 75320 | 76384 |
| 15 | 160995 | 163680 |
| 16 | 342243 | 349184 |

Table 1 retains dimensions through 10. In dimensions 11–16 the star estimate is smaller. The lower bounds use the constructions cited in the paper, including the [edge lists and sources for dimensions 9 and 10](witnesses/).

Run `python3 -BS bounds/verify.py` from the repository root. It recomputes these estimates and checks the three rows of Table 1. It also counts the edges and tests every coordinate square in each graph in dimensions 7 through 10. The numbers through dimension 6 are checked against the list of cited exact values. [Recorded output](../verification/table1.txt).
