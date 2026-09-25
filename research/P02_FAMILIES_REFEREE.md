# P02 referee report: `P02_STRUCTURE.md` / `structure.py` and `P02_FAMILIES.md` / `families.py`

Written 2026-09-25, about 17:35–18:20 UTC (resumed referee run). All computations quoted here finished.

Referee: an independent workflow step, resumed after a usage limit. The first referee run left scratch scripts and
logs but no report. This run re-read every log of that run, re-ran every check whose output was lost, and added new
checks. Branch `claude/optimistic-babbage-asvdof`, working tree at commit `160c0ff`. The refereed files were last
changed in commit `e32e511`, and this referee did not modify them (SHA-256 prefixes: `P02_STRUCTURE.md` 63cd79d2,
`P02_FAMILIES.md` c297106c, `structure.py` 204766ee, `families.py` dc571b32).

Scratch: every script and log quoted below is in
`/tmp/claude-0/-home-user-Agentic-maths/6d094af6-1599-512e-8419-5ec7224c083d/scratchpad/p02_families/referee/`,
written `REF/` below. Labels follow `prompts/00_VERIFICATION_PROTOCOL.md`: `PROOF_DRAFT`, `VERIFIED_FINITE_RESULT`,
`EXPERIMENTAL_SIGNAL`, `CANDIDATE_CONSTRUCTION`. Nothing is `SOLVED`. Verdicts: **CONFIRMED**, **CORRECTED** (the
correction is given), **REFUTED**.

**No septuple was found, and nothing was written to `results/P02/candidates/`.** This referee claims no new
sextuple, almost-septuple or septuple.

## 0. Verdict in brief

Both notes hold up well. Every numerical object passes both verifiers exactly as stated. Every exact census fact the
referee re-derived with independent code agrees, including all 28 objects of Appendix A field by field, both pattern
enumerations and every rank quoted for the known objects. The main algebraic constructions also agree when rebuilt
independently: the order-4 family C8, the P4 surface and its K3 fibration, the seed-1 genus bound, the apex-root,
twin-d, walk and chain identities, the DKP fibre polynomials and the period-3 family.

Tally over the 57 claims of §3 (S1–S25) and §4 (F1–F32): 46 CONFIRMED as stated; 10 CORRECTED, where the main
result stands but a count, a formula, the scope or the wording changes (S4, S15, S20, F5, F6, F11, F12, F16, F21,
F26); and 1 REFUTED (F31).

The findings that change what the notes say:

