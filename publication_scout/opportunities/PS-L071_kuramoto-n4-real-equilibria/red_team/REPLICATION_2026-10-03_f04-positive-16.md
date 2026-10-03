# Red-team replication of F04 (PS-L071): positive couplings, 16 real equilibria out of 20

Date: 2026-10-03 · Replicator: independent red-team subagent (§9.4) · Verdict: **REPRODUCED, not refuted**

## Claim attacked
For the F04 parameters (`findings/F04_positive-coupling-16-real/certificate_params.json`, all six b_ik > 0 and P nonzero),
the K4 Kuramoto equilibrium system P_i = sum_{k != i} b_ik sin(th_i - th_k) has exactly 16 real equilibria
modulo global phase, out of 20 complex solutions.

## Method (written from the definition; none of the discovery agent's code was imported or read)
Code: `red_team/replication_2026-10-03/F04_rt/`. Full log: `F04_rt/run_all.out`. The only inputs taken from the
discovery side were the parameter JSON files for F04, F02 and MNMH, and those were cross-checked against the paper.
The algorithms differ from theirs: they used Groebner basis, multiplication matrix and Sturm, plus their own Krawczyk.

1. **msolve** (`rt_f04.py`): exact F4 Groebner basis over Q with certified real-root isolation. Variables are
   x_j = cos th_j and y_j = sin th_j, with integer-cleared polynomials. It runs in two gauges, reference node 4 and
   reference node 1, which give two different polynomial systems.
2. **Singular** (`rt_f04.py`): `dim`, `vdim(std(I))` and `vdim(std(radical(I)))` give the complex count and show that
   all roots are simple.
3. **Angle-space numerics plus interval certification** (`rt_numeric.py`): 3000 real and 3000 complex-angle Newton
   starts. Every real root is certified by an mpmath interval Krawczyk test (unique root in a box of radius 1e-8), and
   the non-real roots are collected so the total can be compared with 20.
4. **Cross-match** (`rt_crosscheck.py`): the 16 msolve boxes are matched one-to-one to the 16 Krawczyk-certified
   angle roots. The maximum angle mismatch is 1.7e-14 and the maximum residual at the msolve midpoints is 4e-15.
   This also tests that my msolve output parser is correct.

## Results for F04
| check | result |
|---|---|
| all b_ik > 0 (exact rationals) | yes; P = (67621/500000, -3039/10000, 275133/1000000, P4 = -4259/40000) |
| msolve real solutions, ref node 4 / ref node 1 | **16 / 16** |
| Singular dim, vdim, vdim(radical), both gauges | 0, **20**, 20 (zero-dimensional, 20 simple complex roots) |
| numeric: real roots found / Krawczyk-certified | 16 / 16 |
| numeric: non-real found, total | 4, 20; min max-abs Im(theta) of the non-real roots = 0.53 |
| msolve to numeric matching | 16 to 16 distinct |

## Controls and boundary tests (19 parameter sets, each through msolve and certified numerics)
| case | expectation | msolve | numeric (Krawczyk) |
|---|---|---|---|
| MNMH 2016 Table I (values checked against arXiv:1603.05908 PDF; relabelled with slack bus = node 4) | 16 (published) | 16 | 16 |
| F02 parameters | 18 | 18 (Singular vdim 20, radical 20) | 18 |
| F04 couplings with P x 100 (negative control) | 0 | 0 | 0 |
| uniform b = 1, small generic P | <= 10, complex count 14 | 8 (Singular vdim 14) | 8 |
| P -> -P (symmetry th -> -th) | 16 | 16 | 16 |
| node relabelling (1 2 3 4) -> (4 3 2 1) | 16 | 16 | 16 |
| th_1 -> th_1 + pi (flips signs of b12, b13, b14) | 16 | 16 | 16 |
| relative perturbation 1e-6 of P or b, both signs (4 cases) | — | 16 in all 4 | 16 |
| relative perturbation 1e-4 (4 cases) | — | 14, 16, 16, 14 | same |
| relative perturbation 1e-3 (4 cases) | — | 14, 16, 16, 14 | same |

Every test agreed with its expectation. The negative control gives 0, which shows the counter does not just
return 16. The uniform-coupling case reproduces the known complex count of 14.

## Hidden assumptions and misreadings checked
- "Modulo global phase" is handled by gauge fixing. The count is the same for two different reference nodes.
- Over the reals, x^2 + y^2 = 1 forces real (x, y) to be real angles, so real solutions are exactly real equilibria.
- "Out of 20" is confirmed as an affine complex count (vdim 20, radical, dim 0). The number 20 is the generic
  Baillieul–Byrnes count C(6,3).
- The claim is about real equilibria of any stability, not stable equilibria. Nothing in F04 says otherwise.
- The convention matches MNMH (|V| = 1 lossless PV power flow), and the MNMH Table I transcription is correct.

## Caveats (they do not refute the claim)
- **Fragility.** The instance sits close to a fold bifurcation. Two real roots are only 0.006 rad apart (max-norm on
  the torus). A relative perturbation of 1e-4 in some directions drops the count to 14. The claim is about the exact
  rationals and holds for them, and it survives 1e-6 perturbations. Implicit-function arguments still give an open
  set with 16, but that set is thin near this point. Do not round these parameters further.
- **Correlated evidence.** I am the same model family as the discovery agent, so our agreement is correlated
  evidence. The strongest independent pieces are msolve, a third-party exact solver written by other people, and
  Singular's radical and vdim.
- Novelty and openness of "16 with positive couplings" were not assessed. That is outside this replication.

## Counts and budget
2 gauges x (msolve + Singular) on F04; 6000 Newton starts on F04 (plus 6000 more in the cross-check); 19 control
and sensitivity parameter sets, each with msolve and 3000 starts with Krawczyk; Singular on 3 controls.
Total CPU time is about 1 minute on 1 core.
