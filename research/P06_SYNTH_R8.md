# P06 synthesis R8: exact SAT synthesis of finite-state column transducers in frame F1

**Status line.** No bijection candidate. The positive control passed (Bettinelli's (n,2) maps rediscovered from a
generic library); T2* is impossible in every searched transducer class already at n <= 5; at k = 3 the Bettinelli-type
classes are UNSAT at n <= 4 or n <= 5 and the larger classes are lookup-like at n <= 4 and undecided at n <= 5; the
one Occam search run needs >= 21 exceptions on 49 objects and fails validation. Route judged not viable in this form
within the budget (sec. 7).

## 0. Summary

1. **Step 1 (VERIFIED_FINITE_RESULT, n = 2..8).** Bettinelli's Phi is T(LR, q = 3, w = 1) with 4 predicates
   (bug, a_s < a_{s+1}, s = n-1, s = n); his Psi is T(RL, q = 2, w = 1) with 4 predicates. Both equal the r2
   reimplementation on every object for n = 3..8 (at n = 2 both are bijections), and Psi o Phi = id (sec. 2).
2. **Positive control: PASSED (VERIFIED_FINITE_RESULT, n <= 8; a rediscovery).** Library GEN2 of 37 generic
   predicates, select m = 4, q = 3, w = 1, training n <= 5 (263 objects), exception-minimal Occam form: the
   Gog -> Magog run found Bettinelli's Psi in 84 s (4 exceptions); its inverse was synthesised in the class in
   2.9 s (5 exceptions, minimum proved) and is Bettinelli's Phi. Held-out n = 7, 8 bijective; both project
   checkers accept n = 3..8 and the Rust `--reference bettinelli` check confirms gog = Phi_n(magog) (sec. 4). The
   direct Magog -> Gog synthesis did not finish in 4.6-7.5 min under three encodings.
3. **T2* (VERIFIED_FINITE_RESULT).** No transducer with dir in {LR, RL}, q <= 6, w <= 2, the finest key
   (library D), rules "window entry, 1 or s, plus c, |c| <= 2", is an (s,t)-preserving bijection between
   Magog(n,2) and Gog(n,2), in either direction, for n = 2..5 simultaneously (SAT encoding for every q <= 6 and all
   four direction pairs; the independent CP-SAT formulation agrees at q = 1, 3, 6 where it was run; sec. 6, 6a).
