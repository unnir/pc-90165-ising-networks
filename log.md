# PC-90165 research log

Work in UTC on 17 December 2026. The [research trace](trace/README.md) records the experiments and the [paper](ising.pdf) contains the final claims. The intermediate temperature estimates were used for screening.

### 2026-12-17 15:42:03 UTC

Started the PC-90165 search with Yue Ma's frozen target and verifier at yuema137/physics-commons-tasks, commit 357aee4a95de788ccf428348bf356bb1ecb67cba. The only other solution I found in the GitHub all-state search and contribution feed is Qingyun Qian's accepted degree-nine network (#2089). Read the pinned task and benchmarks, Qian's construction and reproduction notes at d1dbd440e1d500cd6113fd6b21cd7b4b69db35ed. I want a new degree budget, especially q=8. Downloaded the exact task-only package and previous submission with Git blob hash checks.

An equilateral triangular lattice cell can contain three-terminal Ising networks. After summing the interior spins each rotation-symmetric triangle contributes an effective coupling. Star and ring experiments at q=8, T=4.23543, give approximately 0.12359 per decorated triangle. The three-color design would require 0.12690. A recursive angular packing raised this to 0.12530, still below the threshold. Next test a variable orientation and richer patches. All such screening is approximate. Only the original evaluator decides success.

### 2026-12-17 15:49:17 UTC

Screened 153 periodic covers by trimer decorations over five choices of cell area through 15 sites, at a fixed trial temperature. They all failed q=8. Wrote a triangulated disk search with stochastic vertex splitting, edge contraction and diagonal flips. Eliminating internal spins at fixed boundary values gives a floating point objective. Attempted annealing for q=8,9,10,11 with terminal capacities q-4 and disks of at most 64 total vertices. A degree-nine disk reached mean coupling 0.2702001 (threshold for the corresponding symmetric disk approximately 0.267688). Placed it in an outer three-vertex ring in color 0, with a star in color 1, the three-color scaffold from Qian. Used exact harmonic embedding with rational elimination.

The original checker (default limits) on 68 sites certified q=9 with theta in [4.49104535138761296073,4.49104535138761296074]. This beats Qian's upper bound 4.48975999123706755254, and both frozen targets by more than the required 0.02. This is a new witness at a solved budget. Seek another budget and a simpler or stronger signature.

### 2026-12-17 15:55:25 UTC

Analyzed the maximal contractible three-cycles of the reference drawings. A large disk frequently consumes most of the cell. Implemented tree.cpp, a finite search using three single-spin boundary partition ratios per disk. Each star or annulus composes earlier records. Retain the best product of the three ratios for each allowed terminal load (heuristic, no optimality claim). Degrees up to 11, 9 iterations. For 11 the 7,7,7 entry at iteration six has 711 vertices and effective coupling ~0.3149476 at theta=5.0462. This would beat the target inside two outer rings with a third star. The 1,432-site cell's default vertex order would hit over 100 million frontier states, above the verifier's storage bound. Work toward a smaller certificate.

At 9 the repeatedly used construction is particularly simple. Fill a ring's inner triangle by a star and recursively fill the three resulting faces identically. At depth four, 164 sites per cell, the unmodified verifier with --work-limit 12000000 --seconds 240 certifies [4.49326339162039145082,4.49326339162039145083], better than the 68-site pilot search. The checker used 5,182,779 work units; an equivalent relabeling run with defaults had exhausted the 5,000,000 unit budget. An initial run of a Python experiment used -I which blocked imports of its local helper, corrected to -B -S.

### 2026-12-17 16:00:33 UTC

Mixed subtrees from the search, retaining low-cost candidates across cell sizes. For a bare ring surrounding an arbitrary patch with single-defect ratios r_i, the outer three couplings are equal by spin reversal. Its value depends on the sum of the three ratios, so I used -log(mean(r_i))/4 for the final 777 patch, instead of the mean negative log. The 202-site entry 33710 from e11.tree just cleared the screen with two copies. A beam search over tied choices of the checker's vertex ordering reduced the storage cost. The first planning estimate was off by a factor of two from omitting the initial open vertex. A separate binary-basis simulation correctly predicted 1,754,603 visits and 32,768 peak states. Fixed the ordering estimate. No change to the checker.

At 16:00:06 the pinned evaluator (45,000,000 work limit, 900 s) returned target_met, valid true on the q=11, 414-site design, enclosing theta in [5.04622735236013704482,5.04622735236013704483]. The first certified degree-eleven witness here is a strict, small improvement over the required margin. Next try to widen the gap and cross-check separately.

### 2026-12-17 16:02:33 UTC

An independent spin-sum calculation (audit.py) reproduced all 1,083 stored coefficients for q=11 and 411 for q=9, plus the vanishing tails through degrees 1,242 and 492. It reads only network.json for the polynomial. Evaluate four signed twist sums at radix 2^(m+2) using binary spin elimination, divide by 2^(n+1), and decode balanced digits. It confirmed the bracket signs and outward decimal bounds with a positive-series artanh tail. Read the critical equation in Cimasoni and Duminil-Copin, arXiv:1209.0951, Theorem 1.1.

### 2026-12-17 16:07:23 UTC

For further size reduction, pulled the root objective through each chosen parent. It has the form log of a ratio of two linear functions of the three single-defect weights and the all-plus weight of a child, divided by four. Optimized descendants against this objective with a vertex cost. This suggested a (3,3,2) patch and two (3,3,3) patches glued using a star. Tested a mirror-related pair for the latter and two reflected branches for the former. At 275 inner sites, there is a construction using just three different ternary star-only programs (sizes 41, 41, 23). For the two copies the whole periodic cell has 560 sites. The more regular recipe has a higher predicted theta and a smaller peak frontier than the 414-site pilot. Started the pinned check with an enlarged time and work allowance. The depth-four q=9 network passed the default limits with vertex order q9n4b.

### 2026-12-17 16:11:07 UTC

The 560-site mirror design passed at 16:08:44. The checker used 29,730,705 work units and 16,384 peak states. It encloses theta_11 in [5.04865344245013225578, 5.04865344245013225579]. Rebuilt the polynomial from scratch using twisted spin sums, matched all 1,491 coefficients and the zero tail to 1,680. Surplus over the required margin exceeds 0.002456313058. The 164-site degree-nine result with the new numbering also passed the default limits and independent check.

Additional screening used lifted diagonal flips, combinatorial map codes and a library of patch signatures. With up to six core sites, this screen did not meet the targets at 7, 8, 10. Corrected the bisection direction in a diagnostic for asymmetric terminal loads. No optimality claim follows. A useful next question is how much certified improvement is possible by applying the constructions recursively beyond evaluator-sized cells.

### 2026-12-17 16:15:40 UTC

Encoded the two explicit cells with three hexadecimal ternary-tree words and two permutations used only to order vertex labels for the evaluator. build.py regenerated both official inputs byte for byte. The outer ring makes any three-terminal signature symmetric and allows the entire repeated construction to be controlled by one scalar. An exploration of available faces suggested plugging 41 copies of the 278-site q=11 patch inside itself. Chose a deterministic first-fit order to avoid storing an extra selection. The resulting 23,356-site cell has estimated theta=5.0502721293.

Derived the three-site twist identity and checked all eight multilinear coefficients. Used the increase of ferromagnetic two-point correlations under an added bond to reduce the upper test to one rational subsolution. bounds.py used intervals in units of 10^-55 to enclose finite depths 22 and 6 and the corresponding limits. For 9 and 11 the resulting intervals are respectively (4.49475020323,4.49475020324) and (5.05027528983,5.05027528984). This extension is separate from the evaluator verdicts for the small cells.

### 2026-12-17 16:27:33 UTC

The first fresh-replay download attempt used Python's isolated TLS configuration and could not verify the local certificate chain. Replaced that fetch with curl using verified TLS and pinned SHA-256 digests. The fresh download run matched both entire JSON reports at 16:19:30. Checked the full construction loads from the three word encodings. Added lower tests for the 1,460-site degree-nine and 23,356-site degree-eleven cells and repeated the whole verification from a pinned local task copy. The second full replay also matched both reports at 16:27:07. Rendered and visually inspected the eight-page paper.

Rechecked the contribution index and open and closed issues for PC-90165. The earlier accepted result found was Qian's degree-nine witness, issue #2089. The degree-eleven construction is the primary submission. The larger recursive bounds are supplied as a separate proof with integer-arithmetic code.

### 2026-12-17 16:30:34 UTC

For the intermediate cells I materialized all 4,380 and 70,068 bonds. Direct elimination in reverse insertion order, with outward rounding of the positive twisted spin sums, confirmed order at both stated test temperatures. Controls on both sides of the transition agreed with the scalar transfer (records 047 and 048). Repeated the entire offline suite with this test included in 049. The accompanying PDF and source include these checks.
