# PS-L074 deep dive: certified global minimum of LJ7 (and LJ8) by rigorous interval branch-and-bound

Date: 2026-10-04 · Branch: claude/jolly-faraday-q88f9i · Draw: randomized 2026-10-04T00:21Z seed 6bd19ff748313cd5 ·
Sections 1-2 were written (01:10Z) before any B&B compute; sections 3-5 after the pilot.

## 1. Frozen statement
Source wording (S1, Kuznetsov & Sahinidis, JOGO 2025, full text): "What is the minimum-energy configuration of a cluster
of identical atoms interacting with each other via the Lennard-Jones potential ... the question of solving this problem
to global optimality has remained elusive for all but the smallest clusters"; the paper's contribution: "enable the
proof of global optimality for the putatively optimal 5- and 6-atom Lennard-Jones clusters by a general-purpose global
optimization solver". S3 (Lecomte, arXiv:2607.09555, Jul 2026): "the global minimum is certified deterministically only
for N <= 6 ... For N >= 7 no certificate is known."

Definitions: E_N(x) = sum_{i<j} V(|x_i - x_j|), x in (R^3)^N, V(r) = r^-12 - 2 r^-6 (S1 eq. (1); min V = -1 at r = 1).
In CCD units V_CCD(r) = 4(r^-12 - r^-6) the energies are identical. V*_N = inf E_N. Putative values (S10, full table):
V*_5 <= -9.103852, V*_6 <= -12.712062, V*_7 <= -16.505384 (pentagonal bipyramid, D5h), V*_8 <= -19.821489 (Cs).

Question frozen for this lead: give a machine-checkable certificate that V*_7 = E_7(pentagonal bipyramid), i.e.
(a) eps-version (what S1/BARON and S6/Charibde actually deliver): V*_7 >= E_put - eps for a stated eps (Charibde used
eps = 1e-9 for N = 5), with every inequality rigorous (directed rounding / exact rationals); (b) exact version: in
addition, every configuration with E <= E_put lies, up to the Euclidean group and relabelling, in a neighbourhood in
which E is certified convex with a unique critical point (Krawczyk/alpha-theory), so the putative configuration is the
global minimiser (and unique up to symmetry). Then LJ8.

Partial results that would count: a certified lower bound on V*_7 strictly better than the best published rigorous
bound. The best published bound I could find is S1 eq. (17) with M = 6: V*_7 >= 7*6/30 * V*_6 = -17.79689 (it relies on
the BARON N = 6 result; with the trivial V*_6 >= -15 it would be -21). Ambiguities: (i) "certified" in S1 means a
BARON run with default tolerances (not rounding-safe, cf. S6 Table 7.4 where BARON's LJ5 value is wrong after the 5th
digit); a rigorous re-certification of N = 5, 6 is itself of some value; (ii) whether the eps-version or the exact
version is wanted: the community has accepted eps-versions (S6: eps = 1e-9; S1: solver gap).

