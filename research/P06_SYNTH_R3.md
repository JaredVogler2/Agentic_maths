# P06 synthesis R3: the Tier-B target T2* (an (s,t)-preserving (n,2) Gog-Magog bijection)

Status: ROUND COMPLETE, NO CANDIDATE (resumed run, 2026-09-26, 16:30-17:40 UTC). Owner files: `src/p06/synth/r3/`,
`results/P06/synth/r3/`, this note. Nothing here is a bijection claim or a novelty claim. Labels follow
`prompts/00_VERIFICATION_PROTOCOL.md`.

## 0. Summary

* **No (s,t)-preserving (n,2) bijection was found** (no BIJECTION CANDIDATE). The kill criteria of plan steps 2
  (compositions) and 3 (slack-deletion codes) were reached at n = 4. Step 4 (refinement) gives strong structure
  but no rule. There was no held-out stage because nothing was frozen.
* **W-frame** (sec. 1): Gog(n,k) and Magog(n,k) are two subsets of ONE set W(n,k), cut out by "rows weakly
  increasing" and "row up-steps <= 1". Krattenthaler's (s,t) has the SAME formula on both. This was found by the
  killed run; here it is proved and checked (k <= 3, n <= 8).
* **Recursions** (sec. 2): the s = 1 and t = 1 reductions are the same W-operations on both families.
  #{s=2,t} = (k-1)T_{n-1}(t-1) + T_{n-1}(t), realised on Magog (proved) but not yet on Gog. t = 2 obeys a similar
  identity. There is none for s = 3, 4 or t = 3.
* **Refinement** (sec. 3): for k = 2, five statistics (s, t, two per-row step counts, and osculations <-> last
  entry) are jointly equidistributed (EXPERIMENTAL_SIGNAL, n <= 9). For k = 3, nothing in the same library joins
  (s,t). Each family has a contact symmetry of a free row inside its channel (EXPERIMENTAL_SIGNAL).
* **Maps** (sec. 4): Krattenthaler's kappa is Deutsch's involution. Row-wise Deutsch/bubbling preserves four of
  the statistics exactly but breaks the nesting for 45% at n = 7. Bettinelli approximately swaps s and t (83% at
  n = 7). No composition of the known maps works (sec. 5).
* **Negative results** (sec. 5, 6): seven searched spaces with sizes; a new peeling obstruction (Delta).
  Min-cost matchings give lower bounds on the mean displacement of any (s,t,u1,u2)-preserving bijection (n = 7):
  at least 10.3 per object in the W-frame, and at least 2.7 from beta, where an optimal matching keeps only 3932
  of the 7094 objects on which beta is already correct. A solution is therefore not a local repair of either.
* **Next steps** (sec. 8): a Gog realisation of the s = 2 identity; an explicit "kappa for channels"; a
  two-path Deutsch recursion.

## 1. The W-frame (re-derived from the killed run's `wframe.py`, checked, and proved)

Positions are 1-based, m = 0. For k rows R_1, ..., R_k (row r of length n+1-r) put

    W(n,k) = { R : 1 <= R_r(i) <= i,  R_r <= R_{r+1} pointwise,  R_r(i+1) <= R_{r+1}(i) + 1 }.

* **Gog** embeds as the F1 rows themselves (R_r = x_r), and is W with every row weakly increasing.
* **Magog** embeds as R_r(i) = i + 1 - c_{r,i} ("Mo"), and is W with every row having up-steps <= 1.
* **Statistics, one formula for both:** s = #{i : R_k(i) = i}, t = #{i : R_1(i) = 1}.

Proof (one line each). R = i+1-c turns 1 <= c <= i into 1 <= R <= i, "c weakly increasing" into "up-steps of R
are <= 1", and c_{r+1} <= c_r into R_r <= R_{r+1}; the relation R_r(i+1) <= R_{r+1}(i) + 1 then follows from
R_r(i+1) <= R_r(i) + 1 <= R_{r+1}(i) + 1. Gog in F1 is literally the W conditions plus monotone rows. The Magog
statistics s' = #{c_{k,i} = 1}, t' = #{c_{1,i} = i} become #{R_k(i) = i}, #{R_1(i) = 1}. With bound i+m the same
holds for Krattenthaler's (m,n,k) objects.

