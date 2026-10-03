# F08 Integer one-parameter family of positive K4 couplings with all 20 equilibria real, and its blow-up mechanism

Opportunity: PS-L071 · Date found: 2026-10-03 · Label: `VERIFIED_FINITE_RESULT` · Track(s): P

## Claim
Let b_ik = N^3 + N·beta_ik with beta = (beta12, beta13, beta14, beta23, beta24, beta34) = (-7, 7, -8, 7, -7, 8), and
P = (P1, P2, P3) = (6, 9, -27) (P4 = 12), node 4 reference. For every N in {18, 19, ..., 30} ∪ {40, 50, 60, 80, 100,
300, 1000, 10000} the K4 system P_i = sum_k b_ik sin(theta_i - theta_k) has exactly 20 complex solutions, all simple
and all real (computationally certified per N; not proved for all N ≥ 18). N = 15–17 give 18, N = 10 gives 16, N = 5
gives 12. The N = 20 member is the integer instance

    b = (b12, b13, b14, b23, b24, b34) = (7860, 8140, 7840, 8140, 7860, 8160),  P = (6, 9, -27),

which is well conditioned (smallest Jacobian singular value ≈ 4.2 at coupling scale ≈ 8000; minimum pairwise angle
distance ≈ 0.085), unlike F05's thin-region instance.

**Mechanism (derived at leading order, not a rigorous theorem).** At uniform coupling and P = 0 the equilibria are 5
isolated points plus a balanced set of three circles meeting pairwise at the 2:2 points A, B, C (exact identity on
the kernel plane: V0 = 2 − 8 sin²(x/2) sin²(y/2)). Under b = 1 + s²·beta, P = s³·pi, each crossing X blows up to a
reduced model f_X = −x²y²/2 + Q_X(beta) + l_X(pi) with 5 complex critical points, so #real = 5 + n_A + n_B + n_C and
20 real ⇔ all three local models have 5 real critical points. The model predicts at most 12 real at P = 0 and at most
14 when P ~ s² near uniform coupling; exact counts at N = 100 agree (20 / 8 / 12 / 12 in the four regimes).

## Evidence
`../../work/A4_mechanism/` (README.md, localmodel.py, family.py, family.out, family_scan.out, pscaling.out); copied
here: `family_N20.json` + `.exact_count.out` (Groebner + Sturm, two separating forms) + `.krawczyk.out` (20 disjoint
certified boxes; arb: 0 non-real) + `.msolve.out` (20 real boxes, degree 20); `family_scan.out`.
Orchestrator re-run (2026-10-03 ~22:30 UTC): exact_count.py D = 20, squarefree, 20 real (two forms); float Newton
sanity check 20 distinct real equilibria (`../../verification/orchestrator_check/newton_count.out`); a definition-level
check that the JSON equals the family formula at N = 20.

## Verification
Exact (Groebner/Sturm), rigorous interval (Krawczyk/arb) and msolve on N = 20; exact_count on all listed N.
Negative controls: N = 5, 10, 15–17 give fewer than 20; the A4 counter rejected a degenerate rounding that a resultant
model had mispredicted. All by agents: correlated. Not yet red-teamed by a separate agent.

## Novelty
Lindberg's 2022 thesis states the heuristic "consider when the susceptances are equal or almost equal" (methodological
prior art for searching near uniform coupling) but gives no K4 count ≥ 20 and no blow-up count formula (NOVELTY_AUDIT
S4). Novelty class: new result (with F05), pending the owner's bibliographic checks.

## Caveats and open questions
* Prove 20 for all N ≥ 18 (show the discriminant in N has no real root on [18, ∞)), or for all small s in the scaling.
* Make the blow-up rigorous (implicit-function / Morse-Bott argument) — that turns the family into a theorem.
* K5 (bound 70): the same recipe reached 38 real (observed, not certified), below the published LZBL zero-injection
  record (≥ 40); no K5 claim. K5 has no crossing blow-up (smooth Morse–Bott balanced set), so the mechanism differs.

## Provenance
Mechanism/generalization agent, workflow `wf_4ab625ec-8c0`, 2026-10-03, branch `claude/jolly-faraday-4236np`.
Reproduce: `python3 verification/exact_count.py --json findings/F08_integer-family-twenty-real/family_N20.json`.
Disclosure status: private.

## Promotion
Not promoted: part of the PS-L071 headline note (F05 + F08 + F06).
