# P06 synthesis R8: exact SAT synthesis of finite-state column transducers in frame F1

**Status line (updated incrementally).** In progress. No bijection candidate so far. Step 1 is done
(Bettinelli's (n,2) map and its inverse are in the class; VERIFIED_FINITE_RESULT for n = 2..8).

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
training n <= 5 = 263 objects; 647... 940 prefix-tree nodes, 44,095 variables, 426,220 clauses):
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
* **What was needed:** q = 3 (2 states used for Psi, 3 for Phi), w = 1, m = 4 selected predicates out of 37,
  training n <= 5, the exception (Occam) bias with per-state defaults. Without the defaults the n <= 5 solution is
  undefined on 37 objects at n = 6 (cells never exercised at n <= 5; previous run, Bettinelli's own 4 predicates).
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

### 5.2 Existence in full mode (stage 1; `adaptive.py`, grid `grids/k3_stage1.json`, data `k3_stage1.jsonl`)

Question: is there ANY transducer of the class T(dir, q, w, P_L) in full mode (the table may depend on the full
key of library L) that is a bijection Magog(n,3) -> Gog(n,3) (MG) or Gog(n,3) -> Magog(n,3) (GM) for every
training n? Rules y = x_{r'}[s+d] + c, |d| <= w, c in [-2, 2]; no position information beyond the library's
flags. Monotonicity (the classes are nested in q, w, L, and a larger training set is a stronger requirement) is used
to skip implied runs. Stages: n <= 4 (60 s), then n <= 5 (180 s + 60 s hard limit), complete eager injectivity,
CaDiCaL 1.5.3. Results (U = UNSAT, S = SAT, T = timeout, (i) = implied):

(table filled in below as the runs finish)

## 6. T2* variant ((s,t) = (s',t'), k = 2)

(pending)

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
