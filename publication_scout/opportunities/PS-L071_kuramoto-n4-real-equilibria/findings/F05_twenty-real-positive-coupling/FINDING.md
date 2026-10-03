# F05 Certified K4 Kuramoto instance with all 20 equilibria real (all couplings positive)

Opportunity: PS-L071 · Date found: 2026-10-03 · Label: `INDEPENDENTLY_VERIFIED_CANDIDATE` · Track(s): P

## Claim
For the exact rational parameters in `certificate_params.json` (node 4 reference, theta_4 = 0):

    b12 = 202981/50000, b13 = 81819/20000, b14 = 16307/4000,
    b23 = 102587/25000, b24 = 81327/20000, b34 = 102439/25000      (all > 0)
    P1 = -7/50000,  P2 = -49/25000,  P3 = 213/100000                (P4 = -(P1+P2+P3))

the system P_i = sum_{k != i} b_ik sin(theta_i - theta_k) (i = 1..4) has exactly 20 complex solutions, all simple, and
**all 20 are real** (20 distinct points of the torus T^3). In Kuramoto form theta_i' = omega_i - sum_j k_ij
sin(theta_i - theta_j), with k_ij = b_ij > 0 and omega_i = P_i, sum omega_i = 0, the complete 4-oscillator network has
20 real equilibria, attaining the Baillieul–Byrnes complex bound C(2n-2, n-1) = 20 for n = 4. This is a
computationally certified fact about one instance (exact arithmetic + rigorous interval arithmetic).

Three further instances are also certified at 20/20 (`../../work/A3_discriminant_search/cert/`): `second20_posP_s22`,
`third20_posP_s22_maxcv` (positive couplings 3.30–4.89, |P| up to 0.03) and `fourth20_signedP_s12_frustrated`
(b12, b13, b14 > 0 > b23, b24, b34; not switching-equivalent to positive couplings since triangle 2-3-4 has negative
sign product).

## Evidence
* `certificate.exact_count.out`: Groebner basis over Q (grevlex), 20 standard monomials, squarefree integer
  characteristic polynomial of a separating form, Sturm count 20 (two forms agree). Re-run by the orchestrator
  (2026-10-03 ~22:05 UTC, `verification/exact_count.py`): D = 20, squarefree, 20 real for both forms.
* `certificate.krawczyk.out`: interval Krawczyk in angle variables (independent of the Groebner basis): 20 pairwise
  disjoint boxes, radius 1e-6, each proven to contain a unique root; arb ball isolation of the charpoly: 20 simple
  roots, all meeting the real axis, 0 certified non-real.
* `certificate.msolve_summary.out`: msolve real root isolation: 20 real solution boxes, RUR degree 20.
* Red team (`../../red_team/REDTEAM_2026-10-03b_A3.md`, `rt_A3/`): an independent pipeline written from the parameter
  JSON only (no A3 code): Singular vdim 20; Singular eliminants for two new separating forms squarefree of degree 20;
  PARI polsturm / polrootsreal 20; msolve with reversed variable order 20 real. Rounding control: the same point at
  denominator 10^4 gives 16 (agrees with A3), so the certifier is not counting blindly.
* Orchestrator float sanity check (`../../verification/orchestrator_check/newton_count.out`, written from the
  definition, independent of all other scripts): 15,625 Newton starts find 20 distinct real equilibria; minimum
  pairwise distance 3.0e-2; smallest Jacobian singular value 3.0e-5 (a near-fold: the 20-real region is thin).

## Verification
Four exact or rigorous methods (Groebner+Sturm; Krawczyk; arb; msolve) plus an independent red-team reconstruction
(Singular, PARI, msolve). All checks were run by agents of one model family: correlated evidence. No human has checked
it. The instance is close to a fold (thin region), so any re-implementation must use the exact rationals.

## Novelty
Audit `../../literature/NOVELTY_AUDIT_2026-10-03b.md` (2026-10-03; red-teamed in `REDTEAM_2026-10-03b_NOV.md`). The
latest explicit openness statement found: Bates, Breiding, Chen, Hauenstein, Leykin, Sottile, "Numerical nonlinear
algebra", arXiv:2302.08585v2 (2024), Kuramoto section: "It remains unknown if all 20 complex equilibria can be real."
Lindberg et al. arXiv:2010.03069 (Sec. IV-B): "It is open as to whether or not this bound is tight for any case
n >= 4." Best published count 18 (Lindberg et al. 2020, numerical, P = 0). Not checked: the paywalled IEEE TPWRS 2023
version of Lindberg et al., Allerton 2018/2019 papers, Baillieul–Byrnes 1982 original wording, MathSciNet/zbMATH.
Competition: active (Ergür–Lindberg–Miller RL, arXiv:2603.05673; AI-agent K7 extremal search in Zimmer et al.,
arXiv:2603.15914). Novelty class (§10): **new result** (apparently new; specialist bibliographic confirmation
required).

## Caveats and open questions
* Statement fidelity: Lindberg et al.'s question is posed for zero injections; this instance has small nonzero P. It
  answers the general question (Baillieul–Byrnes Q5.1 as paraphrased by Coss et al.: arbitrary coupling; the NNA
  survey: general omega), not necessarily the P = 0 variant (F06/A2 evidence suggests P = 0 may cap at 18). See
  `../../red_team/STATEMENT_FIDELITY_2026-10-03.md`.
* Whether Baillieul–Byrnes 1982 restricted the sign of the susceptances is UNVERIFIED_FROM_MEMORY; the instance has
  all couplings positive, so it covers both readings.
* Next: mechanism (perturbation of uniform K4) and a parametric family; K5 (bound 70).

## Provenance
Found 2026-10-03 by research agent A3 (CMA-ES on a discriminant-aware objective, started from F02 and gauge-switched),
workflow `wf_93f5e8bd-c26`, branch `claude/jolly-faraday-4236np`. Reproduce:
`python3 verification/exact_count.py --json findings/F05_twenty-real-positive-coupling/certificate_params.json`
and `python3 verification/krawczyk_angles.py findings/F05_twenty-real-positive-coupling/certificate_params.json`.
Disclosure status: private.

## Promotion
Not promoted: it is the headline of PS-L071 (high-value signal, §9.6).