4. **k = 3 existence grid (sec. 5.2).** UNSAT (VERIFIED_FINITE_RESULT for the exact classes): Gog -> Magog with RL
   scan at w = 1, every q <= 6, libraries A and D, already at n <= 4 (at n = 4 alone); Magog -> Gog RL, w = 1, A,
   q <= 3 at n <= 4; Magog -> Gog LR, w = 1, A (Bettinelli's Phi class with a third row), q <= 2 at n <= 5. All
   other classes tried are SAT at n <= 4 (lookup tables, undefined on n = 6) and undecided at n <= 5 in 180-240 s.
5. **k = 3 Occam search (sec. 5.3; EXPERIMENTAL_SIGNAL).** Gog -> Magog, LR, w = 1, library A, m = 6, q = 3, trained
   on n <= 4: the exception descent stopped at 21 exceptions (16 cells) for 49 objects; validation n = 5 fails
   (191 of 387 distinct valid images).
6. **Method (sec. 7a).** Injectivity makes UNSAT proofs pigeonhole-hard; adding the implied first-order marginal
   cardinality constraints turns > 120 s instances into 0.0 s ones (and CP-SAT needs the same help).
7. **Not done:** step 6 (frame F3 with CB12 control); n <= 6 existence runs for classes not decided at n <= 5.

* **Written:** 2026-09-26 by the R8 synthesis subagent of the P06 session. The first run (about 12:30-13:10 UTC)
  was killed by a usage limit before it wrote this note; the resumed run (16:30 UTC on) continues from its code and
  data and writes this note incrementally.
* **Scope:** approach R8 of the P06 round-2 plan: exact synthesis, with a SAT solver, of finite-state column
  transducers in frame F1; calibration on k = 2 (positive control), then k = 3.
* **Labels** are those of `prompts/00_VERIFICATION_PROTOCOL.md`. Nothing here is a novelty claim or a bijection claim.
* **Owned files:** code `src/p06/synth/r8/`; data `results/P06/synth/r8/`; this note.
  `src/p06/gogmagog.py`, `src/p06/synth/r2/f1.py`, `verifiers/p06/` are used read-only.

---

## 1. Model class T(dir, q, w, P)

Frame F1 (fact (a) of the task; `research/P06_TECHNIQUES.md` sec. 1): both families are k rows, row r of length
n+1-r, 1 <= x_{r,s} <= s, rows weakly increasing; Magog x_{r+1,s} <= x_{r,s}; Gog x_{r,s} <= x_{r+1,s} and
x_{r,s+1} <= x_{r+1,s} + 1. Column s has min(k, n+1-s) entries in both families.

A transducer T(dir, q, w, P) (code: `tcore.py`, class `Transducer`):
* reads the columns s = 1..n (dir = LR) or s = n..1 (dir = RL), with a state in {0..q-1}, initial state 0;
* at column s sees the window x_{r,s+d}, all rows r, |d| <= w; cells outside the shape are a sentinel;
* evaluates the predicates of a fixed library P (every predicate that reads a sentinel is False):
  `cmp(A,B,t)`: x_B - x_A >= t for window cells A, B; `eqd(A,B,t)`: x_B - x_A == t; `max(r,d)`: x_{r,s+d} = s+d;
  `one(r,d)`: x_{r,s+d} = 1; `ex(r,d)`: the cell exists; flags `first` (s = 1), `lastk` (s > n-k),
  `lastrow(r)` (s = n+1-r, the last entry of row r);
* the key is the vector of the predicates in `keyidx` (all of P in *full* mode; m of them chosen by the solver in
  *select* mode);
* table[(state, key)] = (next state, output rules); the output rule of row r is y_{r,s} = x_{r',s+d} + c with
  r' any row, |d| <= w, c in [-2, 2];
* optional per-state *default* entry used for every (state, key) cell that the table does not list (Occam form,
  sec. 3.4); without defaults the map is undefined on an unlisted cell;
* the map is undefined if a rule reads a sentinel or produces a value outside [1, s].

Such a map is uniform in n by construction (its text does not depend on n; the position flags are the only
n-dependent inputs). The inverse is sought in the same class, possibly scanning in the other direction.

## 2. Step 1: Bettinelli's (n,2) map is in the class (VERIFIED_FINITE_RESULT, n = 2..8)

Code `src/p06/synth/r8/bett_class.py`; data `results/P06/synth/r8/bettinelli_transducer_check_n2-8.json`.
F1, k = 2, Magog rows a = x1 (length n), b = x2 (length n-1). A *bug* is s in [1, n-2] with b_{s+1} > a_s + 1.

**Forward Phi: Magog -> Gog is T(LR, q = 3, w = 1, P_F)** with P_F = {bug: x2[s+1]-x1[s] >= 2,
lt: x1[s+1]-x1[s] >= 1, last2: s = n-1, last1: s = n}:

| state | condition | y1 | y2 | next |
|---|---|---|---|---|
| A (0, before the first bug) | s <= n-2, bug | x2[s] | x1[s+1]-1 | B |
| A | s <= n-2, no bug | x2[s] | x1[s] | A (row swap) |
| A | s = n-1, lt (Bettinelli case 2) | x2[s] | x1[s+1]-1 | B |
| A | s = n-1, not lt (case 3) | x2[s] | x1[s] | A |
| A | s = n (case 3 end rule) | x1[s]+1 | - | - |
| B (1, column after the bug) | all | x1[s-1] | x1[s+1]-1 | D |
| D (2, afterwards) | all | x2[s-1]-2 | x1[s+1]-1 | D |

**Inverse Psi: Gog -> Magog is T(RL, q = 2, w = 1, P_I)** with P_I = {kp: x1[s+1]-x2[s-1] >= 0,
c3: x1[s]-x2[s-1] = 1, last1: s = n, first: s = 1}:

| state | condition | y1 | y2 | next |
|---|---|---|---|---|
| N (0, k not found yet; scanning right to left) | s = n, c3 | x1[s]-1 | - | F |
| N | s = n, not c3 | x2[s-1]+1 | - | N |
| N | s < n, kp or first (s = Bettinelli's k) | x1[s+1] | x1[s] | F |
| N | s < n, otherwise | x2[s-1]+1 | x1[s+1]+2 | N |
| F (1, s < k) | all | x2[s] | x1[s] | F |

(`first` is needed only at n = 2, where Bettinelli's max is empty; `kp` is Bettinelli's
g_{2,j-1} <= g_{1,j+1} + 1 in F1.)

Checks, n = 2..8 (every object): the forward transducer equals `bett_phi_f1` of `src/p06/synth/r2/f1.py`, the
inverse equals `bett_psi_f1`, Psi o Phi = id, and both are bijections (counts 2, 7, 35, 219, 1594, 12935, 113945).
Frozen spec hashes: forward `09b16753...6f6c`, inverse `a6e86251...75d1` (full hashes in the JSON).
Table cells used: forward 18, inverse 9 (from n = 6 on).

## 3. The synthesiser (code `synth.py`, driver `runs.py`, grid runner `table.py`)

### 3.1 Unknowns

* The table cells (q, kappa): a one-hot next state Tr[q,kappa,q'], and for every row r a one-hot source cell
  Src[q,kappa,r,(r',d)] and a one-hot constant Cst[q,kappa,r,c] (the output rule y_{r,s} = x_{r',s+d} + c).
* *Full* mode: kappa ranges over the predicate vectors phi of the whole library that occur in the training data.
* *Select* mode: the solver also chooses m library predicates (sel[i,j], ordered, slots may be empty); kappa is the
  m-bit vector of the chosen predicates; K[phi,kappa] says that class phi has key kappa. Class-level variables
  RT[phi,q,q'], RS[phi,q,r,.], RC[phi,q,r,.] hold the entry that class phi sees in state q
  (K[phi,kappa] & Tr[q,kappa,q'] -> RT[phi,q,q'], at most one), so the per-node clauses do not multiply by 2^m.

### 3.2 Runs (prefix tree, as in SAT-based DFA identification)

* The training objects are merged into a prefix tree. A node is (n, the input columns read so far including the
  look-ahead w). Objects with the same node have the same state and the same output column.
* Per node v with parent u and class phi: state St[v,q] (at most one), source value SV[v,r,x], constant C[v,r,c]
  and output value E[v,r,y] (one-hot, y in 1..s):
  St[u,q] & RT[phi,q,q'] -> St[v,q']; St[u,q] & RS[phi,q,r,(r',d)] -> SV[v,r,x_{r',s+d}] (forbidden if that cell
  is a sentinel); St[u,q] & RC[phi,q,r,c] -> C[v,r,c]; SV[v,r,x] & C[v,r,c] -> E[v,r,x+c] (forbidden outside
  [1, s]).
* Target validity: every F1 inequality of the target family, as binary clauses over E, inside a column and
  between a node and its parent (consecutive columns).

### 3.3 Injectivity

* Because |source(n)| = |target(n)|, "valid and injective on every training n" is "bijective on every training n".
* Eager seeding: every pair of objects at L1 distance 1 gets an "outputs differ" clause
  (OR over the columns where their nodes differ of not-Same[v1,v2,r]; Same[v1,v2,r] <- E[v1,r,y] & E[v2,r,y]).
* Then CEGAR: solve, decode all outputs, add "outputs differ" clauses for colliding pairs (all pairs of a group of
  at most 12, else a chain plus random pairs up to 64), re-solve (incremental CaDiCaL 1.5.3 through PySAT).
* For every training n with at most 450 objects (n <= 5 for k = 2, 3) all pairs are added eagerly instead (complete;
  75,573 pairs at k = 3, n <= 5). At k = 3 the CEGAR loop converged too slowly (100+ iterations with 100+ colliding
  objects each), so every k = 3 verdict at n <= 5 below uses the complete eager encoding.
* Optional *marginals*: for every training n, column s, row r and value y, the number of sources with output
  y_{r,s} = y equals the number of targets with that entry (implied by bijectivity; cardinality constraints,
  k-modulo totalizer, one input per object).

### 3.4 Occam bias (exceptions) and the frozen form

* Per state a default entry (DTr, DSrc, DCst); exception indicators XT[q,kappa] (transition differs from the
  default) and XO[q,kappa,r] (the rule of row r differs).
* The number of exceptions is minimised by descent: the first injective solution gives E exceptions (counted on the
  parts of the cells that the training data exercise); then "at most E-1" is added through an incremental
  totalizer; repeat until UNSAT (minimum proved) or the time limit (best found; minimality not proved).
* The frozen spec lists only the exception cells; every other (state, key) cell uses its state's default. So the
  map is defined on every input of every n, and the rule text is independent of n.
* Symmetry breaking on state names: BFS-canonical numbering over the cells in (state, key) order.

### 3.5 Protocol

* Training n <= 5 (all objects); validation n = 6 (used only to decide whether to change the design, e.g. to train on
  n <= 6); held-out n = 7, 8, evaluated only after the spec is frozen (spec SHA-256 recorded).
* The inverse is synthesised in the same class from the frozen forward map's input/output pairs on the training n
  only ("fixed" mode: the outputs are given; same exception descent), then Psi o Phi = id and bijectivity of Psi
  are checked on the validation and held-out n.
* Grid runs: one subprocess per configuration with a hard timeout; improving solutions are checkpointed, and after
  a hard timeout the best checkpointed spec is post-processed (`table.py`, `runs.py --from-checkpoint`).
* An independent CP-SAT formulation of the full-mode existence question (`cpsat_check.py`: per-object runs,
  AddElement lookups, AllDifferent over integer hashes of the outputs, no CEGAR, no symmetry breaking) cross-checks
  SAT/UNSAT verdicts.

## 4. Positive control (k = 2): PASSED (VERIFIED_FINITE_RESULT for n <= 8; the map found is Bettinelli's)

**Library GEN2** (`libs.py`, 37 generic predicates, fixed by a rule from (k, w) = (2, 1), not chosen for
Bettinelli): row steps x_r[s]-x_r[s-1] >= t and x_r[s+1]-x_r[s] >= t (t = 1, 2; 8); same column x2[s]-x1[s] >= t
(t = -1, 0, 1; 3); the four adjacent-column cross differences >= t (t = 0, 1, 2; 12); the two distance-2 cross
differences >= t (t = 0, 1, 2; 6); x_r[s] = s and x_r[s] = 1 (4); flags s = 1, s > n-k, last of row 1, last of
row 2 (4). Rules: y_r[s] = x_{r'}[s+d] + c, r' in {1,2}, |d| <= 1, c in [-2, 2] (30 rules).

**Run `pc_gen2_GM_RL_q3_m4_n5`** (Gog -> Magog, scan RL, q = 3, w = 1, select m = 4 of GEN2, exceptions;
training n <= 5 = 263 objects; 940 prefix-tree nodes, 44,095 variables, 426,220 clauses, CEGAR injectivity):
* first injective solution after 26 CEGAR iterations (11.8 s), 49 exceptions; descent 49 -> 23 -> 18 -> 13 -> 11 ->
  8 -> 5 -> 4 exceptions (84 s). The proof that 3 exceptions are impossible was stopped after about 5 min (so
  "4 is minimal" is NOT proved).
* Frozen spec (SHA-256 `12e822e2...08a9`), 4 key predicates p0: x1[s+1]-x2[s] >= 0, p1: x1[s]-x2[s-1] >= 1,
  p2: x1[s]-x2[s-1] >= 2, p3: x1[s+1]-x2[s-1] >= 0; two states used:

  | state | cell | y1 | y2 | next |
  |---|---|---|---|---|
  | 0 | DEFAULT | x1[s+1] | x1[s] | 1 |
  | 0 | key 0000 | x2[s-1]+1 | x1[s+1]+2 | 0 |
  | 0 | key 0100 | x2[s-1] | x1[s] | 1 |
  | 1 | DEFAULT | x2[s] | x1[s] | 1 |

* validation n = 6 (1594) and held-out n = 7 (12935), n = 8 (113945): bijective, no undefined values.
* It equals Bettinelli's Psi on every object for n <= 7 (agreement 1.0). Reason: on Gog input, p1 and p0 imply
  p3 (Gog: x1[s] <= x2[s-1]+1 and rows increase), p0 is always true at s = 1, and x1[n] - x2[n-1] <= 1; so
  "default" = Bettinelli's "s = k" (kp or first), key 0000 = "s > k", key 0100 at s = n = case 3.
* **Inverse, synthesised in the class** (fixed mode, from the frozen forward's pairs at n <= 5 only):
  Magog -> Gog, T(LR, q = 3, w = 1), select m = 4 of GEN2, 5 exceptions (minimum PROVED, 2.9 s), SHA-256
  `6ba679e3...9e14`; key predicates p0: x1[s+1]-x1[s] >= 1 (lt), p1: x2[s+1]-x1[s] >= 2 (bug),
  p2: x1[s+1]-x2[s] >= 0, p3: s = n-1:

  | state | cell | y1 | y2 | next |
  |---|---|---|---|---|
  | 0 | DEFAULT | x2[s] | x1[s] | 0 |
  | 0 | key 0000 | x1[s-1]+1 | x1[s] | 0 |
  | 0 | key 1011 | x2[s] | x1[s+1]-1 | 1 |
  | 0 | key 1110 | x2[s] | x1[s+1]-1 | 1 |
  | 1 | DEFAULT | x1[s-1] | x1[s+1]-1 | 2 |
  | 2 | DEFAULT | x2[s-1]-2 | x1[s+1]-1 | 2 |

  On Magog input p2 is true exactly when s <= n-1 (x2[s] <= x1[s] <= x1[s+1]), so this is Bettinelli's Phi of
  sec. 2 with "not last1" in place of last1 (the end rule x1[s-1]+1 = x1[s]+1 because case 3 has
  a_{n-1} = a_n). Psi o Phi = id and Psi bijective at n = 6, 7, 8 (every object).
* **Both project checkers, n = 3..8** (`certs.py`, data `pc_gen2_GM_certs_n3-8.jsonl`): certificates of the
  frozen pair (Gog -> Magog transducer as the map, the synthesised Magog -> Gog transducer as the inverse hook) are
  accepted by `src/p06/gogmagog.py check_certificate(enumerate_sets=True)` with forward and inverse hooks, and by the
  Rust `p06_verify check --convention zeilberger --reference bettinelli`, i.e. every pair satisfies
  gog = Bettinelli's Phi_n(magog). Counts 7, 35, 219, 1594, 12935, 113945; certificate SHA-256 at n = 8
  `617cee61...adb5`. (VERIFIED_FINITE_RESULT; a rediscovery of Bettinelli's map, not new.)
* **What was needed:** q = 3 (2 states used for Psi, 3 for Phi), w = 1, m = 4 selected predicates out of 37,
  training n <= 5, the exception (Occam) bias with per-state defaults. Without the defaults the n <= 5 solution is
  undefined on 37 objects at n = 6 (cells never exercised at n <= 5; previous run, Bettinelli's own 4 predicates).
* **Earlier attempt (first session, `pc_gen2_m4_q3.json`, `logs/pc_gen2_m4_q3.log`):** Magog -> Gog, same class,
  training n <= 6 (4530 nodes, 4.6M clauses, the old per-node select encoding), exception bound raised from 0
  upwards; it was at bound 3 after 526 s when the session was killed. The resumed run switched to training n <= 5,
  the class-level select encoding (sec. 3.1) and the descending exception search (sec. 3.4).
* **The direct Magog -> Gog synthesis is much harder** for the solver (same class, same library):
  * CEGAR (neighbour seeding): 20 iterations in 28 s, then one SAT call ran > 7 min without an answer (stopped);
  * complete eager injectivity at n <= 5 (24,488 pairs, 724,329 clauses): no answer after 4.6 min (stopped);
  * with first-order marginal constraints added (sec. 3.3; 924,227 clauses): no answer after 4.7 min (stopped).
  So the practical route for k = 3 is the one that worked here: synthesise the Gog -> Magog direction, then its
  inverse in fixed mode.

## 5. k = 3 configuration table

### 5.1 Libraries (`libs.py`, generated from (k, w) by a fixed rule; nested A < B < C < D)

* **A** (Bettinelli type, 35 predicates at k = 3): for every ordered pair of rows a != b the conflict tests
  x_b[s+1] - x_a[s] >= t (t = 0, 1, 2) and, for a < b, x_b[s] - x_a[s] >= t (t = -1, 0, 1); row steps
  x_r[s+1] - x_r[s] >= 1; flags s = 1, s > n-k, last entry of row r (r = 1..3).
* **B** (116): A plus all comparisons x_b[s+d] - x_a[s] >= t, d in {-1, 0, 1}, t in [-2, 2], all rows; x_r[s] = s,
  x_r[s] = 1.
* **C** (284 at w = 1, 548 at w = 2): B plus all pairs of window cells at column distance <= 2 with t in [-2, 3],
  max/one of every window cell.
* **D** (293 / 725): C plus every pair of window cells and existence tests. At w = 1, C and D induce the same key
  partition at n <= 6 (423 Magog / 401 Gog key classes at n <= 5), so D stands for both.
* Number of distinct full keys at n <= 5 (n <= 6): Magog A 74 (146), B 345 (1379), D w=1 423 (1789),
  D w=2 1254 (10496); Gog A 66 (113), B 346 (1314), D w=1 401 (1565), D w=2 1231 (10070).

### 5.2 Existence in full mode (stage 1; `adaptive.py`; grids `grids/k3_stage1_*_m.json`; data `k3_stage1_*_m.jsonl`)

Question: is there ANY transducer of the class T(dir, q, w, P_L) in full mode (the table may depend on the full
key of library L) that is a bijection Magog(n,3) -> Gog(n,3) (MG) or Gog(n,3) -> Magog(n,3) (GM) for every
training n? Rules y = x_{r'}[s+d] + c, |d| <= w, c in [-2, 2]; no position information beyond the library's
flags. Monotonicity (the classes are nested in q, w, L, and a larger training set is a stronger requirement) is used
to skip implied runs. Stages: n <= 4 (60 s), then n <= 5 (180 s + 60 s hard limit; 120 s + 60 s for the MG-RL
series), complete eager injectivity, CaDiCaL 1.5.3.

**Pigeonhole effect and the marginals.** Without the marginal constraints, several tiny UNSAT instances were out of
reach (e.g. GM, RL, w = 1, D, q = 1, n <= 4: 163 nodes, 44,367 clauses, no answer in 120 s): injectivity is a
pigeonhole-type constraint, which is hard for resolution. With the first-order marginals (sec. 3.3; implied by
bijectivity, so UNSAT with them is UNSAT without them) the same instance is UNSAT in 0.0 s, and MG, LR, w = 1, A,
q = 2, n <= 5 drops from 163 s to 48 s. All k = 3 verdicts below use the marginals (grids `k3_stage1_GM_m.json`,
`k3_stage1_MG_m.json`; data `k3_stage1_GM_m.jsonl`, `k3_stage1_MG_m.jsonl`; the earlier runs without marginals are
kept as `*_nomarg.jsonl` and agree wherever both finished).

Final table (U = UNSAT, S = SAT, T = timeout, (i) = implied by monotonicity; times are solver seconds; every run
with the marginals; training sets {3,4} ("n <= 4") and {3,4,5} ("n <= 5"); `summarize.py` on
`k3_stage1_MG_m.jsonl`, `k3_stage1_MGRL_m.jsonl`, `k3_stage1_GM_m.jsonl`):

| map, scan, w, library | training | q=1 | q=2 | q=3 | q=4 | q=6 |
|---|---|---|---|---|---|---|
| MG, LR, w1, A | n <= 4 | U 0 s | S 2 s | S (i) | S (i) | S (i) |
| MG, LR, w1, A | n <= 5 | U (i) | **U 44 s** | T 240 s | | |
| MG, LR, w1, D | n <= 4 | S 1 s | S (i) | S (i) | S (i) | S (i) |
| MG, LR, w1, D | n <= 5 | not run | | | | |
| MG, RL, w1, A | n <= 4 | **U 0 s** | **U 0 s** | **U 0 s** | | |
| MG, RL, w1, D | n <= 4 | S 1 s | S (i) | S (i) | S (i) | S (i) |
| MG, RL, w1, D | n <= 5 | T 180 s | | | | |
| MG, RL, w2, D | n <= 4 | S (i) | S (i) | S (i) | S (i) | S (i) |
| MG, RL, w2, D | n <= 5 | T 180 s | | | | |
| GM, RL, w1, A | n <= 4 | **U 0 s** | **U 0 s** | **U 0 s** | **U 0 s** | **U 0 s** |
| GM, RL, w1, D | n <= 4 | **U 0 s** | **U 0 s** | **U 0 s** | **U 0 s** | **U 0 s** |
| GM, RL, w2, D | n <= 4 | S 0 s | S (i) | S (i) | S (i) | S (i) |
| GM, RL, w2, D | n <= 5 | T 240 s | | | | |
| GM, LR, w1, A | n <= 4 | U 0 s | S 2 s | S (i) | S (i) | S (i) |
| GM, LR, w1, A | n <= 5 | U (i) | T 240 s | | | |
| GM, LR, w1, D | n <= 4 | U 0 s | S (i) | S (i) | S (i) | S (i) |
| GM, LR, w1, D | n <= 5 | U (i) | T 240 s | | | |
| GM, LR, w2, D | n <= 4 | S 0 s | S (i) | S (i) | S (i) | S (i) |
| GM, LR, w2, D | n <= 5 | T 240 s | | | | |

UNSAT at n <= 5 implies UNSAT at n <= 6 (the training set only grows); no n <= 6 run was made for a class that is
SAT or undecided at n <= 5 (4862 more objects; beyond the budget with the complete encoding). q = 5 is covered by
q = 6 where q = 6 is UNSAT. The held-out columns of the task (n = 7, 8 for SAT solutions) are moot here: every SAT
solution is a full-mode table trained on n <= 4, and each is undefined on all 4862 objects of n = 6 (unseen keys):
full-mode tables are lookup tables, as expected; stage 2 is the generalisation test.

**Conclusions of stage 1 (VERIFIED_FINITE_RESULT for the stated classes; UNSAT verdicts at n <= 4 in the RL rows
cross-checked with CP-SAT, sec. 6a).**
* Dead by kill criterion 1 (UNSAT for every q <= 6 already at n <= 4): Gog -> Magog with RL scan at w = 1, for
  library A and for library D, i.e. for every key a w = 1 window can have. This is exactly the shape of
  Bettinelli's k = 2 inverse Psi (RL, w = 1, 2 states), so that pattern does not lift to k = 3.
* Magog -> Gog with RL scan, w = 1, library A: UNSAT at n <= 4 for q <= 3.
* Magog -> Gog with LR scan, w = 1, library A (the class of Bettinelli's Phi, one row more): no transducer with
  q <= 2 at n <= 5 (UNSAT, 44 s); q = 3 undecided in 240 s.
* Every other class tried is SAT at n <= 4 with q <= 2 (lookup-like solutions, undefined at n = 6) and undecided at
  n <= 5 within the time limit. No class was decided SAT at n <= 5.

**Diagnostic, GM with RL scan at w = 1.** The obstruction is at n = 4 alone: with training set {4} only, q = 6 and
the finest w = 1 key (library D) the instance is UNSAT (0.0 s); with {3} alone it is SAT; at w = 2 the set {4} alone
is SAT. A plausible reading (not proved): in an RL scan the first processed column is s = n (one entry, state 0
fixed), and at w = 1 the transducer has seen only columns n-1 and n when it must output y_{1,n}. Bettinelli's k = 2
inverse Psi is RL with w = 1, so this k = 2 pattern does not lift to k = 3 at w = 1 in this class.

### 5.3 Occam search (stage 2; grid `grids/k3_stage2.json`, data `k3_stage2.jsonl`)

Select mode (the solver picks m = 6 predicates of library A or B), exceptions minimised by descent, marginals,
complete eager injectivity. Because the n <= 5 existence instances already take minutes in full mode, stage 2 is
trained on n <= 4 (49 objects) and validated on n = 5 and 6 (design data); n = 7, 8 stay held out. A spec that
passed validation would then have been retrained on n <= 5 or 6 and frozen before n = 7, 8.

**Result, configuration 1 (GM, LR, w = 1, library A, m = 6, q = 3; the only stage-2 run done).** Training n <= 4:
the first injective solution had 58 exceptions; the descent reached 21 exceptions (16 exception cells) in 306 s
(minimality not proved) with key predicates x2[s+1]-x1[s] >= 0, x2[s]-x1[s] >= -1, x2[s]-x1[s] >= 1,
x1[s+1]-x2[s] >= 0, x1[s+1]-x1[s] >= 1, x3[s+1]-x3[s] >= 1. For 49 training objects this is a lookup table, not a
rule (compare 4-5 exceptions for Bettinelli's maps at k = 2 on 263 objects). Validation n = 5 FAILS: 191 of 387
images distinct and valid (82 invalid, 107 collisions, 7 undefined values); frozen-spec evaluation at n = 7:
4849 of 76505 distinct valid. EXPERIMENTAL_SIGNAL: within 306 s the descent found no low-exception Gog -> Magog
transducer in this class (no lower bound on the exception count was proved). Of the other five stage-2
configurations in `grids/k3_stage2.json`, the second (Magog -> Gog, LR, w = 1, A) was stopped after less than a
minute to free the CPU for the cross-checks, and four were not run (budget).

## 6. T2* variant ((s,t) = (s',t'), k = 2): no transducer in the searched classes (VERIFIED_FINITE_RESULT)

Constraint added to the k = 2 synthesis (sec. 3; `stats: true`): for every training object, the target's
Krattenthaler statistics equal the source's, in F1 (fact (a)): Gog s = #{s : x_{2,s} = s}, t = #{s : x_{1,s} = 1};
Magog s' = #{s : x_{2,s} = 1}, t' = #{s : x_{1,s} = s}; encoded as two cardinality constraints per object over the
output literals. Existence question in full mode (the most expressive tables), grid `grids/t2star_stage1.json`, data
`t2star_stage1.jsonl`, all four combinations of map direction (GM = Gog -> Magog, MG = Magog -> Gog) and scan
direction, q in {1, 2, 3, 4, 6} (q = 5 is implied by q = 6), libraries A, D at w = 1 and D at w = 2 (324 predicates),
with the plain rule alphabet and with the *extended* alphabet that also has the bound-relative sources "1" and "s"
(y = 1 + c, y = s + c; marked br), which is the natural alphabet for statistics that count entries equal to a bound.

| map, scan | strongest class w = 2, D, br | plain alphabet, w = 2, D |
|---|---|---|
| GM, RL | SAT at n <= 4 (q = 1); **UNSAT at n <= 5 for q = 1, 2, 3, 4, 6** (3-10 s each) | UNSAT at n <= 4, every q <= 6 |
| GM, LR | SAT at n <= 4 (q = 1); **UNSAT at n <= 5 for every q <= 6** (< 1 s each) | UNSAT at n <= 4, every q <= 6 |
| MG, RL | SAT at n <= 4 (q = 1); **UNSAT at n <= 5 for every q <= 6** | SAT at n <= 4 (q = 1); UNSAT at n <= 5 (implied) |
| MG, LR | SAT at n <= 4 (q = 1); **UNSAT at n <= 5 for every q <= 6** | SAT at n <= 4 (q = 1); UNSAT at n <= 5 (implied) |

w = 1 (libraries A and D, plain and br): UNSAT already at n <= 4 for every q <= 6 in all four combinations
(run or implied).

**Statement (VERIFIED_FINITE_RESULT for this exact class; SAT encoding of `synth.py` with CaDiCaL, and for q = 1, 3, 6
in the GM-RL, GM-LR (q = 1) and MG-LR directions also the independent CP-SAT formulation of sec. 6a).**
No finite-state column transducer T(dir, q, w, P) with dir in {LR, RL}, q <= 6 states, window w <= 2, any table over
the full key of library D(2, w) (all clipped pairwise differences of window cells in [-3, 3], max/one/existence of
every window cell, the position flags), and output rules y_{r,s} in {x_{r',s+d} + c, 1 + c, s + c : |d| <= w,
|c| <= 2}, is an (s,t)-preserving bijection Magog(n,2) -> Gog(n,2), or Gog(n,2) -> Magog(n,2), simultaneously for
n = 2, 3, 4, 5. The SAT solutions at n <= 4 are real (re-checked with the independent evaluator of `tcore.py`:
bijective and (s,t)-preserving at n = 2, 3, 4) but are lookup-like and undefined on unseen keys at n = 6.

So a T2* bijection, if it exists as a uniform local rule, needs either more than 6 states, a window wider than 2,
or output rules outside "copy a window entry or a bound, shifted by at most 2" (e.g. Krattenthaler's k = 1 map
kappa deletes the leftmost entry of minimal slack, a non-local rule). The select-mode (Occam) T2* search is not
needed: select mode is a subclass of full mode.

## 6a. Independent cross-check of verdicts (CP-SAT; `cpsat_check.py`, data `cpsat_cross*.jsonl`)

A second formulation of the full-mode existence question, written separately from the SAT encoding (it shares only
the object lists, windows and predicate/rule evaluation of `tcore.py`): OR-tools CP-SAT, one worker, per-object runs
with AddElement table lookups, integer outputs with linear validity constraints, AllDifferent over integer hashes of
the outputs (complete injectivity), optional statistics and marginals as linear constraints; no CEGAR, no symmetry
breaking.

| configuration | SAT encoding | CP-SAT | time |
|---|---|---|---|
| T2*, GM, LR, w2, D, br, q = 1, n <= 5 | UNSAT | UNSAT | 2.1 s |
| T2*, MG, RL, w2, D, br, q = 1, n <= 4 | SAT | SAT | 0.1 s |
| k = 3, MG, LR, w1, A, q = 1, n <= 4 | UNSAT | UNSAT | 0.05 s |
| k = 3, MG, LR, w1, A, q = 2, n <= 4 | SAT | SAT | 17.2 s |
| k = 3, GM, RL, w1, A, q = 2, n <= 4 | UNSAT | UNSAT | 0.9 s |
| k = 3, GM, RL, w1, D, q = 2, n <= 4 (no marginals) | UNSAT | UNKNOWN (120 s) | - |
| k = 3, GM, RL, w1, D, q = 3, n = 4 alone (no marginals) | UNSAT | UNKNOWN (120 s) | - |
| k = 3, GM, RL, w2, D, q = 1, n = 4 alone | SAT | SAT | 0.5 s |
| k = 3, GM, RL, w1, D, q = 2, n <= 4, CP-SAT with marginals | UNSAT | UNSAT | 0.16 s |
| k = 3, GM, RL, w1, D, q = 3, n = 4 alone, CP-SAT with marginals | UNSAT | UNSAT | 0.14 s |
| k = 3, GM, RL, w2, D, q = 1, n = 4 alone, CP-SAT with marginals | SAT | SAT | 0.26 s |
| T2*, GM, RL, w2, D, br, q = 3, n <= 5 | UNSAT | UNSAT | 16.0 s |
| T2*, GM, RL, w2, D, br, q = 6, n <= 5 | UNSAT | UNSAT | 23.2 s |
| T2*, MG, LR, w2, D, br, q = 3, n <= 5 | UNSAT | UNSAT | 9.7 s |
| T2*, MG, LR, w2, D, br, q = 6, n <= 5 | UNSAT | UNSAT | 16.9 s |

All 14 decided cross-checks agree with the SAT encoding (the two UNKNOWNs are the pigeonhole instances without
marginals, decided in 0.1-0.2 s once the marginals are added). The T2* statement of sec. 6 is therefore supported by
two independent formulations at q = 1, 3, 6 in the directions checked.

## 7. Labels and kill criteria

* **Labels used.** VERIFIED_FINITE_RESULT: step 1 (Bettinelli in the class, n = 2..8); the positive control's
  maps (bijective at n <= 8, both project checkers at n = 3..8, equal to Bettinelli's Phi_n by the Rust
  reference check); every SAT/UNSAT verdict of the grids, for the exact class, library, rule alphabet and
  training range stated (one implementation: the SAT encoding of `synth.py`; UNSAT verdicts are
  VERIFIED_FINITE_RESULT only in the sense "the solver returned UNSAT on this CNF"; the CNF itself was not
  independently re-derived except where the CP-SAT cross-check is listed). EXPERIMENTAL_SIGNAL: timing and
  difficulty observations. No CANDIDATE_CONSTRUCTION and no PROOF_DRAFT.
* **Kill criteria for R8 (k = 3), fixed before the k = 3 runs:**
  1. a (library, w) whose full-mode class is UNSAT at n <= 5 for every q <= 6 is dead for every select-mode
     (sub)class, every q' <= 6 and every larger training range;
  2. if every exception-minimal select-mode solution trained on n <= 5 fails validation at n = 6, and the n <= 6
     training either times out (20 min) or fails at n = 7, the route is judged not viable within this budget;
  3. held-out n = 7, 8 are never used to change a design; a map that fails there is reported, not repaired.
* **Evaluation.** Criterion 1 fires for Gog -> Magog / RL / w = 1 (libraries A and D, i.e. every w = 1 key) and, for
  q <= 3, for Magog -> Gog / RL / w = 1 / A. Criterion 2 was not reached in its stated form: the n <= 5 instances were
  out of reach for the Occam search, so the one stage-2 run was trained on n <= 4; it failed validation at n = 5.
  Verdict: **R8 in this form is not viable within the budget** -- no k = 3 class was decided SAT at n <= 5, the Occam
  search produced a lookup table, and the T2* stepping stone is impossible in every searched class. A continuation
  would need either a much stronger solver setup for n <= 5 (the SAT-side instances time out at 240 s) or a
  different model class (wider windows, non-local rules such as "delete the entry of minimal slack", or output in
  another frame). Criterion 3 was respected: the automatic post-processing also printed n = 7 for the frozen stage-2
  spec after it had failed validation; nothing was changed afterwards.

## 7a. What was learned about the method

1. **The Occam form matters.** Per-state defaults plus exception minimisation turn a table fitted on n <= 5 into a
   rule that is defined for every n; without defaults the same fit is undefined on unseen keys at n = 6.
2. **Direction asymmetry at k = 2.** Gog -> Magog (RL) was found in 12 s (first injective solution) and reached its
   Occam form in 84 s; Magog -> Gog (LR) gave no injective solution in 4.6-7.5 min under three encodings. The
   Magog -> Gog map was instead obtained in 2.9 s as the fixed-mode inverse of the Gog -> Magog map. The same
   two-step route is the practical one at k = 3.
3. **Injectivity is a pigeonhole constraint.** UNSAT proofs with pairwise distinctness alone can be out of reach
   even for 44k-clause instances; the first-order marginals (implied cardinality constraints) make them
   immediate. CP-SAT with AllDifferent over output hashes has the same difficulty (UNKNOWN after 120 s on such an
   instance) unless the marginals are added as linear constraints.
4. **k = 3 at n <= 5 is at the edge.** Full-mode existence with q >= 2 at n <= 5 (436 objects, about 1.3M clauses)
   usually timed out at 240 s on the SAT side; n <= 6 (4862 more objects) was not attempted except through
   implication (UNSAT at n <= 5 implies UNSAT at n <= 6).

## 8. Step 6 (output in frame F3, CB12 control): not done

Not started: the budget (about 3 CPU-hours) went to the positive control, the k = 3 grid and T2*. The synthesiser
would need a target validator for GOGAm trapezoids along diagonals and the composition with the Schutzenberger
involution S (`src/p06/synth/r1/`); the SAT encoding of "valid after S" is not local, so it would need either CEGAR on
validity or an explicit encoding of S. Left open.

## 9. Reproduction

All commands from `src/p06/synth/r8/`, at `nice -n 5`, one core each:
* step 1: `python3 bett_class.py 8 ../../../../results/P06/synth/r8/bettinelli_transducer_check_n2-8.json`;
* positive control: `python3 runs.py ../../../../results/P06/synth/r8/grids/pc_gen2_GM_RL_q3_m4_n5.cfg.json OUT.json`
  (the recorded run was stopped during the minimality proof and post-processed with
  `python3 runs.py --from-checkpoint CFG ckpt/pc_gen2_GM_RL_q3_m4_n5.jsonl OUT.json`); frozen specs in
  `results/P06/synth/r8/pc_gen2_GM_frozen_specs.json`. That run predates the eager all-pairs injectivity (now the
  default for n with at most 450 objects); add `"eager_max": 0` to the config to reproduce its CEGAR setting;
* certificates and both checkers: `R8_SCRATCH=DIR python3 certs.py ../../../../results/P06/synth/r8/pc_gen2_GM_frozen_specs.json r8_pc_gm 3 8 --reference-bettinelli`;
* grids: `python3 adaptive.py GRID.json OUT.jsonl` for `grids/k3_stage1_GM_m.json`, `grids/k3_stage1_MG_m.json`
  (stopped after the MG-LR series), `grids/k3_stage1_MGRL_m.json`, `grids/t2star_stage1.json`; `python3 table.py grids/k3_stage2.json OUT.jsonl --timeout 300`;
  `python3 summarize.py OUT.jsonl` prints the tables;
* CP-SAT cross-check: `python3 cpsat_check.py ../../../../results/P06/synth/r8/grids/cpsat_cross.json 120`, then
  `cpsat_cross3.json` (with marginals) and `cpsat_cross2.json` (T2*, q = 3, 6) with 150-180 s; all rows in
  `results/P06/synth/r8/cpsat_cross.jsonl`.
* Budget used: about 2.5-3 CPU-hours in total over both sessions (1-2 processes at nice 5).
