# P06 synthesis R2: 3-row tail-swap programs (Bettinelli generalised) in the conjugate frame F1

**Status line.** No bijection candidate. No program in any searched fragment of the R2 language is a bijection
even at n = 4, where there are 42 objects. So no program reached the held-out stage. The route is judged not
viable in this form (§9).

* **Written:** 2026-09-26 by the R2 synthesis subagent of the P06 session. The first run (about 06:25–07:54 UTC)
  was killed by a usage limit before it wrote this note. The resumed run (12:25 UTC on) did three things:
  * rebuilt the record from the code and data;
  * repaired one soundness gap in the search pruning (§4.3) and re-ran the affected searches;
  * wrote this note.
* **Scope:** task R2 of `research/P06_TECHNIQUES.md` §5, "OSC-VIC". Generalise Bettinelli's (n,2) bijection to
  3 rows. That map is a row swap with a first-conflict tail swap and three cases, in the frame F1.
* **Labels** are those of `prompts/00_VERIFICATION_PROTOCOL.md`. Nothing here is a novelty claim or a bijection
  claim.
* **Conventions:** `research/P06_FROZEN_STATEMENT.md` §1–3. Bet16 is Bettinelli, arXiv:1512.03305v2 (fetched;
  copy in the session scratchpad `r2/bet_1512.03305v2.pdf`). The constraints C1–C4 are those of
  `research/P06_TECHNIQUES.md` §0.
* **Owned files:**
  * code: `src/p06/synth/r2/`;
  * data: `results/P06/synth/r2/`.

  `src/p06/gogmagog.py` and `verifiers/p06/` were used read-only.

---

## 0. Summary

1. **Bettinelli reproduced as a 2-row program (VERIFIED_FINITE_RESULT; a reproduction).**
   * His map was re-implemented in F1 from Bet16 as "compare, find the first conflict, swap the tails, three end
     cases" (§2).
   * Both project checkers accept it for n = 3..9, including 1,070,324 objects at n = 9.
   * The frame F1 was re-derived from Zeilberger's conditions. It was checked as a set equality against the
     foundation enumerators for all k ≤ n ≤ 7 (§1).
2. **A language of 3-row programs, searched exhaustively (VERIFIED_FINITE_RESULT for the stated fragments).**
   * The language has:
     * Φ-type and Ψ-type tail swaps on the row pairs (1,2), (2,3) and (1,3), with parametrised conflict
       predicates, moved-box and tail shifts, and four end rules;
     * branches on the third row;
     * conflict-register reuse and global conflicts;
     * ±1 tail shifts;
     * words of up to 7 moves (§3).
   * Both directions were searched: 14 maximal fragments, 8.6·10⁸ program evaluations (9.9·10⁸ over all final
     runs).
   * **No program is a bijection at n = 4**, where there are 42 objects (§4). The search is complete within each
     fragment's cost and depth box.
   * The first session's pruning was unsound for moves that read the conflict register. The resumed run repaired
     it and repeated every affected run, with the same outcome (§4.3).
3. **Near misses (EXPERIMENTAL_SIGNAL).**
   * **Fewest failures at n = 4:** 7 of 42. They are attained by 2-move programs that run Bettinelli on two rows
     and ignore the third. By C1 these are dead for n ≥ 5; they map 0.5% of Magog(7,3) correctly.
   * **Best at n = 5:** B01 ; B12(sQ=0,E=1) ; B01(sQ=−3), with 267 of 387 objects good and 281 distinct valid
     images.
   * **The leaders decline with n:** 0.69, 0.62 and 0.56–0.59 good at n = 5, 6, 7. At n = 7 the failures are
     spread over both classes: 37–45% of the conflict-free objects and 51–54% of the others fail (§5).
4. **Counting does not kill the route; the conflict-free END case blocks every Bettinelli-type end rule
   (VERIFIED_FINITE_RESULT for the stated classes).**
   * **Prefix feasibility (§7.1).** A Hall-type condition allows crossed first-conflict schemes for n ≤ 7. The
     k = 2 control returns Bettinelli's own scheme as the extremal one.
   * **Extremal scheme at k = 3.** For Bettinelli's bug predicate on both adjacent pairs it is prefix offsets
     (−1, −1, −2) with the end case starting at K_end = n−2.
   * **Tables (§7.2).** Bijections respecting that scheme exist for n = 5, 6, 7, and both checkers accept them.
     This is EXPERIMENTAL_SIGNAL only: they are lookup tables that grow with n.
   * **End rule (§7.3).** At that scheme no box-rearrangement END rule exists for the doubly bug-free objects, even
     after a 2-case split. Those objects are 86%, 77% and 69% of Magog(n,3) at n = 5, 6, 7, and 40 of the 42 at
     n = 4. So the n = 4 filter is essentially a test of end rules, and every program fails it.
   * **Conflict statistics (§7.4).** No first-conflict statistic of the scanned forms is equidistributed between
     Magog(7,3) and Gog(7,3). The families were 648 single-pair statistics per side, and 3,780 two-pair Magog
     statistics against 420,552 Gog combinations. The same scan recovers Bettinelli's statistic at k = 2.
5. **Constraints (§6).**
   * C1 is what kills the fewest-failure programs.
   * C2 excludes no program of the language, since only final maps are judged. It predicts that plain
     compositions of 2-row moves fail, which the word searches confirm.
   * C4 does not apply.
6. **Held-out stage (§8):** vacuous, since there is no survivor. The harness is ready and was self-tested on
   Bettinelli.
7. **Verdict (§9):** the tail-swap route is not viable in this form. If it is revisited, attack the END case first.

---

## 1. The frame F1 (re-derived and checked)

Write Zeilberger's Gog trapezoid as d_{i,j} and the Magog trapezoid as c_{i,j} (FROZEN §1). Set

* Magog: X[r][s] := c_{r+1,s+1};
* Gog: X[r][s] := d_{s+1,r+1} − r, i.e. column r+1 of d shifted down by r.

Indices are 0-based, with r = 0..k−1 and s = 0..n−r−1. In both families row r has length n−r, is weakly
increasing, and satisfies 1 ≤ X[r][s] ≤ s+1. The families differ only in the relation between consecutive rows:

* **Magog:** X[r+1][s] ≤ X[r][s] ("descending").
* **Gog:** X[r][s] ≤ X[r+1][s] **and** X[r][s+1] ≤ X[r+1][s] + 1 ("ascending, no jump").

**Derivation (Gog).** Write x_{r,s} := X[r−1][s−1] = d_{s,r} − (r−1), with r and s 1-based. Column r of d has
length n+1−r, because L_i ≥ r iff i ≤ n+1−r. Each Gog condition then translates as follows:

