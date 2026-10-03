# PS-L075: red team of `manuscript/F01_proof.md` (hostile referee), 2026-10-03

Run claude/jolly-faraday-8pbn9a, role: red team (hostile referee). I am independent of the agents that wrote
`manuscript/F01_proof.md`, `verification/exact_algebraic/` and F04, but I am the **same model family**, so my agreement
is correlated evidence, not independent human confirmation. I started from the assumption that the claim is false.

All my code is in `red_team/replication_F01proof/`. It imports **no project code**. It reads only two kinds of data:
the authors' `cases.csv` (sha256 checked) and, for one consistency test, the degree-88 polynomial stored in
`verification/exact_algebraic/results_A.json`. `sh red_team/replication_F01proof/run_all.sh` re-runs everything in
about 30 s on one core. Hashes are in `red_team/replication_F01proof/MANIFEST.sha256`.

## Verdict summary

| item | verdict | one line |
|---|---|---|
| 1 Statement fidelity | **SURVIVES**, with one minor GAP (1c) | The conjecture, definitions, case numbering, open status and radii all match the primary sources. S1 and S2 define density over squares, which the manuscript covers only by an unproved one-line remark. |
| 2 Lemmas of the upper bound (Thm B) | **SURVIVES** | No hidden periodicity, boundary or completeness assumption found. My unpruned enumeration reproduces Lemma 4 exactly. A different derivation (exact incidence cone, extreme rays) gives B₇₈ and B₁₂₃ to 1e-26. |
| 3 Exact certificates | **SURVIVES** (comparison proved independently); the minimal polynomials are only **consistency-checked** | Strict α > β is certified by my own arb enclosures (margins 1.3799e-3 and 1.9030e-3, ball radii < 1e-10). The claimed minimal polynomials are irreducible, vanish at my balls and isolate my values. I did not re-derive them exactly, and the theorem does not need them. |
| 4 Competitor packings | **SURVIVES** | Rebuilt from the written description alone, they match the manuscript's 30-digit tables to 4.4e-30. An exact rational certificate (dilation 1+1e-9) proves densities ≥ 0.911587830013 and ≥ 0.911357843258. 15 contacts per cell. The all-three-sizes variant holds at N = 9 and N = 8, and fails at N = 8 and N = 7, so the stated N are needed. |

No FLAW was found. The main theorem of §7 survives this attack. The gaps below are presentational or are
dependencies on the literature. None of them threatens the result.

## 1. Statement fidelity

**(1a) Conjecture text. SURVIVES.** I fetched and read the primary sources myself (pdftotext, 2026-10-03):
* SoCG 2023 (LIPIcs 258, 32), §1: *"▶ Conjecture 3 (Connelly, 2018). If a finite set of discs allows a triangulated
  saturated packing, then the density of packings by these discs is maximized on a triangulated packing."* The
  manuscript quotes this verbatim and numbers it correctly.
* arXiv:2211.02905v1 states the same text as **Conjecture 2**. Only the numbering differs.

**Definitions.**
* SoCG Definition 2 and arXiv Definition 1 read: "A packing is called triangulated if the graph formed by connecting
  the centers of every pair of tangent discs is a triangulation."
* "Saturated if no more discs from this set can be added to the packing without intersecting already placed discs."
* "A packing of the plane by S is a collection of translated copies of discs from S with disjoint interiors." This does
  not require all sizes to be used.

