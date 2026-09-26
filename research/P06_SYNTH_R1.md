# P06 synthesis R1: repairing the Biane–Cheballah standard procedure on (n,3) trapezoids

**Status line.** No bijection candidate. Every rule family searched here is killed at n ≤ 7, so nothing
reached the held-out stage.

* **Written:** 2026-09-26 (about 06:25–09:30 UTC) by the R1 synthesis subagent of the P06 session.
* **Scope (task R1 of `research/P06_TECHNIQUES.md` §5).** Start from the Biane–Cheballah standard procedure
  Y = X − inv on right (n,3) Gog trapezoids in the Gelfand–Tsetlin frame, then apply the Schützenberger involution
  S to reach Magog(n,3). Search for local repair rules on the objects where the procedure fails, in the way that
  CB12's single rule (iiib) (plus the cascade (ivb)) handles k = 2.
* **Labels** are those of `prompts/00_VERIFICATION_PROTOCOL.md`. Nothing here is a novelty claim or a bijection
  claim.
* **Conventions** are those of `research/P06_FROZEN_STATEMENT.md` §1–3: CB12 = Cheballah–Biane arXiv:1105.4986;
  BC16 = Biane–Cheballah arXiv:1401.6516.
* **Owned files:**
  * code: `src/p06/synth/r1/`;
  * data: `results/P06/synth/r1/`.

  `src/p06/gogmagog.py`, `verifiers/p06/` and `src/p06/explore/` were used read-only.

---

## 0. Summary

1. **CB12 reproduced for k = 2 (VERIFIED_FINITE_RESULT).**
   * The forward rules and the printed inverse (CB12 §3.4, with the Lemma 7 criterion) were re-implemented in
     diagonal coordinates, composed with S, and checked for n = 3..8.
   * Both checkers accept every n = 3..8:
     * the Python checker, with `--enumerate` plus the forward and inverse callables;
     * the Rust verifier, `p06_verify check --convention zeilberger`.
   * The rule usage at n = 8 agrees with the survey's numbers exactly (§2).
2. **Defect and hole sets (VERIFIED_FINITE_RESULT, n ≤ 8).** For the plain standard procedure on right (n,3)
   trapezoids:

   | n | 4 | 5 | 6 | 7 | 8 |
   |---|---|---|---|---|---|
   | \|D_n\| = \|H_n\| | 1 | 33 | 675 | 13707 | 297323 |

   * The procedure is injective off D_n.
   * GT implies GOGAm, with no exception up to n = 8.
   * First failures occur only on the four inversion patterns 010, 100, 101 and 110.

   The full classification is in §4.
3. **Explicit (n,3) GOGAm inequalities (VERIFIED_FINITE_RESULT).** CB12 Prop. 1, specialised to three free
   diagonals, gives four families (I0)–(I3) (§3). They agree with the S-based membership test on every GT
   right trapezoid for n ≤ 6 (1,555,554 arrays at n = 6), and they hold on all of GOGAm(7,3).
4. **Structural obstruction: the "U′-imbalance" (VERIFIED_FINITE_RESULT, n ≤ 7).**
   * *Statement.* Let std₀(X) be the d = 0 output diagonal of the standard procedure. The multiset
     {std₀(X) : X ∈ Gog(n,3)} differs from the multiset of d = 0 diagonals of GOGAm(n,3).
   * *Size.* Every bijection Gog(n,3) → GOGAm(n,3) changes the d = 0 diagonal, relative to std₀, on at least
     2, 59 and 1419 objects for n = 5, 6 and 7. These are the exact total-variation distances.
   * *Contrast with k = 2.* The corresponding fibres agree, which is why CB12 can leave u untouched.
   * *Consequence.* This excludes **every** repair family that keeps the d = 0 diagonal standard. That includes
     the verbatim generalisation of CB12 (family GA below), whose outputs nevertheless always land in GOGAm.
   * *No standard marginal matches.* No other standard-output marginal matches either: V′, W′, the pairs, the
     top row, the row sums and the total all differ. Only X₁₁ matches.
   * *Shape of the needed moves.* In a min-cost transport of the excess classes, every move is a prefix
     *increase* of U′, mostly by +2 on U′[0..p] with the last entries fixed (§5).
