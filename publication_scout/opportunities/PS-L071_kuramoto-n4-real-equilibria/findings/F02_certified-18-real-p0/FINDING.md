# F02 Exactly certified K4 instance with 18 real equilibria (signed couplings, zero injections)

Opportunity: PS-L071 · Date found: 2026-10-03 · Label: `CANDIDATE_COUNTEREXAMPLE` · Track(s): P

## Claim
For the rational parameters in `certificate_params.json` (node 4 reference; P_1 = P_2 = P_3 = 0)

    b12 = 982379/500000,  b13 = -2863251/500000, b14 = 4424267/1000000,
    b23 = 149009/62500,   b24 = 235867/500000,   b34 = 6153543/1000000,

the system  sum_{k != i} b_ik sin(theta_i - theta_k) = 0  (i = 1..4) has exactly **18** distinct real solutions on
the torus T^3 (theta_4 = 0) and exactly 20 complex solutions (all simple). Equivalently: a lossless 4-bus power system
of PV buses with |V_i| = 1, zero active injections and these susceptances has 18 real power-flow solutions
(8 "trivial" ones with all angles in {0, pi} plus 10 non-trivial). Computationally certified (exact arithmetic +
rigorous interval arithmetic), not a proof of anything beyond this instance.

Consequences (relative to the sources read): (i) a certified instance contradicting the conjecture of Molzahn,
Niemerg, Mehta, Hauenstein (arXiv:1603.05908, abstract: "it is conjectured that the system has at most 16 real
solutions"); (ii) an exact, reproducible certificate for the 18-real phenomenon that Lindberg, Zachariah, Boston,
Lesieutre (arXiv:2010.03069) report only as a sampling frequency without parameters. The Baillieul–Byrnes question
(20 real?) is NOT settled by this.

## Evidence
* Method A (`verification/exact_count.py`): Groebner basis over Q (grevlex), 20 standard monomials, multiplication
  matrix of a random integer linear form, integer characteristic polynomial chi of degree 20, gcd(chi, chi') = 1,
  Sturm count of real roots = 18; two separating forms agree (work/runs/signedP0_s1_cert.out uses seed 1).
* Method B (`verification/krawczyk_angles.py`): Newton multistart (6000 starts) in angle variables found 18 real
  roots; the interval Krawczyk operator (mpmath iv, 30 digits, exact rational parameters as intervals) proves a unique
  root in each of 18 pairwise disjoint boxes of radius 1e-6 (mod 2 pi). Rigorous lower bound 18, independent of
  method A's Groebner computation.
* Method C (same script): arb ball isolation (python-flint 0.9.0) of chi for a third separating form: 20 simple
  roots, 2 rigorously non-real, 18 balls on the real axis. With the exact complex count 20 this gives exactly 18.
  Output: `independent_checks.out`.
* Rounding sensitivity: the same screening point rounded to denominator 1000 gives 14 (exact), to 10^6 and 10^12
  gives 18: the 18-region is thin at this point.

## Verification
Three methods; B is independent of the Groebner basis; A and C share the Groebner basis and the multiplication
matrix construction (correlated). All checks were run by the same agent in one session: correlated evidence.
Method A was confirmed on the published MNMH Table I instance (16 real, exact; verification/mnmh_table1_reproduction.out).

## Novelty
Searched (2026-10-03): forward citations of arXiv:1603.05908 (8, Semantic Scholar metadata), web searches for
"four-bus" "16 real" / "18 real" / "20 real"; read Lindberg et al. 2020 full text. Lindberg et al. already report 18
numerically, so "18 exists" is not new; a printed, certified 18 instance and an explicit statement that it refutes
the MNMH 16-conjecture were not found. Not checked: Lindberg's PhD thesis, later versions/journal version of
arXiv:2010.03069, MathSciNet. Novelty class: stronger or certified verification of a known claim (with a correction of
a published conjecture that was already contradicted numerically).

## Caveats and open questions
* MNMH's conjecture wording should be re-read in their journal version (the abstract wording is the general
  lossless four-bus PV system, which covers this instance).
* 20 real (all complex solutions real) remains open; at P = 0 the last non-real pair in our runs sat far from the
  real torus (large |Im|), suggesting P = 0 may be structurally limited (MNMH's sextic reduction).

## Provenance
Found by search (work/search.py signedP0 seed 1) on 2026-10-03, branch claude/jolly-faraday-w0hui6, research agent.
Reproduce: `python3 verification/exact_count.py --json findings/F02_certified-18-real-p0/certificate_params.json`
and `python3 verification/krawczyk_angles.py findings/F02_certified-18-real-p0/certificate_params.json`.
Disclosure status: private.

## Promotion
Not promoted (a short note candidate only together with a stronger result, e.g. 20 or a proof of a bound).
