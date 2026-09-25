# P02 order-4 R-cycles (`order4.py`)

The order-4 mechanism: on a rational Diophantine triple T whose point R has order 4, every coset point
P of E_T gives a 4-cycle d_i = x(P + iR), and the 7-set T ∪ {d0, d1, d2, d3} has at least 19 of its 21
squares. Only the two "diagonals" d0·d2 + 1 and d1·d3 + 1 can fail. One square diagonal gives an
almost-septuple, and two give a septuple. This module finds such triples systematically (all of them come from the
rational points of genus-2 curves over Kubert's Z/2×Z/8 family). It then tests both diagonals of every
4-cycle up to a canonical-height radius. It also computes the two elliptic quotients of the genus-3
"diagonal curve" X_T, which decide whether a rigorous finite determination is possible.

| file | role |
|---|---|
| `src/p02/order4.py` | the mathematics below as code: Kubert curves, the invariant model E_n, the genus-2 search, triple construction and checks (stage 1); the cycle search, diagonal quotients C_T and D_T, hit verification and storage (stage 2); resumable drivers, hub list, summary, CLI |
| `tests/p02/test_order4.py` | 19 tests (`python3 tests/p02/test_order4.py`, about 10 s) |
| `results/P02/order4/` | `curves.jsonl` (one line per m), `triples.jsonl`, `search/<id>.json` (one per triple), `hits.jsonl`, `summary.json`, `hubs_order4k.jsonl`, `state.json`, `logs/`, `code_archive/` |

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
* these points had infinite order on every triple searched. The ranks were high: C_T 1 to 6, D_T 1 to 5
  (§7). So rank J(X_T)(Q) ≥ 3 = g, and Chabauty–Coleman is not available either.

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
   and of x = A. If an upper bound is 0, `rigorous_from_quotients` decides the finitely many candidates.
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
* **Novelty** is only "not in `known.py` or the corpus". A web prior-art check is required before any
  claim.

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
nice -n 5 python3 -m src.p02.order4 search --follow --budget-seconds 3000 --height 5000 --points 10000 --height-cap 12000
python3 -m src.p02.order4 verify          # both verifiers on every triple -> triples_verification.json
python3 -m src.p02.order4 summary         # -> results/P02/order4/summary.json
python3 -m src.p02.order4 hubs            # -> results/P02/order4/hubs_order4k.jsonl (rank >= 2)
python3 tests/p02/test_order4.py -v
```

Both drivers resume after a restart. `curves` skips every m already recorded in `curves.jsonl`, and
`search` skips every triple that has a `search/<id>.json`. `--follow` makes stage 2 wait for new triples
until stage 1 records `finished` or the budget ends. Other options: `curves --d-height/--d-factor/--d-cap/
--s-height/--effort/--max-effort/--max-m`; `search --max-triples/--no-corpus`; `hubs --rank-min/--out`;
`--root DIR` everywhere. Each stage logs the SHA-256 prefixes of the code it imported
(`CODE_SHA256_AT_IMPORT`) and copies the code to `results/P02/order4/code_archive/<sha16>/`. Every
search file records the hashes too.

RESULTS_SECTION

## 8. Caveats and open issues

* **The triple search is not exhaustive.** The genus-2 search on the reduced model and the lattice
  search on E_n complement each other, and each misses triples the other finds. On one curve
  (m = −37/23) the reduced-model image of the triple's point had height 56390, 51·h_triv, above the
  adaptive bound 30·h_triv. The lattice search found that triple. The lattice search needs generators:
  at ellrank effort 1 they were found on only part of the positive-rank curves (§7). Completeness holds
  only for the curves marked `triples_complete` (rank E_n = 0 or rank E″_n = 0).
* **Ranks.** They rest on PARI's ellrank upper bounds (2-descent). Saturation is proved at primes < 1000
  only, and no index bound is computed. Heights are PARI floats (256 bits). These are the assumptions
  (A1)–(A3) of `mw.py`.
* **The (L4) shortcut never applied**, since C_T and D_T have positive rank. Nothing is proved about
  the 4-cycles above the recorded radii. X_T has genus 3, so each triple has only finitely many diagonal
  hits (Faltings), but no bound is known.
* **Local-square depths are not probabilities.** A diagonal is a function on a fixed coset, so its
  residues modulo small primes are strongly biased (the histogram in §7 is far from 2^−k). They are a
  diagnostic, not evidence.
* **Novelty** means only "not in `known.py` or the corpus". A web prior-art check is required before any
  claim. The non-regular order-4 triples, and the curves D_n, E″_n, C_T and D_T, were derived here from
  the brief and have not been checked against the literature.
* **Provenance.** The code changed during the run. The cycle searches that ran before the final code
  were discarded and redone, and the first stage-1 pass (fixed genus-2 bound) was archived outside the
  repository and redone with the adaptive bound. `triples.jsonl` keeps its first-pass lines, and each
  triple's first record is the one used. Each stage logs the code hash it imported.