## 2. Prior-art audit (§12)
| step | done? | what was searched / read (inspection level, date) | finding |
|---|---|---|---|
| earliest relevant work | partly | Hoare & Pal 1971 (via S1, S10; not opened); Maranas & Floudas 1992 (via S1; not opened) | Putative LJ7 from Hoare-Pal 1971; M-F 1992 deterministic claims are invalid per S1 ("incorrect optimality certificates (for example, for the 7-atom instance ...)"). |
| strongest current work | yes | S1 full text (2026-10-04); S2 repo cloned (commit 8585b76) | N = 5, 6 proved with BARON; N = 6 took 31.7 h single thread (x588 over N = 5). No N = 7 attempt reported; repo has 5-atom GAMS models only. |
| papers citing the strongest work | yes | OpenAlex cites:W4408283080 (2), Semantic Scholar (4), 2026-10-04 | S3, S4 (Lecomte, Jul 2026: diameter-bound notes; S3 explicitly "For N >= 7 no certificate is known" and its own interval B&B fails at N = 6), S8 (Durand, JOTA Aug 2026: heuristic), S9 (heuristic). None certifies N >= 7. |
| exact equations / distinctive numbers searched | yes | GitHub code search "16.505384" + certified / lower bound; arXiv/WebSearch "pentagonal bipyramid ... certificate" | Nothing. |
| equivalent formulations / older terminology | partly | "microclusters", "molecular conformation", "interval", "Charibde", "alphaBB", Kearfott/Csendes/Messine interval LJ (WebSearch) | Only the N = 5 interval proof (S6/S7). Not checked: Morse-cluster or distance-geometry certificate literature. |
| recent preprints (last 24 months) | yes | arXiv listing searches (6 queries, newest first), Zenodo, 2026-10-04 | S3, S4, S5, S15; none certifies N >= 7. |
| theses / dissertations | partly | S6 (Vanaret PhD, Ch. 7 full text); searched for a Kuznetsov PhD thesis (Georgia Tech) - not found; UFRJ COPPE thesis "Uma Abordagem Deterministica para a Minimizacao Global da Energia Potencial de Moleculas" found by title only (page 404) | Vanaret: N = 5 only. UFRJ thesis unread (owner task, low priority: likely older and smaller N). |
| code and data repositories | yes | GitHub repo search (3 queries: 0 relevant; "lennard-jones cluster": 23 heuristic/MD repos), S2 cloned, Zenodo records of S3/S4 (PDF only) | No public certificate or certification code for N >= 7. S3's lj_bnb.c is described but not public. |
| author pages / errata | partly | S2 commit log (no activity after 2025-03-22) | No erratum or follow-up from S1's authors found. |
| negative results that could rule out the idea | yes | S3 Sec. 7 (full text) | **Strong negative datapoint:** a per-pair interval B&B with gauge fixing needs 1.5-2.0e6 nodes for N = 5 and "N = 6 exhausts memory". S1: N = 6 costs 588x N = 5 even with a strong convex envelope. |
| source that poses the question verbatim | yes | S1 abstract/intro (quoted in §1); S3 Sec. 2 | "global optimality has remained elusive for all but the smallest clusters"; "For N >= 7 no certificate is known". |
| competition | yes (2026-10-04) | S3/S4 author (3 LJ certification notes in Jul 2026, with an interval B&B code); ENAC/Charibde group active (S8, Aug 2026); Sahinidis group (S1); AI-assisted Lean proofs of Thomson N = 7, 8 (S13, Sept 2026; this program killed PS-L083 for that reason) | Real priority risk: at least two groups hold working rigorous codes for N <= 6, and AI-proof teams are moving through small-N point-energy problems. |
| "assume it is already solved" | yes | S1 and S3 read in full; S6 Ch. 7 read in full; Durand 2026 abstract | Not solved as of these sources (latest dated 2026-07-13 for S4 and 2026-08-20 for S8). Gap after 2026-08-20 covered only by searches. |

Openness label: `OPEN_CONFIRMED_AS_OF_20261004` (LJ7 and LJ8 global optimality: no certificate found in full-text reads
of S1, S3, S6 or in citation/arXiv/GitHub/Zenodo searches; S3, July 2026, states it explicitly). Residual risk:
unpublished work by the S1, S3 or S8 groups; the AIChE 2022 abstract (403) and the UFRJ thesis (404) unread.

## 3. Feasibility pilot
All runs were single-core on the shared 4-CPU container. Pilots are exploratory; only F01 and F02 are claimed.

**A0 (baseline values, F01).** `work/A0_local_opt/local_opt.py` (seed 20261004, 400 starts per N, 14.5 s) reproduces
all six CCD values N = 3..8 to < 1e-6. Exact-rational energies give V*_7 <= -16.505384168012 and
V*_8 <= -19.821489192155. The KS diameter bounds (diam < 3, 4, 5, 6 for N = 5..8) were re-derived in exact rationals by
brute force over slice profiles.

