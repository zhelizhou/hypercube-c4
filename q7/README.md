# The seven-cube

Theorem 1.1 of the [paper](../paper/hypercube-c4.pdf) gives f(7) = 304. The upper bound uses one finite lemma, Lemma 4.1. [q7-304-review.zip](q7-304-review.zip) contains the source and reference tables for that lemma, together with the lower-bound check.

From the repository root on Linux or WSL, choose a fresh output directory and run the following with Python 3.11 or later and G++ supporting C++20 and unsigned 128-bit integers.

~~~bash
set -e
python3 -m zipfile -e q7/q7-304-review.zip .replay/q7-current
cd .replay/q7-current/q7-304
g++ -O3 -march=native -std=c++20 slice.cpp -o slice
./slice --dump generated.bin > run.log
diff -u <(grep -v '^mode 0 ' table.log) run.log
python3 -BS compare.py generated.bin --log run.log
python3 -BS lower.py
~~~

Appendix A describes the two recursions. The extra `mode 0` line in the archived table concerns an older obstruction and is omitted in this replay. The 2,156 terminal choices give 299 unmarked six-cube classes. The 21 entries in the count by type reduce to the four rows of Table 2. The minimum of $3e(H)-2S'$ is 80. This proof requires no clausal refutations.

[Minamoto's graph](https://github.com/minamominamoto/c4free-hypercube/blob/d55a01b9b7a64e3b81baca72c216590a9b1b1c41/selected_edges_best.json) is provided as [witness-304.json](witness-304.json). The top-level [verifier](../verify.py) checks agreement with the direction masks in `lower.py`.

The historical discussion in the archive refers to the [earlier manuscript](https://github.com/zhelizhou/hypercube-c4/blob/da9b980eab4ab417d31534ca9fc524025435a31a/paper/hypercube-c4.pdf). The [earlier instructions](README-v2.md) cover `q7/verify.py` and the historical 21-input proof. The current checks are `python3 -BS verify.py finite` from the repository root or the commands above.