| Gog condition (Z96) | F1 form |
|---|---|
| (ii) d_{s,r} ≤ d_{s+1,r} | x_{r,s} ≤ x_{r,s+1}: the rows are weakly increasing |
| (i) d_{s,r} < d_{s,r+1} | x_{r,s} + r − 1 < x_{r+1,s} + r, i.e. x_{r,s} ≤ x_{r+1,s} |
| (iii) d_{s,r+1} ≥ d_{s+1,r} | x_{r+1,s} + r ≥ x_{r,s+1} + r − 1, i.e. x_{r,s+1} ≤ x_{r+1,s} + 1 |
| the bounds r ≤ d_{s,r} ≤ s+r−1 | 1 ≤ x_{r,s} ≤ s; they also absorb (iv) and (v) |

The Magog statement is the definition read row by row.

**Check.** `src/p06/synth/r2/f1.py` has its own generator `gen_f1` and its own validators. Its self-test
compares, as sets, the images of the foundation enumerators (`gogmagog.iter_gog_trapezoids` and
`iter_magog_trapezoids`) with `gen_f1`, validates every object, and round-trips Gog objects. It passes for every 1 ≤ k ≤ n and 2 ≤ n ≤ 7
(`results/P06/synth/r2/f1_frame_selftest_n2-7.log`, 40 s). This is a VERIFIED_FINITE_RESULT with two
generators, one of them the foundation's.

The survey's §1 states the same frame (lit: `frame1.py`), so this agrees with it.

## 2. Task 1: Bettinelli's map as a 2-row program (VERIFIED_FINITE_RESULT; a reproduction)

Take k = 2 in F1. The Magog object is a = X[0] (length n) ≥ b = X[1] (length n−1). The Gog object is
x = X[0] ≤ y = X[1]. Bettinelli's notation maps to ours as m₂ = a, m₁ = b, g₁ = x, g₂ = y + 1.

**Φ = F01 (Magog → Gog)** runs as follows, with 1-based indices:

```
compare : bug(t) :<=> b_{t+1} > a_t + 1                      (t = 1..n-2)
find    : k := first bug
swap    : x := b_1..b_k , a_k , b_{k+1}-2 .. b_{n-1}-2        (case 1: the box a_k stays in the long row)
          y := a_1..a_{k-1} , a_{k+1}-1 .. a_n-1
end     : no bug and a_{n-1} < a_n : the same with k = n-1    (case 2)
          no bug and a_{n-1} = a_n : x := b , a_n+1 ; y := a_1..a_{n-1}   (case 3)
```

**Ψ = B01 (Gog → Magog)** runs as follows:

```
scan    : k := max{ t in [2, n-1] : y_{t-1} <= x_{t+1} }
swap    : a := y_1..y_{k-1} , x_{k+1} , y_k+1 .. y_{n-1}+1 ;  b := x_1..x_k , x_{k+2}+2 .. x_n+2
end     : k = n-1 and x_n = y_{n-1}+1 :  a := y , x_n-1 ;  b := x_1..x_{n-1}
```

The third case uses the erratum reading g_{1,n} = g_{2,n−1} (FROZEN §5).

**What the program does.**
* It exchanges the contents of the two rows. The long Magog row becomes the short Gog row.
* The exception is one box: at the first conflict, a_k stays in the long row, so that the lengths n and n−1 are
  kept.
* The tails are shifted by −2 and −1.
* The first-conflict position k is **preserved as a statistic**. The inverse reads it back by a max-scan. This
  is the design feature §7.4 tests at k = 3.

**Verification** (`bett_verify.py`; data `results/P06/synth/r2/bettinelli_f1_verify_n3-7.json` and
`…_n8-9.json`). Each certificate was written in both formats. It was checked by:
* the Python checker `gogmagog.check_certificate`, with forward = Ψ, inverse = Φ and `enumerate_sets=True`;
* the Rust verifier `p06_verify check --convention zeilberger --reference bettinelli`.

| n | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|
| \|(n,2)\| | 7 | 35 | 219 | 1594 | 12935 | 113945 | 1070324 |
| case 1 / 2 / 3 | 0/4/3 | 2/20/13 | 24/122/73 | 240/864/490 | 2357/6841/3737 | 23592/59002/31351 | 242862/544322/283140 |
| Python checker | ok | ok | ok | ok | ok | ok | ok |
| Rust verifier | ACCEPT | ACCEPT | ACCEPT | ACCEPT | ACCEPT | ACCEPT | ACCEPT |

The certificate SHA-256s are in the JSON files. At n = 9 the Rust digest is `3336c9f0…`.

**The end case dominates.** Cases 2 and 3 (no conflict) make up most of Magog(n,2):

| n | 4 | 5 | 6 | 7 | 9 |
|---|---|---|---|---|---|
| share of cases 2 + 3 | 0.943 | 0.890 | 0.849 | 0.818 | 0.773 |

(`results/P06/synth/r2/endcase_stats.log` and the table above.) The k = 3 analogue is of the same size: 86%, 77%
and 69% at n = 5, 6, 7 (§7.3). An (n,3) program therefore stands or falls with its end rule.

## 3. Task 2: the DSL of 3-row programs

### 3.1 Programs and their meaning

* **State:** the three F1 rows R0 (length n), R1 (length n−1) and R2 (length n−2), plus a *conflict register*
  KREG, initially 0.
* **Program:** a word o₁ ; o₂ ; … applied from left to right.
* **Direction.** A Magog→Gog program is run on Magog(n,3) and judged against Gog(n,3); a Gog→Magog program the
  other way round. Both directions are searched: the inverse of a short program need not be short in the
  language.
* **Well-definedness.** A program fails on an input if an intermediate entry leaves the window [−8, 23]. This is
  part of the language's semantics, and the Python reference and the C engine implement it identically.

Every move acts on a pair of positions i < j. Let d = j − i ∈ {1, 2}. The move exchanges the contents of the two
rows, except that d boxes of row i stay in row i: P_k (and P_{k+1} if d = 2) for an F move, X_{k+1} (and X_{k+2})
for a B move. This keeps the row lengths at n, n−1, n−2.

Moves are named by 0-based positions: F01/B01 act on rows 1–2, F12/B12 on rows 2–3, and F02/B02 on rows 1–3.
S_r is a shift of the 0-based row r.

