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

## 4. Positive control (k = 2)

(in progress)

## 5. k = 3 configuration table

(pending)

## 6. T2* variant ((s,t) = (s',t'), k = 2)

(pending)

## 7. Labels and kill criteria

(pending)
