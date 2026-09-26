# P02 order-4 R-cycles (`order4.py`)

The order-4 mechanism: on a rational Diophantine triple T whose point R has order 4, every coset point
P of E_T gives a 4-cycle d_i = x(P + iR), and the 7-set T ∪ {d0, d1, d2, d3} has at least 19 of its 21
squares. Only the two "diagonals" d0·d2 + 1 and d1·d3 + 1 can fail. One square diagonal gives an
almost-septuple, and two give a septuple. This module finds such triples systematically (all of them come from the
rational points of genus-2 curves over Kubert's Z/2×Z/8 family). It then tests both diagonals of every
4-cycle up to a canonical-height radius. It also computes the two elliptic quotients of the genus-3
"diagonal curve" X_T, which decide whether a rigorous finite determination is possible.

The order-4 criterion itself is not new: it is Lemma 1(iii) of Dujella–Mikić (2020), with the torsion
Z/2×Z/8 (§10). The mathematical write-up, with the theorems, the final results and the prior art, is
`research/P02_ORDER4.md`.

| file | role |
|---|---|
| `src/p02/order4.py` | the mathematics below as code: Kubert curves, the invariant model E_n, the genus-2 search, triple construction and checks (stage 1); the Pythagorean μ-box search and the import of triples found elsewhere (stage 1b); the cycle search, diagonal quotients C_T and D_T, hit verification and storage (stage 2); resumable drivers, hub list, summary, CLI |
| `tests/p02/test_order4.py` | 23 tests (`python3 tests/p02/test_order4.py`, about 4 s) |
| `results/P02/order4/` | `curves.jsonl` (one line per m, plus one line per curve imported by stage 1b), `triples.jsonl`, `search/<id>.json` (one per triple), `hits.jsonl` (created at the first hit), `summary.json`, `triples_verification.json`, `hubs_order4k.jsonl`, `state.json` (stage 1), `mubox_state.json` (stage 1b), `logs/`, `code_archive/` |
| `results/P02/order4_theory/` | the theory scripts and outputs of `research/P02_ORDER4.md` (§8 there), including `gt_isogeny.py` (Theorem 5.3 with isogeny-class bounds) and `prior_art_dp_check.py` |

Reused, not reimplemented: `mw.TripleMW` (rank certification with ellrank, the known coset points and the
isogeny class, torsion, ellsaturation, the φ-rank 2-saturation check, heights, and the ellipsoid coset
enumerator with every torsion translate); `hub.radius_for_count` (point budgets) and the hub-list format;
`corpus` (canonical keys, both verifiers, novelty against `known.py`, the verified stores,
`save_septuple_candidate`); and `regular.InducedCurve` (an independent exact group law for the checks).
Dependencies: PARI 2.15.4 through cypari2, and gmpy2. Verifier B needs gcc and GMP.

## 1. Mathematics

Notation follows `research/P02_STRUCTURE.md` §1.2. T = {a, b, c} is a Diophantine triple,
E_T: y² = (ax+1)(bx+1)(cx+1), S = (0, 1), and R = (1/abc, rst/abc) with r, s, t ≥ 0 the roots of ab+1,
ac+1, bc+1. R lies in 2E_T(Q). For every point P of the coset S + 2E_T(Q), the values x(P ± R) are the two
regular quintuple extensions of T ∪ {x(P)} (the *R-edges*). Each statement below is re-derived here and
checked with exact arithmetic. The test file names the test that checks it.

**(L1) Order 4.** For a labelling T = {A, B, C}, 2R = (−1/A, 0) holds iff (1 + BC)² = BC(A−B)(A−C). R has
order 4 iff one labelling satisfies this. Then ⟨R⟩ ≅ Z/4 lies in 2E_T(Q), so E_T(Q)_tors = Z/2×Z/8
(Mazur) and R = ±2G8. Since 2E_tors = ⟨R⟩, the torsion translates t_P + 2E_tors that `mw.TripleMW`
enumerates for one lattice vector are exactly the 4-cycle {P, P+R, P+2R, P+3R}. All four points have the
same canonical height. *Checks:* the criterion agrees with the group law on 45 triples: 4 with R of
order 4, 40 random regular triples and {1, 3, 8} (`test_order4_criterion`). At run time, every cycle is
recomputed by `elladd` with R and compared with the set of translates (`translate_set_checks`).

**(L2) The 4-cycle lemma.** Let d_i = x(P + iR) (indices mod 4) be distinct, nonzero and not in T. Then
each T ∪ {d_i, d_{i+1}} is a regular quintuple, so the 7-set T ∪ {d0, d1, d2, d3} has at least 19
of its 21 squares. Only the diagonals (d0, d2) and (d1, d3) can fail. Consequently:
* if d1·d3 + 1 is a square (and d0·d2 + 1 is not), Q = T ∪ {d1, d3} is a quintuple and (Q; d0, d2) is an
  almost-septuple. Symmetrically, a square d0·d2 + 1 gives Q = T ∪ {d0, d2}, with x, y = d1, d3;
* if both diagonals are squares, the 7-set is a septuple.

*Correction to the task brief, item (3).* The brief says that Q = T ∪ {d1, d3} with x = d0, y = d2 is an
almost-septuple iff d0·d2 + 1 is a square. The condition should be d1·d3 + 1: Q must itself be a quintuple,
and x·y + 1 = d0·d2 + 1 is the pair that fails. The code tests both diagonals of every cycle and builds the
matching Q. *Checks:* random cycles, found with this file's own group law, fail at exactly the non-square
diagonals, and every T ∪ {d_i, d_{i+1}} satisfies Dujella's quintuple relation
(`test_four_cycle_lemma_and_closed_form`). At run time, all 21 pairs are checked on the first 64 cycles
of each triple and on a 1% sample, and any discrepancy aborts the run.

**(L3) Closed form.** Translation by 2R = (−1/A, 0) sends x to −1/A + (A−B)(A−C)/(ABC(Ax+1)), so
d0·d2 + 1 = N(d0) / (BC(A·d0 + 1)), where N(x) = BC + (ABC + A − B − C)x − BC·x². *Checks:* the same test,
plus the run-time samples (`sample_closed_form`).

**(L4) The diagonal curves.** At a coset point with A·d0 + 1 ≠ 0, d0·d2 + 1 is a square iff d0 is the
x-coordinate of a rational point of the elliptic curve
  C_T: z² = BC(Ax+1)N(x)    (a cubic with the rational 2-torsion point (−1/A, 0)).
Because (Ax+1)(Bx+1)(Cx+1) is a nonzero square at coset points, the same holds for
  D_T: v² = BC(Bx+1)(Cx+1)N(x)    (a quartic with the rational point x = −1/B).
The curve X_T: w² = d(P)·d(P+2R) + 1 over E_T is the fibre product E_T ×_{P¹} C_T. It is a (Z/2)²-cover of
the x-line; the group is generated by P ↦ −P and w ↦ −w, and its three quotients are E_T, C_T and D_T.
So g(X_T) = 1 + 1 + 1 = 3, and J(X_T) ~ E_T × C_T × D_T (Kani–Rosen). *Checks:*
* points of the Weierstrass models used here map to the defining equations;
* at coset points, "diagonal square", "on C_T" and "on D_T" agree;
* #X_T(F_p) = p + 1 − (a_p(E_T) + a_p(C_T) + a_p(D_T)), by direct point counting on the fibre product
  at 4 or more good primes for two triples (`test_quotient_models_and_point_counts`).

*The brief's item (6), checked.* The involutions σ: (P, w) ↦ (P + 2R, −w) and τσ: (P, w) ↦ (P + 2R, w) are
fixed-point free. Their quotients therefore have genus 2 and double-cover E′ = E_T/⟨2R⟩, and Kani–Rosen
gives J(X_T) ~ E_T × F_Y × F_Z. By Poincaré reducibility, {F_Y, F_Z} are isogenous to {C_T, D_T}, which are
explicit here. The shortcut is also correct: if C_T or D_T has rank 0, then X_T(Q) is finite and explicit
(`rigorous_from_quotients` lists the torsion x-values and decides each one). **It never applies in
practice**, for three reasons:
* C_T and D_T always contain the rational point x = 0, the image of P = S (d(S)·d(S+2R) + 1 = 1);
* D_T also contains x = A for every order-4 triple, because N(A) = (A−B)(A−C) and so BC·N(A) = (1+BC)² by (L1);
* these points had infinite order on all 38 triples searched. The ellrank upper bounds were high: 2–6 for
  C_T and 1–5 for D_T (§7.3). So rank J(X_T)(Q) ≥ 3 = g whenever rank E_T ≥ 1, and Chabauty–Coleman is not
  available either. (For rank E_T = 0 the coset is finite and is searched completely.)

A rigorous determination of the 4-cycle objects through a fixed T would need a different method, such as
elliptic Chabauty on a cover or a Mordell–Weil sieve.

**(L5) All triples with R of order 4.** Kubert's family E_t: y² + (1−c)xy − by = x³ − bx², with
b = (2t−1)(t−1) and c = b/t, has (0, 0) of order 8. It has full rational 2-torsion iff 8t² − 8t + 1 is a
square, iff t = 2(m+4)/(8−m²) for some m ∈ Q; this is the line of slope m through (t, s) = (0, 1) on the
conic, and 8t² − 8t + 1 = ((m² + 8m + 8)/(8 − m²))². Put R = 2(0, 0), and let e_i be the 2-torsion
abscissae of the completed-square model. The numbers X(R) − e_i are squares α_i² (because R ∈ 2E), and
scaling α_i = κ·n_i with coprime positive integers n_i gives
  E_n: Y² = (X + n1²)(X + n2²)(X + n3²),   R = (0, n1n2n3),   2R = (−nA², 0).
{n1, n2, n3} is an isomorphism invariant, since ±R are the only order-4 points of 2E(Q). It is the
deduplication key; `test_invariant_n_and_model` checks it against PARI's minimal models. Up to sign, the
triples T with E_T ≅ E_n are the rational points (W, Y), W ∉ {0, ±n_i}, of the genus-2 curve
  D_n: Y² = (n1² − W²)(n2² − W²)(n3² − W²),   T(W) = { Y / (W(n_i² − W²)) },
with ab + 1 = (n_c/W)² for each pair. This is the point S = (−W², Y) of E_n, via `structure.triple_from_points`. D_n maps to
E_n by (W, Y) ↦ (−W², Y), and to E″_n: Z² = ∏(n_i²s − 1) by (W, Y) ↦ (1/W², Y/W³). So D_n(Q) is finite and
explicit when rank E_n = 0 (only torsion S) or rank E″_n = 0 (torsion points of E″_n with s a square).
The triple list of such a curve is then **complete**. *Checks:* the four triples of the orchestrator's
probe come back on their curves, both from the genus-2 search and from the lattice search. The regular
C8 triple {−36/35, 49/60, −85/84} comes from a torsion point S of order 8. The isomorphism E_n → E_T,
x = W(X + W²)/Y, maps generators and torsion points to E_T. On the rank-0 E″ curve of t = −5/7 the list is
the single triple (`TestKubert`, `TestTriples`).

*The brief's item (5), confirmed.* The torsion S found in the range give exactly the regular members of C8:
n = 2 at m = −1/2 and n = 3 at m = −31/20. All other triples come from S of infinite order.

**(L6) The Pythagorean form (stage 1b).** (L1) is equivalent to 1/(1+AB) + 1/(1+AC) = 1/(1+BC)
(`research/P02_ORDER4.md` §1.4). So (√(1+BC), √(1+AC), √(1+AB)) is proportional to (1/H, 1/X1, 1/X2) for a
Pythagorean triple (X1, X2, H) = (p²−q², 2pq, p²+q²). The order-4 triples of that curve are the rational
points (n, Y), Y ≠ 0, of
  Y² = (n² − X1²)(n² − X2²)(n² − H²),   1+BC = (n/H)², 1+AC = (n/X1)², 1+AB = (n/X2)²,
  A = H·Y/(X1·X2·(n² − H²)),  B = (n²/X2² − 1)/A,  C = (n²/X1² − 1)/A.
This is D_n in other coordinates, with coefficients of size p⁴ instead of the n_i² ~ p⁸ of the m-model. A
plain `hyperellratpoints` search on it costs 0.01–0.2 s per curve even at n-height 3·10⁵; stage 1 costs
0.5–1 s per curve. The μ = q/p of a curve is related to Kubert's m by m = 4μ/(1 − μ), up to the 8 symmetries
of μ. `m_orbit_of_triple` inverts this, and `curve_data_of_triple` finds the curve E_n of any order-4 triple
without a search. *Checks:* the probe triples and C8 n = 2 map to the keys of their m-box curves. Every m of
the orbit satisfies the Pythagorean relation (own inversion), and a μ-box run re-finds them
(`TestStage1b`).

## 2. The search

**Stage 1: curves and triples** (`process_curve`, `run_curves`). The m = p/q, in lowest terms, are taken
in order of height max(|p|, q) and then (q, p) (`m_values`); the list for hmax is a prefix of the list for
hmax + 1. Each m is processed as follows:
1. Skip it if its t was already seen (`dup_t`; m and (8−8t)/(tm) give the same t), or if t is degenerate
   (t ∈ {0, 1, 1/2}).
2. Build Kubert's curve and check that its torsion is Z/2×Z/8 and that (0, 0) has order 8. Compute n and
   A, and build E_n, checking that R has order 4 and that 2R = (−nA², 0). Skip the curve if another m
   already gave the same key {n1, n2, n3} (`dup`).
3. Run ellrank on E_n (effort 1 in the production run; saturation at primes < 100, then LLL), and ellrank
   and torsion on E″_n. If rank E″_n = 0, list the W of its torsion points.
4. Search the genus-2 curve: `hyperellminimalmodel`, then `hyperellred`, then `hyperellratpoints` on
   the reduced model. The known nontrivial points have tiny height there, and the points at infinity are
   included; every point is mapped back by the Möbius maps and re-checked on D_n. The bound is
   max(2·10⁴, 30·h_triv), capped at 3·10⁶, where h_triv is the largest reduced-model height of the
   trivial points W = 0, ±n_i. On large curves even those have reduced heights above 10⁴, so a fixed bound
   would go blind.
5. Search the lattice: S = Σc_iG_i + t for the ellrank generators, c up to sign in the ellipsoid
   ĥ(S) ≤ 60 (lowered if more than 4000 vectors), and all 16 torsion points t.
6. Check each triple T(W) exactly (`check_order4_triple`): it is Diophantine with no zero square,
   exactly one labelling satisfies (L1), and 4R = O and 2R = (−1/A, 0) under the independent group law
   of `regular.InducedCurve`. Record ĥ(S), the order of S, the sources, and the x-coordinates on E_T of
   the E_n generators (`extra_x`). These are passed to TripleMW, which uses them if its own ellrank
   finds too few points.

**Stage 1b: the μ-box and imports** (`run_mubox`, `import_triples`). For every coprime 1 ≤ q < p with
pmin ≤ p ≤ pmax, `hyperellratpoints` finds the points of the (L6) sextic with n of height ≤ hbound. Each
triple not yet in `triples.jsonl` goes to `import_triples`, and so does any triple from a JSONL file
(`import`). That function checks the triple exactly and finds its curve (`curve_data_of_triple`). It then runs
all of stage 1 on the curve (`process_curve_n`), with the triple's W added as the source `import:<kind>`, so
every other triple on the curve is found too. A new curve gets a curve record with an `origin` and no
`index`, because it lies outside the m-box. The m-box driver then treats its key as done (`dup`/`dup_t`
with `first_index` "import"), and the m-box statistics leave it out. If the curve is already recorded, only
the missing triples are appended. The state is saved after every p in `mubox_state.json`, one entry per
(hbound, pmin), and a restart repeats at most one p.

**Stage 2: the cycle search** (`cycle_search`, `run_search`). For each triple:
1. Build `TripleMW` (saturation bound 1000, ellrank effort up to 3, isogeny class, plus the known points).
   Put R = (D², D³rst) on its model, and check that ord R = 4 and 2R = (−D²BC, 0).
2. Choose the radius: rank 0 means the whole finite coset; rank 1 means every coset point with
   ĥ ≤ 5000; rank ≥ 2 means a point budget of 10⁴ (`hub.radius_for_count`, 8% overshoot), with the radius
   capped at 12000 and a visit cap of 4N + 4000 (if the cap is hit, the radius is lowered and the
   enumeration repeated).
3. For every lattice vector v, take the 4 translates, form the cycle P, P+R, P+2R, P+3R with `elladd`,
   check P + 4R = P and that the cycle equals the translate set, and classify degeneracies (0 in the
   cycle, which is the cycle of S; repeated values; values in T; zero squares).
4. Test **both diagonals of every nondegenerate cycle exactly** (gmpy2 `mpq`). On samples, check all 21
   pairs and (L3). For each diagonal, record how many of the first 40 odd primes it is a square modulo
   (`depth_hist`); non-squares with depth ≥ 30 are listed as near misses. For the cycle of S, test whether
   its three nonzero values form a sextuple with T.
5. Compute C_T and D_T: `ellrank` on the minimal models, torsion, the orders of the image of S (x = 0)
   and of x = A. If an upper bound is 0, `rigorous_from_quotients` decides the finitely many candidates:
   the finite x of the torsion points (`quotient_torsion_x`). On D_T these include x = −1/B, the image of
   O of the cubic model (review finding F2, §9).
6. Send every hit to `HitSink`:
   * a square d1·d3 + 1 gives Q = T ∪ {d1, d3} with x, y = d0, d2; a square d0·d2 + 1 gives
     Q = T ∪ {d0, d2} with x, y = d1, d3;
   * the certificate Q + [x, y] goes to both verifiers, which must REJECT it with NOT_SQUARE at exactly
     (6, 7). Only then is it stored with `corpus.Corpus.add_almost_septuple`, with the provenance
     (source `order4`, hub, v, height, rank, certified, radius, m, t, curve key, run id);
   * both diagonals square: the 7-set goes to `corpus.save_septuple_candidate`, which runs both
     verifiers, default and `--strict`, and writes `SEPTUPLE_CANDIDATE_<id>.json` or
     `FLAGGED_REJECTED_<id>.json`;
   * every hit, verified or rejected, is also appended to `results/P02/order4/hits.jsonl`.

## 3. Coverage semantics

* **Triples.** A curve's triple list is complete only when ellrank's upper bound proves rank E_n = 0 or
  rank E″_n = 0 (`triples_complete`, with the reason). Otherwise it is complete only for the searched
  heights. The m-range is a finite box, so nothing is claimed about all order-4 triples.
* **Cycles.** If a triple's rank is certified ((A1) of `mw.py`) and its enumeration is complete, then
  every 4-cycle whose points have canonical height ≤ `coverage_radius` has been tested on both diagonals.
  This holds under (A1)–(A3) of `mw.py`, with saturation proved only at primes < 1000. Otherwise
  `coverage_radius` is `None` and the statement begins "NO COVERAGE CLAIM". A certified rank 0 means
  the finite coset was searched completely (radius ∞).
* **Rigorous determination** at all heights would need rank C_T = 0 or rank D_T = 0 (L4). It never happened.
* **Novelty** is only "not in `known.py` or the corpus". The web prior-art audit is summarised in §10, and no
  novelty is claimed.

## 4. Verification

* Every stored hit is verified by both repository verifiers before it is stored, and again by the
  corpus (A in process, B in batch). Septuple candidates go through `save_septuple_candidate`
  (default and `--strict`, full output).
* Every triple is also checked as a 3-element certificate: verifier A with `--strict` and verifier B
  (`python3 -m src.p02.order4 verify`, output in `triples_verification.json`).
* Every exact assertion in the run is fatal: the 19/21 pattern, (L3), P + 4R = P, translate set =
  R-cycle, ord R = 4, 2R = (−1/A, 0), and the reduced-model points mapping back to D_n.

## 5. Commands (repository root)

```
python3 -m src.p02.order4 curve 3                                  # one m: curve, ranks, triples (JSON)
python3 -m src.p02.order4 triple -64/255 119/120 225/136 --height 3000 --no-corpus
nice -n 5 python3 -m src.p02.order4 curves --hmax 100 --budget-seconds 2100 --max-effort 1
nice -n 5 python3 -m src.p02.order4 mubox --pmin 2 --pmax 290 --hbound 200000 --budget-seconds 900
nice -n 5 python3 -m src.p02.order4 import results/P02/order4_theory/triples_certs.jsonl --kind theory
nice -n 5 python3 -m src.p02.order4 search --follow --budget-seconds 3000 --height 5000 --points 10000 --height-cap 12000
python3 -m src.p02.order4 verify          # both verifiers on every triple -> triples_verification.json
python3 -m src.p02.order4 summary         # -> results/P02/order4/summary.json
python3 -m src.p02.order4 hubs            # -> results/P02/order4/hubs_order4k.jsonl (rank >= 2)
nice -n 5 python3 results/P02/order4_theory/screen_build.py   # G_T screening of new triples (Theorem 5.3)
nice -n 5 python3 results/P02/order4_theory/gt_isogeny.py     # ... with isogeny-class bounds where unsettled
python3 tests/p02/test_order4.py -v
```

All drivers resume after a restart. `curves` skips every m already recorded in `curves.jsonl`. `mubox`
continues after the last p recorded for its (hbound, pmin) in `mubox_state.json`, so rerunning the same line
with a larger `--pmax` extends the box. `import` and `search` skip what is already there: a triple in
`triples.jsonl`, or a triple that has a `search/<id>.json`. `--follow` makes stage 2 wait for new triples
until stage 1 records `finished` or the budget ends; it also picks up stage-1b imports. Other options:
`curves --d-height/--d-factor/--d-cap/--s-height/--effort/--max-effort/--max-m`; `mubox --timeout`
(seconds per (p, q)); `import --kind`; `search --max-triples/--no-corpus`; `hubs --rank-min/--out`; and
`--root DIR` everywhere. Each stage logs the SHA-256 prefixes of the code it imported
(`CODE_SHA256_AT_IMPORT`) and copies the code to `results/P02/order4/code_archive/<sha16>/`. Every search
file records the hashes too.

## 6. Throughput (4 shared CPUs, load 3.5–5 from other jobs, `nice -n 5`)

* **Stage 1:** mean 0.46 s per curve over the production run. Up to m-height 24 this was 0.16 s. The time
  goes into ellrank on E_n (effort 1) and, on larger curves, into the genus-2 search, whose adaptive bound
  reached 2.2·10⁶ (about 1 s at that bound). Effort 2 was tried on the first 4203 m (first pass) and
  gave generators on only 27 more curves. The one triple on such a curve (m = −7/12) was also found by
  the genus-2 search, so the production run used effort 1.
* **Stage 1b (μ-box):** 0.03 s per curve at p ≤ 50, rising to 0.1–0.2 s at p ≈ 250 (n-height ≤ 2·10⁵).
  Importing a new curve (all of stage 1 on it) takes 0.1–2 s. The whole box p ≤ 290 took the CPU time given
  in §7.2, a fraction of the m-box's, and it re-finds every m-box triple (§7.2). **Per new triple it is the
  cheapest search here.**
* **Stage 2:** rank 0 takes 0.03 s. Rank 1 takes 0.4 s on average (radius 5000, 10–24 cycles, values up
  to about 4·10³ digits). Rank 2 takes 7.4 s on average and 12.8 s at most (radius 12000, 170–1172
  cycles, values up to about 10⁴ digits). The time goes into exact `elladd` on large rationals; the
  square tests (gmpy2) are negligible. Uncertified triples take 11–46 s, mostly in ellrank at effort 3.
  C8 n = 5 exceeded the 300 s TripleMW limit.

## 7. Results

Summary: **39 order-4 triples, 38 searched, 6761 nondegenerate 4-cycles, 13522 diagonals tested exactly,
none a square. So there is no almost-septuple and no septuple, and nothing was stored.** For 19 of the 39
triples, Theorem 5.3 of `research/P02_ORDER4.md` excludes 4-cycle septuples at every height. That note's §9
has the per-triple table and the theorems with their assumptions.

### 7.1 Stage 1: the m-box (production run of 2026-09-25, 17:40–18:18 UTC)

It processed the first 7846 m in the order of `m_values`: all 7735 m of height ≤ 79, plus 111 of the m of
height 80. That is 4566 isomorphism classes of curves with torsion Z/2×Z/8 (915 m repeated a t, 2363 gave an
isomorphic curve, and 2 were degenerate).

| quantity | distribution |
|---|---|
| ellrank bounds of E_n (effort 1) | [0,0] 1534 · [1,1] 2227 · [2,2] 125 · [3,3] 4 · [0,2] 604 · [1,3] 70 · [0,4] 2 |
| generators found / upper bound, positive-rank curves | all: 256 (1/1: 207, 2/2: 47, 3/3: 2); none: 2678; some: 98 |
| ellrank bounds of E″_n | [0,0] 1545 · [1,1] 2224 · [2,2] 645 · [3,3] 70 · [0,2] 76 · [1,3] 5 · [4,4] 1 |
| curves whose triple list is complete (rank E_n = 0 or rank E″_n = 0) | 2472 |

**27 distinct triples with R of order 4.** They comprise:
* 2 regular triples, both from torsion S: C8 n = 2 {−36/35, 49/60, −85/84} at m = −1/2, and C8 n = 3
  {9600/8897, −6727/9840, −32759/52080} at m = −31/20, up to sign;
* 25 non-regular triples, 4 of them the orchestrator's probe triples. They lie on curves with m-heights 3–78;
  the 27 triples sit on 26 curves, because t = −24/41 carries two.

By the certified rank of E_T (stage 2, `mw.TripleMW`):

| rank of E_T | triples | log₁₀ of the largest height of an element | ĥ(S) |
|---|---|---|---|
| 0 (certified) | 1 (C8 n = 2) | 1.9 | 0 (torsion) |
| 1 (certified) | 12 | 2.4–10.6 | 2.0–11.2 |
| 2 (certified) | 10 | 3.8–11.3 | 3.6–16.4 |
| uncertified, bounds [0, 2], no point known | 1 (C8 n = 3) | 4.7 | 0 (torsion) |
| uncertified, bounds [1, 3], one point | 2 (m = −27/68, 23/78) | 11.6–11.7 | 15.0–15.1 |
| uncertified, bounds [2, 4], one point | 1 (m = 73/36) | 11.2 | 11.7 |

Histogram of floor(log₁₀(max height)) over the 27 triples: 1:1, 2:1, 3:2, 4:3, 5:1, 6:5, 7:7, 8:1, 9:1, 10:1,
11:4. The yield per curve falls with the height of m. The share of curves carrying a triple is:

| m-height | curves carrying a triple |
|---|---|
| < 10 | 9.2% (6 of 65 curves, carrying 7 triples) |
| 10–19 | 2.8% (6 of 216) |
| 20–29 | 1.1% (4 of 350) |
| 30–39 | 0.8% (4 of 475) |
| 40–49 | 0.3% (2 of 657) |
| 50–80 | 0.14% (4 of 2803) |

These figures were corrected after review finding F1 (§9).

How the triples were found (union over both stage-1 passes; `summary.json` counts the first record of each
triple):
* the genus-2 search and the lattice search both found 22;
* the genus-2 search found 2 more together with the torsion S, and 1 more together with the E″ torsion and the
  lattice search;
* the lattice search alone found 1 (m = −37/23; m = 29/44 was lattice-only in the first pass, with the fixed
  genus-2 bound);
* the genus-2 search alone found 1 (m = 73/36, where no generator was known).

A factor-300 genus-2 rescan of 120 random positive-rank curves of m-height ≤ 45 that have no triple found
nothing new (107 s). For m = 73/36, efforts 2–5 on E_n and on all 8 curves of its isogeny class found no second
point (conductor 6.7·10¹⁹).

### 7.2 Stage 1b: the μ-box and imports (2026-09-26, 00:16–00:54 UTC)

* **μ-box** p ≤ 290, n-height ≤ 2·10⁵ (`mubox_state.json`, box `200000:2`): 25637 curves (all coprime
  1 ≤ q < p ≤ 290) in 1719 s of CPU time, with no timeout and no error.
  * It **re-finds all 27 m-box triples**. This was checked afterwards: every one of them lies in the box, and
    `mubox_points` at its own (p, q) returns it.
  * It adds **9 triples** whose curves lie outside the m-box, with minimal m-heights 81–257. Two of them
    (p = 88 and p = 95) were already in THEORY's list; the other 7 are new to the repository.
  * The m-box's last 2803 curves (m-height 50–80, about 27 CPU-minutes) gave 4 triples. The whole μ-box, in
    about the same CPU time, gave all 27 plus 9.
* **Imports** from `results/P02/order4_theory/triples_certs.jsonl` (`import --kind theory`): C8 n = 4
  (m = 161/200), C8 n = 5 (m = 529/17220) and the third Γ-member (m = 1687/780), whose curves lie far outside
  both boxes.
* The 12 imported curves: none has a complete triple list. The E_n bounds are [2,2] ×5, [1,1] ×4 and
  [1,3] ×3, and every E″_n has positive rank.
* The 12 new triples are listed with their elements in `research/P02_ORDER4.md` §9.1. All 39 triples are
  accepted by both verifiers as 3-element certificates (`triples_verification.json`: verifier A with
  `--strict`, and verifier B).

### 7.3 Stage 2 on all 39 triples

| rank of E_T (TripleMW) | triples | cycles | nondegenerate | diagonals | coverage radius (ĥ) | square diagonals |
|---|---|---|---|---|---|---|
| 0 (certified) | 1 | 1 | 0 | 0 | ∞ (whole coset) | 0 |
| 1 (certified) | 14 | 186 | 172 | 344 | 5000 | 0 |
| 2 (certified) | 12 | 6388 | 6376 | 12752 | 12000 | 0 |
| uncertified | 11 | 224 | 213 | 426 | none | 0 |
| no MW data (C8 n = 5: TripleMW exceeded 300 s) | 1 | 0 | 0 | 0 | none | 0 |
| **all** | **39** | **6799** | **6761** | **13522** | | **0** |

* **Degenerate cycles.** The 38 degenerate cycles are the cycles of S, which contain 0. For none of them does
  the remaining diagonal give a sextuple, and no cycle has a zero square.
* **Coverage.** 27 triples carry a coverage claim, under (A1)–(A3) of `mw.py` with saturation at primes
  < 1000: C8 n = 2 completely, 14 rank-1 triples to ĥ ≤ 5000, and 12 rank-2 triples to ĥ ≤ 12000.
* **C8 n = 5.** It has no nondegenerate cycle to test in any case: S is torsion and no generator of E_T is
  known.
* **Independent checks, by the 2026-09-25 review,** on the 27 m-box triples:
  * an independent stage-2 implementation reproduced all 27 search files exactly;
  * the same implementation at 4× the radius (rank 1 to ĥ ≤ 20000, rank 2 to ĥ ≤ 48000) tested 47742 diagonals,
    none a square. That run is in the review's scratchpad, not in the repository.

**The diagonal quotients (L4)**, on the 38 searched triples:
* ellrank upper bounds are 2–6 for C_T and 1–5 for D_T;
* the images of S on C_T and D_T, and x = A on D_T, have infinite order on all 38;
* so the rank-0 shortcut never applied (`rigorous_determinations` 0).

**Local-square depth of the 13522 diagonals** (the number of leading odd primes at which the value is an l-adic
square):
* depths 0–12: 5563, 2143, 816, 945, 1133, 765, 216, 503, 100, 696, 127, 239, 137;
* depths 13–19: 89; depths 20–30: 50.

One non-square is an l-adic square at the first 30 odd primes (a "near miss"). The distribution is far from
2^−k (§8), so it is a diagnostic only.

### 7.4 Septuple exclusions (Theorem 5.3 of `research/P02_ORDER4.md`)

Each triple's septuple curve G_T was screened (`results/P02/order4_theory/screen_build.py`, `gt_isogeny.py`).
* **Excluded (19 of 39):** no 4-cycle septuple goes through T at any height, whatever the rank of E_T. The
  condition is that rank Jac(G_T)(Q) = 0, from PARI's ellrank upper bound on Jac(G_T) or on an isogenous curve,
  with torsion of order 8.
* **Genus 0 (3):** the Γ-members.
* **Positive rank (10):** a search of small multiples finds only the 8 natural points.
* **Undetermined (7):** upper bound 1 or 2 and no point found.

Per-triple details are in `research/P02_ORDER4.md` §9.

### 7.5 Known objects and the hub list

* **Known objects.** None of the 62772 Diophantine sub-triples of the 6604 known and corpus objects
  (`known.py`, and `results/P02/corpus/*.jsonl` as of 2026-09-26 01:05 UTC) has R of order 4. So no known
  object is an instance of this mechanism. The web audit (`research/P02_ORDER4_PRIOR_ART_2026-09-25.md`) finds
  the same for the 34 public 20/21 sets.
* **Hub list.** `hubs_order4k.jsonl` holds 13 hubs in the format of `hub.read_hub_list`: tier 3, torsion
  Z/2×Z/8, 4 torsion translates, B_ref 2.6·10⁴–2.1·10⁵.
  * 12 have certified rank 2: the 10 from 2026-09-25, plus m = −85/57 and m = −81/44.
  * One is uncertified, `b8a0c69d316f4978` (bounds [3,3], 2 generators known), with rank_certified false.
  * Triples with only one known generator (e.g. m = 73/36) are not listed.
  * No hub run was started from this list.

**Files and code.** The results are `results/P02/order4/{curves.jsonl, triples.jsonl, search/*.json,
summary.json, triples_verification.json, hubs_order4k.jsonl, state.json, mubox_state.json, logs/,
code_archive/}`. No hit, so `hits.jsonl` does not exist, nothing was written to the corpus, and there is no
`results/P02/candidates/` entry. Code versions:
* stage 1 ran `order4.py` `ff89e0ab1f6c226a`;
* the first 27 stage-2 searches ran `1a3e917f48fea1e1`;
* stage 1b and the 12 later searches ran `f98b711d9342fded`, the final file.

Between `1a3e917f` and the final file, the stage-2 path differs only by the F2 fix, in a branch that never ran,
and the text of a statement. All versions are in `code_archive/`, and every `search/<id>.json` records the
hashes of all code files.

## 8. Caveats and open issues

* **The triple search is not exhaustive.** The genus-2 search on the reduced model and the lattice
  search on E_n complement each other, and each misses triples the other finds. On one curve
  (m = −37/23) the reduced-model image of the triple's point had height 56390, 51·h_triv, above the
  adaptive bound 30·h_triv. The lattice search found that triple. The lattice search needs generators:
  at ellrank effort 1 they were found on only part of the positive-rank curves (§7). Completeness holds
  only for the curves marked `triples_complete` (rank E_n = 0 or rank E″_n = 0). The μ-box is a plain height
  search on the (L6) sextic: complete for n-height ≤ 2·10⁵ on each of its 25637 curves, nothing beyond.
* **Ranks.** They rest on PARI's ellrank upper bounds: the 2-Selmer rank minus the rank of Sha[2]/2Sha[4]
  detected by the Cassels pairing. Saturation is proved at primes < 1000 only, and no index bound is computed. Heights are PARI floats (256 bits). These are the assumptions
  (A1)–(A3) of `mw.py`.
* **The (L4) shortcut never applied**, since C_T and D_T have positive rank: the image of S has
  infinite order on both. Nothing is proved about the 4-cycles above the recorded radii. X_T has genus 3, so each triple has only finitely many diagonal
  hits (Faltings), but no bound is known.
* **Local-square depths are not probabilities.** A diagonal is a function on a fixed coset, so its
  residues modulo small primes are strongly biased (the histogram in §7 is far from 2^−k). They are a
  diagnostic, not evidence.
* **Novelty** means only "not in `known.py` or the corpus". The web prior-art audit
  (`research/P02_ORDER4_PRIOR_ART_2026-09-25.md`, §10) found the order-4 criterion, the torsion, the regular
  family and the Γ curves in print. It found no statement of the 19/21 R-orbit consequence, of the order-4 triples
  on the Γ curves or the sporadic ones, or of a diagonal search. That audit is a statement about the sources it
  read. The 19/21 statement is a short corollary of published ingredients, and 19/21 sets are cheap in general.
* **Uncertified ranks.** 11 searched triples have an uncertified rank of E_T (7 of them from stage 1b), and C8
  n = 5 has no Mordell–Weil data at all. For these, the cycles tested are a sample and there is no coverage
  claim.
* **Provenance.** The code changed during the run. The cycle searches that ran before the final code
  were discarded and redone, and the first stage-1 pass (fixed genus-2 bound) was archived outside the
  repository and redone with the adaptive bound. `triples.jsonl` keeps its first-pass lines, and each
  triple's first record is the one used. Each stage logs the code hash it imported.


## 9. Review findings (adversarial review of 2026-09-25) and their disposition

| id | finding | disposition |
|---|---|---|
| F1 | statistics in §7 and in the BUILD report misstated | **FIXED.** Recomputed from `curves.jsonl` and `triples.jsonl`: 9.2% of the m-height < 10 curves carry a triple (6 of 65 curves; they carry 7 triples, since t = −24/41 carries two), not 11% (7 of 65); 0.14% for m-height 50–80 (4 of 2803), not 0.2%; the log₁₀-height histogram has 7:7, 8:1, not 7:6, 8:2; the m-box is the 7735 m of height ≤ 79 plus 111 of height 80, not "7,846 values of height ≤ 79". §7 now gives the corrected figures. |
| F2 | `rigorous_from_quotients` omitted x = −1/B from the D_T candidates (the image of O of the cubic model x = −1/B + 1/s) | **FIXED** in code (`quotient_torsion_x`, which lists every finite x of D_T(Q)_tors, including −1/B) with the regression test `test_quotient_torsion_x_complete`. That test checks every listed x on the defining equations with its own square test, and checks that the cycle through T_B is degenerate (d1 = d3) and gives no hit. The code path never ran, because no quotient had rank 0, so no result changes. |
| F3 | item (3) of the brief has the indices swapped | **FIXED in the notes** (§1 (L2) here, `research/P02_ORDER4.md` §1.5): Q = T ∪ {d1, d3} with x, y = d0, d2 needs d1·d3 + 1 = □. The code always tested both diagonals and built the matching Q. The probe scripts (`order4probe/*.py`) contain no such statement; the wrong sentence exists only in the brief text, which is outside this module's paths. |
| F4 | test runtime stated three different ways | **FIXED.** The suite has 23 tests (20 after the F2 regression test, then 3 stage-1b tests) and takes about 4 s (3.5–4.6 s measured). The file table above and the test docstring now say so. |

## 10. Prior art

Source: the web prior-art audit `research/P02_ORDER4_PRIOR_ART_2026-09-25.md` (verified on 2026-09-26; its
labels are quoted below). Details are in `research/P02_ORDER4.md` §10. **Notation warning:** Dujella's papers
write P = (0, 1) and S = (1/abc, rst/abc), so **Dujella's S is our R, and Dujella's P is our S**.

* **`PRIOR_ART_FOUND`** for the following:
  * the order-4 criterion (L1): Dujella–Mikić, *Rank zero elliptic curves induced by rational Diophantine
    triples* (Rad HAZU 2020, arXiv:2005.11666), Lemma 1(iii). Its §3 gives the torsion Z/2×Z/8, and §2 the
    explicit half of R;
  * the symmetric form 1/(1+AB) + 1/(1+AC) = 1/(1+BC), "in substance": it is an algebraic reformulation of that
    criterion;
  * the regular order-4 family C8: Dujella–Peral (RACSAM 2019, arXiv:1712.02082) §5, on −4r⁴ + 4r² + 1 = □;
  * the regular "6P" triple: Dujella–Mikić 2014, Remark 4;
  * "every Z/2×Z/8 curve is induced by a triple": Dujella (Glasnik 2007, arXiv:0705.1875), and Campbell–Goins;
  * the R-translation (R-edges): Dujella 1997 (Thm 1) and 2001 (Prop. 1, Thm 1);
  * the curve of the first Γ-member: Dujella–Peral §5 at w = 3.

  This module's `results/P02/order4_theory/prior_art_dp_check.py` shows the same for the second Γ-member
  (w = 26/89, Dujella–Peral's own example). On those curves Dujella–Peral use regular triples with R of infinite
  order.
* **`NO_PRIOR_STATEMENT_FOUND_2026-09-25`** for the following (this is not a novelty claim):
  * the 19/21 consequence of an order-4 R-orbit. Its ingredients are in print (DKMS 2017 §2, Prop. 1,
    Remark 5, the order-3 analogue), and it is a short corollary of them;
  * the order-4 inducing triples on the Γ curves, and the sporadic ones;
  * any search of the diagonal conditions.
* **Caveat from the audit:** 19/21 seven-sets are cheap in general (a sextuple plus a regular fifth element of a
  sub-quadruple). What distinguishes the order-4 sets is that the two missing pairs are disjoint and that the
  7-set contains no sextuple.