5. **Search results (EXPERIMENTAL_SIGNAL unless stated otherwise).**
   * **GA.** Verbatim CB12 analogues at levels 0 and 1, plus (ivb)-cascades on v and w. It lands in GOGAm(n,3)
     for every object at n ≤ 7, but it is not injective: 2, 59 and 1438 collisions at n = 5, 6, 7. It is killed
     by item 4.
   * **Natural repairs L0/L1 at the step level.** They fix 30/32, 516/560 and 9135/10131 of the step defects at
     m = 5, 6, 7.
   * **NAT, a partial bijection with an explicit inverse (§6.2a).** NAT = the standard step plus L0/L1, and
     nothing else.
     * It is injective, lands in GOGAm(n,3), and has an explicit CB12-style inverse.
     * Its coverage is 99.48 %, 98.66 % and 97.62 % at n = 5, 6, 7 (n = 8 in §6.2a).
     * The uncovered sets have sizes 2, 65 and 1821, against the U′-imbalance lower bound 2, 59 and 1419.
     * So the difficulty is concentrated in a residual map of that size.
   * **Leftovers.** The rest (2, 44, 996) are almost all "L1 followed by overflow of the new v-entry". The holes
     they must hit have the signature of an L1 output with the GOGAm inequality (I1) **tight at s = t−1**.
     Filling them with lookup tables gives tables of size 0, 2, 44, 996 for m = 4..7. That growth is exactly
     what a solution may not have.
   * **CP-SAT rule search.**
     * *Search space:* 1440 action templates × 11-bit features, shared across sizes.
     * *Feasibility:* feasible at m ≤ 5. All 32 realisable m = 5 behaviours fail to extend to m = 6.
     * *The library itself is insufficient:* even without the feature-consistency requirement, the m = 6
       defect→hole graph has Hall deficiency 8 for every one of the 32 m = 5 behaviours.
   * **Window-locality Hall tests** (history-free where stated). The permitted repair is "the standard output up
     to a uniform shift of each diagonal's old prefix, plus arbitrary values in a window of w NW-SE diagonals".
     The window that is needed **grows with n**:

     | test | result |
     |---|---|
     | step level, natural history | w = 2, 3, 4 needed at m = 5, 6, 7 |
     | step level, over *all* histories (joint CP-SAT, n ≤ 6) | w = 1 impossible; w = 2 undecided within 3000 s (§6.5) |
     | global model (standard procedure on all non-defects), sliding window, no history | minimal w = 1, 2, 3 at n = 5, 6, 7 (w = n − 4) |

     The global model's Hall deficiency at n = 7 is 614 for w = 1 and 59 for w = 2, and 0 for w = 3.
   * **Hand-derived inequality-saturation rules.** These raise the U-prefix until (I1) at t−1, or (I0), is
     tight, as the hole-side data suggests.
     * They give a bijection for n ≤ 5.
     * They fail at n = 6: the best variant (R4) is injective on 4848 of 4862 objects, with 6 non-GT outputs,
       3 non-GOGAm outputs and 5 collisions.
     * Each refinement exposes a new configuration: runs of equal v-entries need "staircase" U-increments.
6. **Variants (task 4)** at n = 7, as the fraction of objects landing in GOGAm(n,3):

   | variant | fraction at n = 7 |
   |---|---|
   | right frame (the baseline) | 82.1 % |
   | S applied first | 0.3 % |
   | left frame (minimal completion) | 13.9 % |
   | co-standard procedure | 0 % |

   The baseline is the only viable frame (§7).
7. **Kill criteria reached** (§9):
   * K1: the U′-imbalance kills every standard-d=0 family;
   * K2: the CP-SAT library has a Hall deficiency at m = 6;
   * K3: the window needed for bounded-window repairs grows linearly (w = m − 3 in the step model;
     w = n − 4 in the global model);
   * K4: the hand rules break at n = 6.

   The needed moves involve U₀ (the top entry, i.e. the Magog entry c_{1,n}), GOGAm-inequality slacks and
   unbounded v-chains. They are not local in any bounded-window sense.

---

## 1. Frame and step decomposition (as used by all code here)

**Frame (F3).**
* Coordinates:
  * The GT triangle is X_{i,j}, n ≥ i ≥ j ≥ 1, with row n the top.
  * The right Gog trapezoid is ρ(d), completed by X_{i,j} = j for i − j ≥ 3 (`core.gog_to_gt`).
  * The Magog GT triangle is X_{s+r−1,s} = c_{r,s}, with 1 for i − j ≥ 3.
  * GOGAm = S(Magog), with S = ω₁⋯ω_{n−1} and ω_j = s_j⋯s₁ (Berenstein–Kirillov toggles).
* S check: `core.schutz` agrees with the independent RSK-evacuation implementation `src/p06/explore/gm.py:schutz_rsk`
  on 337,930 triangles (n ≤ 7).

**Diagonal coordinates.**
* Z[d][t] = X_{n−t+d, n−t} for d = 0, 1, 2 (u, v, w) and t = d..n−1.
* Step t adds the NW-SE diagonal j = n−t, that is e = (a, b, c) = (Z[0][t], Z[1][t], Z[2][t]). The fixed value
  is f = n−t.
* Inversion bits: p = ([a=b], [b=c], [c=f]).
* The standard step subtracts p_d from every old entry of diagonal d and appends e. The global procedure
  Y = X − inv is the composition of the standard steps (`stdz.py`, cross-checked against the triangle version on
  270,993 objects).

**Step view.**
* The partial triangle after step t, shifted down by f−1, is the output for size t+1.
* So a sequential algorithm is determined by its "last step" rule, applied at every size m (step t = m−1, f = 1).
* CB12 uses the standard step whenever it produces a GT triangle. Rules (i), (ii), (iiia) and (iva) are exactly
  that. It repairs only the step defects.
* The step-level objects are:
  * SD_m = step defects;
  * SH_m = step holes, i.e. GOGAm(m,3) minus the standard-step images of the non-defects.

  For a bijective history at smaller sizes, |SD_m| = |SH_m| (`steplevel.py`).

## 2. Task 1: CB12 for k = 2 (VERIFIED_FINITE_RESULT; a reproduction, not a new result)

**Code.**
* `cb12.py`: forward rules (i)–(ivb) and inverse rules (i)–(ivb) exactly as printed.
* Only one choice was needed: when l reaches t, v′_{t−l} is treated as +∞, so the inverse reads rule (iiib).

