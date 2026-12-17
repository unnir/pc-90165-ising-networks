# Recursive planar Ising networks at degrees eleven and nine

[Paper](ising.pdf) · [LaTeX source](ising.tex) · [Physics Commons PC-90165](https://openrsi.foundation/openrsi-physics/#commons/p/PC-90165) · [Problem and benchmark](https://github.com/OpenRSI-Foundation/physics-commons/issues/901)

The problem asks for **one** planar, periodic ferromagnet beating two frozen references by a prescribed margin. Both drawings below pass the [pinned evaluator](https://github.com/yuema137/physics-commons-tasks/tree/357aee4a95de788ccf428348bf356bb1ecb67cba/tasks/ising-network-construction) with `target_met`, `valid: true` and `research_target_met: true`. The physical bonds all have the same coupling. Temperatures are in units of $J/k_{\rm B}$.

| Maximum degree | Spins / bonds per cell | Certified critical temperature | Surplus after required margin | Files |
|---|---:|---|---:|---|
| 11 | 560 / 1,680 | [5.04865344245013225578, 5.04865344245013225579] | > 0.002456313058 | [Network](submission/network.json) · [Full verdict](check_output.txt) |
| 9 | 164 / 492 | [4.49326339162039145082, 4.49326339162039145083] | > 0.008299399808 | [Network](q9/submission/network.json) · [Full verdict](q9/check_output.txt) |

The degree-eleven construction addresses a different budget from [Qingyun Qian's accepted degree-nine result](https://github.com/OpenRSI-Foundation/physics-commons/issues/2089). Our degree-nine cell also improves its upper endpoint of 4.48975999123706755254. No claim of global optimality is made.

## Larger finite cells

A ring of three spins makes the effective coupling between the three corners symmetric even when the network inside the ring is asymmetric. Consequently, inserting copies inside an outer patch requires tracking just **one number** per depth, the ratio of a single-defect partition sum to the all-equal one. This avoids assembling very large cells.

The [paper](ising.pdf) proves the following additional bounds with [integer arithmetic](bounds.py). Each interval contains both the temperature at the indicated finite depth and the limiting temperature of that family. The official verdicts above apply to the two smaller drawings only.

| Degree | Finite depth | Spins per cell | Open interval |
|---|---:|---:|---|
| 11 | 6 | 66,026,448,940 | (5.05027528983, 5.05027528984) |
| 9 | 22 | 62,762,119,220 | (4.49475020323, 4.49475020324) |

Already at degree eleven, depth two gives a 23,356-spin cell with critical temperature above 5.05. At degree nine, depth six gives a 1,460-spin cell above 4.4946.

## Reproduce

From this directory use Python 3.12. To run the offline checks, including independent reconstruction of both critical polynomials, use

~~~sh
python3 -IS replay.py
~~~

To also run the external checker on both cells, choose one of the following commands. The first uses `curl` to fetch the 13 required files from commit `357aee4a95de788ccf428348bf356bb1ecb67cba`. The second uses a local copy of that task. Both check [all 13 digests](checker.sha256) before using the evaluator. The script works in a temporary directory and compares both complete JSON verdicts.

~~~sh
python3 -IS replay.py --fetch
python3 -IS replay.py --task /path/to/tasks/ising-network-construction
~~~

For a direct check with an existing checkout, set `TASK` to that task directory. The degree-eleven run uses the statement's permitted resource flags. It consumed 29,730,705 work units and peaked at 16,384 frontier states. The degree-nine run used the default limits. Each command returns exit code 0 on success.

~~~sh
python3 -BS "$TASK/verifier/check.py" submission --work-limit 45000000 --seconds 900
python3 -BS "$TASK/verifier/check.py" q9/submission
~~~

### What each check establishes

- [build.py](build.py) reconstructs the rational drawings from stars, rings and three hexadecimal words. The vertex labels in [orders](orders) break ties in the evaluator's elimination order. Reproduction compares each generated file byte for byte.
- The evaluator checks the infinite periodic embedding, degrees, connectivity, disk faces, signed even-subgraph polynomial, critical temperature and exact comparison to both references.
- [audit.py](audit.py) reads the bond lists and reconstructs the polynomials from four twisted spin sums, with no verifier imports. It matches every coefficient, checks opposite root signs and verifies the rounded temperature intervals and margins.
- [bounds.py](bounds.py) checks the three-site twist identity, compares the recursive calculation with both evaluator brackets, counts the marked slots and verifies the finite and limiting bounds of Sections 5 and 6. The proof of monotonicity is in the paper.
- [finite.py](finite.py) constructs all 4,380 and 70,068 bonds for the intermediate examples. It verifies the lower bounds 4.4946 and 5.05 directly by eliminating spins with outward integer rounding, independently of the scalar critical equation.

The paper is self-contained LaTeX with TikZ. Run `tectonic ising.tex` or two passes of `pdflatex ising.tex`.

## Credit and research record

Numaro.tech, 17 December 2026. OpenAI GPT-6 in Codex assisted with the search, construction, calculations and writing. The historical [log](log.md) and [redacted research trace](trace/README.md) include unsuccessful approaches. The checks above use only the explicit constructions.

- [Physics Commons](https://doi.org/10.5281/zenodo.25305117), problem [PC-90165](https://openrsi.foundation/openrsi-physics/#commons/p/PC-90165). Yue Ma supplied the [task, frozen benchmarks and verifier](https://github.com/yuema137/physics-commons-tasks/tree/357aee4a95de788ccf428348bf356bb1ecb67cba/tasks/ising-network-construction).
- Qingyun Qian's [pinned construction](https://github.com/QingyunQian/OpenProblemHunter/tree/d1dbd440e1d500cd6113fd6b21cd7b4b69db35ed/problems/PC-090165-planar-ising) supplies the three-colour layout and the star and ring operations. We change the fillings and derive two recursive families.
- David Cimasoni and Hugo Duminil-Copin, [The critical temperature for the Ising model on planar doubly periodic graphs](https://arxiv.org/abs/1209.0951), Theorem 1.1, gives the critical equation for the infinite network.

[Licensing](LICENSE.md) · [File checksums](SHA256SUMS)