**A1 (interval B&B, F02, F03).** `work/A1_interval_bnb/ljbb.c` is a depth-first coordinate B&B with these components:
- gauge fixing: closest pair, atom 3 closest to atom 1, x-ordering of atoms 4..N, reflection;
- exact pair squared-distance ranges, clipped below by r_12;
- the recursive subset bound max(sum m, L_{N-1} + row_i, L_{N-2} + row_i + row_j - m_ij);
- an optional mean-value bound;
- a replayable preorder bisection-tree certificate.

`verification/check_cert.py` re-derives every leaf in exact rationals plus 160-bit arb balls and shares no code with the
search. Negative controls: 9/9 rejected. Gauge soundness test (`verification/gauge_soundness_test.py`): 3000 sampled
configurations, gauge-fixed and located in the tree, all land in bound leaves. A deliberately broken gauge puts 28/300
in infeasible leaves, so it is detected.

Node counts (T = CCD value - eps; full logs in `work/A1_interval_bnb/runs_N5.txt`, `runs_N6.txt`, `runs_N7_probe.txt`):

| eps | N = 5 | N = 6 | ratio 6/5 | N = 7 |
|---|---|---|---|---|
| 1.0 | 1 (trivial) | 7.56e6 (2.8 s) | - | not closed after 1.5e9 nodes (731 s; ratio 7/6 > 198; conditional on S1 V*_6) |
| 0.5 | 1.82e5 | 8.29e7 (29 s) | 455 | - |
| 0.3 | 4.25e5 | 2.26e8 (80 s) | 532 | - |
| 0.1 | 1.09e6 | not run | - | - |
| 1e-2 | 4.05e6 (1.4 s; **exactly checked, F02**) | - | - | - |
| 1e-3 | 1.19e8 (27 s); 8.6e7 with the MV bound | - | - | - |
| 3e-4 | did not close in 600 s (> ~2e9) | - | - | - |

Ablations:
- Subset bound: at N = 6, eps = 1, the count falls from 7.0e7 to 7.6e6 (9.3x) with L1 = -9.113852 (the F02 bound on
  V*_5). At N = 5 it is inert, because V*_4 = -6 equals the pair floor.
- Mean-value bound: -28 % at N = 5, eps = 1e-3.

At N = 5, eps = 1e-2, 90 % of the closed leaves have a centre energy >= 0.1 above the target. So the cost is the
looseness of the pair-decoupled bound over the whole low-energy region. The near-minimiser cluster dominates only below
eps ~ 1e-3.

**Cost estimate for N = 7 (evidence-based, wide error bars).** At equal eps the N = 5 -> 6 growth is 455-532x. S1 found
588x with BARON plus convex envelopes, and S3 hit a memory wall at N = 6 with a best-first interval B&B, so the factor
is method-robust. At N = 5 the eps-multiplier from 0.3 to 1e-3 is 280x. Assumptions for N = 6 and 7:
- the same eps-multiplier (range 100-1000x);
- the same N -> N+1 factor (range 300-2000x);
- throughput ~2e6 nodes/s (21 pairs at N = 7).

Estimates:
- N = 6 at eps = 1e-3: about 6e10 nodes, i.e. 6 CPU-hours (range 2-25).
- N = 7 at eps = 1e-3: about 3e13 nodes, i.e. about 5,000 CPU-hours (range ~1e3 to 6e4).
- An exact certificate (eps-exclusion outside a certified-convex neighbourhood of each minimiser copy) needs an
  exclusion margin of order lambda*rho^2 ~ 1e-3-1e-4. That is the same order of cost, plus an interval-Hessian/Krawczyk
  layer.
- N = 8 would add another ~500x.

This puts N = 7 above pre-registered K2 (2,000 CPU-hours). The best single bound improvement found (the subset bound,
9.3x) is already in the baseline and falls short of the 10x K2 requires.

**What would make N = 7 feasible (proposal, not tested).**
1. A coupled per-node relaxation, so that pairs sharing an atom cannot all sit at r = 1 at once. Options: an LP over the
   S1 coordinate-space convex envelope (Thm 3), or Cayley-Menger / distance-geometry cuts on 4- and 5-point subsets.
   Target: >= 100x fewer nodes at N = 6. Unknown cost per node.