1. **REFUTED:** "DKP a and b have no rational build: every build needs a double cover or an elliptic step"
   (FAMILIES §0 item 8 and §10; the report's "DKP a and b always need an extra square root"). The authors' own
   `rational_builds` with `max_free=4`, and an independent implementation, both find a rational build with **two
   equations** (4 free vertices) for DKP a and for DKP b. The same holds for 146 of the 161 classes the note says
   "need a double cover or an elliptic step". The true statement: no rational build with at most one equation.
2. **CORRECTED (scope):** "No one-parameter family of seed-1 type exists" (FAMILIES §0 item 2, the report). What is
   proved (`PROOF_DRAFT`, confirmed here) is that the component of the seed-1 relation variety through seed 1, and
   its negation image, have genus ≥ 16. The two (32, 14) components (a mod-p bound), the small factors of the
   elimination and the A-type P4 components are not covered.
3. **CORRECTED:** STRUCTURE §0 says two squares are accidental. There are three: seed 3 also has
   a2·a4 + 1 = (437/277)², which lies in no relation (it is inside Q, so the x/y tables of §2 do not show it).
4. **CORRECTED:** the second B-type factor of the P4 relation is B′ = B(−θ, −ρ, p), not B(θ, −ρ, p) as in
   FAMILIES §3.1. B(θ, −ρ, p) does not divide N5. Since (θ, ρ) ↦ (−θ, −ρ) leaves the walk unchanged, B and B′
   carry the same configurations. "Seed 2 lies on B′" holds only under the convention ρ > 0: seed 2 lies on B at
   (θ, ρ) = (1380/791, −41/13).
5. **CORRECTED (wording):** "no rational points at all" on V_a, V_b in the box (the families report; FAMILIES §0
   item 5 says "no rational point"). The searches establish **no rational point with nonzero, pairwise distinct
   values**. The fibre polynomials have hundreds of rational roots in the box (830 for V_a, 2,244 for V_b in the
   referee's pass). In random samples almost all come from degenerate twin-d bases or spurious factors, but V_a also
   has genuine degenerate rational points, e.g. (m, n, λ) = (17/12, 17/7, −50/21), where all five relations hold and
   13/84 occurs three times.
6. Minor corrections: the "disc_p g" factorisation of FAMILIES §4.2 is that of Res_p(g, ∂_p g) = ±lc·disc (the
   multiplicities at the factors of lc differ; the bound is unaffected). "Rank 1" for the C8 members n = 4, 5, 8
   rests on PARI's parity step, since no point was found. STRUCTURE §3.3's "minimum 1 attained only at T(t)" is not
   established for four family rows. One of the six odd sections of FAMILIES §6 lies outside the coefficient box
   the note states. The single-hub "consequence" is stated as a fact in the families report, but it depends on
   translates that were never classified. "The P4 sextuples form an explicit surface" (FAMILIES §0 item 1) holds for
   the B-type component only; the A-type components carry non-degenerate P4 configurations too and were not searched.

What the referee added beyond re-derivation: an independent re-search of 1,530 of the 4,402 P4 fibres on the other
model w² = h₂ (identical hits); both DKP surface searches extended from Markov height 19 to 22; the seed-1 curve
searched in the p-projection up to p-height 1000 (these searches are `VERIFIED_FINITE_RESULT` for their boxes, and
none found anything new); the seed-1 relation germ (modular evidence, §5.2); the rational-build search with two
equations (§5.1).

## 1. Method

"Independent" means the referee's own code, written from the notes and not calling the function under test. The
repository modules were used only as data sources (`known.py` for the object lists, stored JSON/text results) or,
where stated, as the thing being compared against. Every script is in `REF/`. The main independent routes:

| route | what it re-derives | code |
|---|---|---|
| own census | square test, d±/e± with sign, F₃/F₄/F₅, relations, exact Jacobian rank (sympy), F₂ rank of the square-class identities | `census_lib.py`, `census_check.py`, `census_multi.py`, `appendix_check.py` |
| own isomorphism types | brute force over all permutations | `types_check.py` |
| own pattern enumeration | canonical form over S₅ × S₂, the consistency clauses, k, coverage, apexes, the build-order DP | `patterns_ref.py`, `patterns_analyze.py`, `patterns_compare.py`, `mech_check.py` |
| own sympy identities | 37 identities of STRUCTURE §1.1–1.2, §6.3 and FAMILIES §1, §7, §8.1, §9.2, §9.3 | `sym_ident.py` |
| own integral models | Y² = (X + D²bc)(X + D²ac)(X + D²ab), `ellrank`, points counted | `ranks_ref.py`, `ranks_sext.py`, `order4_ref.py`, `order4_n678.py` |
| own C8 arithmetic | chord-tangent on Y² = X³+X²+X+1, own triple map, own group law on E_T | `order4_ref.py` |
| own P4 construction | walk matrix, N5 in (θ, ρ, p), P4 relations, D₂ and γ identities | `p4_B_check.gp`, `p4_factor_spec.py`, `p4_Bprime.py`, `p4_numeric.py`, `p4_check.py` |
| own seed-1 checks | irreducibility by specialisation, smooth point, poldisc Riemann–Hurwitz, a power-series germ of the relation curve from the six relations in the original seven coordinates | `seed1_genus.py`, `seed1_germ.py`, `germ2.gp`, `seed1_points_ref.py` |
| own DKP fibre polynomials | explicit square roots and norms over the twin-d root (not resultants) | `dkp_ref.gp`, `dkp_ref_modp.py`, `dkp_slice_ref.py` |
| own rebuilds | every rational root of every fibre polynomial rebuilt and checked with own code | `dkp_rebuild.py`, `dkp_slice.py`, `dkp_diag.py`, `dkp_ext.py` |
| own P4 point search | w² = h₂(ρ, u) instead of h₁, own integral model, own sextuple build | `p4_research.py` |
| own chains, DKMS candidates, builds | group law instead of the recurrence; own candidate generator; own build search written from the note's rules | `chain_ref.py`, `dkms_lib.py`, `dkms_ref.py`, `p4_closure_ref.py`, `builds_ref.py` |

Re-runs of the authors' own code are listed as such (the test suites, the seed-1 divisibility certificate,
`rational_builds` with a larger cap, `dkp_fibre_polynomial` as the object compared against).

Resources: at most two CPU-heavy referee processes at a time, each under 30 CPU-minutes, checkpointed or sliced. Tools:
PARI 2.15.4 (cypari2), sympy 1.14.0, gcc 13.3 + GMP 6, Singular 4.3.2 (already installed by the families step; used
here only to factor the referee's own slice polynomials mod p). Nothing was installed.

## 2. Verifier record (both repository verifiers, re-run by the referee)

The C verifier was rebuilt (`gcc -O2 -std=c99 -o REF/v2/p02_verify verifiers/p02_verify.c -lgmp`). Verifier
SHA-256: `p02_verify.py` 4d0c6c5e…, `p02_verify.c` ce279b79…, as in both notes. The structure certificates were
regenerated with `python3 -m src.p02.structure --certs` and split by size; their SHA-256 match STRUCTURE §8 exactly
(size 3: 8913b3cf…, 5: 1d1c73c9…, 6: 2e53b405…, 7: 0c4fbe31…). The families certificates match FAMILIES §12 (5:
a0bb546f…, 6: cd21759c…, 7: b8ecc1f8…). Commands: `--stream --size k --strict` for k = 3, 5, 6; `--size 7` with and
without `--strict`.

| file | objects | Python verdicts | C verdicts | detail |
|---|---|---|---|---|
| structure size 3 | the 7 C8 triples n = 2..8 | 7 ACCEPT | 7 ACCEPT | no zero square |
| structure size 5 | Q_G ∪ {e_i} (6), Q_D ∪ {e_i} (5) | 11 ACCEPT | 11 ACCEPT | no zero square |
| structure size 6 | the 21 known sextuples | 21 ACCEPT | 21 ACCEPT | no zero square |
| structure size 7 | the 5 known almost-septuples | 5 REJECT | 5 REJECT | nonsquare_list = [[6,7]] for all 5, with and without `--strict`; no zero square |
| families size 5 | 133 period-3 quintuples | 133 ACCEPT | 133 ACCEPT | no zero square |
| families size 6 | 60 P4 sextuples (30 up to sign) | 60 ACCEPT | 60 ACCEPT | no zero square |
| families size 7 | seeds 1, 2 from P4 coordinates; DKP a, b from Markov coordinates | 4 REJECT | 4 REJECT | [[6,7]] for all 4, strict and literal; no zero square |
| referee example (F21) | the degenerate V_a point (17/12, 17/7, −50/21): its 5 distinct values; the 7-tuple | ACCEPT (size 5, strict); REJECT (size 7) | ACCEPT; REJECT | the 7-tuple has all 21 products + 1 square but is rejected for DUPLICATE (13/84 three times) |

Content checks (own code): the size-6 structure file is exactly the 21 sextuples of `known.py` (as sets); the size-7
files are exactly the known almost-septuples, with (x, y) in positions 6, 7; the size-5 structure file is exactly
Q_G ∪ {e_i} and Q_D ∪ {e_i}; the size-3 file is exactly the referee's own C8 triples n = 2..8; the families size-6
file is exactly the 60 census sets; the 133 period-3 certificates are closed period-3 walks around a pair with
pq = −3/4, and none is a regular quintuple. Outputs: `REF/v2/*.out`.

## 3. `P02_STRUCTURE.md` and `structure.py`: claim by claim

| # | claim (section) | referee check | verdict |
|---|---|---|---|
| S1 | Appendix A: for all 28 objects the elements, non-square pairs, every d± and e± that is an element (with its sign), regular triples/quadruples/quintuples, non-regular sub-quadruples with G = □, Jacobian rank, dimV, k | `appendix_check.py` parses the appendix and re-derives every field with own code: all fields agree for all 28 objects. (The appendix lists each regular triple three ways, once per element; this is the same triple.) | CONFIRMED (`VERIFIED_FINITE_RESULT`) |
| S2 | the 28 objects fall into 15 types; DKP a ≇ DKP b | own brute-force isomorphism on the relation hypergraph plus non-square pairs: 13 classes among the 26 sextuples and almost-septuples (8 + 5), plus the 2 quadruple objects | CONFIRMED |
| S3 | negative findings: x, y are never irregular; no almost-septuple contains a regular triple; x, y are never e± of one quadruple; no G-square non-regular sub-quadruple in an almost-septuple; among the 28 such quadruples occur only in the DKMS family and in Gibbs-6 + {e1, e2}, where both e± are elements | `census_check.py`, `census_multi.py`, `appendix_check.py` | CONFIRMED |
| S4 | "two squares are accidental: y·a5+1 (seed 2), x·a4+1 (seed 3)" (§0, §4) | own coverage test (pairs in no relation) | **CORRECTED**: three. Seed 3 also has a2·a4 + 1 = 190969/76729 = (437/277)², a pair inside Q that lies in no R3/R4/R5 and is not e₊e₋ of any sub-quadruple. The x/y tables of §2 are right; the count k = 4 already includes this class |
| S5 | the mechanisms of §4 (type A: seed 2, DKP a, DKP b; type B: seeds 1, 3); every relation in the §2 and §4 tables; the twin-d quintuples; the hubs and their R-edges | own d±/e± lists reproduce every relation quoted; the hub triples and the "u ~ v" statements follow from them (S12) | CONFIRMED |
| S6 | dimV = 1, 2, 3, 2, 2, "rigorous" | exact Jacobian rank of the F_k at the object (sympy, own gradients): 6/6, 5/5, 4/4, 5/5, 5/5 | CONFIRMED (local statement at the object) |
| S7 | k = 0, 1, 4, 0, 0; k = 0 means every rational point of V with all uv+1 ≠ 0 satisfies all 20 squares | own F₂ elimination; the logic checked: each identity says a product of values uv+1 is the square of a rational function on V, so a class in the span is trivial at every such point | CONFIRMED |
| S8 | heuristic counts: (δ_opt, δ_Q) = (1,0), (1,0), (2,1), (2,1), (2,1); cores (3,2) ×3, (2,1) ×2, (2,1), (3,2) ×2, and (3,1), (3,2), (3,2) | own build-order DP (`patterns_ref.cost`), own core search (`mech_check.py`) | CONFIRMED (`EXPERIMENTAL_SIGNAL` as a heuristic, as labelled) |
| S9 | δ_Q ≤ 2 for every pattern with independent relations (≤ 1 for septuple patterns with no relation through both x and y) | proof re-derived: the first four elements contribute ≤ 1 each, the fifth ≤ 0, x and y ≤ −1 each (≤ −2 for y in a septuple pattern) | CONFIRMED (`PROOF_DRAFT`, elementary) |
| S10 | R4/R5 patterns up to 6 relations: 1, 4, 20, 92, 454, 1986, 7579 classes; min k by number of relations 20, 15, 10, 6, 2, 0, 0; 15 δ-optimal fully explained classes (4 seen, **11 unseen**, the listed 11); 54 self-squaring 5-relation classes (DKP a, b seen, **52 unseen**), composition 25/16/6/7 with 6 and 3 Q-internal | own enumeration (`patterns_ref.py 45`) and analysis; the note's list of 11 equals the recomputed unseen optimum | CONFIRMED (`VERIFIED_FINITE_RESULT`) |
| S11 | with R3: 1, 6, 51, 468, 4630, 43247 classes; 33 optimal classes, 18 with R3 (the listed 18); 181 self-squaring classes, 127 with R3, composition as listed; 75 with a regular triple inside an R5, 29 of them inside Q | own enumeration (`patterns_ref.py 345`); the note's list of 18 equals the recomputed set | CONFIRMED |
| S12 | §1.1–§1.2 identities: F₃, F₄, F₅ forms and their S_k symmetry; R = (1/abc, rst/abc) ∈ 2E; {d±} = {x(S ± R)}; {e±} = {x(P_d ± R)}; ψ₃(1/abc) = disc_d G/(abc)²; x(2R) + 1/a = w²/(4abc(ab+1)(ac+1)(bc+1)); the 2-torsion translation and x·x′ + 1 | `sym_ident.py`: 37/37 identities hold. ψ₃ is 2ff″ − f′² and "disc" is the reduced discriminant (C+3A)² − (A²+1)(C²−4B−3); with the full discriminant the ratio is 1/(4A²). Only the vanishing is used | CONFIRMED (`PROOF_DRAFT`) |
| S13 | §1.3: triples from (E, S, R); admissible S on a fixed curve form a genus-2 curve; torsion consequences (R of order 3 ⇒ Z/2×Z/6, order 4 ⇒ Z/2×Z/8, order 2 ⇒ a zero square) | argument re-read and checked (divisor of X − X(R) is (R) + (−R) − 2(O), so the double cover has genus 2; Mazur for the torsion) | CONFIRMED (`PROOF_DRAFT`) |
| S14 | order-4 family: a·w_c = 2r(r²−1)a² + (4r⁴−6r²+1)a + 2r(r²−1)²; discriminant −4r⁴+4r²+1; C8 ≅ Y² = X³+X²+X+1 by the stated map; conductor 128, torsion Z/2, rank 1, generator (0, 1); members n = 2..8 Diophantine, regular, no zero square, R of order 4, S of order 8 | sympy (`sym_ident.py`); PARI (`ellglobalred`, `elltors`, `ellrank` [1,1] with the point (0,1) of infinite order); own chord-tangent arithmetic and own group law (`order4_ref.py`); the 7 triples equal the structure certificates | CONFIRMED. The rank of C8 is unconditional (a point of infinite order plus the 2-descent bound), so the family is infinite |
| S15 | E_T for n = 2..8: torsion Z/2×Z/8; ellrank bounds [0,0], [0,2], [1,1], [1,1], [0,2], [0,4], [1,1]; no generator found for n = 4, 5, 8 | own integral models, `ellrank` effort 1: identical bounds for all seven; 0 points found for n = 4, 5, 8 (`order4_ref.log`, `b2_order4_n678_*.log`) | CONFIRMED. **CORRECTED (wording)**: "rank 1" for n = 4, 5, 8 (the structure report says "three members have rank 1") is conditional. Without a point, PARI's lower bound 1 uses the evenness of the 2-rank of Sha (see the `ellrank` documentation), i.e. the absence of a divisible 2-primary part, as §6.3 itself says |
| S16 | the 4-cycle: 19 of 21 squares; d₁d₃ + 1 = G(T∪{d₀})/(p₀−1)²; the closed form of d₀d₂ + 1; almost-septuple iff G(T∪{d₀}) = □ | logic re-derived (four regular quintuples T ∪ {d_i, d_{i+1}}; T–d pairs from the coset; the two diagonals); the x·x′ + 1 formula checked in `sym_ident.py` | CONFIRMED as `CANDIDATE_CONSTRUCTION` (no instance exists). Note: "a 2-dimensional family" is a surface fibred over the rank-1 curve C8, not a rational 2-parameter family |
| S17 | the §6.3 table (k, and δ assuming independence): type A minimal 10 (2,3); type B minimal 11 (1,2); R-path 7 (2,2); DKMS + extension 8 (2,2), 7 (1,1) with T regular; order-4 cycle 6 (2,2), 3 (1,1) with T regular | own F₂ rank and own DP (`mech_check.py`) | CONFIRMED |
| S18 | ranks on every triple curve of the 5 almost-septuples (§2.1, §3.3): histograms, minimum ranks 3, 3, 4, 3, 3 and where they are attained; rank-4 triples of Q; type-A hubs of rank 4 | own models, `ellrank`: all 150 curves, every bound equal and **witnessed by as many independent points** (`ranks_*.json`); every histogram and minimising set matches | CONFIRMED (`VERIFIED_FINITE_RESULT`; ranks are unconditional since the points are found) |
| S19 | §3.3 for the 11 non-family sextuples and the base quadruples: histograms, minima and minimising triples | own models (`ranks_sext.py`): all 228 curves certified by points; everything matches | CONFIRMED |
| S20 | §3.3 family rows, and "the family sextuples have minimum 1, attained only at T(t)" | not re-run. From the note's own table: in the rows T(4/3) (second point), T(3) (second), T(5/2) (second) and T(4) (second) some triples have lower bound 1 ("≥1" or "[1,5]") | **CORRECTED**: the minimum value 1 is determined, but "attained only at T(t)" is not established in those four rows |
| S21 | "every twin-d hub that contains x or y attains the minimum" (`EXPERIMENTAL_SIGNAL`) | from the certified ranks: {a1,a5,x}, {a2,a5,x} (3), {a2,a3,x} (3), {a1,a5,x} (4), {b1,e3,x} (3), {b1,b4,y} (3) | CONFIRMED as stated |
| S22 | heights (§2.1) | naive heights recomputed exactly; canonical heights spot-checked on the seed-1 and DKP-a hubs (9.94/15.63 and 7.58/9.93, own model) | CONFIRMED (spot check) |
| S23 | §3.2: Gibbs-6 and DKP-5 structure, the regular ladder e1–e2–e3–e4, DKP-5 rigid (dimV 0, k 0) | `census_multi.py` | CONFIRMED |
| S24 | 51 tests pass (1 slow skipped) | re-run by the first referee run (`test_structure.log`: 51 tests, OK, 37.7 s) | CONFIRMED |
| S25 | 44 certificates, both verifiers, hashes (§8) | §2 above | CONFIRMED |

## 4. `P02_FAMILIES.md` and `families.py`: claim by claim

| # | claim (section) | referee check | verdict |
|---|---|---|---|
| F1 | §1 walk coordinates: p·d₊ + 1 = (ρα + pβ)², q·d₊ + 1 = (qα + ρβ)², the recurrence v_{n−1} + v_{n+1} = 2(p+q) + (4ρ²−2)v_n, v₀v₁ + 1 = (ρv₀ + α₀β₀)², the twin-d value (v₀−p−q)² − 4pq − 3, M³ = −I at pq = −3/4 | `sym_ident.py` | CONFIRMED (`PROOF_DRAFT`) |
| F2 | §2 seeds 1 and 2 contain a P4 sextuple (the table: pairs, walks, R5 with hub q, the relations of y) | own census relations (S1, S5) | CONFIRMED |
| F3 | §2 the only free class of a P4 sextuple is γ (k = 1); γ = 1 is forced in seed 1 by R4{v₀,v₁,v₂,y} and in seed 2 by the R5 through y | k = 1 for seed 1 + x and seed 2 + x (own census); identities re-read | CONFIRMED |
| F4 | §3.1 S-level: the octic factors as f(S;p,ρ)·f(S;p,−ρ)·g₄; disc_S f as printed; the conic w² − X² = ρ²(1−2ρ²) and the formula for p(ρ, u); `p4_coeffs` = the printed f | disc: PARI identity; conic and p(ρ, u): re-derived by hand from the printed disc; at 200 random (ρ, u): the three R4 and the R5 vanish (60-digit numerics, relative residual < 10⁻⁶⁰), D₂·den = h₁h₂ and the γ identities hold exactly (`p4_numeric.py`) | CONFIRMED (`PROOF_DRAFT`) |
| F5 | §3.1 θ-level: N5 has degrees (16, 32, 24); it factors as B·B′·A·A′ with B of degrees (4, 9, 6); **B′ = B(ρ → −ρ)**; seed 1 on B, seed 2 on B′ | own N5 (`p4_B_check.gp`): degrees (16, 32, 24); B divides N5 exactly in Q[θ, ρ, p]. At 5 random (ρ, p) N5 splits as 4 × quartic, B divides N5, **B(θ, −ρ, p) does not**, but B(−θ, −ρ, p) does (`p4_factor_spec.py`, `p4_Bprime.py`). Seed 1: on B at (θ, ρ) = (−655/952, 13/6). Seed 2: on B at (1380/791, −41/13) | **CORRECTED**: B′(θ, ρ, p) = B(−θ, −ρ, p) (equivalently B composed with the walk-reversal Möbius map). (θ, ρ) ↦ (−θ, −ρ) does not change the walk, so B and B′ carry the same configurations. "Seed 2 on B′" holds only with ρ > 0. The census is unaffected (it runs over both signs of ρ) |
| F6 | §3.1 the A-type components carry non-degenerate P4 configurations and are not searched | numerically at 4 random (ρ, p): the roots of the two A-type quartics give P4 configurations (relations vanish to 10⁻¹⁶) with distinct nonzero values | CONFIRMED. **CORRECTED (scope)**: the §0 wording "the P4 sextuples form an explicit surface … 30 P4 sextuples" should read "B-type P4 sextuples"; §3.1 and §13 already say so |
| F7 | §3.2 theorem: away from the degenerate loci, B-type P4 sextuples ⟺ rational (ρ, u) with h₁ = □ and h₂ = □; the seeds at (13/6, −676/27) and (−41/13, −52111/2197) | identities of F4; the argument re-read (D₂ = h₁h₂·□; pv₀ + 1 = (a+c+pz/2)²/(2(a+c)) and 2(a+c) = h₂/□); the degenerate loci u = −ρ and u = ρ − 2ρ³ give p = 0 identically, so no non-degenerate point is lost there; seeds rebuilt exactly (families certs_7 are the known sets) | CONFIRMED (`PROOF_DRAFT`) |
| F8 | §3.3 X₁ is a K3 surface: non-minimal at ρ = 1 with valuations (4, 6, 12); after the twist degrees 8, 12, 20; χ = 2; fibres I₄ (0), IV (−1), IV (−1/2), 2 I₂, 4 I₁, I₄ (∞); MW rank ≤ 6 | own I, J, Δ (`k3_check.gp`): I = (ρ−1)⁴…, J = (ρ−1)⁶…, Δ = (ρ−1)¹²ρ⁴(ρ+1)⁴(2ρ+1)⁴(2ρ²−1)²(12ρ⁴−8ρ³−4ρ+3), degrees 12, 18, 32; hence the stated fibre types and Euler number 24 | CONFIRMED |
| F9 | §3.3 seed fibres have ranks 4 (ρ = 13/6) and 5 (ρ = −41/13); disc_u h₁ as printed; Y_ρ has genus 5; at ρ = ±1/2 the fibres are the period-3 degenerations, and 4w² = u(4u³+6u+1) has rank 1 | own `ellrank`: [4,4] with 4 points, [5,5] with 5 points; poldisc_u h₁ equals the printed product exactly; h₁, h₂ squarefree and coprime at 3 random ρ (so the (Z/2)²-cover has 8 simple branch points, genus 5); h₁(−1/2, u) = (2u−1)⁴, h₂(−1/2, u) = u(4u³+6u+1), rank [1,1] with a point | CONFIRMED |
| F10 | §3.4 census: every ρ of height ≤ 60 (4,402 fibres), u-height ≤ 10⁵ on w² = h₁: 60 hits = 30 up to sign, ρ-heights 9–55, seeds among them, each with its negative; no two share an element | `p4_check.py`: 4,402 fibres recorded; all 60 records satisfy own P4 checks (ρ² = pq+1, p = p(ρ,u), three R4, R5 with hub q, h₁, h₂ squares, recurrence); 60 distinct sets, all negatives present, no shared element. **Independent re-search** on w² = h₂ with own model and own build (`p4_research.py`): the 58 fibres carrying hits plus 60 random fibres give exactly the 60 census sextuples; every third fibre of the box (1,467 fibres, 25 of them with hits) gives exactly the 26 census sextuples on those fibres, nothing missed and nothing new (`b7_p4_research_*.log`, 1061 s) | CONFIRMED (`VERIFIED_FINITE_RESULT` for the box) |
| F11 | §4 seed 1: C₁ has genus ≥ 16; g irreducible of bidegree (24, 10); 49 simple branch points of the projection to ρ (g ≥ 16), 70 of the projection to p (g ≥ 12); g divides Res_θ(B, Rm) (certificate with 5,106 values); C₁ maps onto {g = 0} | independent: irreducibility over Q from an irreducible specialisation (ρ = 3) with trivial content; absolute irreducibility from the smooth rational point (13/6, 95/112); Riemann–Hurwitz from PARI's poldisc: 49 simple branch points ⇒ g ≥ 16, and 70 ⇒ g ≥ 12 (`seed1_genus.log`). A power-series germ of the relation curve at seed 1, computed from the six relations in the seven original coordinates (no walk or θ coordinates, no Singular), satisfies g(ρ(t), p(t)) = O(t⁸¹⁹²) modulo 10⁹+7 and modulo 998244353, while the controls g(−ρ, p), g(ρ, −p), g(−ρ, −p) have valuation 0 (checked modulo the first prime; the second run was stopped after the main check) (`germ8192_*.log`). Re-run of the authors' exact certificate: 5,106 values, 0 failures, B divides N5, Rm divides the resultant (`b2_seed1_cert_rerun.log`, 292 s) | CONFIRMED (`PROOF_DRAFT`). **CORRECTED (terminology)**: the printed "disc_p g" is Res_p(g, ∂_p g) = ±lc_p(g)·disc_p(g). The true discriminant has (ρ−1)⁴², ρ¹², (2ρ+1)²³ and no factor ρ²+2ρ−1; only lc-factors change, so the count 49 is unaffected |
| F12 | §4 "no one-parameter family of seed-1 type exists" (§0 item 2, §11, the report) | see F11 | **CORRECTED (scope)**: proved for the component through seed 1 (and its negation image). Not covered: the two (32, 14) components (genus ≥ 20 only mod p and only if absolutely irreducible), the small factors of Res, the A-type P4 components. Correct wording: "no one-parameter family through seed 1" |
| F13 | §4.4 the rational points of {g = 0} with ρ-height ≤ 1000 are the 10 listed; all but seed 1 are degenerate | own `nfroots` search: ρ-height ≤ 300 gives the same 10 points; **p-height ≤ 1000** (the other projection) gives the same 10 (`seed1_points_*.log`). For each of the 10 points all common rational roots θ of B and Rm were rebuilt with own walk code: 6 points have p = 0, and (−3/2, −5/4), (1/2, 3/4), (3/4, 7/4) give only configurations with zero or repeated values (`p4_factor_spec.py`) | CONFIRMED (`VERIFIED_FINITE_RESULT` for the boxes) |
| F14 | §5 seed 2: y = e±(v₀, p, q, v₂) automatically compatible; almost-septuple iff h₃ = □, septuple iff also h₄ = □; Y′ has ρ-fibres of genus ≥ 9, so no family along the fibration | logic re-read; genus: an irreducible double cover of a genus-5 curve has genus ≥ 9, and irreducibility holds because h₃ is not a square at most census points | CONFIRMED (`PROOF_DRAFT`) |
| F15 | §5 closure of the 60 census sextuples: only the seed-1 and seed-2 seventh elements (and negatives), no septuple | own candidate generator (every pair, triple and quadruple extension; `p4_closure_ref.py`): exactly 4 candidates miss ≤ 1 square, namely ±38269/6480 (missing ±196/45) and ±43953/39605 (missing ±13/105); none misses 0 | CONFIRMED |
| F16 | §6 odd sections of X₁ (coefficients of height ≤ 3): −ρ, −ρ³, −2ρ³+ρ, −4ρ³+3ρ, (1−2ρ²)/ρ, −4ρ³+4ρ−1/ρ, all degenerate | own enumeration of the three shapes (`odd_sections_ref.py`, 15 coefficient values each): exactly the first five; −4ρ³+4ρ−1/ρ needs the coefficient −4 in the first or third shape, so it lies outside the stated box. All six make h₁ and h₂ squares, and all six give degenerate configurations (checked at 1 or 3 values of ρ) | CONFIRMED (`EXPERIMENTAL_SIGNAL`); the box statement is slightly off |
| F17 | §7 apex-root identities a²F₃ = (Y²−(X+a)²)(Y²−(X−a)²), a²F₄ = M₊M₋, a⁶F₅ = P₊P₋ | `sym_ident.py` | CONFIRMED (`PROOF_DRAFT`) |
| F18 | §8.1 twin-d parametrisation: u+v = 2mn, uv = m²+n²−1−a², s² = (m²−1)(n²−1)+a² = a²(ef+1), t² = a²(bc+1) = ((m−n)²−a²)((m+n)²−a²)+a² | `sym_ident.py` (5 identities); the elimination (u−v)(u+v−2mn) = 0 re-derived by hand | CONFIRMED (`PROOF_DRAFT`) |
| F19 | §8.2 DKP a at (481/336, 247/32, 126635/32256), DKP b at (247/176, 143/72, −143491/63360) | own rebuild from (m, n, λ) (`dkp_rebuild.py`): every element and every relation reproduced | CONFIRMED |
| F20 | §8.2 fibre polynomials: V_a degree 160 = 8 × 20; V_b degree 212 = λ¹²·(quadratic)⁸·4×22·4×24; at the known points a degree-20 (V_a) or degree-24 (V_b) factor splits off the known λ, and its partner splits off K/λ (the negative) | over Q (`dkp_factor_check.py`): the patterns at 2 (V_a) and 3 (V_b) random points, and at the known points (linear factors λ₀ and K/λ₀). **Own fibre polynomials** (explicit roots and norms, `dkp_ref.gp`) reduced mod 1000003 at the known point and 6 (V_a) or 5 (V_b) random points (`dkp_ref_modp.py`): the radicals agree exactly for V_a (degree 160); for V_b the referee's polynomial has degree 184 = 4×22 + 4×24 and equals the authors' radical minus exactly the spurious λ and quadratic λ² − K; the known λ is a root of the common part. (The same comparison over Q, `dkp_ref_test.py`, was stopped after 15 minutes at the known point; the mod-p comparison replaces it.) | CONFIRMED (the "generic" factor degrees remain `EXPERIMENTAL_SIGNAL`, as labelled) |
| F21 | §8.3 searches, H ≤ 19, 56,406 pairs per surface: no point with nonzero distinct values | a third pass (the first referee run, `dkp_a_full.log`, `dkp_b_s{1,2,3}.log`): all 56,406 pairs for each surface, the authors' fibre polynomial, every nonzero rational root rebuilt and checked with own code: 0 identically-zero fibre polynomials, 830 (V_a) and 2,244 (V_b) rational roots, **0 hits**. Diagnostics on random 6,000-pair samples (`dkp_diag.py`): the rational roots come from degenerate bases (a zero or repeated value, or a = 0), and a few are genuine degenerate points of the relation surface, e.g. (m, n, λ) = (17/12, 17/7, −50/21) on V_a gives a 7-tuple with 13/84 three times. V_a sample: 86 degenerate bases, 1 with a = 0, 2 degenerate points of the surface. V_b sample: 56 degenerate bases, 82 with a = 0 (λ² = K, the spurious quadratic), 100 rational twin-d bases on which no sign choice satisfies the DKP-b relation (resultant-spurious roots) | CONFIRMED (`VERIFIED_FINITE_RESULT` for the box). **CORRECTED (wording)**: "there are no rational points at all" should read "no rational points with nonzero, pairwise distinct values" |
| F22 | the search is complete for its box | `dkpa_configurations`/`dkpb_configurations` catch `ValueError` from `quad_ext` and silently skip configurations with abce = 1 or abcf = 1 (where one regular extension is at infinity and the other is finite). In the box no Diophantine base hit this: the referee's rebuild divides by abce − 1 and abcf − 1 without a guard and completed on all 56,406 pairs of each surface | CONFIRMED for the box, with this caveat stated |
| F23 | §8.4 septuple condition: f·y + 1 = □ on V_a, e·x + 1 = □ on V_b; the ZERO_SQUARE curve xy = −1 is covered by the searches | algebra re-derived ((n²−1)(η²−1) + a² = a²(fy + 1)); a point with xy = −1 would have been reported by the referee's rebuild as a 7-set with no failing pair under the literal convention; none | CONFIRMED |
| F24 | §8.5 slice genus bounds mod 1000003 (V_a: m-slice 28, 29; n-slice 29, 30; ρ-slice 38, 38; V_b: m-slice 32, 36; n-slice 41, 43) | `dkp_slice_ref2.py`: the authors' slice polynomial mod 1000003 is factored by Singular (the one shared tool); the factor through the known point has bidegrees (20, 22), (20, 22), (24, 26), (24, 28) as stated; for each of the four slices it divides the **referee's own** fibre polynomial (explicit roots and norms) at 4 random values of the free coordinate, so the curve lies on the referee's surface model; own Riemann–Hurwitz from `poldisc`: 28, 29; 29, 30; 32, 36; 41, 43, identical to the note. Modulo a third prime, 1000037, everything repeats exactly (same bidegrees, same bounds, 4 of 4 fibres on the referee's surface). The bivariate own slice polynomial itself was too slow (stopped after 5 minutes) | CONFIRMED as `EXPERIMENTAL_SIGNAL` (the ρ-slice bound 38 was not recomputed) |
| F25 | §9.1 single-hub lemma: w·x(P) + 1 = □ for infinitely many coset points P forces w ∈ T | proof re-read: div(wx + 1) = (P₀) + (−P₀) − 2(O); if P₀ is not 2-torsion the double cover has genus 2 (Faltings); the 2-torsion x-values are −1/a, −1/b, −1/c | CONFIRMED (`PROOF_DRAFT`) |
| F26 | §9.1 consequence: with one hub and one moving point, the largest automatic configurations are DKMS and the 4-cycle, so a family needs two hubs | depends on classifying the translates D with x(P)x(P+D) + 1 of even divisor; the note says this was not done and labels it `EXPERIMENTAL_SIGNAL` | **CORRECTED (scope)**: the families report states it as fact ("the most you get for free is …"). Only the fixed-partner half is proved |
| F27 | §9.2 R-chains: 18 of 21 squares for every triple; numerator of G(c₂) irreducible of degrees (10, 6, 6) in (A, C, ρ); no chain square among 153,020 triples (height 7; 22,345 at height 5) | own chains by the **group law** (not the recurrence), `chain_ref.py`: 40 random triples, no square outside {c₁c₃, c₂c₄, c₁c₄} fails; own PARI construction of G(c₂): degrees (10, 6, 6), one factor of multiplicity 1; own search: **153,020** triples at height 7 and 22,345 at height 5, 0 hits | CONFIRMED |
| F28 | §9.3 period-3 walks: W₃(p, m) is a Diophantine quintuple for all p, m; not regular; sextuple condition with one odd factor of bidegree (20, 16), genus-7 fibres | own walk and own derivation (`period3_ref.py`): conic, closure v₃ = v₀, {p,q,v₀,v₁} regular, one odd-multiplicity factor of bidegree (20, 16), odd part squarefree of degree 16 in m at p = 2, 3/2, −7/4 (genus 7); 133/133 certificates are closed period-3 walks, none regular; both verifiers accept | CONFIRMED |
| F29 | §9.4 DKMS + one regular extension: per sextuple 15 candidates with 4 of 6 squares, none with 5 of 6 (150 sextuples; counts 2,250 / 5,856 / 4,044) | own candidates and group law on the 60 sextuples with \|k\| ≤ 2 (`dkms_ref.py`): every sextuple has exactly {2 missing: 15, 3: 39, 4: 27}, none with ≤ 1 missing. (The authors' totals imply 6 candidates with 3 instead of 4 missing among the 90 sextuples with 3 ≤ \|k\| ≤ 5, not re-run) | CONFIRMED on 60 of the 150 |
| F30 | §10: of the 181 self-squaring classes 64 have a common apex (9 two); 20 have a rational build with one equation; none has a build with two free vertices | own analysis of own enumeration; `builds_ref.py` (own build search written from the note's rules) | CONFIRMED |
| F31 | §10 and §0 item 8: "the other 161 classes, DKP a and DKP b among them, need a double cover or an elliptic step"; "DKP a and b have no rational build" | the authors' `rational_builds(pattern, max_free=4)` and the referee's own `builds_ref.py`: minimum free vertices 3 for 20 classes, **4 for 146 classes (DKP a and DKP b among them)**, none for 15 classes (indices 42, 109, 115, 116, 118, 120, 123, 125, 126, 168, 171, 174, 178, 179, 180 of `self_squaring_classes.json`) | **REFUTED** as stated; see §5.1 |
| F32 | §12 verification record; 31 tests pass | §2 above; the first referee run re-ran the suite (`test_families.log`: 31 tests OK, 173 s) | CONFIRMED |

## 5. The corrections in detail

### 5.1 DKP a and DKP b have rational builds with two equations (F31, REFUTED)

`families.rational_builds` has `max_free = 3` by default, so "no rational build" in `self_squaring_classes.json`
(`rational_build_free = None`) means only "none with at most one equation". With `max_free = 4` the authors' own
function returns a build for 146 of those 161 classes, DKP a and DKP b included. The referee's build search, written
from the rules of FAMILIES §10 and run on the referee's own enumeration, gives the same distribution: 20 classes with
3 free vertices, 146 with 4, and 15 with none up to 4. For DKP a (vertices b1, b2, b3, b4, e3, x, y):

* free: b1; b2; b3 with b1b3 + 1 = □ and b2b3 + 1 = □; e3 with b1e3 + 1 = □ and b3e3 + 1 = □ (each a conic through 0,
  so a rational 4-fold of parameters);
* x = d(b1, b3, e3), rational;
* equation 1: R4{b1, b2, e3, x}. On it, the square-class identities make b1b2, b2x, b2e3 squares, and their roots are
  rational functions (for example √((b1b2+1)(e3x+1)) = ±(b1+b2−e3−x)/2);
* b4 = e(b1, b2, b3, x) and y = e(b1, b2, b3, e3), rational on that hypersurface;
* equation 2: R4{b2, b4, e3, y}.

DKP b has a build of the same shape (free b1, b2, b3, b4; y = d(b1, b3, b4); e2 = the other d of {b1, b4, y};
equation R5{b2, b3, b4, e2, y}; x = d(b2, b4, e2); equation R5{b1, b2, b3, e2, x}). So each DKP surface is cut
out by two equations in a rational 4-fold, with no square root to adjoin: the roots used after equation 1 are
rational functions on the 4-fold that agree with true square roots on the first hypersurface. The twin-d model of
§8.1 (a rational 3-fold, one square root, one equation) is correct; it is simply not the only description, and the
claim that every description needs a square root is false. The correct statement of §10 is: "no class has a
rational build with at most one equation apart from the 20; 146 classes, DKP a and DKP b among them, have one with
two equations; 15 have none with at most two".

### 5.2 Scope of the seed-1 result (F12)

What is proved (with the certificate, `PROOF_DRAFT`): the irreducible plane curve g = 0 has geometric genus ≥ 16,
and the component of the seed-1 relation curve through seed 1 maps onto it. The referee confirmed the second point by
a route that does not use the P4 coordinates, B, Rm, the resultant or Singular: the relation germ at seed 1 lies on
g = 0 to order 8192 modulo two primes. Hence that component has genus ≥ 16 and finitely many rational points. The
seed-1 relation variety has other components, and they are not covered. The families report's "for seed 1 no such
family exists" and FAMILIES §0 item 2 "No one-parameter family of seed-1 type exists" should say "through seed 1".

### 5.3 A third accidental square (S4)

In seed 3, Q = {a1, …, a5} contains the pair a2·a4 + 1 = (437/277)². No relation of seed 3 contains both a2 and a4.
The pair is not e₊e₋ of a sub-quadruple, and it is not in the F₂ span of the identities. So seed 3 needs two
coincidences beyond its relations, x·a4 and a2·a4, not one. This does not change k = 4, dimV = 3 or any table, only
the sentence in §0 (and the "Negative findings" of the structure report).

### 5.4 The second B-type factor (F5)

B(θ, −ρ, p) does not divide the P4 relation N5; B(−θ, −ρ, p) does, at every sampled (ρ, p). The substitution
(θ, ρ) ↦ (−θ, −ρ) replaces (α₀, β₀) by (−α₀, β₀) and M by M(−ρ) = −M⁻¹; then Mⁿ(α₀, β₀) becomes (±α_n, ∓β_n), so
every v_n = (α_n² − 1)/p is unchanged, and B and B′ parametrise the same P4 configurations. Seed 2 is on B with
ρ = −41/13; "seed 2 lies on B′" is the same statement under the convention ρ = +41/13. Nothing downstream changes:
the (ρ, u) census covers both signs of ρ, and the seed-1 curve uses B only.

### 5.5 Wording of the DKP search result (F21)

The fibre polynomials have rational roots throughout the box: 830 on V_a and 2,244 on V_b. Almost all come from
degenerate twin-d bases, and some are genuine points of the relation surfaces with repeated values (example in F21).
The claim the searches support is "no rational point with nonzero, pairwise distinct values", which is what FAMILIES
§8.3 says ("points found: none", hits = 7-sets with nonzero distinct values). The families report's "there are no
rational points at all" is too strong.

### 5.6 Minor

* F11: rename "disc_p g" to Res_p(g, ∂_p g), or divide by lc_p g.
* S15: "rank 1" for C8 members n = 4, 5, 8 is conditional (PARI's lower bound without a point).
* S20: "attained only at T(t)" is not established for four family rows of §3.3.
* F16: −4ρ³ + 4ρ − 1/ρ is outside the stated coefficient box (the list itself is right, and all six sections are
  degenerate).
* F26: the single-hub consequence depends on an unfinished classification of automatic translates.
* S16: the 4-cycle "2-dimensional family" is a surface over the rank-1 elliptic curve C8, not a rational family.

## 6. Error hunt (the checks the task asked for)

* **Genus from a non-squarefree or non-minimal model.** None found. The seed-1 bound uses simple roots of a
  discriminant of an absolutely irreducible plane curve, not a hyperelliptic model. The period-3 fibres were checked
  squarefree in m (degree 16, genus 7). The P4 fibres Y_ρ need h₁, h₂ squarefree and coprime: checked at random ρ. The
  K3 computation removes the non-minimal fibre at ρ = 1 correctly. Not re-checked: the "squarefree part of degree 22,
  58, 114" of the sections nP∞ (FAMILIES §6) and the chain odd parts on regular triples (§9.2).
* **Missed degenerate points.** (i) The DKP builders skip configurations with abce = 1 or abcf = 1 (F22); in the box no
  such Diophantine base occurred. (ii) The P4 parametrisation loses only the loci u = −ρ and u = ρ − 2ρ³ (both give
  p = 0 identically) and u = 0, ρ ∈ {0, ±1, ±1/2}, all degenerate. (iii) `chain_search` skips triples whose chain hits
  A·c_k = 1; the referee's group-law version (which returns None there) found the same 153,020 tested triples.
* **Specialisations that hit poles.** The seed-1 certificate skips x with lc_p g(x) = 0, which is what the
  pseudo-remainder argument needs. A drop of θ-degree of B or Rm at ρ = x can only multiply the specialised resultant
  by a power of the other leading coefficient, so "g(x,·) | Res(B(x), Rm(x))" still implies "g(x,·) | Res(x,·)". The
  ρ-degree bound 272 + 199·24 = 5048 < 5106 was re-derived. The certificate is sound.
* **Families that only pass through known objects.** The seed-1 curve (genus ≥ 16) has only seed 1 up to ρ-height
  1000. The DKP surfaces have no non-degenerate point in the box other than the known ones, whose Markov heights (481,
  247) lie far outside it. These are the notes' own conclusions, and the referee's searches agree. The referee also
  extended the V_a search to Markov height 22 (the 32,100 pairs of height 20–22, `dkp_ext.py`, 576 s): 0 zero
  polynomials, 250 rational roots, no point with nonzero distinct values; and the V_b search likewise (32,100 pairs in
  two slices, 808 s and 774 s): 0 zero polynomials, 540 rational roots, no such point. Both are
  `VERIFIED_FINITE_RESULT` for the new box (Markov height ≤ 22), with the same caveat as F22.
* **Overclaimed novelty.** The notes claim no novelty for any object. Two items should be flagged before any external
  use. (1) The infinitude of Diophantine triples whose induced curve has torsion Z/2×Z/8 is, from memory (MEMORY,
  unverified), in Dujella's work on the torsion of curves induced by Diophantine triples (JTNB 2001 and later papers);
  the C8 description of the regular ones may be a reformulation. (2) The Markov-type cubic for regular quadruples
  through a fixed element, the walk/Chebyshev description and the period-3 quintuple family are presumably classical,
  as the notes already say. A web-enabled check is needed.

## 7. What remains unverified

* **Component bookkeeping of the seed-1 elimination.** The referee did not recompute Res_θ(B, Rm) or its factorisation
  mod p (Singular, in the families run). The point it serves ("C₁ maps onto g = 0") was confirmed by the germ route
  (§5.2), which is strong evidence but modular: g(ρ(t), p(t)) vanishes mod two primes to order 8192, not over Q. The
  authors' own argument ("only one factor of Res vanishes at seed 1", mod 1000003) was not repeated either.
* **The (32, 14) components** of the same elimination (genus ≥ 20 if absolutely irreducible, mod p), and all
  seed-1-type components over the A-type P4 components.
* **B-type census completeness beyond the tested fibres.** The independent re-search covered the 58 fibres with hits,
  60 random fibres and every third fibre of the box (1,530 distinct fibres in all, about a third of the 4,402); the
  other fibres rest on the authors' run. The census's own bound (u-height ≤ 10⁵ on the fibre X₁,ρ, which has
  infinitely many points when its rank is positive) is inherent: it is complete for the box, not for the fibres.
* **The A-type P4 configurations** (never searched, as the notes say).
* **DKP**: the "generic" fibre factor degrees (checked at 2–3 random points and 4–6 more mod p); the ρ-slice bound 38
  of V_a (walk coordinates; not recomputed); the absolute irreducibility of the mod-p slice factors (needed for the
  genus bounds; the notes label these `EXPERIMENTAL_SIGNAL`).
* **FAMILIES §6** (lines and conics through census points; sections nP∞ and their squarefree degrees 22, 58, 114), the
  chain odd parts of bidegree (16, 32), (28, 56)·(4, 8), (28, 56) on regular triples, and the class-175 fibre degree
  168 (§9.2, §10).
* **DKMS + regular extension** for the 90 sextuples with 3 ≤ |k| ≤ 5 (F29).
* **STRUCTURE §3.3 family rows** (ranks on the 200 triple curves of the 10 DKMS sextuples), and the canonical heights
  apart from the two hubs spot-checked.
* **The completeness assumptions of §1.3** beyond what is argued (Kubert's families are quoted from memory).
* **Literature and novelty** (§6): no source was read; the VM cannot reach the primary pages.

## 8. Reproduction

All in `REF/` (Python 3.11, PARI 2.15.4 via cypari2, sympy 1.14, Singular 4.3.2 only where stated). Logs from the
first referee run keep their names; this run's logs are `b1_*`–`b9_*`.

| check | command | log |
|---|---|---|
| verifiers | see §2 | `v2/*.out` |
| Appendix A, all 28 objects | `python3 appendix_check.py` | (stdout, quoted in S1) |
| census of the 5 + 2 objects | `python3 census_check.py`, `python3 census_multi.py` | `census_check.log`, `census_multi.log` |
| types | `python3 types_check.py` | `types_check.log` |
| pattern enumerations | `python3 patterns_ref.py pat45.json 45 6`, `… pat345.json 345 5`; `python3 patterns_analyze.py`; `python3 patterns_compare.py` | `pat45.log`, `pat345.log`, `b2_patterns_analyze.log`, `b2_patterns_compare.log` |
| mechanisms, δ of the objects | `python3 mech_check.py` | (stdout, quoted in S8, S17) |
| sympy identities | `python3 sym_ident.py` | `sym_ident.log` |
| ranks | `python3 ranks_ref.py NAME ranks_NAME.json`, `python3 ranks_sext.py` | `ranks_ref.log`, `ranks_*.json`, `b2_ranks_sext.log` |
| order-4 family | `python3 order4_ref.py 2 3 4 5`, `python3 order4_n678.py N` | `order4_ref.log`, `b2_order4_n678_*.log` |
| P4 surface | `p4_B_check.gp`, `python3 p4_factor_spec.py`, `python3 p4_Bprime.py`, `python3 p4_Atype.py`, `python3 p4_numeric.py`, `python3 p4_check.py` | `p4_B_check.log`, `b1_p4_*.log` |
| K3 | `python3 k3_ranks.py` | `b1_k3_ranks.log` |
| P4 re-search | `python3 p4_research.py 60 100000 p4_research_rhos.txt` (and `p4_research_third.txt`) | `b3_p4_research_60_100000.log`, `b7_p4_research_*.log` |
| P4 closure | `python3 p4_closure_ref.py` | `b1_p4_closure_ref.log` |
| odd sections | `python3 odd_sections_ref.py` | `b4_odd_sections_ref.log` |
| seed-1 genus | `python3 seed1_genus.py` | `seed1_genus.log` |
| seed-1 germ | `python3 germ2_run.py 8192 1000000007`, `… 998244353` | `germ8192_a.log`, `germ8192_b.log` |
| seed-1 points | `python3 seed1_points_ref.py 300 100`, `python3 seed1_points_ref.py 0 1000` (ρ-box, p-box) | `seed1_points_ref.log`, `seed1_points_pbox.log` |
| seed-1 certificate (authors' code) | `python3 seed1_cert_rerun.py` | `b2_seed1_cert_rerun.log` |
| DKP rebuild, searches, diagnostics | `python3 dkp_rebuild.py`; `python3 dkp_sample.py "DKP a" 0 1`; `python3 dkp_slice.py "DKP b" -k 1` (k = 1, 2, 3); `python3 dkp_diag.py a 6000 1` | `dkp_a_full.log`, `dkp_b_s{1,2,3}.log`, `b6_dkp_diag_*.log` |
| DKP fibre polynomials | `python3 dkp_factor_check.py`; `python3 dkp_ref_modp.py a 6 5 1000003`, `… b 6 6 1000003` | `b1_dkp_factor_check.log`, `b5_dkp_ref_modp_*.log` |
| DKP slices | `python3 dkp_slice_ref2.py KIND FIXED 1000003` (and 1000037) | `b8_slice_*.log`, `b9_slice_*.log` |
| DKP box extension | `python3 dkp_ext.py KIND 20 22 I K` | `b7_dkp_ext_*.log` |
| chains | `python3 chain_ref.py 5`, `… 7` | `b1_chain_ref_5.log`, `b4_chain_ref_7.log` |
| period 3 | `python3 period3_ref.py` | `b1_period3_ref.log` |
| DKMS candidates | `python3 dkms_ref.py` | `b1_dkms_ref.log` |
| builds | `python3 builds_cap4.py` (authors' function, cap 4); `python3 builds_ref.py 4` (own) | `builds_cap4.log`, `b2_builds_ref_4.log` |
| test suites (first referee run) | `python3 tests/p02/test_structure.py -v`, `python3 tests/p02/test_families.py -v` | `test_structure.log`, `test_families.log` |
