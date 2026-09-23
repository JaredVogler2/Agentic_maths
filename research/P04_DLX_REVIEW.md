# Adversarial review of `src/p04/dlx.c` (fast mode, splitting, sweep driver)

Date: 2026-09-23. Reviewer: an independent review agent. I did not change
`src/p04/dlx.c`, `src/p04/DLX_README.md` or `tests/p04/test_dlx.py`.

Scope:

* `src/p04/dlx.c`, sha256 `b242b9d642ef7c4d…` (HEAD `a76f8b9`; the same file is in
  `5454725`, `17525af` and `4fe6c30`).
* `src/p04/DLX_README.md`.
* The sweep driver in `tests/p04/test_dlx.py` (`sweep`, `run_parts`).
* The ledger lines in `results/P04/ledger.jsonl` produced by them.

My artefacts:

* `tests/p04/test_dlx_review.py`: kill suite, full-mode tests and a mutation driver.
* This report.
* Scratch files in `/tmp/p04_dlx_review/`.

**The claim that matters most.** The H = 3 infeasibility for n = 101..112 has only
one support: the fast mode

```
dlx --engine inc --sym --probe 99 --probe-len 2 --order 2 --part k/K --split-depth 4
```

It was run as K = 2 parts for n = 101..105 and K = 3 parts for n = 106..112. So I
concentrated on the `inc` engine, `--sym`, `--probe`, `--part` and the driver.

## Verdict

**I found no bug that can affect any recorded UNSAT claim.** I am confident that
the fast mode is a sound, exhaustive search for n = 101..112, with the same
reliability as the plain engine at n <= 100.

1. **The rules are sound.** I re-derived `--sym`, `--probe` (with `--probe-len`
   and the `probe_seen` shortcut) and `--part` from the problem statement
   (§2). All three are sound. `--sym` is also count-exact, as the README says.
2. **The code implements the rules.** I wrote an independent Python replica of
   the fast-mode search. It gives exactly the same results as the C `inc`
   engine for:
   * every whole H = 3 tree with n = 1..55, 60 and 64..84, and every H = 2
     tree with n <= 24;
   * **at the frontier sizes n = 101, 104, 107, 110, 112: the whole upper tree
     (levels < 4) and 43-44 random level-4 subtrees per n.**

   "The same" means identical edges, edges per level, rows deleted by the
   probe, probe failures, split nodes and mirror point.
3. **Deletions never hit a cover.** An instrumented copy of `dlx.c` logged every
   row that `--probe` and `--sym` deleted, on thousands of H = 2 nodes and on
   H = 3 and H = 4 instances that do have covers. None of the deleted rows
   belongs to a cover that satisfies the symmetry restriction and extends that
   node's partial cover.
4. **The internal state is correct.** At every node of H = 3 fast-mode runs up to
   n = 80, the incremental state (counters, available rows, uncovered points,
   symmetry state) matches a from-scratch recomputation from the path.
5. **Mutation testing: 27 of 27 non-equivalent mutants were killed.** The
   mutants cover every construct named in the task. I also found two
   equivalent mutants and explain them in §4.
6. **The binary and the ledger match the committed source.**
   * The running frontier binary is byte-identical to a fresh build of the
     committed `dlx.c` with the recorded flags.
   * Every n >= 101 ledger line records the right source hash, binary hash,
     flags, options and all K parts.
   * A fresh binary reproduces each line's split level (`split_nodes`) and
     mirror point.

**The finite result "no H = 3 cover for n <= 112" is trustworthy as far as
`dlx.c` is concerned.** The n = 113 line that the running sweep added during
this review passes the same provenance checks.

At n >= 98 the result rests on this one program, not on two independent ones.
Only n = 100 was also run with a different `dlx.c` code path: the plain
engine, which I re-ran (§5, F2).

The minor findings in §6 are about documentation, provenance hygiene and
driver hardening. None of them changes a recorded result.

## 1. What the fast mode computes