So the manuscript's §2 reading matches, including "a size need not be used". Two further points support this reading:
* The sources count binary triangulated packings as triangulated packings for a ternary case (Thm 1(b): "the density
  is maximized by triangulated binary packings").
* Their own counterexamples in Thm 1(c) are non-triangulated **binary** packings.

A two-size competitor is therefore the sources' own standard, and the all-three-sizes variant (§6) is an extra.

**(1b) Case identity and radii. SURVIVES.**
* FHS21 (arXiv:1808.10677v2, Annexe A, read by me) lists "78 11rsr / 1rr1ss" and "123 1rrrr / 11rsrs" (s-corona /
  r-corona). These equal the csv rows.
* S2 says the cases "are indexed by positive integers from 1 to 164, like in [FHS21]".
* I re-derived (r, s) from the FHS21 coronas alone (`rt3_radii_coronas.py`). I solved the two closure equations from a
  19×19 grid of starting points. Exactly one solution has 0 < s < r < 1:
  * case 78: r = 0.729593514636950553217241383613, s = 0.545069126933275898337205767896;
  * case 123: r = 0.733046227080816815831392774803, s = 0.545480109184478883245065032177.
* Each matches exactly one real root of the csv minimal polynomials, both of which are irreducible. The csv minimal
  polynomial of r has 3 real roots in (0,1), so the root has to be selected, and I selected it by closure, not by the
  csv decimals.
* The coronas close at the exact roots to within 1e-89 (arb, 400 bits).
* The identity r = (9s³ − 93s² + 235s − 99)/4 (case 78) holds exactly: m_r(P(s)) ≡ 0 mod m_s in sympy.
* Caveat: FHS21 was read in the French arXiv v2 (2018), not the DCG version. S2 uses FHS21 numbering, and S2 and the
  thesis list 78 and 123 consistently, so a renumbering is very unlikely.

**Open status.** In the thesis (read by me):
* §5.1.1 lists 78 among the 18 "2 coronas" cases.
* §5.1.2 lists 123 among the 50 "empty polyhedra" cases.
* Neither is among the 45 counterexamples of Theorem 3.2, whose list I read.

The 2026 survey (S4) was not re-read by me, so the claim "nor in the 2026 survey" is UNCHECKED here. It was checked
earlier, per `literature/SOURCES.md`.

**(1c) Density notion. GAP, minor and fixable.**
* S1 and S2 define δ(P) = limsup_n area([−n,n]² ∩ P)/area([−n,n]²), which uses **squares** about the origin.
* The thesis uses discs B_n about the origin.
* The manuscript (§2) bounds δ⁺ = limsup_R sup_c (discs) and asserts that "every usual notion of density … is at
  most δ⁺". For disc-based notions this is trivial. For the square definition of the very source it quotes, it needs
  an argument, and none is given.

The fix is one line, and I checked it. For any bounded measurable Q and any R,
|Q ∩ ∪P| = (πR²)⁻¹ ∫ |B(c,R) ∩ Q ∩ ∪P| dc ≤ (πR²)⁻¹ ∫_{Q+B_R} |B(c,R) ∩ ∪P| dc ≤ |Q+B_R|·sup_c δ_R(P,c).
With Q = [−n,n]², we have |Q+B_R|/|Q| → 1 as n → ∞ for fixed R, so the square density is at most δ⁺. Lemma 2 likewise
needs "squares" next to "discs", and the same cell-count argument covers that. **Required edit:** add this paragraph
to §2.

**(1d) Hypothesis "allows a triangulated saturated packing". SURVIVES (G3 can be strengthened).** The manuscript's
Descartes argument is correct: three mutually tangent discs of curvature ≥ 1 enclose a hole whose inscribed radius is
≤ 1/(3+2√3) = 0.1547 < s. Hence **every** triangulated packing by {1, r, s} is saturated, and under the literal reading
even the hexagonal packing of unit discs witnesses the hypothesis. Only the stricter reading (a saturated triangulated
packing that uses all three sizes) depends on FHS21's existence result. For case 123 that existence is also consistent
with B₁₂₃ = δ_T, which I recomputed. G3 can therefore be narrowed to "under the stricter reading only".

## 2. Lemmas of the upper bound

**Line-by-line reading. SURVIVES.**
* **Lemma 1** (non-crossing): correct. A centre cannot lie on another contact segment, and two crossings at tangency
  points are excluded by the cusp argument.
* **Lemma 3** (sector in face): correct. The ray from c_v to p meets the line c_a c_b inside the segment [c_a c_b],
  because the face angle is < π.
* The consequences (fan of faces at each vertex; |X ∩ ∪P| ≤ Σ D_f; Σ m_p θ = 2π) follow from the triangulation
  reading (G1).
* **Lemma 5:**
  * The boundary count (8R+8)/s² is correct: annulus area over the minimum disc area.
  * The degree bound of 8 is correct: my certified minimum angle is 0.72108 for case 78 and 0.72145 for case 123,
    and 2π/0.72108 < 9.
  * Every vertex of a face in F_R is either interior or boundary, so the identity is exact up to e_{x,t}.
* **Lemma 6:** I re-derived every listed identity from the corona table by hand, and each is right. The O(R) terms are
  uniform in c.
* **Theorem B:**
  * The sign argument needs B > π/√12 so that E_111, E_rrr, E_sss < 0. This holds: 0.910208 and 0.909455 versus
    0.906900.
  * Σ_{F_R} A_f ≤ π(R+2)² is right, since faces have diameter ≤ 2.
* **No periodicity** is used anywhere in Lemmas 1–6 or Theorem B. Non-periodic triangulated packings are covered.
* **G1** (no rattlers): this is the literal content of "the contact graph is a triangulation", because an isolated
  vertex cannot be part of a triangulation. I agree it is a reading, not a gap in the argument.

**Lemma 4 re-run. SURVIVES** (`rt3_radii_coronas.py`).
* My enumeration is different from both of the manuscript's. It is **unpruned**: every vector with |m| ≤ 10 is
  tested, which is 8007 per centre and 48,042 in total. Angles use a third formula, θ = 2·asin√(bc/((a+b)(a+c))), in
  arb at 400 bits.
* The survivors are **exactly** the manuscript's table: per centre, the hexagonal corona plus one special corona, in
  both cases.
* The closest excluded vectors miss 2π by 3.1e-5 or more (case 78, centre s) and 1.3e-4 or more (case 123, centre r),
  far above the ball radii (~1e-89).
* Negative control (`rt3_enum_control.py`): shifting s or r by ±1e-8 or ±1e-6 removes every special corona, 8/8.

**Lemma 6 / Theorem B by a different route. SURVIVES** (`rt3_bound.py`).
* I wrote the exact incidence system over Q (18 equations, 16 unknowns) and found its null space (dimension 4).
* I enumerated the extreme rays of the cone by brute force. There are 4: three hexagonal rays and one bundle.
* The bound is the maximum ray density, by the mediant inequality.
* The bundle ray is (111:2, 11s:3, 1rr:3, 1rs:6, rrr:1, rss:3), which is 3× the manuscript's B₇₈ bundle, and
  (11r:2, 1rr:1, 1rs:2, rrs:3) for case 123, identical to the manuscript.

| | my B (arb) | manuscript |
|---|---|---|
| B₇₈ | 0.9102079224696123022210965 ± 5e-28 | 0.910207922469612302221096499… |
| B₇₈, closed form of §5.3 evaluated by me | same; differs from the ray value by < 2e-90 | |
| B₁₂₃ | 0.9094548637038017570043791 ± 1.5e-26 | 0.909454863703801757004379085… |

**B₁₂₃ = δ_T(123)** holds structurally: the csv triangle counts (11r:4, 1rr:2, 1rs:4, rrs:6) are exactly 2× the bundle
ray, so the two densities are the same ratio. For case 78 the csv ternary packing has 111:6 against the bundle's 4
(scaled), so δ_T = 0.9099307703 < B₇₈. This is consistent with the manuscript.

**Soundness control of the method** (`rt3_soundness_all_cases.py`, floating-point LP, a control and not a
certificate). For every one of the 164 csv cases, the corona enumeration plus incidence LP must give a bound ≥ the
density of the case's own triangulated packing.
* **162 of 164 pass**, and 103 give equality.
* The 2 failures are **cases 49 and 147**. Their csv rows are provably internally inconsistent:
  * Case 147: the r-corona 111ss forces at least 2 faces of type 11r per r-disc, but the csv lists 0 faces 11r.
  * Case 49: the r-corona 1rrr1s forces 16 faces of type 1rs from the 8 r-discs, but the csv lists 12, and 38
    triangles for 20 discs.
* The csv density values (0.958895, 0.922238) exceed my bounds for those radii (0.917221, 0.921270). Taken at face
  value, the incidence argument says those two csv densities cannot be densities of triangulated packings with those
  radii.
* The earlier red team already flagged these rows (`REDTEAM_2026-10-03.md`, F02). The rows of 78 and 123 are
  consistent: the triangle counts match the coronas, and the density from the counts matches the csv to 1e-22.

This side observation about the authors' data does not affect F01. It is recorded so that nobody reads the two failures
as a defect of the method.

## 3. Exact algebraic certificates

* **Strict inequality. SURVIVES, independently proved.** `rt3_competitor.py` and `rt3_bound.py` compute both sides in
  arb from my own radii balls:
  * case 78: δ(P₇₈) − B₇₈ = 0.0013799094 ± 3.4e-11 > 0;
  * case 123: δ(P₁₂₃) − B₁₂₃ = 0.0019029814 ± 2.3e-11 > 0.

  These match the manuscript's 1.379909366e-3 and 1.902981377e-3. The comparison does not depend on any minimal
  polynomial.
* **Minimal polynomials. Consistency only** (`rt3_minpolys.py`, `rt3_bound.py`):

  | claimed polynomial | irreducible (flint) | vanishes at my ball | my value in the stated isolating interval | real roots in that interval |
  |---|---|---|---|---|
  | α₇₈, degree 16 (same as in results_A.json) | yes | yes, to 5e-70 | yes | exactly 1 (sympy) |
  | α₁₂₃, degree 88 (read from results_A.json) | yes | yes, ball 1e-27 against coefficients ~1e30+ | yes | exactly 1 |
  | β₇₈, degree 4 | yes | yes, to 4e-82 | yes | not separately counted |
  | β₁₂₃ = csv "minpoly density", degree 11 | yes | yes, to 9e-81 | n/a | n/a |

  * The csv polynomial is the minimal polynomial of δ/π, not of δ: it is far from zero at δ itself, which I checked.
  * Controls: altering the constant term by +1 is rejected for both α polynomials (2/2).
  * Numerical vanishing at a ball does not prove that α is a root. The **degree** claims (16, 88, 4, 11) are therefore
    supported, not proved, by my check. They rest on the manuscript's two exact implementations (flint tower, PARI).
    Main theorem item 2 ("β algebraic of degree 4 / 11") inherits this status. **The refutation itself does not use
    the degrees.**

## 4. Competitor packings from the written description

**SURVIVES** (`rt3_competitor.py`).
* I implemented T(·) exactly as §4 defines it (left of c₁→c₂) and built both packings from the bullet lists alone.
* **Table match:** all printed centres and lattice vectors agree with the manuscript's 30-digit tables to 4.4e-30 and
  4.1e-30.
* **Contacts:** 15 unordered contacts per cell in both cases, at 400 bits. The lists are identical to Lemma A1(3). For
  example, case 123 has (0,3−v), (2,4−u), (2,5−u), …
* **Smallest non-contact gap:** g = 7.1252e-4 (case 78) and 4.7965e-3 (case 123), matching the manuscript.
* **Rigorous existence without any tangency identity:**
  * Round centres and lattice to 1e-60 rationals. Dilate by 1+1e-9. Bound s from above by its exact isolating
    interval.
  * Check all pairs exactly in Fractions: 303 (78) and 879 (123) unordered pair/translate checks. The translate range
    is certified by an exact Gram-matrix eigenvalue bound m with G − mI ⪰ 0.
  * Both configurations are valid packings, with minimum exact gaps 2.38e-9.
  * Rational density lower bounds: 0.911587830013 and 0.911357843258, both certified > B.
* **Exact density** (arb): 0.9115878318359455909055547 ± 4e-26 and 0.9113578450809871527661764 ± 7e-27. These equal
  the manuscript's Theorem A values.
* **Controls:** 12/12 rejected.
  * Undilated rounding: the exact contacts make the gaps −7e-60, as they should.
  * u shrunk by 1e-6.
  * An s-disc relabelled as a unit disc.
  * A stick built on the wrong side.
  * s increased by 1e-4.
  * A fake density B − 1e-6.
* **All three sizes:**
  * Case 78: N = 9 gives 0.910235199 > B₇₈; N = 8 gives 0.909876 < B₇₈.
  * Case 123: N = 8 gives 0.909665417 > B₁₂₃; N = 7 gives 0.909147 < B₁₂₃.

  The stated N are correct and minimal for this construction.
* **Minor wording point:** Lemma A1(2) says "only |k|,|l| ≤ 2 (case 78) or ≤ 3 (case 123) need checking: 318 and 462
  ordered triples". The full boxes contain 894 and 1758 ordered triples. 318 and 462 are the triples that survive
  the |w| ≤ D+2 filter (see `tower_exact_output.txt`: "318 ordered (i,j,w) pairs in range"). The text should say so.
  My own check covers every triple in the certified range, so nothing is missing.

## What remains a gap (precise list)

1. **GAP-1c** (minor, fixable): square-based density (the S1/S2 definition) is not covered explicitly. The averaging
   paragraph above closes it. It must be added to §2 and Lemma 2.
2. **Literature dependency (unchanged G3/G4):**
   * Under the stricter reading of the hypothesis, the existence of the ternary triangulated packings of cases 78 and
     123 rests on FHS21, which I did not reconstruct geometrically. Under the literal reading the hypothesis holds
     trivially (hexagonal unit packing, saturated because s > 0.1547).
   * FHS21 was read in the 2018 French arXiv version, not the DCG version.
3. **Degrees of α and β** are supported by my consistency checks, not re-proved. Only the manuscript's own flint and
   PARI implementations prove them exactly. They are not needed for the refutation.
4. **G5** (unchanged): the Computational Geometry 115 (2023) journal version is still unread. A prior-art collision
   with its counterexample list remains possible until it is read (ladder 8).
5. **Correlated evidence:** every implementation, including mine, was written by agents of one model family. No human
   has re-run the corona enumeration or read the proof.
6. **Wording:** the 318/462 count in Lemma A1(2) (see §4 above). Also, S2 numbers the conjecture as Conjecture 2.

## Recommendation

* No FLAW was found, and every computational step was reproduced by code that shares nothing with the authors'.
* Lemma 4 was reproduced by an unpruned enumeration with a third angle formula.
* Theorem B was reproduced by an exact extreme-ray computation instead of hand bookkeeping or an LP dual.
* Theorem A was reproduced from the prose description, with a tangency-free rational certificate.

I consider the proof adequate for the claim type (§11: written proof; finite parts certified twice; negative controls;
independent reconstruction), **once GAP-1c is fixed in the text**. Recommended ladder for the project: **level 7**.
F04 is ready to move from `PROOF_DRAFT` to `INDEPENDENTLY_VERIFIED_CANDIDATE` after the §2 edit. Level 8 still
requires reading the Comput. Geom. 2023 journal version (G5).