**F_ij(al, de, tau, tau2, sP, sQ, E): the Φ-type move.** Let P = R_i (length p) and Q = R_j (length q = p − d).
* **Conflict:** k := min{t ∈ [1, min(p, q−al)] : Q_{t+al} > P_t + de}.
* **Conflict found:**
  * R_i ← Q_1..Q_k, P_k+tau, [P_{k+1}+tau2 if d = 2], Q_{k+1}+sQ, …, Q_q+sQ;
  * R_j ← P_1..P_{k−1}, P_{k+d}+sP, …, P_p+sP.
* **No conflict:** the end rule E decides.
  * E = 0 is Bettinelli's rule: use k := q if P_{p−1} < P_p, else "append+1".
  * E = 1 always uses k := q.
  * E = 2 is always "append+1"; E = 3 is always "append+0".
  * Here "append+e" means R_i ← Q, P_{p−d+1}+e, …, P_p+e and R_j ← P_1..P_{p−d}.
* **Defaults.**
  * d = 1: Bettinelli's Φ, al=1, de=1, tau=0, sP=−1, sQ=−2, E=0.
  * d = 2 ("two Bettinelli steps at once"): al=2, de=2, tau=tau2=0, sP=−2, sQ=−4, E=1.

**B_ij(al, de, tau, tau2, sP, sQ, E): the Ψ-type move.** Let X = R_i (length p) and Y = R_j (length q = p − d).
* **Scan:** k := max{t ∈ [2, min(q+1, p−max(al,d))] : Y_{t−1} ≤ X_{t+al} + de}, and k := 1 if there is none.
* **Formula:**
  * R_i ← Y_1..Y_{k−1}, X_{k+1}−tau, [X_{k+2}−tau2], Y_k−sP, …, Y_q−sP;
  * R_j ← X_1..X_k, X_{k+d+1}−sQ, …, X_p−sQ.
* **"Unappend":** R_i ← Y, X_{p−d+1}−1, …, X_p−1 and R_j ← X_1..X_{p−d}. It is used when k = q and one of the
  following holds: E = 0 and X_p > Y_q, or E = 2. It is never used when E = 1.
* **Defaults.**
  * d = 1: Bettinelli's Ψ, al=1, de=0, tau=0, sP=−1, sQ=−2, E=0.
  * d = 2: al=2, de=0, sP=−2, sQ=−4, E=1.

**Optional branch on the third row** (h = 3−i−j). At the conflict k, one comparison chooses the alternative
parameters (atau, asP, asQ) in place of (tau, sP, sQ). The comparison is R_h[k+bo] ≤ P_k + bv, R_h[k+bo] ≤ Q_k + bv,
or the same two with ≥. Here bo, bv ∈ {−1, 0, 1}.

**Register modes (non-local state).** Every move writes its conflict into KREG (0 means the end rule was used).
* km = 1 forces k := KREG + ko, with ko ∈ {−1, 0, 1}: "reuse the previous conflict".
* km = 2 (F moves only) sets k := min(own conflict, first Bettinelli bug of either adjacent pair): a global
  first conflict.

**Shift S_r(±1, ko, E).** It adds ±1 to R_r from position KREG + ko on. When KREG = 0, E = 1 shifts only the last
entry, and E = 0 does nothing.

**Description length (cost).** The costs are:
* 1 per move, plus 1 per parameter that differs from the Bettinelli default;
* plus 1 for a register mode;
* plus 1 for a move of the "inverse" kind in the mixed alphabets;
* a branch move costs 2 + (deviations of the alternative parameters);
* a shift costs 1, or 2 with E = 1.

The search enumerates all words with total cost ≤ C and length ≤ D.

Sorting-network words are covered. For example, F01 ; F12 ; F01 applies the reversal s₁s₂s₁ to the row contents,
which is the crossed pairing c→x, b→y, a→z of `research/P06_FIBRES.md` §7. The (0,2) moves transfer two boxes at
once. Branches and register modes are the two ways the survey's §2.4 conclusion allows a 3-row rule to "act on
three rows at once or carry non-local state".

### 3.2 Alphabets

| family | ops | contents (ranges per move) |
|---|---|---|
| F | 2160 | F moves on (0,1), (1,2) (d = 1): de ∈ {0,1,2}, tau ∈ {−1,0,1}, sP ∈ {−2..0}, sQ ∈ {−3..0}, E ∈ {0..3}. F moves on (0,2) (d = 2): de ∈ {1,2,3}, tau, tau2 ∈ {−1,0,1}, sP ∈ {−3..−1}, sQ ∈ {−5..−2}, E ∈ {0..3} |
| B | 1620 | B moves on the same pairs: de ∈ {−1,0,1}, tau, (tau2) ∈ {−1,0,1}, sP ∈ {−2..0} or {−3..−1}, sQ ∈ {−3..0} or {−5..−2}, E ∈ {0,1,2} |
| FB / BF | 3780 | F ∪ B; the non-natural kind costs +1 |
| Fbr / Bbr | 2487 | the default move on each pair plus one third-row branch: bc ∈ {1..4}, bo, bv ∈ {−1,0,1}, (atau, asP, asQ) differing from the default in 1–2 places |
| Fkm / Bkm | 1180 / 816 | moves with ≤ 2 deviations, each also in the register modes |
| Fkms / Bkms | 253 / 200 | moves with ≤ 1 deviation, register modes, and the 48 shifts |
| words | 15 | the default F move on each pair in km ∈ {0,1,2}, and the default B move on each pair in km ∈ {0,1}; cost 1 each |

### 3.3 Engine, pruning and cross-checks

* **Engine.** `src/p06/synth/r2/r2eng.c` holds all Magog/Gog(n,3) objects for n = 4..6 in memory and runs a DFS
  over words.
* **Scoring.** For each complete word it computes the map on the 42 objects at n = 4:
  * a word whose n = 4 map is not injective is discarded;
  * otherwise it is a **tested program**, and its score is **fail4**, the number of the 42 images that are not
    valid;
  * if fail4 = 0, the word is run on all 387 objects at n = 5 and all 4862 at n = 6 (validity and
    injectivity), and reported as a survivor if it passes.
* **Near-miss lists.** For each run the engine keeps the best words by fail4 and, separately, by the number of
  distinct valid images at n = 5.
* **Pruning.** A prefix is discarded when it merges two n = 4 objects, since no suffix can separate them. That
  is sound only if the suffix cannot read anything but the state; §4.3 gives the repair.
* **Semantics cross-check.** `dsl.py` is an independent Python reference for every move. `python3 dsl.py check`
  compares the engine's full n = 4, 5 statistics with the reference, on random programs with and without
  branches, register modes and shifts. In the resumed run it passed on 3,608 (program, n, direction)
  cases (`results/P06/synth/r2/dsl_check_v2engine.log`). It ran against the compiled v2 engine, whose move and
  evaluation code is that of `r2eng.c` (only MAXDEPTH differs).