The model is in `dlx.c` lines 136-230. The rows are the pairs `(a,m)` with
`2 <= m`, `1 <= a <= m` and `a + (H-1)m <= n`. Row `(a,m)` stands for the class
`{a, a+m, ...} ∩ [1,n]`.

* A class that meets `[1,n]` has a unique least element `a`, and `a <= m`.
* The class has `>= H` hits exactly when `a + (H-1)m <= n`.

So every admissible congruence is exactly one row. Rows with the same point set
but different moduli are different rows.

`test_rows_formula` checks the RESULT field `rows` against an independent count,
for H = 2..5, n = 1..80 and n = 101, 112. `ledger_provenance` checks the same
field in every n >= 101 ledger line.

**`inc` engine (lines 722-793).** Each tree level has its own copy of three
things:

* the available-row bitset `A = AS[level]`;
* the per-point counters `cnt = CS[level]` (the number of available rows
  through each point);
* the uncovered-point bitset `Up = US[level]`.

The search runs these steps:

1. **Split test (only with `--part`).** At `level == split_depth`, the node
   takes the next global index `idx` and returns unless `idx % K == k`.
2. **Leaf.** If `Up` is empty, the node is a cover: it is counted with weight
   1 or 2 (§2.2). Part 0 alone counts leaves above the split level.
3. **Probe.** Run the probe at the node, in place on the node's own copy.
4. **MRV.** Pick the first uncovered point, in `--order`, with the fewest
   available rows.
5. **Branching.** For each available row `r` through that point, in increasing
   row index, build the child state:
   * `A2 = A & ~K[r]`, where `K[r]` is the set of rows that share a point or
     the modulus with `r`, including `r` itself;
   * `cnt2` is decremented for every removed row;
   * `U2 = Up & ~P[r]`;
   * then the `--sym` deletions are applied.

## 2. Soundness, re-derived

### 2.1 Branching is complete

Invariant, at every node:

* `A` ⊇ { rows of C \ path : C is a cover with path ⊆ C that satisfies the
  enumeration restriction R* of §2.2 };
* every row in `A` avoids every covered point and every used modulus;
* `cnt[x] = |A ∩ col(x)|` for every uncovered x.

The invariant holds at the root.

Branching keeps it. Every such C contains exactly one row through the MRV point
x, and that row lies in `A`. So branching over `A ∩ col(x)` puts each C in
exactly one child. The rows of C \ path \ {r} are disjoint from r and have other
moduli, so they survive `A & ~K[r]`.

The deletions in §2.2 and §2.3 keep the first line of the invariant. A leaf
(`Up` empty) is exactly a cover. So the tree enumerates exactly the covers with
R*, each once.

The instrumented copy (`h3_invariants`) recomputes lines 2-3 of the invariant
from `path[]` at every node: H = 3, n = 1..80, and H = 2, n = 2..24. It found no
violation.

### 2.2 `--sym` (reflection)

Let `R(x) = n+1-x`. R maps the class `S(a,m)` onto a class of the same modulus
with the same number of hits. The image is `{e', e'+m, ...}` with
`e' = n+1-max S(a,m)`. Because `a <= m`, the next point up would be
`n+1-a+m > n`, and the next point down would be `< 1`. So R acts on covers, and
it is an involution.

Fix `p != q = n+1-p`. For a cover K, let `mu(K)` be the modulus of the class
through p and `nu(K)` the modulus of the class through q.

* The class through p in RK is R(class through q in K). So `mu(RK) = nu(K)`
  and `nu(RK) = mu(K)`.
* **Type 1:** p and q lie in one class. RK is also of type 1.
* **Type 2:** p and q lie in different classes. Then `mu != nu`, because the
  moduli are distinct. Exactly one of K, RK has `mu < nu`, and in particular
  `K != RK`.
* **Mirror-invariant covers (K = RK) are always type 1.** Type 2 would give
  `mu = nu`, which is impossible.

**R\*** is "type 1, or `mu < nu`". Weighting each enumerated cover by 1 (type 1)
or 2 (type 2) gives `#type1 + 2·#{type 2 with mu < nu} = #covers`. So `--sym`
is count-exact.

