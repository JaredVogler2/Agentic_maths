# F04 Cases 78 and 123: exact algebraic certificates and a written proof of the F01 refutation

Opportunity: PS-L075 · Date found: 2026-10-03 · Label: `INDEPENDENTLY_VERIFIED_CANDIDATE` (computer-assisted; exact certificates verified by two implementations; written proof red-teamed by a separate agent, F06, SURVIVES; GAP-1c fixed in manuscript §2; was `PROOF_DRAFT` until the red team) · Track(s): P

## Claim
Case numbering and radii as in F01 (authors' `cases.csv`, commit 9c0e7249). All numbers below are exact algebraic
numbers, given by their minimal polynomial and an exact rational isolating interval.

* **Case 78.** s and r have degree 4, and r ∈ Q(s): r = (9s³ − 93s² + 235s − 99)/4.
  * The b2-flow competitor P₇₈ (discs 1 and s, 3 + 3 per cell) has density πα₇₈. Here α₇₈ is algebraic of
    **degree 16**, α₇₈ = 0.290167418998228351522135702816…, so δ(P₇₈) = 0.9115878318359455909055547…
  * Every triangulated packing by {1, r, s} has upper density ≤ B₇₈ = πβ₇₈, where β₇₈ is the root of
    **6656X⁴ + 1471488X³ + 81951072X² + 807807744X − 240959673**:
    β₇₈ = 0.289728180204886855693881058964…, so B₇₈ = 0.910207922469612302221096499…
  * In closed form, B₇₈ = π(1 + r² + s²)/(√(s(2+s)) + 2√(rs(1+r+s)) + s√(r(r+2s)) + r√(1+2r) + (r²+2)/√3).
  * This is the red team's sharper 0.9102079225 bound, now exact.
* **Case 123.** s and r have degree 11, and r ∈ Q(s).
  * α₁₂₃ has **degree 88**: α₁₂₃ = 0.290094211940433751723113524891…, so δ(P₁₂₃) = 0.9113578450809871527661763…
  * β₁₂₃ has **degree 11**. Its minimal polynomial is identical to the csv "minpoly density" of the case's ternary
    packing, so B₁₂₃ = δ_T(123) = 0.909454863703801757004379085…
  * The bound is therefore attained, and in case 123 the ternary packing is densest among all triangulated packings.
* **Certified strict inequalities.** Exact rational endpoints of the isolating intervals give
  * α₇₈ ≥ 0.290167418998228… > 0.289728180204887… ≥ β₇₈, and
  * α₁₂₃ ≥ 0.290094211940434… > 0.289488474154852… ≥ β₁₂₃,
  * so π(α − β) > 1.37·10⁻³ (case 78) and > 1.90·10⁻³ (case 123).
* **All three sizes.** Shrinking one unit disc per 9×9 (case 78) or 8×8 (case 123) block of cells to radius r gives a
  periodic packing that uses all three sizes and is still denser than every triangulated packing.
* **Mechanism, stated precisely** (manuscript `manuscript/F01_proof.md`, Lemmas 4–6 and Theorem B):
  * In both cases each disc size admits exactly two coronas: the hexagonal one and one "special" corona. This was found
    by an exhaustive, interval-certified enumeration of count vectors, with no parity assumption.
  * The incidence identities then force all non-hexagonal faces into a fixed "bundle". The bound holds with boundary
    terms O(R) for every triangulated packing, with no periodicity assumed.
  * The b2-flow packing beats the bundle density.

Novelty class (§10): new result. Two cases of a published conjecture that the latest sources list as open are refuted.
This finding upgrades the evidence for F01 and does not claim a separate discovery.

## Evidence
`verification/exact_algebraic/`:
* `tower_exact.py` (Method A: an explicit quadratic tower over Q(s) in python-flint; exact contacts; arb signs;
  characteristic polynomial by norms and resultant; factor selection);
* `pari_check.gp` (Method B: PARI/GP absolute number fields via `rnfequation`; `charpoly`; polmod tangency tests);
* `tri_bound_exact.py` (corona enumeration in arb and mpmath.iv; LP; rational dual certificates; controls);
* `closure_bound_A.py` and `closure_bound_B.gp` (r ∈ Q(s); exact closure of the 6 special coronas; minimal
  polynomials of β; exact comparison);
* `final_compare.py` (independent root identification via flint root enclosures; comparison; the all-three-sizes variant);
* `controls_exact.py` (negative controls).

Outputs are in `*_output.txt` and `results_*.json`, with hashes in `MANIFEST.sha256`. `sh run_all.sh` runs everything
in about 8 minutes on 2 cores.

## Verification
* **Two independent exact implementations** (python-flint tower vs PARI/GP number fields) agree on every reported
  item: 318 / 462 pair-translate checks; 15 exact contacts per cell in both cases; the minimal polynomials of α, which
  are **identical**, of degree 16 and 88; the closure of all 6 special coronas; and the minimal polynomials of β,
  which are **identical**, of degree 4 and 11.
* **Two interval implementations** (arb and mpmath.iv, using different angle formulas) agree on the corona enumeration:
  * case 78: 2486 / 1212 / 741 count vectors tested, 2 admissible per centre;
  * case 123: 2465 / 1227 / 733 count vectors tested, 2 admissible per centre.

  They also agree on the triangle inequalities of the dual certificates.
* **Rational dual certificates** (an exact check of the corona inequalities; the triangle inequalities in arb and iv)
  prove δ⁺ ≤ λ at λ = 1821/2000 and 227551981/250000000 (case 78), and at λ = 91/100 and 454727433/500000000
  (case 123).
* **Controls.**
  * Negative controls: 10/10 rejected in `controls_exact.py` (a wrong minimal polynomial, an s-disc relabelled as a
    unit disc, a lattice shrunk by 1e-6, a false tangency claim, a fake α); 8/8 rejected in `tri_bound_exact.py` (λ set
    1e-6 below the optimum, corrupted y, λ = 0.8).
  * Positive control: s := r2 reproduces δ(b2) = 0.9116274775 and refuses to certify 0.9115.
* The results agree with F01 and with the red team (0.9115878300 / 0.9113578433; 0.9109483069 / 0.9102079225 /
  0.9094548637).
* **Caveat:** all code was written and run by AI agents of one model family (discovery agent, red team, and this
  agent). This is correlated evidence. No human has reviewed the code or the written proof.

## Caveats and open questions
* **Gaps and dependencies** (proof §8):
  * G1. The definition of "triangulated" is read as "every face of the straight-line contact graph is a triangle"
    (no rattlers). A weaker reading would need an extra argument.
  * G2. The corona enumeration, the finite non-overlap check and the algebraic identities are computer-assisted. Each
    was done twice, but by correlated agents.
  * G3. That cases 78 and 123 allow a saturated triangulated packing is taken from FHS21 and the thesis.
    Saturation itself is immediate: any hole has inradius ≤ 1/(3+2√3) < s.
  * G4. The case ↔ radii identification uses `cases.csv`.
  * G5. The journal version (Comput. Geom. 115, 2023) has not been read.
* Not done: a figure; a Lean formalisation (not attempted); an independent red-team reading of `manuscript/F01_proof.md`.

## Provenance
Theorist and certificate agent, run claude/jolly-faraday-8pbn9a, 2026-10-03. It builds on F01 (discovery agent) and
on the red team's LP bound. All code in `verification/exact_algebraic/` was written fresh: it imports only the
floating-point flow port (`work/A2_b2_flow_certificates/construct.py`), and only for the independent root
identification in `final_compare.py`. Disclosure status: private.

## Promotion
Not promoted. Together with F01, this is the core of a short note. Ladder recommendation: level 6 (mechanism stated
precisely). Level 7 needs an independent check of the written proof (§9.4).

## Red team (2026-10-03, run claude/jolly-faraday-8pbn9a, hostile referee of manuscript/F01_proof.md)
Full report: `red_team/REDTEAM_F01_proof_2026-10-03.md`. Code: `red_team/replication_F01proof/`, which imports no
project code; re-run with `sh run_all.sh` (~30 s). Same model family, so the evidence is correlated.

**Verdict: SURVIVES. No FLAW.**
* **(1) Statement fidelity: SURVIVES.**
  * SoCG Conjecture 3 and the definitions were quoted from the primary sources. Case codes 78 = 11rsr/1rr1ss and
    123 = 1rrrr/11rsrs were checked in FHS21 Annexe A.
  * The radii were re-derived from those coronas alone and match the csv roots uniquely.
  * Open status was checked in the thesis (§5.1.1, §5.1.2, Thm 3.2).
  * One minor GAP: S1 and S2 define density over squares [-n,n]², and §2 only asserts that this is ≤ δ⁺. The averaging
    paragraph in the report closes this and should be added.
* **(2) Lemmas: SURVIVES.**
  * An unpruned enumeration (48,042 vectors, asin formula, arb at 400 bits) reproduces Lemma 4 exactly.
  * An exact incidence-cone / extreme-ray computation gives B78 = 0.9102079224696123022210965 and B123 = δ_T =
    0.9094548637038017570043791.
  * Soundness control: 162 of 164 csv cases give bound ≥ δ_T. The 2 failures (49, 147) are provably inconsistent csv
    rows.
* **(3) Certificates: SURVIVES.** α > β is certified independently in arb, with margins 1.3799e-3 and 1.9030e-3. The
  minimal polynomials and degrees (16, 88, 4, 11) are consistency-checked only: irreducible, vanish at my balls, and
  isolate my values. They are not needed for the refutation.
* **(4) Competitor: SURVIVES.**
  * Rebuilt from the prose description, the packings match the 30-digit tables to 4e-30, with 15 contacts per cell.
  * A tangency-free rational certificate gives density ≥ 0.911587830013 / 0.911357843258.
  * The all-three-sizes N = 9/8 are correct; N = 8/7 fail.
  * Controls: 12/12 + 8/8 + 2/2 rejected.

**Recommendation:** after the §2 density edit, ladder level 7 and label `INDEPENDENTLY_VERIFIED_CANDIDATE`. Level 8
still needs the Comput. Geom. 2023 version (G5).