* **Pruning cross-check.** `prune_check.py` counts by brute force, on small alphabets:
  * the words whose final n = 4 map is injective, which must equal the v2 engine's count;
  * the words all of whose prefixes are state-injective, which must equal `r2eng.c`'s count.

  Both engines agree exactly in 5 of 5 cases (`results/P06/synth/r2/prune_check.log`).

## 4. Search sizes and outcome (VERIFIED_FINITE_RESULT for the stated fragments)

### 4.1 Result

The table lists the maximal runs only. Every other run is an exact rerun or lies inside one of these cost and
depth boxes; the full list, including the superseded first-session register runs, is in
`results/P06/synth/r2/search_summary_final.json`.

* **"Tested"** counts the complete words whose n = 4 map is injective.
* **"Fewest n=4 failures"** is the minimum of fail4 over those words.
* **"Best n=5"** is the largest number of distinct valid images at n = 5 (of 387) among the words that were
  evaluated at n = 5:
  * for the `r2eng.c` rows, the 100 best by fail4;
  * for the v2 rows, in addition the 100 best by n = 5 score among all tested words with fail4 ≤ 20.

  For runs with only the first list the column is a lower bound. The first session's "…b" reruns of F/B/FB/BF at
  cost 8–9 had the second list as well. They reach 267 on the F side, for F01(de=2,sQ=−3) ; F12(E=1) ; F01, a
  word that also lies inside F_d3c10, whose fail4-ranked list shows only 246. On the B side they reach 281, the
  same as the fail4-ranked lists.

| run | engine | direction | alphabet (ops) | depth | cost | programs tested | pass n=4 | fewest n=4 failures (of 42) | best n=5 | CPU s |
|---|---|---|---|---|---|---|---|---|---|---|
| F_d3c10 | r2eng.c | Magog→Gog | F moves, all deviations (2160) | 3 | 10 | 116,356,028 | 0 | 9 | 246 | 283 |
| F_d4c8 | r2eng.c | Magog→Gog | F moves, all deviations (2160) | 4 | 8 | 15,208,364 | 0 | 9 | 246 | 75 |
| FB_d3c9 | r2eng.c | Magog→Gog | F + B moves (3780) | 3 | 9 | 49,334,112 | 0 | 7 | 150 | 148 |
| Fbr_d3c9 | r2eng.c | Magog→Gog | default F + one row-3 branch (2487) | 3 | 9 | 189,666,065 | 0 | 15 | 231 | 529 |
| Fkm_d3c7 | r2eng_v2.c | Magog→Gog | F (≤ 2 dev.) + register modes (1180) | 3 | 7 | 3,650,056 | 0 | 9 | 269 | 15 |
| Fkms_d4c6 | r2eng_v2.c | Magog→Gog | F (≤ 1 dev.) + registers + shifts (253) | 4 | 6 | 37,182,701 | 0 | 7 | 269 | 110 |
| words_F_d7 | r2eng_v2.c | Magog→Gog | 15 default moves + registers (15) | 7 | 7 | 57,213,951 | 0 | 11 | 271 | 231 |
| B_d3c10 | r2eng.c | Gog→Magog | B moves, all deviations (1620) | 3 | 10 | 71,727,744 | 0 | 11 | 281 | 169 |
| B_d4c8 | r2eng.c | Gog→Magog | B moves, all deviations (1620) | 4 | 8 | 10,331,835 | 0 | 9 | 281 | 45 |
| BF_d3c9 | r2eng.c | Gog→Magog | B + F moves (3780) | 3 | 9 | 39,194,864 | 0 | 7 | 168 | 117 |
| Bbr_d3c9 | r2eng.c | Gog→Magog | default B + one row-3 branch (2487) | 3 | 9 | 164,089,698 | 0 | 10 | 278 | 457 |
| Bkm_d3c7 | r2eng_v2.c | Gog→Magog | B (≤ 2 dev.) + register modes (816) | 3 | 7 | 2,016,312 | 0 | 11 | 281 | 7 |
| Bkms_d4c6 | r2eng_v2.c | Gog→Magog | B (≤ 1 dev.) + registers + shifts (200) | 4 | 6 | 28,658,064 | 0 | 7 | 269 | 72 |
| words_B_d7 | r2eng_v2.c | Gog→Magog | 15 default moves + registers (15) | 7 | 7 | 80,109,241 | 0 | 7 | 269 | 329 |
| **total (14 maximal runs)** | | | | | | **864,739,035** | **0** | **7** | **281** | 2,587 |

* **Totals.**
  * All final runs, including the nested ones and the reruns: 990,449,321 evaluations, 0 passing n = 4.
  * The first session's recorded total, including the runs now superseded, was 1,054,473,936.
  * The maximal runs still overlap in part; for example, the depth-≤ 3 part of F_d4c8 lies inside F_d3c10.
* **Engine version.** Runs without the n = 5-ranked list used an earlier `r2eng.c` build that lacked only that
  list. The pairs F_d3c9/F_d3c9b, B_d3c9/B_d3c9b, words_*_d6/…b and *kms*/…b report identical tested and pruned
  counts, so the search logic was the same.

### 4.2 Reading the table

* **Nothing passes n = 4.** Hence nothing passes n = 5 and there are no survivors. As a finite statement: for
  every word w in each fragment (alphabet, cost ≤ C, length ≤ D), w is not a bijection Magog(4,3) → Gog(4,3)
  (resp. Gog(4,3) → Magog(4,3)).
  * **Completeness.** The DFS visits every word in the box. Pruning drops only prefixes that no suffix can make
    injective, and the brute-force check of §3.3 confirms this.
  * **Evidence status.** There is one search implementation. Its move semantics and its pruning are cross-checked
    against an independent Python reference and brute force on samples, not on the whole search.
* **n = 4 is almost a pure END test.** 40 of the 42 objects at n = 4 have no conflict in either adjacent pair,
  on either side (§5). The n = 4 filter therefore mainly tests how the moves' end rules and their compositions
  treat conflict-free objects. It kills every one of them. This agrees with the END-rule result of §7.3 at
  n = 5, 6.
* **More depth or cost does not help.**
  * The fewest n = 4 failures (7) are already reached by 2-move programs (§5).
  * The best n = 5 score, 281 distinct valid images, is already reached at cost 5 by
    B01 ; B12(sQ=0,E=1) ; B01. Among the words evaluated at n = 5, no larger box improves on it, up to cost 10
    and depth 4.
  * Depth 7 words add only 2 over depth 6 on the F side (269 → 271).