**Enforcement (lines 773-787).** Suppose the chosen row r contains p, does not
contain q, and q is still uncovered (`save_qr < 0`). Every R\*-completion
covers q with some row s, which must have `m(s) > m(r)`:

* rows with `m(s) = m(r)` are already in `K[r]`;
* rows with `m(s) < m(r)` are the rows the code deletes, `A2 ∩ col(q) ∩ BLT[m(r)]`.

So exactly the non-R\* completions are cut. The case "r contains q, not p, p
uncovered" deletes the rows through p with modulus `> m(r)`, symmetrically.

When the second of p and q is covered later, no action is needed. The partner
point was uncovered when the first row was chosen: otherwise that row would
contain both points. So the restriction was already applied then.

`bs_p_has_q`, `bs_p_row` and `bs_q_row` are saved before, and restored after,
every child. At a leaf, `bs_p_has_q` describes the class through p on the
current path.

**The rule does not depend on the branching column.** It fires when a row
through p or q is chosen, whichever column MRV branched on. The mirror point is
chosen once, before the search: the first point in list order with the fewest
rows in the full matrix, excluding the middle point.

For `inc` with `--probe` this can differ from the column the engine actually
branches on at the root, because the probe runs first. That is harmless (§6,
F4).

The existence argument alone is enough for UNSAT: if a cover K exists, then K
or RK satisfies R\* and is found.

Checked by:

* `sym_every_point`: for every admissible p, n in {11, 17..23}, with all three
  engines. The enumerated set is exactly `{C : R*(C)}`, each cover once. The
  count equals the number of covers, and covers + mirrors = all covers. Type 1
  covers occur (for example, 4 of them for p = 3, 6, 9, ... at n = 20), so the
  weight-1 branch is exercised.
* `trace_soundness`.

### 2.3 `--probe`

**The rule.** At a node, let x be an uncovered point with `|A ∩ col(x)| <= K`,
and let r ∈ A be a row not through x that conflicts with every row of
`A ∩ col(x)`. Then r is in no completion C of the node, with or without R\*:

* C contains some s ∈ A through x;
* s is compatible with r (disjoint points, different modulus);
* but r ∈ K[s], a contradiction.

So deleting r keeps the invariant of §2.1. If some uncovered x has no row, the
node has no completion, and failing it is correct. The rule is applied at every
level `< D`, for D = 99, which is more than any depth reached (depth <= n/3).

Every set of deletions allowed by the rule is sound, so the choice of D and K
only affects speed. Probing inside the matrix already restricted by `--sym` is
also sound: the probe's completions (within A) include all R\* completions.

**Fixpoint and uniqueness.** A row that can be deleted stays deletable when A
shrinks:

* `|A ∩ col(x)|` only decreases, so the `<= K` test stays true;
* the conflict test is over a subset.

So the deletions converge to the unique greatest fixpoint, independent of scan
order. The dlx, bits and inc engines therefore produce the same tree.
`engines_tree` confirms this for H = 3 up to n = 78.

**The `probe_seen` shortcut (lines 687-699).** Inside one `inc_probe` call, A
only shrinks. So if `cnt[x]` has not changed, the option set `A ∩ col(x)` is the
same set. Then

```
X_new = A_new ∩ ~col(x) ∩ ⋂_{s ∈ A ∩ col(x)} K[s]  ⊆  X_old \ X_old = ∅
```

X_old was either removed from A or empty, and every X ⊆ A. So skipping loses no
deletion: the loop still ends at the same fixpoint. The loop ends only after a
full pass with no change. That pass checks `c == 0` for every uncovered point,
so a failure at the fixpoint is always detected.

One latent hazard needs `cnt` to be wrong. If `cnt[x] > 0` but
`A ∩ col(x) = ∅`, then `X` would keep a stale value from the previous point.
The invariant check shows that `cnt` is always exact, so this cannot happen.

