# Eight-dimensional proof

**New proof for review** · [Exact value 682, proof and certificates](exact-682/) · [中文合订本 PDF](exact-682/proof-zh.pdf) · [正文](exact-682/global683/SYNTHESIS.md)

The new proof has a self-contained replay in [exact-682/](exact-682/). The commands and release archives below refer to the earlier interval proof.

## Interval proof in the paper

The [paper](../paper/hypercube-c4.pdf) proves 682 ≤ ex(Q₈, C₄) ≤ 683 in Section 5 and Appendix B. The upper bound combines local six-face exclusions, a rational separation certificate, and a complete four-face maximization.

- [instances/results/](instances/results/) contains the 23 original DIMACS inputs used in the shorter proof and the hole-orbit cover.
- [instances/gate/](instances/gate/) contains the four additional DIMACS inputs and their compressed RUP traces.
- [instances/pricing/](instances/pricing/) contains the parity profiles, root-edge histograms, and parameters for the active inequalities.
- [certificate/](certificate/) contains the exact combination, the final four-face query, and its maximization transcript.
- [tools/](tools/) contains the CNF rebuilders, RUP checkers, exact coefficient reconstruction, and four-face enumerator.
- [proof/](proof/) gives the one-sided six-face argument and the exact formulas for the certificate rows.
- [witness-682.edges](witness-682.edges) gives a 682-edge odd-square witness. Section 1 of the paper gives the attribution for the lower bound.

From the repository root, use Python 3.12 or later to check the witness, regenerate the parity profiles and root-edge histogram orbits, and check the rational inequality against the saved enumeration:

~~~bash
python3 q8/verify.py
~~~

Download the [Q₈ trace archive](https://github.com/zhelizhou/hypercube-c4/releases/download/q8-asymptotic-artifacts-v0.1/q8-traces.tar.gz) and [pricing inputs](https://github.com/zhelizhou/hypercube-c4/releases/download/q8-asymptotic-artifacts-v0.1/q8-pricing-inputs.tar.gz) into `.artifacts/`. The full replay uses Bash, a C++17 compiler available as `g++`, and the Python dependencies in [requirements.txt](requirements.txt). It can run on Linux, WSL, or macOS with these dependencies.

~~~bash
python3 -m venv .replay/q8-env
.replay/q8-env/bin/python -m pip install -r q8/requirements.txt
.replay/q8-env/bin/python q8/verify.py all --out .replay/q8
~~~

The modes `q6`, `reconstruct`, and `q4` check the three stages separately. `q6` rebuilds the 27 formulas and checks 4,578,141 RUP additions. It reads the 23 original traces from the release archive and the four additional traces from `instances/gate/`. `reconstruct` rebuilds both final query files from 356 equality rows and 83 active inequality rows. `q4` enumerates 13,150,453 legal marked completions, obtains the raw maximum −37,440, and checks the strictly positive rational separation margin. Only `reconstruct` and `all` need NumPy and SciPy.

The release archive also includes the two traces used by the earlier six-face argument.

The arithmetic check with the saved transcript is distinct from running the enumerator. Use `all` for the combined reconstruction, maximization and refutation replay. The derivations connecting the encoded checks to the theorem are in the paper and the proof notes.