* **The kinds of move.**
  * Third-row branches (Fbr/Bbr) were the costliest fragments and did not beat the plain moves.
  * The register modes (reuse of the previous conflict) produced the best F-side words. An example is
    F01{k=prev+0} ; F12 ; B12 ; F12{k=prev+0} ; F01 ; B12 ; F12.

### 4.3 Soundness repair made in the resumed run

`r2eng.c` keyed its prefix pruning on the F1 state alone. When a later move reads the conflict register (km = 1,
or a shift), two objects in the same state but with different registers can still be separated. So the recorded
register-mode runs (Fkm, Bkm, Fkms, Bkms, words) could have skipped programs.

`r2eng_v2.c` differs from `r2eng.c` only in the DFS. It prunes a prefix only when two objects reach the same
(state, register) pair. A prefix that merges states but keeps the registers apart is not a tested program, since
it is not injective, but it is still extended. The move semantics and the evaluation path are unchanged.

Every register-mode run was repeated with v2 (`search_v2.py`; `results/P06/synth/r2/search_v2_*.json`). The v2
counts are 0.8–8.5% higher:

| run | recorded | v2 |
|---|---|---|
| Fkm_d3c7 | 3,508,926 | 3,650,056 |
| Bkm_d3c7 | 2,001,112 | 2,016,312 |
| Fkms_d4c6 | 34,268,362 | 37,182,701 |
| Bkms_d4c6 | 27,906,565 | 28,658,064 |
| words_F_d7 | 54,164,894 | 57,213,951 |
| words_B_d7 | 74,248,183 | 80,109,241 |
| Fkm_d4c6 | 280,972 | 291,326 |
| words_F_d6 | 3,958,068 | 4,141,609 |

**No re-run has a program passing n = 4**, and every run's fewest n = 4 failures are unchanged. So the gap did not
hide a solution in these fragments.

The register-free runs stand as recorded, because their pruning was sound.

Two other engine notes:
* **The depth-7 runs.** `r2eng.c` has MAXDEPTH 6. Its depth-7 runs overflowed a near-miss record only into the
  printed `valid5` field, which nothing uses. The decisions, counts and move ids are unaffected, and v2 has
  MAXDEPTH 8.
* **The value window [−8, 23]** is part of the semantics (§3.1).

## 5. Near misses (task 4: smallest failures)

The data are in `results/P06/synth/r2/nearmiss_top.json` (best by the n = 5 score, from the first session) and
`nearmiss_fail4min.json` (best by n = 4 failures, plus a re-analysis of the n = 5 leaders, from the resumed run).
Both use the Python reference semantics.

"Good" means valid and not shared with another object. The END class is the set of objects with no conflict:
* on the Magog side, no Bettinelli bug in either adjacent pair;
* on the Gog side, Bettinelli's inverse scan finds k at the end for both adjacent pairs.

The CONFLICT class is the rest. At n = 4 the classes have 40 and 2 objects; at n = 7 they have 52462 and 24043
on the Magog side, and 62312 and 14193 on the Gog side.

**Good objects per n.** Each cell gives good / total, with the fraction in brackets. The last column gives the
failing objects at n = 7 per class.

| program | dir. | cost | n = 4 | n = 5 | n = 6 | n = 7 | n = 7 failing: END / CONFLICT |
|---|---|---|---|---|---|---|---|
| *best by the n = 5 score* | | | | | | | |
| F01{k=prev+0} ; F12 ; B12 ; F12{k=prev+0} ; F01 ; B12 ; F12 | M→G | 7 | 31/42 | 266/387 (0.687) | 3057/4862 (0.629) | 44756/76505 (0.585) | 37% / 52% |
| F01{k=prev−1} ; F12(E=1) ; F01 | M→G | 5 | 31/42 | 264 (0.682) | 3017 (0.621) | 43860 (0.573) | 38% / 54% |
| B01 ; B12(sQ=0,E=1) ; B01(sQ=−3) | G→M | 6 | 31/42 | 267 (0.690) | 3008 (0.619) | 42766 (0.559) | 42% / 53% |
| B01 ; B12(sQ=0,E=1) ; B01 | G→M | 5 | 31/42 | 261 (0.674) | 2919 (0.600) | 41475 (0.542) | 45% / 51% |
| *fewest n = 4 failures* | | | | | | | |
| S2(+1 from k−1, end:last) ; F01 | M→G | 3 | 35/42 | 84 (0.217) | 182 (0.037) | 378 (0.005) | 99% / 100% |
| S2(−1 from k−1, end:last) ; B01 | G→M | 3 | 35/42 | 84 (0.217) | 182 (0.037) | 378 (0.005) | 99% / 100% |
| F01 ; B12(tau=1,sP=−2,E=1) ; F12(tau=1) | M→G | 8 | 35/42 | 98 (0.253) | 297 (0.061) | 884 (0.012) | 99% / 99% |
| F12(de=0,sQ=−3,E=1) ; B12(de=−1) ; B01 | G→M | 8 | 35/42 | 168 (0.434) | 915 (0.188) | 5186 (0.068) | 94% / 91% |
| B01 ; B12{k=prev+0} ; B02 ; F12 ; F02 ; F01 ; B01 | G→M | 7 | 35/42 | 265 (0.685) | 1261 (0.259) | 5480 (0.072) | 92% / 97% |
| F12(E=3) ; F01 ; F12(E=3) (best F-only by n = 4) | M→G | 5 | 33/42 | 246 (0.636) | 2547 (0.524) | 34105 (0.446) | 49% / 69% |

**Smallest failures and their local configurations.**
* **n = 4.** Every failing object lies in the END class, and every violated condition sits at the right end of a
  row.
  * For the fail4 = 7 programs the violation is the bound (or monotonicity) of the last entry of the third row.
    For S2 ; F01, for example, the shift raises c₂ = 2 to 3. In the Gog→Magog direction it sometimes comes
    together with the Magog relation between rows 2 and 3 in the last column.
  * The failing configurations are the doubly bug-free ones, mostly with b_{n−2} = b_{n−1}.
* **n = 5, the n = 5 leaders** (`nearmiss_top.json`).
  * **Magog→Gog.** The violations are the monotonicity of the long Gog row x at its last entry (53 objects) and
    x ≤ y or y ≤ z in the last column. The failing objects cluster in the doubly bug-free configurations with
    b_{n−2} = b_{n−1}: 54 of the 112 objects with a_{n−1} < a_n and 39 of the 63 with a_{n−1} = a_n fail. The
    few objects with a bug at the second-last position of (a,b) fail completely (6/6 and 4/4).
  * **Gog→Magog.** The violations are the Magog relation between rows 1 and 2 two or three columns from the
    right (39 objects), and the bound of row 1 there (28). The objects fail when both inverse scans end at the
    last position, especially with y_{n−1} = z_{n−2}+1.