**Checks.** `run_cb12_checks.py` produced these; the results are in `results/P06/synth/r1/cb12_checks.json`.

| n | pairs | Python checker (`--enumerate`, forward, inverse) | Rust `p06_verify` | cert SHA-256 (prefix) |
|---|---|---|---|---|
| 3 | 7 | ok | ACCEPT | a50447b1a28aba08 |
| 4 | 35 | ok | ACCEPT | ae810fc6806f652d |
| 5 | 219 | ok | ACCEPT | 004fc3a3998ec179 |
| 6 | 1594 | ok | ACCEPT | 1a7cd27be6cc8c5f |
| 7 | 12935 | ok | ACCEPT | f2681b5340de5871 |
| 8 | 113945 | ok | ACCEPT | f4efebe49671e6ba |

* Rule usage at n = 8 (objects using each rule): (i) 28859, (ii) 113944, (iiia) 58338, (iiib) 13969,
  (iva) 109406, (ivb) 1089. These agree with `P06_TECHNIQUES.md` §2.2.
* X₁₁ is preserved on every object.
* The certificates are in `results/P06/synth/r1/certs/` (`*.jsonl` in the Python format, `*.rust.jsonl` in the
  per-line Rust format). The full hashes are in the JSON file.

## 3. Explicit GOGAm(n,3) inequalities (VERIFIED_FINITE_RESULT)

**Derivation.** In Prop. 1 of CB12, X_{j_i+i, j_i} is the entry of SW-NE diagonal i at step t_i = n − j_i.
* For i ≥ 3 the diagonal is identically 1, so its terms cancel, and the last term equals 1 when n−k ≥ 3.
* Maximising the chain length for fixed (t₁, t₂, t₃) gives the family (I3).

With U = Z[0], V = Z[1], W = Z[2]:

```
(I0) U0 ≤ n
(I1) U0 − U[t1] + V[t1]                                  ≤ n − 1       (1 ≤ t1 ≤ n−1)
(I2) U0 − U[t1] + V[t1] − V[t2] + W[t2]                  ≤ n − 2       (t1 < t2)
(I3) U0 − U[t1] + V[t1] − V[t2] + W[t2] − W[t3]          ≤ t3 − 3      (t1 < t2 < t3)
```

GOGAm(n,3) is the set of GT right trapezoids (fixed part 1) satisfying (I0)–(I3).

**Checks** (`gogam3.py`; `results/P06/synth/r1/gogam3_check.json`):
* every GT array with entries ≤ n+1, for n = 3, 4, 5, 6 (112, 2100, 52,404 and 1,555,554 arrays):
  (I0)–(I3) ⇔ S-membership, and the counts 7, 42, 387, 4862 are reproduced;
* that range loses nothing: S fixes the top row, whose maximum is U₀, so an array with an entry above n+1 fails
  both tests;
* all 76505 elements of GOGAm(7,3) satisfy (I0)–(I3).

**Two readings via S** (CB12 Lemma 1):
* (I0) is the Magog bound c_{1,n} ≤ n, since U₀ = X_nn is fixed by S;
* max_s (U₀ − U[s] + V[s]) is the Magog entry c_{1,n−1}, so (I1) is c_{1,n−1} ≤ n−1.

## 4. Task 2: defect set D_n and hole set H_n (global standard procedure)

Code: `defects.py`. Data: `results/P06/synth/r1/defects_global_k3.json` (n = 4..7) and
`results/P06/synth/r1/defects_global_k3_n8.json`. VERIFIED_FINITE_RESULT.

### 4.1 Sizes

| n | \|Gog(n,3)\| | \|D_n\| = \|H_n\| | defect rate | GT but not GOGAm | std injective off D_n |
|---|---|---|---|---|---|
| 4 | 42 | 1 | 2.38 % | 0 | yes |
| 5 | 387 | 33 | 8.53 % | 0 | yes |
| 6 | 4862 | 675 | 13.88 % | 0 | yes |
| 7 | 76505 | 13707 | 17.92 % | 0 | yes |
| 8 | 1426308 | 297323 | 20.85 % | 0 | yes |

### 4.2 Defects by first failure