**Restoring state on backtrack is exact by construction.**

* **`inc`:** the probe changes only `AS[level]` and `CS[level]` of its own node.
  The parent rebuilds these with `memcpy` from its own arrays before each child
  (lines 767-772), and no child writes a level `<= level`. Nothing needs undoing.
  * The globals shared across subtrees are handled: the sym triple is saved and
    restored, and `probe_seen` is reset on every call.
  * The scratch buffer `XS2`, used both as `Dl` and as the probe's `X`, is
    always recomputed before it is read.
* **`dlx`:** deletions go on a LIFO `hide_stack` and are undone in reverse order
  on every exit path (lines 429-433, 441, 472).
  * The `dlx_probe_unhide` mutant shows that the tests notice a missed undo.

### 2.4 `--part k/K --split-depth D`

The traversal of levels `< D` is a deterministic function of (n, H, options).

* The split test is the first statement of the search function. It comes
  before the leaf test and before the probe.
* Every level-D node therefore gets the same index in every part.
* Its state is determined by its path, so its subtree is identical to the
  unsplit subtree.

Each part explores exactly the level-D nodes with `idx ≡ k (mod K)`. So the
parts partition the level-D nodes, and hence the leaves at depth >= D.

Leaves above level D are counted only by part 0. Probing at a level-D node
happens only in the part that owns it. Probing above D changes the tree shape
in the same way in every part, because it depends only on the node state.

Consequence (verified): `Σ_k nodes_k = nodes_unsplit + (K-1)·E_up(D)`, where
`E_up(D)` is the number of edges out of levels `< D`. `E_up` can be measured
cheaply with `--part 999999999/1000000000`: that part owns no level-D node, so
only the upper tree runs.

* `test_parts` checks the counts, the leaves, the multiset of certificates,
  equal `split_nodes` in every part, and this node identity:
  * H = 2, n = 20..30, with (K, D) ∈ {(2,0), (2,1), (3,2), (4,3), (5,4), (7,4),
    (3,6), (2,8)};
  * H = 3, n = 60, 70, 80, with (K, D) ∈ {(2,4), (3,4), (3,2), (5,5)}.
* For the ledger, the `split_nodes` of every part of n = 101..112 equal a fresh
  recomputation and the Python replica (§5).

## 3. Empirical checks

Commands, all from the repository root:

```
python3 tests/p04/test_dlx_review.py                 # kill suite, normal ranges
python3 tests/p04/test_dlx_review.py --full          # + full-mode tests
python3 tests/p04/test_dlx_review.py --mutants       # mutation testing
python3 tests/p04/test_dlx_review.py --mutants --kill-matrix --mutant-names ...
```

| test | what | result |
|---|---|---|
| rows_formula | `rows` = independent count, H=2..5, n=1..80, and n=101/112 fast mode | PASS |
| h2_counts | H=2 n=1..32: plain dlx = json (n<=28) = README (29..32) = own enumeration (n<=24); 8 fast-mode variants (probe-len 1/2/3/inf, --probe 3, orders 0-3, dlx/bits/inc) equal | PASS |
| sym_every_point | every p, n ∈ {11,17..23}, 3 engines: exact R\* set, each once, count exact, mirror closure | PASS |
| replica_tree | Python replica = C inc: H=2 n=1..24 (7 configs), H=3 n=1..55,60,64; sym-point variants; parts | PASS |
| engines_tree | dlx = bits = inc (nodes, per-level nodes, leaves, max depth), fast mode and 3 other configs, H=2 n=17..26, H=3 n=45..78 | PASS |
| parts | as in §2.4 | PASS |
| trace_soundness | 147,635 deletion events (H=2, n ∈ {11,17..25}, every p, probe-len 1/2/3/inf): no deleted row lies in an R\*-cover that extends the node | PASS |
| relaxed_probe | same check, 23,625 events, and exact counts (9,120 covers, 4,444 of them H=3), for H=3 n=3..40, H=4 n=4..48, H=2 n=2..18 with repeated moduli allowed (instrumented copy: equal moduli do not conflict; probe code unchanged), so H>=3 instances have covers | PASS |
| h3_invariants | node invariants recomputed from the path (H=3 n=1..70,75,80; H=2; parts) | PASS |
| endsearch_nodes | plain dlx and plain inc nodes = endsearch − 1, n=71..80 | PASS |
| replica_h3_large (full) | whole fast-mode tree, H=3, n=65..84 | PASS (56 s) |
| frontier_samples (full) | n=101/104/107/110/112, upper tree and random level-4 subtrees, C = replica | PASS (150 s) |
| h3_fast_vs_plain (full) | H=3 n=1..90: fast and plain dlx UNSAT; fast node counts = ledger for every n | PASS (111 s) |
| ledger_provenance (full) | §5 | PASS |
| sanitizer (full) | `-O1 -g -fsanitize=address,undefined -fno-sanitize-recover=all`, 446 runs (H=2 n<=26 all engines/options with `--all-certs`, H=3 n<=60,70,80, parts, time limit, bad options); results equal to the -O3 build | PASS |