VERIFIED_FINITE_RESULT (set equality with the F1 generators of `common.py`, which are themselves checked against
`src/p06/gogmagog.py`; one implementation): k = 1, 2, 3 and n <= 8 (`python3 wframe.py 8 3`).

| k | n = 3 | 4 | 5 | 6 | 7 | 8 | note |
|---|---|---|---|---|---|---|---|
| 2 | 6 | 20 | 70 | 252 | 924 | 3432 | |Gog ∩ Mo| = C(2n-2, n-1) |
| 3 | 6 | 26 | 136 | 784 | 4800 | 30624 | equals the F2 "gapless" counts of the survey |

The intersection is exactly the set of arrays of W whose rows have steps in {0,1}. Up to the change of
coordinates this seems to be Striker's frame F2 (the intersection counts agree), but with the extra property that
Krattenthaler's statistics become one formula.

**Height picture (k = 2).** Write heights p_i = i - B(i), q_i = i - A(i) for Gog and b_i = B(i) - 1, a_i = A(i) - 1
for Mo. All four are Dyck height sequences (h_1 = 0, 0 <= h_{i+1} <= h_i + 1); the long paths q, a have n up
steps, the short ones p, b have n - 1. Then (exact reformulation, checked with the generators for n <= 8):

    Gog(n,2) = {(p,q) : p_i <= min(q_i, q_{i+1})},   s = ret(p),  t = fph(q),
    Mo(n,2)  = {(b,a) : a_i <= b_i (i <= n-1)},       s = fph(b),  t = ret(a),

with ret = #returns (#{h_i = 0}) and fph = height of the first peak. Geometrically (NE lattice paths): in Gog the
long path is inner and the short one outer; in Mo the long path is outer. So an (s,t)-preserving map must send the
Gog inner path to the Mo outer path while exchanging "first-peak height" and "returns", as Deutsch's involution
does for one path. Bettinelli's map instead keeps inner to inner (it swaps the F1 rows), which is why it
approximately swaps s and t (sec. 5).

## 2. Step 1: fibre data and recursion identities (k = 2)