* **n ≥ 6.** The failures also fill the CONFLICT class.
  * For the Magog→Gog leaders its failure rate grows from 30% at n = 5 to 45% at n = 6 and 52–54% at n = 7.
  * For the Gog→Magog leaders it stays at 51–62%.
  * The END failure rate grows from 28–32% at n = 5 to 37–45% at n = 7.

**What this shows.**
* No program in the language is close to a bijection in a way that improves with n.
* The C1-violating programs with the fewest n = 4 failures collapse to 0.5% at n = 7.
* The n = 5 leaders lose about 5 points of good fraction per step in n.

## 6. How the survey constraints entered (task 3)

* **C1 (the k = 2 part must depend on the third row).**
  * A program whose output rows x, y are a function of the Magog rows a, b alone would induce an (n,2) bijection
    compatible with truncation. `research/P06_FIBRES.md` Theorem A excludes that for every n ≥ 5.
  * Such programs (F01 or B01 alone, possibly with shifts S2 of the third row) were not filtered explicitly. They
    are a negligible part of every alphabet.
  * They matter for reading the near-miss lists. The fewest-n=4-failure program, "S2(+1 from k−1, end:last) ;
    F01", is of this type. It is Bettinelli on rows 1–2 with the third row untouched except its last entry. So
    it is dead for all n ≥ 5 no matter what repair is added, and closeness at n = 4 is not a meaningful ranking.
* **C2 (no mixed intermediate class is equinumerous).**
  * C2 only forbids a factorisation Magog → C → Gog through a *whole* class C defined by local inequalities.
    The language never requires an intermediate state to lie in any class, since only the final map is judged.
    So C2 excludes no program a priori, and none was pruned by it.
  * What C2 predicts is that plain compositions of 2-row moves do not work. The words runs confirm this. No word
    of up to 7 default Bettinelli moves, on any pairs, in either kind and with register reuse, is a bijection at
    n = 4.
  * This is why the language also has third-row branches, register modes, global conflicts and 2-box (0,2)
    moves, the "simultaneous / non-local" escape routes. None of them helped either.
* **C4 ((s,t) and β are incompatible)** does not bite: the language imposes no statistic, and Bettinelli's
  k = 2 map preserves none.