**Frontier samples.** "Upper" is the number of edges out of levels < 4. "Samples"
is the number of level-4 subtrees compared. The last column is the total number
of edges in those subtrees. Every value compared was identical in C and in the
replica: edges, probe deletions, probe failures and leaves.

| n | upper edges | level-4 nodes | samples | edges in samples |
|---|---|---|---|---|
| 101 | 27,192 | 23,844 | 44 | 99,603 |
| 104 | 34,547 | 30,549 | 44 | 166,315 |
| 107 | 41,343 | 36,887 | 44 | 658,551 |
| 110 | 46,546 | 41,712 | 44 | 611,219 |
| 112 | 54,669 | 49,263 | 43 | 831,485 |

**Why the H = 3 tests are not enough on their own, and what covers the gap.**
For the real H = 3 problem, every soundness check at the level of covers is
vacuous: there are no covers to lose. So an over-deleting probe would still
report UNSAT. The gap is covered in four ways:

* **(a) The code is independent of H.** H enters only in `build()`. Its output
  is checked by `rows_formula`, by the ledger `rows` field, and by
  `endsearch_nodes`: the endsearch rows were computed independently.
* **(b) Exact counts and traces.** The probe and sym code is exercised with exact
  counts and deletion traces where covers exist: H = 2, and H = 3 / H = 4 with
  repeated moduli.
* **(c) The replica matches.** The replica reproduces the C tree exactly on H = 3,
  including frontier-size samples. The C code therefore does at H = 3 what the
  proven rule prescribes.
* **(d) The internal state is exact.** The invariant checker confirms it on
  H = 3 runs.

## 4. Mutation testing

`python3 tests/p04/test_dlx_review.py --mutants` builds each mutant of `dlx.c` in
`/tmp/p04_dlx_review/mutants/`. It runs the quick kill suite and stops at the
first failure. Each mutation is an exact text substitution; the target's number
of occurrences is asserted, so a changed source fails loudly instead of testing
nothing.

Class U means the mutant is **unsound**: it can lose covers or give wrong
counts. Class D means it is sound but **deviates** from the specified tree or
counters. A D mutant cannot fake an UNSAT, but the tests must still notice it.