For each defect, we take the first step of the sequential scan (in BC's order) at which the partial triangle
stops being GT. We record the inversion pattern (u=v, v=w, w=f) of the new diagonal there.

| n | 010 | 100 | 101 | 110 | other patterns |
|---|---|---|---|---|---|
| 4 | 0 | 0 | 1 | 0 | 0 |
| 5 | 9 | 3 | 16 | 5 | 0 |
| 6 | 244 | 94 | 238 | 99 | 0 |
| 7 | 5675 | 2419 | 3911 | 1702 | 0 |
| 8 | 132640 | 61175 | 72674 | 30834 | 0 |

* **Violation type.** Every first-failure violation is of type A (an entry smaller than its lower-left
  neighbour), at an *old* position, on d = 0 or d = 1. For example, at n = 8 there are 414,328 violated
  inequalities on d = 0 and 418,988 on d = 1 (counted as violations, not objects).
* **Mechanism** (from §6.2):
  * pattern 1·0 fails iff some old U[s] = V[s] (level 0, CB12's case (iii));
  * pattern ·10 fails iff some old V[s] = W[s] (level 1, the new phenomenon for k = 3).
* **Failing step t.** The step-level breakdown (for example n = 7: t = 3: 296, t = 4: 2536, t = 5: 4179,
  t = 6: 6696) is in the JSON.

### 4.3 Holes by first inverse failure

For each hole H we run the inverse peeling (standard inverse, from the left) and take the first step at which
the partial reconstruction stops being a Gog array. We record the pattern of H's diagonal there.

| n | 000 | 001 | 010 | 100 | 101 | 110 |
|---|---|---|---|---|---|---|
| 5 | 2 | 0 | 13 | 6 | 6 | 6 |
| 6 | 83 | 15 | 314 | 103 | 82 | 78 |
| 7 | 2920 | 306 | 6221 | 2083 | 1133 | 1044 |
| 8 | 87176 | 5259 | 125944 | 44915 | 17855 | 16174 |

The violations there are always of type A on d ∈ {0, 1} at the failing step (n = 8: 86,355 on d = 0 and
211,077 on d = 1).

### 4.4 The same sets at the step level (the CB12-relevant view)

These use the history "standard step plus natural repairs L0/L1, with the leftovers matched by minimum cost"
(`incremental.py`).

| m | step defects | fixed by L0 | fixed by L1 | fixed by L0+L1 | leftovers |
|---|---|---|---|---|---|
| 4 | 1 | 1 | 0 | 0 | 0 |
| 5 | 32 | 16 | 14 | 0 | 2 |
| 6 | 560 | 235 | 273 | 8 | 44 |
| 7 | 10131 | 3841 | 5031 | 263 | 996 |

* **L0** is the verbatim CB12 (iiib) at level 0. If p₀ ∧ ¬p₁ and some U[s] = V[s], it also subtracts along v
  and sets b := c.
* **L1** is the same at level 1. If p₁ ∧ ¬p₂ and some V[s] = W[s], it also subtracts along w and sets c := f.
* **Leftover defects** (`holeside.py`, and the scratch script `tight.py`). After the natural repair, the only
  violation is V[t] > V[t−1], an (ivb)-type overflow of the new v-entry. It appears mostly right after L1 or
  L0+L1; occasionally it is W[t] > W[t−1].
* **Leftover holes.** At m = 6, 38 of the 44 are L1-signature outputs (w′ = f < v′) whose L1-preimage violates
  (I1). Equivalently, (I1) is *tight* at s = t−1 in H. The other 6 are (ivb)-type (L0-preimage state valid, but
  the diagonal incompatible). At m = 7: 658 are tight at t−1 only, 57 are tight at t−2 and t−1, 44 have no
  tight position, and 237 are not of L1 signature.

## 5. The U′-imbalance (VERIFIED_FINITE_RESULT)

`make_results.py uimbalance` writes `results/P06/synth/r1/uimbalance.json`. For a statistic σ we compare the
multiset {σ(std(X)) : X ∈ Gog(n,3)} with {σ(Y) : Y ∈ GOGAm(n,3)}. The table gives the total-variation distance
(TV). TV is a lower bound on the number of objects on which any bijection Φ must have σ(Φ(X)) ≠ σ(std(X)).

| statistic σ | n=4 | n=5 | n=6 | n=7 |
|---|---|---|---|---|
| U′ (d = 0 diagonal) | 0 | **2** | **59** | **1419** |
| V′ (d = 1) | 1 | 15 | 253 | 4574 |
| W′ (d = 2) | 0 | 16 | 366 | 7569 |
| (U′, V′) | 1 | 19 | 333 | 6349 |
| (V′, W′) | 1 | 32 | 643 | 12885 |
| (U′, W′) | 0 | 16 | 375 | 8023 |
| top row (U′₀, V′₁, W′₂) | 1 | 30 | 530 | 9917 |
| row sums of the GT triangle (tableau content) | 1 | 23 | 399 | 7215 |
| total of all entries | 1 | 16 | 169 | 3464 |
| X₁₁ (the β statistic of BC) | 0 | 0 | 0 | 0 |

**Aggregate invariant (VERIFIED_FINITE_RESULT).** Σ_{Y ∈ GOGAm(n,3)} |U′(Y)|₁ − Σ_{X ∈ Gog(n,3)} |std₀(X)|₁
= 0, 12, 444, 13016 for n = 4, 5, 6, 7, where |·|₁ is the sum of the entries. So **every** bijection raises the
d = 0 diagonal, summed over all objects, by exactly this amount relative to the standard procedure.

The minimum-cost transport between the U′-classes (L1 cost) has cost exactly 12, 444 and 13016, so an optimal
re-assignment only *raises* U′.

**Comparison with k = 2.** There the U′-fibres agree for n ≤ 7 (0 unequal classes), as CB12 requires, since
CB12 never modifies u.

**Shape of the necessary changes** (EXPERIMENTAL_SIGNAL; this is the min-cost transport of the excess classes,
not a statement about every bijection):
* The GOGAm-excess classes have "steps", for example (5,5,5,3,3). The Gog-excess classes are flat, for example
  (3,3,3,3,3).
* In the min-cost transport every move is non-negative.
* The most frequent moves are prefix increases on U′[0..p] with the last two entries fixed:
  * at n = 6: (2,2,2,0,0,0) ×20, (2,2,2,2,0,0) ×17;
  * at n = 7: (2,2,2,0,0,0,0) ×227, (2,2,2,2,0,0,0) ×209, (2,2,2,1,0,0,0) ×109, (3,3,3,3,3,0,0) ×86.
* The exact move list depends on how ties in the transport are broken; see `uimbalance.json`.

**Why.** Take U′ = (5,5,5,3,3) at n = 5.
* On the Gog side, row strictness forces w ≡ (3,2,1) and leaves 4 completions.
* GOGAm(5,3) also contains (5,5,5,3,3 | 2,2,2,2 | 2,2,1). It has V′[s] = W′[s] at s = 2, 3, a configuration the
  Gog side cannot produce under the standard procedure with that U′.

Pre-composing with the ASM transpose (which preserves Gog(n,3); checked) gives the same TV (2, 59, 1419), so
that frame change does not help.

## 6. Task 3: the rule search

### 6.1 GA: verbatim CB12 generalisations (killed)

Code: `seq3.make_ga_policy`; data: `results/P06/synth/r1/ga_eval.json`.

**The family.**
* L0 then L1 as in §4.4.
* An (ivb)-cascade on w (floor f).
* An (ivb)-cascade on v, with the chain floor taken from the w-values ("floorW") or from c.
* Options control the order and the treatment of b under L1.

**Results.**

| n | 4 | 5 | 6 | 7 |
|---|---|---|---|---|
| all outputs GT and in GOGAm(n,3) | yes | yes | yes | yes |
| collisions | 0 | 2 | 59 | 1438 |

* It restricts **exactly** to CB12 on the ι-embedded (n,2) objects (w at the floor), where L1 never fires. This
  was checked on all 7, 35, 219, 1594 and 12935 embedded objects for n = 3..7; GB (§6.4) does the same.
* **Collisions.**
  * At n = 5 both collisions are an "L1 + v-cascade" image that coincides with a standard or L0 image.
  * At n = 6 the most frequent collision types are (010+L1+Cv, 011) ×18, (101+L0, 110+L1+Cv) ×15 and
    (100+L0+L1+Cv, 101+L0) ×3.
  * The remaining collisions propagate from collisions at earlier steps.
* **Killed:** GA never changes the d = 0 diagonal, so §5 rules it out for n ≥ 5, whatever the choices for v
  and w.

### 6.2 Step-level natural repairs and leftovers (EXPERIMENTAL_SIGNAL; tables grow)

These are the numbers of §4.4.

* The leftover tables found by the min-cost matching have 2, 44 and 996 entries at m = 5, 6, 7. Together with the
  set of states where the natural repair is admissible, which is also a table in `incremental.py`, they grow
  with m.
* This is recorded only as a signal (`results/P06/synth/r1/incremental_natural_tables.json`). It is **not** a
  solution under frozen §8.4.

### 6.2a NAT: the verbatim analogues as a partial bijection with an explicit inverse

Code: `natpartial.py`; data: `results/P06/synth/r1/nat_partial.json`.

**Definition of NAT.** Step t has fixed value f = n−t, state (U, V, W), Gog diagonal e = (a,b,c) and
p = ([a=b], [b=c], [c=f]).
1. If the standard step output is GT, take it.
2. Otherwise start from q := p and (b′, c′) := (b, c):
   * **L0:** if p₀ ∧ ¬p₁ and some U[s] = V[s] (1 ≤ s ≤ t−1), set q₁ := 1 and b′ := c;
   * **L1:** then, if q₁ ∧ ¬q₂ and some V[s] = W[s] (2 ≤ s ≤ t−1), set q₂ := 1 and c′ := f.

   If at least one fired and the standard step with (q, (a,b′,c′)) is GT, take it.
3. Otherwise NAT is undefined at X.

The domain A_n is the set of X on which no step is undefined.

**Explicit inverse step.** It reads only the output. Let (u′, v′, w′) be the new diagonal, eqUV = [∃ old s:
U′[s] = V′[s]] and eqVW = [∃ old s: V′[s] = W′[s]].

| case | condition | recovered e | add back |
|---|---|---|---|
| L0+L1 | u′ > v′ > w′ = f, eqUV, eqVW | (u′, u′, v′) | (1,1,1) |
| L0 | u′ > v′ = w′, eqUV | (u′, u′, w′) | (1, 1, [w′=f]) |
| L1 | v′ > w′ = f, eqVW | (u′, v′, v′) | ([u′=v′], 1, 1) |
| standard | otherwise | (u′, v′, w′) | its own pattern |

This is the exact analogue of CB12's separation of (ii) from (iiib) by "∃ u′ᵢ = v′ᵢ". Each case is sound for the
same reason:
* a standard step with v′ = w′ decrements v but not u, so it can never create U′ = V′;
* a standard step with w′ = f decrements w but not v, so it can never create V′ = W′;
* L0 and L1 decrement both diagonals involved, so the equality that triggered them survives.

**Results** (VERIFIED_FINITE_RESULT for the finite statements; the rule itself contains no fitted choices):

| n | \|Gog(n,3)\| | covered \|A_n\| | coverage | injective on A_n | NAT(A_n) ⊂ GOGAm | NAT⁻¹∘NAT = id | image = {Y : NAT⁻¹(Y) valid and maps back} | uncovered | U′-imbalance lower bound |
|---|---|---|---|---|---|---|---|---|---|
| 4 | 42 | 42 | 100 % | yes | yes | yes | yes | 0 | 0 |
| 5 | 387 | 385 | 99.48 % | yes | yes | yes | yes | 2 | 2 |
| 6 | 4862 | 4797 | 98.66 % | yes | yes | yes | yes | 65 | 59 |
| 7 | 76505 | 74684 | 97.62 % | yes | yes | yes | yes | 1821 | 1419 |
| 8 | 1426308 | NAT8_COVER | NAT8_PCT | NAT8_INJ | NAT8_IN | NAT8_INV | NAT8_CHAR | NAT8_UNC | (not computed) |

**Reading.**
* NAT never changes the d = 0 diagonal beyond the standard procedure. So by §5 its complement must contain every
  object whose U′ has to change, and at n = 5 it attains the lower bound exactly.
* The whole difficulty of R1 is therefore concentrated in the residual bijection
  Gog(n,3) \ A_n → GOGAm(n,3) \ NAT(A_n), of size 2, 65 and 1821 at n = 5, 6, 7.
* Both residual sets are characterised by a polynomial-time run of the rules: forward failure on the Gog side,
  inverse failure on the GOGAm side.
* §6.3–6.5 show that this residual map cannot be a bounded-window modification of the standard procedure.
* NAT preserves X₁₁ (the β statistic).
* On the ι-embedded (n,2) objects, NAT is CB12 without (ivb).

**Label.** Partial map, finite checks only: EXPERIMENTAL_SIGNAL. It is **not** a bijection candidate.

### 6.3 CP-SAT search over a local rule library (`rulesearch.py`, `rulesearch_tree.py`)

**Search space.** A rule is a table from an 11-bit feature to one of 1440 actions. The table has at most 2¹¹
entries and does not depend on n. It is used only when the standard step is not GT.

* **Features:**
  * the pattern p;
  * ∃U[s]=V[s];
  * ∃V[s]=W[s];
  * U[t−1]=V[t−1];
  * V[t−1]=W[t−1];
  * the overflow flags b > V[t−1]−p₁ and c > W[t−1]−p₂;
  * b ≥ V[t−1];
  * c ≥ W[t−1].
* **Actions** (1440 = 8 × 5 × 3 × 2 × 3 × 2):
  * uniform decrements q ∈ {0,1}³ of the old u, v, w;
  * a template for the new diagonal: (a,b,c), (a,c,c), (a,b,f), (a,c,f) or (a,f,f);
  * a v-cascade: none, floor c, or floor w;
  * a w-cascade: none, or floor f;
  * a U-prefix move U[0..t−2] += 0, 1 or 2;
  * a V-prefix move V[1..t−2] += 0 or −1.

  The action set contains CB12's (iiib) and (ivb) at both levels and the U-moves required by §5.

**Procedure.**
* Solve size by size, preferring natural actions (cost = distance from the verbatim analogue).
* A feature solved at a smaller size keeps any action that reproduces its earlier outputs.
* All distinct realisable step bijections are enumerated with blocking clauses.

**Result** (EXPERIMENTAL_SIGNAL; exhaustive within this space for n ≤ 6):
* m = 4 is forced.
* m = 5 has exactly 32 realisable behaviours.
* None of them extends to m = 6. For every one, 10–14 of the m = 6 defects have no admissible action.
* **Even ignoring features**, the m = 6 bipartite graph (defects → holes reachable by some library action) has a
  maximum matching of 552 out of 560, i.e. Hall deficiency 8, for **every one** of the 32 m = 5 behaviours
  (`library_hall.py`; `results/P06/synth/r1/library_hall_m6.json`). For behaviour 0 the violating set consists of
  68 defects, of patterns 101, 010, 100 and 110, with only 60 reachable holes.
* **The library is killed at m = 6.**

### 6.4 Hand-derived inequality-saturation rules (`gb.py`; `results/P06/synth/r1/gb_eval.json`)

The hole-side data (§4.4) suggests a new move for the leftover class "L1 then v-overflow". The move raises the
U-prefix until the GOGAm inequality (I1) at s = t−1 becomes tight. Writing σ for the slack of (I1) at t−1 in the
state and ρ = n − U₀ for the slack of (I0):

* **R\*** (shift 2):
  * U[0..t−2] += 2 − p₀, U[t−1] −= p₀;
  * V[1..t−2] −= 1, with V[t−1] kept;
  * w decremented only if some V[s] = W[s] with s ≤ t−2;
  * new diagonal (a, b, f).

  This reproduces both m = 5 leftovers exactly.
* **R\*\*\*:** the same with shift σ.
* **R4:** shift min(σ, ρ + p₀), and V′[t−1] = V[t−1] + σ − shift, so that (I1) at t−1 is tight.

| policy | n=4 | n=5 | n=6: distinct valid / 4862 | n=6: failures | n=7: distinct valid / 76505 |
|---|---|---|---|---|---|
| std + L0 + L1 + R* + cascades | bij. | bij. | 4842 | 4 not GT, 16 collisions | 75740 |
| … with R*** | bij. | bij. | 4846 | 4 not GT, 9 not GOGAm, 3 collisions | 75858 |
| … with R4 | bij. | bij. | 4848 | 6 not GT, 3 not GOGAm, 5 collisions | 75947 |

**The failures at n = 6 are of new kinds:**
1. A run V[t−2] = V[t−1] = b. It needs a "staircase" U-increment (+2, …, +2, +1, 0) along the run, analogous to
   CB12's (ivb) chain but on u.
2. (I1) is violated at the new position t, so the shift must also respect U₀′ − a + b ≤ n−1.
3. L0+L1 images collide with L1 images; the inverse cannot recover the shift from local data.

We stopped refining by hand: every refinement is driven by which holes the rest of the bijection leaves free,
which is the signature of a non-local assignment. **Killed at n = 6.**

### 6.5 Window-locality Hall tests

**Class LOC(w, D).** The repaired output may differ from the standard output only by:
* a uniform shift, of size at most D, of each diagonal's old part outside the last w NW-SE diagonals;
* arbitrary values inside the window.

A Hall deficiency (maximum matching smaller than the defect count) excludes **every** rule in the class, whether
or not it is feature-consistent.

**(a) Step level, natural history** (`hallwindow.py`; `results/P06/synth/r1/hall_window_m7_incremental_history.json`
for m = 7). Hall deficiency by window:

| m | w=1 | w=2 | w=3 | w=4 |
|---|---|---|---|---|
| 5 | 2 | 0 | 0 | 0 |
| 6 | 38 | 8 | 0 | 0 |
| 7 | 703 | 230 | 67 | 0 |

* The minimal window is w = m − 3.
* D ∈ {1, 2, 3} give identical deficiencies; D = 0 is far worse.

**(b) Step level, over all histories** (`halljoint.py`; `results/P06/synth/r1/hall_joint_n6.json`).
* The model is one CP-SAT problem over every m = 5 step bijection in LOC(w,1) and the induced m = 6 step problem.
* **w = 1: INFEASIBLE.** So no step rule of window 1 (standard step kept on non-defects) gives bijections for
  n ≤ 6, whatever the choices at n = 5. This is a VERIFIED_FINITE_RESULT: exact CP-SAT infeasibility of a finite
  model.
* w = 2: see §10 (run status).

**(c) Global model, no history** (`hallglobal.py --suffix-fixed`; `results/P06/synth/r1/hall_global_suffixfixed.json`).
* The model: Φ = std off D_n. For X ∈ D_n, Φ(X) ∈ H_n may differ from std(X) by a uniform prefix shift
  (|δ| ≤ 2) before a window of w NW-SE diagonals placed anywhere, with everything after the window unchanged.
* This is the shape of a single CB12-style repair followed by standard steps. VERIFIED_FINITE_RESULT (exact
  max-flow).

| n | w=1 | w=2 | w=3 |
|---|---|---|---|
| 5 | 0 | 0 | 0 |
| 6 | 11 | 0 | 0 |
| 7 | 614 | 59 | 0 |

**Controls:**
* If the part after the window may also shift, the class is too loose (w = 1 works for n = 5, 6).
* If *every* object may move (the model-free `hallfull.py`), w = 1 also works at n = 5, 6.

So the growth in (a) and (c) is tied to CB12's structural assumption, the standard step on non-defects. It is
not a statement about arbitrary bijections.

### 6.6 A negative control: GT-ification by sorting

Every first-failure violation is of type A, i.e. inside one NW-SE diagonal. The obvious global fix is to sort
each NW-SE diagonal of std(X) so that u ≥ v ≥ w. It does not work (scratch check, EXPERIMENTAL_SIGNAL):

| n | defects | sorted image GT | sorted image in H_n |
|---|---|---|---|
| 5 | 33 | 3 | 0 |
| 6 | 675 | 146 | 7 |
| 7 | 13707 | 3876 | 338 |

## 7. Task 4: variant frames and orders (`variants.py`; `results/P06/synth/r1/variants.json`)

The table gives the number of objects whose image lies in GOGAm(n,3), and the rate. The map is injective there
in all cases.

| variant | n=5 | n=6 | n=7 |
|---|---|---|---|
| V1 right trapezoid → std (baseline) | 354 (91.5 %) | 4187 (86.1 %) | 62798 (82.1 %) |
| V2 S applied first (S∘std∘S) | 98 (25.3 %) | 247 (5.1 %) | 247 (0.3 %) |
| V3 left trapezoid, minimal completion → std | 313 (80.9 %) | 2346 (48.3 %) | 10595 (13.9 %) |
| V4 co-standard procedure ρ∘std∘ρ | 0 | 0 | 0 |
| V5 ASM transpose first | same image multiset as V1 (it permutes Gog(n,3)) | | |

**On the maximum overlap.** std(X) is GOGAm exactly when it is GT, so S is already optimal: no other target
involution can raise the overlap above the GT fraction.

**Not run.** The conjugate frame F1 has no Gelfand–Tsetlin structure, so the standard procedure is not defined
there. It belongs to R2.

## 8. Task 5: held-out test

**Not reached.** No rule is a bijection on the training range n ≤ 7, so nothing was frozen and there was nothing
to test at n = 8 or 9.

For the record, the natural-repair / leftover split and the defect statistics were recomputed at n = 8 (§4)
without any fitting.

## 9. Kill criteria and what an R1-type solution would need

**K1 (U′-imbalance, §5).** No repair family that leaves the d = 0 diagonal standard can work for n ≥ 5. The
number of objects whose d = 0 diagonal must change grows: 0.5 %, 1.2 % and 1.9 % of all objects at n = 5, 6, 7.

**K2 (local library, §6.3).** The 1440-action library is killed at m = 6 by a Hall deficiency.

**K3 (window growth, §6.5).** In both models that keep the standard procedure on non-defects, the window needed
grows with n: w = m − 3 at the step level with the natural history, and w = n − 4 (1, 2, 3 at n = 5, 6, 7) in the
global model. This excludes bounded-window repairs of the CB12 type for all n. The history-free step-level statement is proved only
for w = 1 at n ≤ 6.

**K4 (hand rules, §6.4).** The inequality-saturation rules break at n = 6, and the process does not converge. For
R4 the number of distinct failure categories (keyed by failure type, step, pattern, v-run length, σ, ρ) grows from
8 (14 objects) at n = 6 to 44 (546 objects) at n = 7. New types appear at n = 7:
* failures at non-final steps;
* propagated collisions;
* standard steps that are GT but violate (I2) after an R4-modified history, so the invariant "GT ⇒ GOGAm" of
  the plain procedure is lost on such states.

**What the data says a k = 3 CB12 analogue would need, beyond (iiib) and (ivb) at two levels:**
* a move that raises the u-prefix, driven by saturating the GOGAm inequalities (I1) and (I0);
* staircase variants along runs of equal v-entries;
* a Lemma-7-type rule for the inverse to read off the shift.

In the Magog frame, (I0) and (I1) are the first-row bounds c_{1,n} ≤ n and c_{1,n−1} ≤ n−1. So the missing moves
act on the first-row maxima of the Magog trapezoid. That suggests the repair should be described on the Magog
side, or in the (s,t)-statistic language of `P06_FROZEN_STATEMENT.md` §4.2, rather than as local rewriting of the
Gog array. We have not tried this.

## 10. Reproduction, files and run status

**Environment.**
* Python 3.11.15 with ortools 9.15, numpy 2.4 and the standard library (no scipy).
* The Rust verifier binary `verifiers/p06/target/release/p06_verify` was used as built by the foundation workflow.
* The machine is the shared 4-CPU VM; all runs were at `nice -n 5`, with at most 2 heavy processes.

```
cd /home/user/Agentic_maths
python3 src/p06/synth/r1/core.py 6                 # conversions, S involution, counts (1 s)
python3 src/p06/synth/r1/run_cb12_checks.py 8      # task 1, both checkers (~1 min)
python3 src/p06/synth/r1/defects.py 4,5,6,7 3 --out results/P06/synth/r1/defects_global_k3.json   # task 2 (5 s)
python3 src/p06/synth/r1/defects.py 8 3 --out results/P06/synth/r1/defects_global_k3_n8.json      # (~6 min)
python3 src/p06/synth/r1/gogam3.py 5               # (I0)-(I3) check
python3 src/p06/synth/r1/make_results.py           # uimbalance, GA, GB, variants, gogam3 JSONs (~3 min)
python3 src/p06/synth/r1/incremental.py 7 0 --out results/P06/synth/r1/incremental_natural_tables.json
python3 src/p06/synth/r1/rulesearch.py 6 7         # CP-SAT library (fails at m = 6)
python3 src/p06/synth/r1/rulesearch_tree.py 6 40   # all m = 5 behaviours; none extends
python3 src/p06/synth/r1/hallwindow.py 7 --out results/P06/synth/r1/hall_window_m7_incremental_history.json  # (~15 min)
python3 src/p06/synth/r1/halljoint.py 1,2 1 --out results/P06/synth/r1/hall_joint_n6.json
python3 src/p06/synth/r1/hallglobal.py 5,6,7 1,2,3 2 --suffix-fixed --out results/P06/synth/r1/hall_global_suffixfixed.json
python3 src/p06/synth/r1/gb.py 7                   # hand rules (default R4)
python3 src/p06/synth/r1/library_hall.py           # library Hall deficiency at m = 6 for all 32 m = 5 behaviours
python3 src/p06/synth/r1/hallfull.py 5,6 1,2 2     # model-free control
python3 src/p06/synth/r1/variants.py 7             # task 4
```

**Code files** (all in `src/p06/synth/r1/`):

| file | purpose |
|---|---|
| `core.py` | frames, S, conversions |
| `stdz.py` | the standard procedure in diagonal coordinates |
| `cb12.py`, `certtools.py`, `run_cb12_checks.py` | task 1 |
| `defects.py` | task 2 |
| `gogam3.py` | §3 |
| `seq3.py`, `steplevel.py`, `incremental.py`, `holeside.py` | the step engine and analyses |
| `rulesearch.py`, `rulesearch_tree.py` | CP-SAT search |
| `hallwindow.py`, `halljoint.py`, `hallglobal.py`, `hallfull.py` | Hall tests |
| `gb.py` | hand rules |
| `library_hall.py` | library Hall check over all m = 5 behaviours |
| `variants.py` | task 4 |
| `make_results.py` | the result JSONs |

**Run status at the time of writing:**
* `halljoint.py` with w = 2 (1.46 M booleans before pruning) did not finish within 3000 s; its result, if any,
  is appended to `hall_joint_n6.json`.
* The global test at n = 7, w = 3 was first killed for memory (8.7 GB as a Python edge set) and then rerun with
  61,022,887 streamed arcs (193 s): Hall deficiency 0.