* **The m-extension filter** (survey S4, Krattenthaler's (m,n,3)). The engine supports it (`eval DIR N M`), but it
  was never reached, because no program passed n = 4.

## 7. Structural probes: why the route fails, and what counting still allows

### 7.1 Prefix feasibility of crossed first-conflict schemes (VERIFIED_FINITE_RESULT)

This probe (`prefixfeas.py`) is independent of how the tails are rewritten. Consider any program of Bettinelli
form:
* a conflict predicate π with first conflict K(X), or K := K_end if there is none;
* an image that keeps the **crossed** prefixes x[1..K+e_x] = c[1..], y[1..K+e_y] = b[1..] and
  z[1..K+e_z] = a[1..].

It must satisfy the following, for every κ and every prefix pattern P:

  (*) #{X ∈ Magog(n,3) : K(X) ≥ κ, prefix(X) = P} ≤ #{Y ∈ Gog(n,3) : prefix(Y) = P}.

The prefixes here are those of length κ+e. The sets of admissible images are laminar (nested or disjoint), so by
Hall's theorem (*) is also **sufficient** for the existence of *some* prefix-respecting bijection, given as a
table.

* **Positive control, k = 2** (n = 5..8, exact frontier). For Bettinelli's predicate the maximal feasible schemes
  are ((e_x, e_y), K_end) = ((−1,−2), n) and ((0,−1), n−1). The second one **is Bettinelli's map**: x keeps
  b[1..K], y keeps a[1..K−1], and K_end = n−1. The probe therefore recovers the known solution as extremal.
* **k = 3, broad scan.** There were 115,200 combinations of predicate, offsets and K_end. The predicates are ORs
  of a (0,1) bug with offset δ₁, a (1,2) bug with offset δ₂ and position shift ε₂, and an (0,2) comparison;
  offsets range over {−2..1}³ and K_end over n−4..n. The number passing (*) is:
  * 20,674 at n = 5;
  * 11,310 at n = 6;
  * 186 of the 1,191 Pareto-maximal ones at n = 7.

  (`prefixfeas_k3.log`; this took 7.8 CPU-minutes.)
* **k = 3, exact frontiers** at n = 5..7 (`prefix_frontiers.json`). With Bettinelli's bug predicate on *both*
  adjacent pairs at the same position, the **unique** maximal scheme is (e_x, e_y, e_z) = (−1, −1, −2) with
  K_end = n−2. Bettinelli's k = 2 values are e_x = 0 and K_end = n−1.

  The frontiers for the other predicates are:

  | predicate | maximal feasible schemes |
  |---|---|
  | (1,1) with ε₂ = +1 | ((−1,−1,−2), n−2), ((−1,−1,−1), n−3), ((0,−2,−2), n−3) |
  | (0,0) | ((−1,−2,−2), n−1), ((−1,−1,−1), n−2), ((0,−1,−2), n−2), ((0,−1,−1), n−3) |
  | (1,·) only | ((−2,−1,−2), n−3), ((−1,−1,−2), n−4) |
  | (·,1) only | ((−1,−2,−2), n−4) |
  | (2,2) | ((−1,−2,−2), n−4) |

**Conclusion.** Counting does **not** exclude a crossed first-conflict program for (n,3) at n ≤ 7. Any such
program must live at or below these frontiers.

### 7.2 Prefix-respecting table bijections (EXPERIMENTAL_SIGNAL; tables, not rules)

`laminar_match.py` builds a second code path, a constructive deepest-first greedy on the laminar family. Its
result is independent of `prefixfeas.feasible`. For the scheme predicate (1,1,0), offsets (−1,−1,−2), K_end = n−2,
it builds a prefix-respecting bijection Magog(n,3) → Gog(n,3) for n = 5, 6 and 7.

Both checkers accept all three (`laminar_table_cert_n{5,6,7}.json`; Rust digests `89a7b750…`, `bae59def…` and
`37e70534…`). The parameters were not stored with the certificates. The resumed run recovered them by
re-deriving the n = 5 and n = 6 certificates bit for bit (`laminar_id.py`), and the other candidate schemes do
not reproduce the hashes.

These are **lookup tables with |(n,3)| entries**. They are not rules, and they would grow with n (387, 4862 and
76505 entries). They show only that the extremal crossed scheme is consistent with counting.

### 7.3 The end case: no box-rearrangement end rule (VERIFIED_FINITE_RESULT, n = 5, 6)

The objects with no bug in either adjacent pair are the doubly bug-free ones. Their share of Magog(n,3) is:

| n | 4 | 5 | 6 | 7 |
|---|---|---|---|---|
| doubly bug-free | 40/42 | 334/387 = 86% | 3733/4862 = 77% | 52462/76505 = 69% |
| K = K_end class of the scheme | | 93% | 84% | 75% |

(`endcase_stats.log`.) At the maximal
scheme of §7.1 their image must keep x[1..n−3] = c, y[1..n−3] = b and z[1..n−4] = a. It must fill the 7 window
cells x_{n−2}, x_{n−1}, x_n, y_{n−2}, y_{n−1}, z_{n−3}, z_{n−2} from the 7 input cells c_{n−2}, b_{n−2}, b_{n−1},
a_{n−3}..a_n.

`endrule_csp.py` searches all **box-rearrangement end rules**: each window cell receives a *distinct* window input
cell plus a constant in {−2..2}. The search is exhaustive and checks validity at n = 5 and n = 6 together. It
finds:
* **no valid rule at all.** The only placements that keep validity for the first five cells are the identity
  crossed ones, z = a_{n−3}, a_{n−2}; y = b_{n−2}, b_{n−1}; x_{n−2} = c_{n−2}. After that, a_{n−1} and a_n
  cannot be placed at x_{n−1}, x_n with any shift. The search dies after 6 nodes.
* **no valid rule after splitting** the class into two cases by any one of 8 end equalities: a_{n−1}=a_n,
  a_{n−2}=a_{n−1}, a_{n−3}=a_{n−2}, b_{n−2}=b_{n−1}, b_{n−1}=a_{n−1}, b_{n−1}=a_{n−2}+1, c_{n−2}=b_{n−2} and
  c_{n−2}=b_{n−3}+1 (`endrule_csp.log`).

The class used is the doubly bug-free set, a subset of the scheme's K = K_end class, so the negative result
carries over to that class.

Compare k = 2, where Bettinelli's end rule is exactly such a rearrangement: x := b, a_{n−1} and
y := a_1..a_{n−2}, a_n−1 (case 2).

**Consequence.** At k = 3 the two surplus boxes of the long Magog row a have to travel *through* the middle row
to reach the long Gog row x. A Bettinelli-type end rule cannot do this by moving boxes.

### 7.4 Conflict statistics (VERIFIED_FINITE_RESULT for the stated families)

In Bettinelli's map the first-bug position on the Magog side equals a scan statistic on the Gog side. That is how
Ψ finds k. Any R2 program that works the same way forces the two statistics to be equidistributed.

* **Positive control, k = 2** (`scanstats.py`, n = 4..8). The family has 216 statistics per side: first, last
  or count of t with R_j[t+al] ≷ R_i[t] + de, over ordered row pairs, al ∈ {0,1,2} and de ∈ {−2..3}, up to one
  shift that is the same for all n. Exactly one pair matches: the Magog first bug and a Gog last-scan, with shift
  −1. This is Bettinelli's pair.
* **k = 3, single pairs** (648 statistics per side). At n = 5, 6 exactly 11 pairs match. They are all built from
  rare events; on the Magog side it is c_{t+2} > b_{t+1} + 2. They are constant at n = 5, and 99.3% on one value
  at n = 6. **All 11 fail at
  n = 7** (`scanstats_single.log`; resumed-run recheck of all 11 in `scanstats_single_recheck_n5-7.log`).
* **k = 3, global conflicts** (`scanstats2.py`). There are 3,780 non-degenerate Magog "first conflict over two
  pairs" statistics (min of two first-scans), to be matched against min or max of any two Gog scans:
  * 77,528 pairs match at n = 5 and 6;
  * **none** matches at n = 7 (`scanstats2.log`).

**Conclusion.** No 3-row program can preserve a first-conflict position of these forms and read it back with a
scan, which is how Bettinelli's inverse works.

## 8. Task 4: held-out stage

There was no survivor, so nothing was frozen for n = 7, 8, 9 and no inverse program had to be checked. The
held-out harness is ready: `verify_prog.py` takes an explicit F1 rule Φ and an explicit inverse rule Ψ. For each
n it:
1. writes both certificate formats;
2. runs `gogmagog.check_certificate(forward=Ψ, inverse=Φ, enumerate_sets=True)` and
   `p06_verify check --convention zeilberger`.

It was self-tested on Bettinelli (k = 2, n = 3..6, both ACCEPT;
`results/P06/synth/r2/harness_selftest_bettinelli.json`) and used for the §7.2 tables. The near-miss
failure counts at n = 6, 7 in §5 play the role of the held-out numbers. The best programs lose ground as n grows.

## 9. Viability verdict

**Verdict: the tail-swap route is not viable as specified.** "As specified" means Bettinelli's first-conflict
2-row move, generalised to 3 rows by composing moves (including sorting-network words), by third-row branches,
by conflict-register reuse and by 2-box moves. The reasons:

1. **The exhaustive search fails at n = 4.**
   * It made 8.6·10⁸ program evaluations in 14 maximal fragments of the language (9.9·10⁸ over all final runs),
     in both directions.
   * Not one program maps (4,3), the 42 size-4 triangles, bijectively.
   * The best miss 7 of 42 objects. The programs attaining that are C1-dead for n ≥ 5 (§6).
   * The best n = 5 score recorded is 281 of 387 distinct valid images.
   * The n = 5 leaders fall from 0.69 to 0.62 to 0.56–0.59 good at n = 5, 6, 7 (§5). They are not converging.
2. **Two structural obstructions explain the failure; the conflict cases fail as well.**
   * **The END case.** At n = 4 almost every object is conflict-free, and for n ≤ 7 most are. For Bettinelli's
     predicates on both pairs, the counting-maximal crossed scheme has no box-rearrangement end rule (§7.3). At
     k = 3 the two surplus boxes of the long Magog row must pass through the middle row. There the ascending and
     no-jump conditions stop every constant-shift placement.
   * **The inverse.** No first-conflict statistic of the scanned forms is equidistributed between Magog(7,3) and
     Gog(7,3) (§7.4). An inverse therefore cannot recover the conflict position by a scan, which is how
     Bettinelli's Ψ works.
   * **The conflict cases.** From n = 6 on, the leaders fail on about half of the conflict objects too (§5). The
     END rule is the first obstruction, not the only one.
3. **What stays open, and is not excluded.** Counting still allows crossed first-conflict maps up to the
   frontier of §7.1; table bijections of this kind exist for n = 5, 6, 7 (§7.2). Such a map would need an END
   rule that changes values across several cells (not a rearrangement), and a way to identify its case that is
   not a single scan statistic. Nothing in the search points to a uniform rule of that kind. This is a
   description of the gap, not a conjecture.

**Recommendation.**
* Stop enumerating R2 programs. More depth or cost buys little:
  * the minimum n = 4 failure count (7 of 42) is already reached by 2-move programs;
  * the best n = 5 scores (269–281 distinct valid images of 387) are reached at cost 5–7 and do not improve in
    the larger boxes.
* If R2 is revisited, attack the END case first, as a separate constraint problem. Look for a uniform rule on
  the doubly bug-free objects (86%, 77% and 69% of Magog(n,3) at n = 5, 6, 7) that realises the §7.1 extremal scheme. The template
  would be a small non-affine rule on the 7-cell window, required to be the same at n = 5, 6, 7 (a SAT or CSP
  formulation). Without an END rule, no tail-swap design can work. With one, the conflict cases could be
  re-attempted with the prefix frontier as a hard constraint.

## 10. Reproduction, files and accounting

**Environment.**
* 4 shared CPUs (Linux 6.18 VM), gcc 13.3.0 (`-O2`), Python 3.11.15, numpy 2.4.6.
* Every run used `nice -n 5`, with at most 2 heavy processes.
* The repository head at the end of the resumed run was `41744d7`. The session's checkpoint commits pick up these
  files; this agent made no commits.
* Source hashes:
  * `results/P06/synth/r2/SOURCE_SHA256.txt`: the first-session versions. It was re-checked at resume, and all
    14 files match.
  * `SOURCE_SHA256_resumed.txt`: all files at the end of the resumed run.

**Code (`src/p06/synth/r2/`).**

| file | role |
|---|---|
| `f1.py` | Frame F1: conversions, validators, generator, Bettinelli Φ/Ψ in F1; self-test (§1) |
| `bett_verify.py` | Task 1: Bettinelli in F1, certificates, both checkers |
| `proto.py` | Prototype 3-row move; checks that the default move on (0,1) equals Bettinelli (n ≤ 7) |
| `dsl.py` | Python reference semantics of all moves, the alphabets, and the C-vs-Python check |
| `r2eng.c`, `search.py` | First-session engine and driver (`R2_SCRATCH` = directory of the compiled `r2eng`) |
| `r2eng_v2.c`, `search_v2.py` | Register-sound engine and driver (resumed run) |
| `prune_check.py` | Brute-force check of both engines' pruning semantics |
| `nearmiss.py`, `report_nearmiss.py`, `nearmiss_fail4.py` | Near-miss analyses |
| `verify_prog.py` | Held-out harness: explicit Φ and Ψ, both checkers |
| `prefixfeas.py` | Condition (*) and frontiers (§7.1) |
| `laminar_match.py`, `laminar_id.py` | Laminar table bijections and certificates; parameter recovery (§7.2) |
| `endrule_csp.py` | End-rule CSP (§7.3) |
| `scanstats.py`, `scanstats2.py`, `scanstats_recheck.py` | Statistic probes (§7.4) |
| `endcase_stats.py` | Sizes of the END case |
| `summarize.py` | Final accounting (§4) |

**Data (`results/P06/synth/r2/`).**

| files | content |
|---|---|
| `bettinelli_f1_verify_*.json` | §2 |
| `search_*.json` (first session) and `search_v2_*.json` (resumed) | one per run, with near-miss lists |
| `search_summary.json` | first session |
| `search_summary_final.json` | final accounting |
| `prune_check.log`, `dsl_check_v2engine.log`, `f1_frame_selftest_n2-7.log`, `harness_selftest_bettinelli.json` | cross-checks |
| `nearmiss_top.json`, `nearmiss_fail4min.{json,log}` | near misses (§5) |
| `SOURCE_SHA256.txt`, `SOURCE_SHA256_resumed.txt` | source hashes |
| `prefixfeas_k3.{json,log}`, `prefix_frontiers.json` | §7.1 |
| `laminar_table_cert_n{5,6,7}.json` | §7.2 |
| `endrule_csp.log` | §7.3 |
| `scanstats_single.log`, `scanstats_single_recheck_n5-7.log`, `scanstats2.log`, `scanstats2_matches.json` | §7.4 |
| `endcase_stats.log` | END-case sizes |

Certificates (up to 158 MB each) are kept in the session scratchpad, under `…/scratchpad/r2/certs/`, not in the
repository. Their SHA-256s are in the JSON files above.

**Typical commands** (SCR = a scratch directory):

```
gcc -O2 -o $SCR/r2eng src/p06/synth/r2/r2eng.c ; gcc -O2 -o $SCR/r2eng_v2 src/p06/synth/r2/r2eng_v2.c
python3 src/p06/synth/r2/f1.py 7                                   # frame self-test
python3 src/p06/synth/r2/bett_verify.py 3 7 results/P06/synth/r2 $SCR/certs
R2_SCRATCH=$SCR python3 src/p06/synth/r2/search.py F_d3c10 B_d3c10 ...      # register-free runs
R2_SCRATCH=$SCR python3 src/p06/synth/r2/search_v2.py words_F_d7 ...        # register runs
R2_SCRATCH=$SCR python3 src/p06/synth/r2/prune_check.py 3 0 words
python3 src/p06/synth/r2/dsl.py check $SCR/r2eng_v2
python3 src/p06/synth/r2/prefixfeas.py 3 5 6 7 --out=results/P06/synth/r2/prefixfeas_k3.json
python3 src/p06/synth/r2/laminar_match.py 7 1 1 0 -1 -1 -2 -2 --cert
python3 src/p06/synth/r2/endrule_csp.py --perm ; python3 src/p06/synth/r2/endrule_csp.py --perm-split
python3 src/p06/synth/r2/nearmiss_fail4.py ; python3 src/p06/synth/r2/summarize.py
```

**CPU accounting.**
* **First session, about 70 CPU-minutes recorded:**
  * search engine: 2,910 CPU-s;
  * prefix scan: 7.8 min, plus frontiers 0.5 min;
  * Bettinelli n ≤ 9 verification: about 2.6 min;
  * probes and near-miss analyses: the rest.
* **Resumed run, about 16 CPU-minutes:**
  * v2 re-runs: 783 CPU-s;
  * frame self-test, C-vs-Python check, pruning brute force, laminar parameter recovery, scan recheck, END-case
    sizes and near-miss analysis: about 3 CPU-minutes together.