| # | mutant | what it breaks | class | first killing test |
|---|---|---|---|---|
| 1 | probe_union | probe uses union instead of intersection of conflict sets | U | h2_counts |
| 2 | probe_keep_col | probe does not exclude the rows through x | U | h2_counts |
| 3 | probe_one_extra | probe deletes one row too many (an option of x) | U | h2_counts |
| 4 | probe_seen_not_reset | `probe_seen` not reset per call | D | replica_tree |
| 5 | probe_counters_stale | probe deletes rows without updating counters | D, and U through F5 (stale counters can reach the stale-`X` path) | replica_tree |
| 6 | probe_fail_ignored | a point with 0 rows does not end the probe | D | replica_tree |
| 7 | probe_one_pass | no fixpoint iteration | D | replica_tree |
| 8 | sym_pair_off_by_one | mirror pair (p, n-p) | U | h2_counts |
| 9 | sym_wrong_side | p-side restriction deletes modulus > m | U | h2_counts |
| 10 | sym_restore_q | q row not restored on backtrack | U (over-enumerates) | h2_counts |
| 11 | sym_restore_p | p row not restored on backtrack | U (over-enumerates) | h2_counts |
| 12 | sym_weight | weights 1/2 swapped | U (count) | h2_counts |
| 13 | sym_p_has_q_lost | `p_has_q` never set | U (count) | h2_counts |
| 14 | sym_skip_mod4 | p-side restriction skipped for modulus 4 | U (over-enumerates) | replica_tree |
| 15 | sym_q_side_skip_mod5 | q-side restriction skipped for modulus 5 | U (over-enumerates) | h2_counts |
| 16 | cnt_copy_short | counter array copied without point n (restore bug) | U | replica_tree |
| 17 | split_le | leaves at the split level counted by part 0 only | U | replica_tree |
| 18 | split_ge | round-robin at every level >= D | U | replica_tree |
| 19 | split_after_probe | split test after the leaf test and the probe | U (count) | replica_tree |
| 20 | bound_H3_only | rows with a + (H-1)m = n dropped, only for H >= 3 | U | rows_formula |
| 21 | bound_a_lt_m | rows with a = m dropped | U | rows_formula |
| 22 | maxmod_off | largest modulus (n-2)/(H-1) | U | rows_formula |
| 23 | conflict_no_modulus | bitset conflicts ignore equal moduli >= 5 | U | h2_counts |
| 24 | mrv_last_tie | MRV ties to the last point | D | replica_tree |
| 25 | order2_mid | `--order 2` middle wrong for even n | D | replica_tree |
| 26 | dlx_probe_unhide | dlx engine: one probe-hidden row never restored | U | h2_counts |
| 27 | dlx_sym_undo | dlx engine: `p_row` not reset by `sym_undo` | U (over-enumerates) | h2_counts |

**Result: 27/27 killed.** The run takes 2 min 18 s. Command:
`python3 tests/p04/test_dlx_review.py --mutants`.

**Equivalent mutants found (and replaced).**

* "Skip the p-side restriction when p's class has modulus 2": no row through q
  has modulus `< 2`.
* "Skip it when the modulus is 3": the only smaller modulus is 2. A class mod 2
  and a class mod 3, each with >= 2 hits in [1,n], always intersect: they meet
  in every 6 consecutive integers, and short cases check directly. So such a
  cover cannot contain both.

These two do not reveal a weakness in the tests. They show that the restriction
is vacuous for those moduli. I replaced them with modulus 4 (p side) and
modulus 5 (q side), and both are killed.

**Kill matrix.** Several independent tests catch each of the most dangerous
mutants. Command:
`--mutants --kill-matrix --mutant-names probe_union,probe_one_extra,sym_wrong_side,sym_skip_mod4,split_le,bound_H3_only,cnt_copy_short`.

| mutant | killed by |
|---|---|
| probe_union | h2_counts, sym_every_point, replica_tree, engines_tree, trace_soundness, relaxed_probe |
| probe_one_extra | h2_counts, sym_every_point, replica_tree, engines_tree, trace_soundness, relaxed_probe |
| sym_wrong_side | h2_counts, sym_every_point, replica_tree, engines_tree, trace_soundness, h3_invariants |
| sym_skip_mod4 | replica_tree, engines_tree, trace_soundness, h3_invariants |
| cnt_copy_short | replica_tree, engines_tree, trace_soundness, h3_invariants, endsearch_nodes |
| split_le | replica_tree, parts |
| bound_H3_only | rows_formula, replica_tree, relaxed_probe, endsearch_nodes |