2. A second-order (interval-Hessian) convexity test around each minimiser copy, plus Krawczyk or Smale-alpha
   certification (S12 certified LJ7 minima with alpha-theory). This removes the small-eps cluster and gives the exact
   statement.
3. Stronger symmetry reduction, e.g. canonical labelling by sorted distance rows.
4. Sharding the depth-first tree by its first k splits across Actions runners (embarrassingly parallel).

With (1) achieving 100x and (2) working, N = 7 would be about 50 CPU-hours, i.e. sharded Actions territory. That
multiplier is a hope, not a measurement.

Total compute for this lead: about 40 CPU-minutes including verification reruns (largest single job: the N = 7 probe, 12.2 CPU-min).

## 4. Scores (0-5)
| criterion | score | evidence |
|---|---|---|
| Novelty opportunity | 4 | S3 (Jul 2026, full text): "For N >= 7 no certificate is known"; no later certificate found in citing works, arXiv, GitHub or Zenodo (2026-10-04). |
| Significance | 3 | An open, explicitly posed milestone of deterministic global optimisation (S1, S3); a JOGO/MPC-level result, of limited physical consequence (LJ7 is not in doubt). |
| Agent comparative advantage | 2 | The obstacle is bound strength, not tedium. Our prototype hits the same wall as S1/S3 (~500x per atom). |
| Verification strength | 4 | Replayable tree certificates checked exactly (F02: 4e6 nodes in 2 min); the soundness argument is short (SPEC.md). |
| Compute feasibility | 1 | N = 7 estimated at ~5,000 CPU-hours (1e3-5e4) with pair-interval bounds. |
| Data accessibility | 5 | Synthetic. |
| Time to first falsifiable result | 4 | Hours (N = 5 certificate today). |
| Path to minimum publishable unit | 2 | Intermediate results are weak: eps-certificates for N <= 6 are weaker than S1/S6, and even the modest V*_7 >= -17.505 (eps = 1, which would beat S1's -17.797) did not close in 1.5e9 nodes. |
| Prior-art saturation (5 = low risk) | 2 | Sahinidis group, Lecomte (3 notes in Jul 2026, with an interval B&B), ENAC/Durand (JOTA Aug 2026), and AI-proof teams on adjacent problems (S13). |
| Venue fit | 4 | JOGO, Reliable Computing, Math. Prog. Comp. |
| Reproducibility | 5 | `verification/verify_publication.sh` (2.5 min). |
| Human-expert dependency (5 = low) | 4 | Reviewable by any global-optimisation expert. |

Lead class (§5.1): computation stopped early (3) + method transfer (6). Track-P gates: comparative advantage 2 < 3 ->
**fails**; verification 4 passes. EV per run: P(certified LJ7 at this budget) < 0.05, times medium value -> low.

## 5. Decision
Gates: safety PASS (classical physics benchmark); data ethics PASS (no data); IP none; licences (S1 CC BY, S2 MIT,
used only as references).

High-ceiling test: significance 3 < 4 -> not shortlisted.

**Decision: PARK** (label `INFEASIBLE_WITH_CURRENT_RESOURCES`). Pre-registered K2 fired: the extrapolated N = 7 cost
is ~5,000 CPU-hours, and the best measured bound gain is 9.3x < 10x. K1 did not fire (no prior certificate). K3 did not
fire (the N = 5 eps = 1e-2 certificate was produced and exactly checked in < 3 CPU-minutes).

It is not KILL because openness is confirmed, verification is strong, and a clear technical reopening condition
exists. Reopen only if:
- (a) a coupled relaxation (proposal 1 in §3) is shown, in a <= 2-work-block side experiment, to cut the N = 6
  eps = 0.3 node count (2.26e8) by >= 100x at equal or better throughput; or
- (b) the owner allocates >= 5,000 CPU-hours.

Priority risk is high (three active groups, plus AI-proof teams on adjacent problems), so reopening should be quick or
not at all.