**Data** (`fibres.py`, output `results/P06/synth/r3/fibres_k2.json`; F1 enumeration, one implementation).
The joint (s,t) tables of Gog(m,n,2) and Magog(m,n,2) are equal for m = 0, n <= 9 (1,070,324 objects at n = 9),
m = 1, n <= 8, and m = 2, n <= 7 (590,078 objects). VERIFIED_FINITE_RESULT for these ranges (reproduces and
extends the survey's checks). Example, (5,2), entries (s, t, count):
(1,2,7) (1,3,12) (1,4,11) (1,5,5) (2,1,7) (2,2,19) (2,3,23) (2,4,16) (2,5,5) (3,1,14) (3,2,23) (3,3,21) (3,4,11)
(3,5,3) (4,1,14) (4,2,14) (4,3,9) (4,4,4) (4,5,1). The table is not symmetric in s and t.

**Recursion identities as W-operations** (`d1d2.py`; VERIFIED_FINITE_RESULT k = 2, 3, n <= 8; the proofs are
one line each):

* D1 = "delete position 1 of every row" maps the s = 1 fibre of Gog(n,k) AND of Mo(n,k) bijectively onto the
  whole (n-1,k) family, with t -> t-1. (s = 1 means R_k(i) <= i-1 for i >= 2 in both families; on Mo it is
  equivalent to R_k(2) = 1.)
* D2 = "delete position 1 of every row and subtract 1" maps the t = 1 fibre (R_1(i) >= 2 for i >= 2) of both
  families bijectively onto (n-1,k), with s -> s-1.

These are the frozen statement's reductions (7.2) and the task's t = 1 reductions, but read in the W-frame they
are literally the same operation on both families. Hence any T2* candidate can be required to satisfy
Phi_n = D1^{-1} Phi_{n-1} D1 on s = 1 and Phi_n = D2^{-1} Phi_{n-1} D2 on t = 1 (the two fibres are disjoint for
n >= 3). They cover only 40, 32, 27.5, 24.6, 22.7, 21.3 % of the objects for n = 4..9 (e.g. 3188 of 12935 at
n = 7); the objects with s >= 2 and t >= 2 are the bulk.

**Further peeling maps that fail** (VERIFIED_FINITE_RESULT, `delta.py`, k = 2: n = 3..9; k = 3: n = 4..7): the
W-operation Delta = "delete position 1 of every row and lower every entry >= 2 by one" maps Gog(n,k) onto
Gog(n-1,k) and Mo(n,k) onto Mo(n-1,k), but the fibre-size multisets differ for every n tested (already at n = 3),
so no bijection is Delta-compatible. This adds one more item to fact (b).

**Block decomposition at the returns of the inner path** (`/tmp` scratch `blocks.py`, recorded here): both
families split into sequences of blocks at the returns of the inner path (Gog: q; Mo: b), but the block families
have different sizes (non-last blocks of size L = 1..7: Gog 1, 1, 4, 22, 147, 1121, 9413; Mo 1, 2, 9, 55, 400,
3266, 28999), so there is no block-by-block bijection. The naive "offset" families (Gog^(d): p_i <= d +
min(q_i,q_{i+1}); Mo^(d): a_i <= b_i + d) are not equinumerous for d = 1, 2, 3 (`offset.py`, e.g. d = 1, n = 4:
63 vs 62), so the insides of blocks do not close up into a recursion of that simple kind.

### 2.1 Further recursion identities (task step 1: "fibres with s = 2 or t = 2")

Exact linear fits over n = 5..9 (`recfit.py`, output `results/P06/synth/r3/recfit.json`; basis: shifted rows and
marginals of the (n-1) and (n-2) tables), EXPERIMENTAL_SIGNAL as identities of numbers, n <= 9:

* **s = 2:** #{s = 2, t} = T_{n-1}(t) + T_{n-1}(t-1), where T_{n-1} is the t-marginal of (n-1,2). For k = 3
  the analogue is #{s = 2, t} = 2 T_{n-1}(t-1) + T_{n-1}(t) (n <= 8), and for general k it is
  (k-1) T_{n-1}(t-1) + T_{n-1}(t).
  * **Magog realisation (proved; checked by `s2fibre.py` for k = 2, 3, n <= 8):** on Mo, s = 2 means
    R_k(2) = 2 and R_k(3) <= 2; deleting position 2 of every row maps the s = 2 fibre k-to-1 onto Mo(n-1,k),
    the k preimages being the columns 1 <= R_1(2) <= ... <= R_k(2) = 2 of 1s and 2s, and t changes by
    [R_1(2) = 1].
  * **Gog realisation: not found.** Position-2 deletion works on Gog only when the unique non-initial maximum of
    the last row sits at i0 = 2; splitting the Gog s = 2 fibre by i0 or by A(2) does not produce the two copies
    (e.g. n = 7: parts of sizes 813, 219, 2156 against 1594 + 1594).
* **t = 2:** #{t = 2, s} = S_{n-1}(s-1) + S_{n-1}(s) - F_{n-1}(s, 1) (S = s-marginal), i.e. one copy of (n-1,2)
  with s shifted, plus the (n-1) objects with t >= 2. No realisation on either side yet.
* No identity of this form exists for s = 3, s = 4 or t = 3 (the linear systems are inconsistent).

A Gog-side realisation of the s = 2 identity with the same t-behaviour would extend the recursive
(s,t)-preserving bijection given by D1, D2 to the s = 2 fibre (at n = 7: s = 1, s = 2 and t = 1 together cover
1594 + 3188 + 1594 - 219 = 6157 of 12935 objects). This is a concrete open sub-problem.

## 3. Step 4: refinements (statistics jointly equidistributed with (s,t))

Search: greedy over a library of about 70 statistics per side (path statistics of each row, contact statistics
between the rows), in the height picture (`statlib.py`), in F1 (`features.py`, `jointfeat.py`) and in the W-frame
(`wjoint.py`, for any k). EXPERIMENTAL_SIGNAL (exhaustive for n = 4..8, k = 2; n = 4..7, k = 3).

**k = 2: five jointly equidistributed statistics.** With W-rows A (long) and B (short):

| | Gog | Mo (Magog in W) |
|---|---|---|
| s | #{B(i) = i} | #{B(i) = i} |
| t | #{A(i) = 1} | #{A(i) = 1} |
| u1 | #{A(i+1) <= A(i)} (= flat steps of A) | #{A(i+1) <= A(i)} |
| u2 | #{B(i+1) <= B(i)} | #{B(i+1) <= B(i)} |
| u3 | #{i : A(i+1) = B(i) + 1} (osculations) | A(n) - 1 |

(s,t,u1,u2,u3) on Gog(n,2) and on Mo(n,2) have the same joint distribution for n = 4..9 (n = 9: 1,070,324
objects, 3153 classes, largest 5285; second implementation `check5.py`, streaming, n = 8 and 9). The refinement
is specific to m = 0: for Krattenthaler's m = 2, 3 already (s,t,u1,u2) fails (n = 3..6), also with a virtual
first entry (which repairs m = 1 = (0,n+1) for (s,t,u1,u2)). The first four have one
formula on both sides. In Dyck-path language u1, u2 are "#double rises" on the Gog side and "#valleys" on the
Magog side of the two paths, the pair that Deutsch's involution exchanges. The classes of the 5-tuple still have up
to 123 elements at n = 7 (752 classes) and 662 at n = 8 (1622 classes); no further statistic of the library joins.

**k = 3: nothing joins.** In the W-frame no statistic of the same library (per-row ones, maxima, flat, non-up and
up steps, last entries, and contacts between consecutive rows) is jointly equidistributed with (s,t) on Gog(n,3)
and Mo(n,3) for n = 4..7; even the per-row "non-up step" counts are not marginally equidistributed for n >= 6. The
k = 2 refinement does not lift in the obvious way.

**Contact symmetries inside each family (new, EXPERIMENTAL_SIGNAL).** In the W-frame, fix all rows but one; that
row then moves in a "channel" [lo(i), hi(i)] given by its neighbours:

* Mo, last row R_k: channel [R_{k-1}(i), i];  Gog, last row: channel [max(R_{k-1}(i), R_{k-1}(i+1) - 1), i];
* (k = 2) Mo, row A: channel [1, B+(i)] with B+ = (B, B(n-1)+1); Gog, row A: channel [1, min(B(i), B(i-1)+1, i)].

In every such fibre the joint distribution of (#lower contacts, #upper contacts) of the free row is symmetric
(checked for every fibre, k = 2 with n <= 8 and k = 3 with n <= 7; the Magog consequence below also at n = 9).
The upper contacts of the last row are s.
So each family has an (a priori non-explicit) involution fixing t and exchanging s with the number of lower
contacts of the last row, e.g. on Magog s' = #{c_{k,j} = 1} is exchanged with #{c_{k-1,j} = c_{k,j}}. Random
tests (`channel.py`, log `log_channel.txt`; 3000 random channels each) support a general single-row lemma:

* for weakly increasing v in any channel [lo, hi] with lo, hi weakly increasing, (#{v = lo}, #{v = hi}) is
  symmetric (0 failures);
* for v with up-steps <= 1 in a channel whose two boundaries also have up-steps <= 1, the same holds (0 failures);
  it fails for general weakly increasing boundaries (1565 of 3000).

For lo = 1 and hi = i this is the k = 1 case (Deutsch / Krattenthaler). The naive "channel kappa" (delete the
leftmost entry of minimal upper slack with right-aligned channel bounds, output lo + slack) is NOT an explicit
involution for general channels (`chkappa.py`: it leaves the channel in 1024 of 1500 random channels), so the
lemma has no explicit proof here. It gives no Gog-to-Magog map by itself:
Gog (s,t,e_G) and Mo (s,t,e) with e the lower contacts are NOT jointly equidistributed (n >= 4).

## 4. Product maps and the known bijections, measured against (s,t)

**Krattenthaler's kappa is Deutsch's involution.** Read in the W-frame, kappa (k = 1) is the confluent bubbling
system (x, y) -> (y-1, x) whenever y >= x+2 on adjacent entries of a row: W-bubbling(R) = i+1-kappa(R) (1-based
i), checked for all rows of length <= 10 (killed run: m <= 2, n <= 10). In the height picture bubbling is
exactly Deutsch's involution phi(U A D B) = U phi(B) D phi(A) on Dyck paths (`deutsch.py`; checked for all paths
of semilength <= 10). phi exchanges (returns, first-peak height) and (double rises, valleys).

**beta = bubbling on each W-row** (`wbubble.py`) is a bijection Gog-rows x Gog-rows -> Mo-rows x Mo-rows that
preserves s, t, u1, u2 (all objects, n <= 8). It lands in Mo(n,2), and is then injective, for
32, 172, 1048, 7094, 52484 of the 35, 219, 1594, 12935, 113945 objects (n = 4..8); for k = 3: 39, 292, 2666,
28535 of 42, 387, 4862, 76505 (n = 4..7). The failures are nesting violations A'(i) > B'(i).

**Pi = (phi on the short path, rev o phi on the long path)** (height picture) agrees with every forced pair on
the two extreme fibres (s maximal: B is the staircase; t maximal: A is all ones), including u3 there, but lands in
Mo only for 5717 of 12935 objects at n = 7 (44%).

No product map can work: fibring over either row is excluded by fact (b). The minimum-cost matchings of sec. 6
quantify how far any (s,t,u1,u2)-preserving bijection must be from beta.

**Bettinelli and CB12** (`compose.py`, `bettalt` scratch): Bettinelli's map keeps the inner path inner (it swaps
the F1 rows), so it approximately swaps the statistics: s(Bett(M)) = t'(M) and t(Bett(M)) = s'(M) for 75.8%,
80.6%, 83.2% of Magog(n,2), n = 5, 6, 7 (s' -> t alone: 95.5% at n = 7). An exact swap is impossible because the
(s,t) table is not symmetric. It preserves (s,t) on 1832 of 12935 objects (n = 7). CB12's inverse preserves
(s,t) on 10% at n = 7. No combination of the four contact statistics (s, t, lower contacts of B, upper contacts
of A) is preserved exactly by either map.

## 5. Searched spaces, sizes and kill criteria

All searches demand exact (s,t)-preservation on every object; "killed" means no member survives at the stated n
(VERIFIED_FINITE_RESULT for the stated finite families; one implementation each).

| # | space (file) | size | criterion | outcome |
|---|---|---|---|---|
| S1 | step 2 compositions  w o B, w a word of length <= 8 in gamma = B o C, gamma^-1, tau (ASM transpose on max completions of Gog(n,2)); B = Bettinelli, C = CB12 (`compose.py`) | 766 distinct maps | (s,t) preserved on all of Magog(n,2), n = 4..7 | killed at n = 4; best at n = 7 is B itself, 1832 / 12935 |
| S2 | in-W single-row bubbling plus ONE coupled 2-column move: trigger = conjunction of <= 3 of 14 atoms, action = pair of 6 row actions (`linksearch.py`, written by the killed run, run here) | 16450 rules | every component of the move graph has <= 1 Gog and <= 1 Mo, and more (1,1) components than bubbling alone | killed at n = 4 (0 rules). Bubbling alone: 30 / 146 / 790 / 4685 matched components at n = 4..7, i.e. worse than beta |
| S3 | step 3 joint two-row kappa: delete one entry of each row per step, positions chosen by leftmost/rightmost minimal slack with 8 coupling windows, A or B first (`jointkappa.py`) | 64 rules | image in Mo, injective, (s,t) | killed (no rule even lands in Mo bijectively; KAPPA x KAPPA = beta) |
| S4 | step 3 slack-deletion codes, one rule per family: row selection 6 x position 4 x slack type 2 x alignment 2 x recorded key 2 (`slackcodes.py`) | 192 rules per family, 36864 pairs | injective codes with coinciding code sets | 72 pairs at n = 3, 0 at n = 4: killed |
| S5 | Gog-side realisation of the s = 2 identity: delete one position in each row among {1, 2, i0-1, i0, i0+1} and lower a suffix of each row by 1 (`s2gog.py`) | 900 operations | 2-to-1 onto Gog(n-1,2) with t-values {t', t'+1} | none (n = 4, 5, 6) |
| S5b | the same in the height picture, as pairs "op1 where valid, else op2": p loses its second return (the k = 1 solution) or the inside of its first component; q loses one of 6 indices and is lowered by 1 on one of 43 index ranges (`s2gog_h.py`) | 516 operations, 265740 ordered pairs | both parts bijective onto Gog(n-1,2), one keeping t, one lowering it | none (n = 4, 5, 6) |
| S6 | peeling map Delta (`delta.py`) | 1 | equal fibre-size multisets | fails for all n (k = 2: n = 3..9; k = 3: n = 4..7) |
| S7 | offset families Gog^(d), Mo^(d) (`offset.py`) | d = 1, 2, 3 | equinumerous | fails from n = 4, 5, 6 respectively |

Step 2 kill criterion (the plan's "accept only maps that preserve (s,t) on every object for n <= 7"): reached for
the library above. Step 3 kill criterion ("code sets coincide for n <= 7"): reached at n = 4 for S3 and S4.
Nothing survived, so there was nothing to freeze and no held-out stage (n = 8, 9) was run; criteria C1-C4 do not
apply.

## 6. How far must a solution be from the simple maps? (EXPERIMENTAL_SIGNAL, tables not rules)

Min-cost perfect matchings inside the statistic classes (`mincost.py`, `mincost_beta.py`, OR-tools assignment):

* Inside the (s,t,u1,u2,u3) classes, with cost = L1 distance of the W-arrays, the minimum mean displacement
  (total |entry differences| per object) is 1.83, 4.02, 6.93, 10.55 for n = 4..7. The optimal matchings found fix
  only 12, 24, 43, 80 objects, while the W-frame intersection has 20, 70, 252, 924 elements. With the four same-formula statistics (s,t,u1,u2) the numbers are 1.77,
  3.93, 6.76, 10.33 (n = 4..7) with 14, 39, 71, 143 fixed objects: the optimal matching does not even keep the
  intersection fixed.
* With cost = L1 distance between beta(x) and y inside the (s,t,u1,u2) classes, the optimum keeps only 32, 161,
  770, 3932 objects at distance 0 (n = 4..7), fewer than the beta-good sets (32, 172, 1048, 7094), with total
  cost 35395 at n = 7.

The optimal costs are lower bounds for every bijection preserving these statistics. So the mean displacement of such
a bijection is large in both frames; a solution is neither "beta plus local repairs" nor "identity on the
intersection plus local exchanges" in these metrics. This matches fact (b):
the map must be crossed, not fibred over either row.

## 7. The lift to k = 3 (what transfers, what does not)

Transfers (checked): the W-frame with one (s,t) formula (n <= 8); D1 and D2 (n <= 8); the s = 2 identity with
(k-1) = 2 copies and its Magog realisation (n <= 8); the last-row contact symmetry in both families (n <= 7), and
the resulting Magog symmetry (s', t', e) <-> (e, t', s') (n <= 7); beta lands in Mo for 28535 of 76505 at n = 7.

Does not transfer: the refinement. For k = 3 no statistic of the library is jointly equidistributed with (s,t)
(sec. 3), so a k = 3 construction in the spirit of Tier A+(a) has only (s,t) to guide it, and the per-row
"double rise / valley" matching that the k = 2 data suggest has no k = 3 counterpart in these terms.

## 8. Verdict and next steps

**No T2* candidate.** No rule in the searched spaces (S1-S5) preserves (s,t); the kill criteria of plan steps 2
and 3 were reached at n = 4. Step 4 produced a strong refinement for k = 2 (five statistics, n <= 9) but no rule
inside the refined classes, and the matchings of sec. 6 show that no rule close to the obvious maps exists. No
held-out test was run because nothing was frozen. Nothing here is claimed as solved or novel.

What the round established (labels as in the sections):

1. W-frame: one set, two row conditions ("weakly increasing" vs "up-steps <= 1"), one (s,t) formula
   (VERIFIED_FINITE_RESULT k <= 3, n <= 8; proved in two lines).
2. The s = 1 and t = 1 reductions are the same W-operations D1, D2 on both families (proved; checked k = 2, 3).
   The s = 2 fibre satisfies #{s=2,t} = (k-1)T_{n-1}(t-1) + T_{n-1}(t), realised on Magog by deleting
   position 2 (proved) but with no Gog realisation found. The t = 2 fibre satisfies a similar identity. Nothing of
   this form exists for s = 3, s = 4, t = 3.
3. Krattenthaler's kappa is Deutsch's involution (checked to semilength 10). The row-wise product beta preserves
   (s,t,u1,u2) exactly but violates the nesting for 45% of Gog(7,2).
4. k = 2 has five jointly equidistributed statistics (EXPERIMENTAL_SIGNAL, n <= 9); k = 3 has none beyond (s,t)
   in the same library.
5. Contact symmetry of a free row in its channel, in both families (EXPERIMENTAL_SIGNAL). It gives, for example,
   the Magog symmetry (s', t', #{c_{k-1,j} = c_{k,j}}) <-> (#{c_{k-1,j} = c_{k,j}}, t', s') (k = 2, 3; n <= 9 for
   k = 2).
6. Further negative results: Delta-peeling, offset families, inner-return blocks, 766 compositions, 16450
   coupled bubbling moves, 64 joint-kappa rules, 36864 slack-code rule pairs, and 900 + 265740 candidate Gog
   realisations of the s = 2 identity.

**Recommended next steps** (ranked):

* (a) A Gog-side realisation of the s = 2 (and t = 2) identity. Together with D1, D2 and the Magog realisation it
  would give a recursive explicit (s,t)-preserving bijection on the fibres s <= 2 or t = 1 (48% of objects at
  n = 7). The k = 1 case is solved by "delete the position of the second maximum", and the Magog side is
  "delete position 2". The Gog side must use a less local operation, for example component surgery on the outer
  path p in the height picture.
* (b) An explicit involution for the channel contact-symmetry lemma (a "kappa for channels"). Krattenthaler's
  deletion rule does not generalise naively. An explicit version would give explicit Gog- and Magog-internal
  involutions that exchange s with a contact statistic, and so more freedom in choosing the target formulation.
* (c) A two-path Deutsch recursion. The data say that the natural map is "Deutsch on each path, with the long
  path reversed" (it is forced on both extreme fibres), and that the nesting has to be repaired inside the
  recursion rather than afterwards (sec. 6). A search over recursive schemes that decompose both paths at the
  inner path's returns and swap "inside" and "rest" is the remaining principled R3-type space. It is not searched
  here.
* For T3 (k = 3) the lack of any refinement beyond (s,t) means that Tier A+(a) has less structure to exploit than
  k = 2. The W-frame, D1, D2 and the s = 2 identity do lift.

## 9. Reproduction and files

`src/p06/synth/r3/` (all Python 3, standard library + numpy + sympy + ortools; run from that directory):

| file | purpose |
|---|---|
| common.py | F1 generators for (m,n,k) Gog/Magog, validators, (s,t); self-test against `src/p06/gogmagog.py` |
| wframe.py | W-frame maps and the set-equality check |
| kappa.py | Krattenthaler's kappa (reconstruction) and its test |
| wbubble.py | W-bubbling and the product map beta |
| deutsch.py | Deutsch's involution, the product map Pi |
| fibres.py | (s,t) tables for m <= 2 (-> fibres_k2.json) |
| d1d2.py, s2fibre.py, recfit.py | recursion identities (sec. 2) |
| delta.py, offset.py | failed peeling and offset tests |
| features.py, jointfeat.py, statlib.py, wjoint.py, wfeatures.py, check5.py | statistic searches and checks (sec. 3) |
| forced.py, mincost.py, mincost_beta.py | refined classes and min-cost matchings (sec. 6) |
| compose.py, linksearch.py, rewrite.py, jointkappa.py, slackcodes.py, s2gog.py, s2gog_h.py | searches S1-S5b |
| chkappa.py, channel.py | failed naive channel kappa; random tests of the channel lemma |

`results/P06/synth/r3/`: `fibres_k2.json`, `recfit.json`, `linksearch_n6.txt`, `log_*.txt` (one per script) and
`run_all.sh`, which regenerates all logs (about 15 CPU-minutes at nice 5; `check5.py 9` adds about 2 minutes).
Scratch-only checks mentioned in the text (`blocks`, `bettalt`, `contact*`) were run from the session scratchpad; their numbers are quoted in the text, and the
same quantities can be recomputed with the modules above (`statlib.py`, `wframe.py`, `f1.py` of R2).

Compute used by this resumed run: about 1 CPU-hour (at most 2 heavy processes, nice 5).