`sym_skip_mod4` is not caught by the H = 2 counts. It over-enumerates only
covers in which p's class has modulus 4 and q's class has modulus 2 or 3, and no
tested n has such a cover. It is caught by the tree replica, the deletion trace
and the invariant checker. This is why those structural tests are part of the
kill suite and not just the counts.

## 5. Binary and ledger provenance

* **Binary.** A fresh build, `gcc -O3 -march=native -Wall -Wextra -Werror` (the
  flags of `tests/p04/test_dlx.py`), of the committed `src/p04/dlx.c` has sha256
  `22cc5f9a28f4c823…`.
  * It is **byte-identical** (`cmp`) to `/tmp/p04_dlx_test_6pt4budu/dlx`, the
    binary running the n = 113/114 frontier.
  * It equals the `binary_sha256` of every ledger line from n = 96 to 113.
* **Source.** Every n >= 96 ledger line of `dlx.c` records `dlx_c_sha256 =
  b242b9d6…`, which is the file at HEAD.
* **Every n >= 101 UNSAT line** (test `ledger_provenance`) satisfies all of these:
  * solver `dlx.c/inc`;
  * `argv` = the production options (plus `--time-limit 600` for n <= 105);
  * `cflags` as above;
  * `min_modulus = 2`, `max_modulus = (n-1)/2`, no excluded moduli;
  * `rows` = the independent count;
  * `count = 0` and `count_complete` true;
  * `threads = jobs = K` = the number of parts, with part labels exactly
    `0/K .. K-1/K`, every part UNSAT and complete;
  * the parts' node counts add up to the recorded total;
  * every part's `split_nodes` equals a fresh recomputation;
  * `sym_point` equals the default a fresh binary picks.

  Per n:

| n | rows | sym point | level-4 nodes (parts, = fresh) | K | total nodes | time limit |
|---|---|---|---|---|---|---|
| 101 | 849 | 68 | 23,844 | 2 | 49,387,463 | 600 s, parts 199 s |
| 102 | 866 | 35 | 29,111 | 2 | 61,972,708 | 600 s |
| 103 | 883 | 69 | 28,174 | 2 | 87,608,560 | 600 s |
| 104 | 900 | 35 | 30,549 | 2 | 102,785,744 | 600 s |
| 105 | 918 | 70 | 32,589 | 2 | 161,413,638 | 600 s, parts 349 s |
| 106 | 935 | 36 | 34,830 | 3 | 196,745,540 | none |
| 107 | 953 | 72 | 36,887 | 3 | 338,306,712 | none |
| 108 | 971 | 37 | 39,920 | 3 | 364,804,024 | none |
| 109 | 989 | 73 | 41,577 | 3 | 540,871,034 | none |
| 110 | 1,007 | 37 | 41,712 | 3 | 620,342,377 | none |
| 111 | 1,026 | 74 | 47,697 | 3 | 1,027,251,087 | none |
| 112 | 1,044 | 38 | 49,263 | 3 | 1,235,303,022 | none |
| 113 | 1,063 | 76 | 48,285 | 3 | 1,904,150,777 | none (added during this review) |

  The n = 106 `UNKNOWN` line with `"--part", "k/2"` is a manually aborted run.
  Its note says so, and it is superseded by the complete 3-part line.

**Plain engine at n = 97 and n = 100.** I re-ran both with the committed
binary. Each run used 2 parts with split depth 4. The unsplit count is
Σ parts − E_up(4), where E_up(4) is the number of edges above level 4 (§2.4).

| n | part nodes | E_up(4) | unsplit nodes (committed plain dlx) | comparison |
|---|---|---|---|---|
| 97 | 57,365,614 + 56,857,479 = 114,223,093 | 40,973 | **114,182,120** | endsearch frontier record: 114,192,587 total over 3 parts, minus 2 × 5,233 upper nodes = 114,182,121 (endsearch counts the root): **equal** |
| 100 | 143,082,583 + 144,095,952 | 49,357 | **287,129,178** | ledger line `dlx.c/dlx` n = 100 says **330,536,873** |

Both parts were UNSAT at both n.

* At n = 97 the committed plain engine and endsearch (two independent
  programs) still visit the identical tree.
* At n = 100 the committed plain engine re-proves UNSAT. But the recorded
  plain-engine line **cannot be reproduced**: it came from an unrecorded early
  revision whose tree was different (see F2).

## 6. Findings

None of these can change a recorded UNSAT.

* **F1 (provenance, cosmetic).** The `git_commit` field of the `dlx.c` ledger
  lines is `HEAD` at run time, not a commit that contains the source used.
  * The 100 inc lines n = 1..100 and the 95 plain lines n = 1..95 record
    `e2147ff`. That commit's `dlx.c` has sha256 `ced6abaf…` (it predates the
    `probe_seen` shortcut).
  * Their `dlx_c_sha256` is `b242b9d6…`, the file committed in `4fe6c30` and
    unchanged since. So the source is identified by the sha, not by the
    commit.
  * Suggestion: record `git hash-object src/p04/dlx.c` or refuse to sweep with
    a dirty `dlx.c`.
* **F2 (provenance, the most substantive finding; no effect on the truth of
  any claim).** The plain-engine n = 100 line (`dlx.c/dlx`, 330,536,873 nodes,
  `dlx_c_sha256: null`) was written by an uncommitted early revision. Its
  `revision_note`, and DLX_README.md, say that "the dlx-engine search path used
  by this run is unchanged in the committed file". **That is false.**
  * The committed plain engine visits 287,129,178 nodes at n = 100 (§5).
  * The committed plain engine agrees exactly with endsearch at n = 71..97.
  * So the early revision searched a different tree. Its source is lost, so the
    line cannot be audited.
  * n = 100 is still settled: my re-run with the committed plain engine is
    UNSAT, and so is the fast mode.
  * Proposed ledger fix (for the orchestrator; the ledger is not in my paths):
    add a `dlx.c/dlx` n = 100 line from the committed source. Run
    `python3 tests/p04/test_dlx.py --sweep 100 100 --jobs 2 --ledger -- --engine dlx`;
    it should report 287,178,535 total nodes over the two parts. Also mark the
    old line as "unreproducible revision, superseded", and correct the README
    sentence.
* **F3 (driver hardening).** `run_parts` combines whatever RESULT lines it
  receives. It does not assert that it received exactly `jobs` of them with
  the labels `0/K..K-1/K`, or that their `split_nodes` agree.
  * A part that exited 0 without a RESULT line would currently shrink the set
    silently. This is not a realistic failure: a crash gives a nonzero code,
    which the driver rejects.
  * Every recorded line passes these checks (§5).
  * Proposed hardening in `run_parts`:
    ```python
    assert len(parts) == jobs and sorted(p["part"] for p in parts) == [f"{k}/{jobs}" for k in range(jobs)]
    assert len({p["split_nodes"] for p in parts}) == 1
    ```
* **F4 (documentation).** Two README statements are out of date or inaccurate.
  * The README's headline says "no cover for any n <= 105". The ledger now
    reaches n = 112, and later lines are being added by the running sweep.
  * The README says the default mirror point is "the column MRV picks at the
    root", "so the restriction takes effect at the first branching". For
    `--engine inc --probe`, the probe runs before the root MRV. The branching
    column can then differ from `sym_point`, which is computed on the full
    matrix. This does not affect soundness or counts (§2.2).
* **F5 (latent, not reachable).** In `inc_probe` (not `bs_probe`, which counts
  from `A` directly), if `cnt[x] > 0` but no row of `A` passes through `x`,
  `X` keeps its previous contents and would be deleted.
  * This requires the counter invariant to be broken.
  * The invariant is verified at every node of the H = 3 runs above.
  * A defensive `if (first) continue;` after the inner loop would remove the
    hazard.

## 7. Resources used

About 30 CPU-minutes, of which about 12 went to the two plain-engine re-runs
(n = 97, 100). Everything ran at normal priority, with at most 2 of my
processes at a time. No running sweep was touched.
