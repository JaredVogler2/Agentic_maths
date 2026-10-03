# Red-team replication: F02 (18 real of 20 complex, K4, P = 0)

Date: 2026-10-03 · Replicator: independent red-team agent (§9.4) · Verdict: **REPRODUCED, not refuted**

## Claim attacked
`findings/F02_certified-18-real-p0/certificate_params.json` (b12=982379/500000, b13=-2863251/500000,
b14=4424267/1000000, b23=149009/62500, b24=235867/500000, b34=6153543/1000000, P=0): the system
sum_{k!=i} b_ik sin(theta_i - theta_k) = 0, theta_4 = 0, has exactly 18 distinct real solutions on T^3 and
exactly 20 complex solutions (all simple).

## What I did (no discovery-agent code imported or copied; only the params JSON and finding text were read)
System written from the definition in variables (c_i, s_i) = (cos, sin), node 4 = (1, 0):
c_i^2 + s_i^2 - 1 = 0, sum_k b_ik (s_i c_k - c_i s_k) = 0 (i = 1,2,3), coefficients cleared to integers
(`gen.py`; equations checked by hand against the JSON values).

1. **msolve 0.6.5** (installed from Ubuntu apt for this check; different CAS, F4 + real root isolation over Q):
   18 real isolating boxes (pairwise disjoint, each meets the three circles), rational parametrization of
   degree 20; 8 boxes are the trivial points with all angles in {0, pi}. (`run_msolve.py`)
2. **Singular 4.3.2** + **Hermite quadratic form** (different counting algorithm from the agent's Sturm count):
   Krull dim 0, vdim(I) = 20, vdim(radical(I)) = 20, so there are 20 distinct complex solutions, all of
   multiplicity 1. Hermite matrix H_ij = Tr(m_{b_i b_j}) over Singular's kbase, computed exactly. Rank 20 and
   signature 19 - 1 = 18, so there are 18 distinct real solutions. The signature was computed from the exact
   charpoly of the rational symmetric H with Descartes' rule (exact because the polynomial is real-rooted;
   the consistency check pos+neg = rank passed). (`hermite.py`)
3. **Own total-degree homotopy** (numpy, 64 paths, gamma trick) + mpmath 60-digit Newton refinement with
   exact rational coefficients. This stands in for HomotopyContinuation.jl, which is **not installed**: no Julia,
   and installing and precompiling it would go beyond the 30-CPU-minute budget. Two gamma seeds give 44
   diverging paths, 20 finite distinct endpoints and 18 real. The remaining pair has |Im| ~ 101.8, far from real.
   This method is numerical, not a certificate. (`homotopy_td.py`)

## Controls / boundary tests (all with methods 1 and 2; several with 3)
| instance | expected | msolve real/deg | Hermite sig/rank | homotopy real/finite |
|---|---|---|---|---|
| F02 | 18/20 | 18/20 | 18/20 | 18/20 (2 seeds) |
| F02, nodes 1<->2 relabelled | 18/20 | 18/20 | 18/20 | – |
| F02, nodes 1<->4 relabelled (other reference bus) | 18/20 | 18/20 | 18/20 | 18/20 |
| F02, all b scaled by -7/3 | 18/20 | 18/20 | 18/20 | – |
| F02 rounded to 1e-3 (finding says 14) | 14/20 | 14/20 | 14/20 | 14/20 |
| MNMH Table I (transcribed by me from arXiv:1603.05908 PDF) | 16/20 | 16/20 | 16/20 | 16/20 |
| F04 (positive couplings, P != 0; side check) | 16/20 | 16/20 | 16/20 | – |
| star graph (b12=b13=b23=0), negative control | 8/8 | 8/8 | 8/8 | – |
| uniform b=1, P=0 (known continuum) | pos-dim | dim>0 reported | Krull dim 1 | – |
| uniform b=1, P1=100 (infeasible) | 0 real | 0/10 | 0/10 | – |

Count of objects checked: 10 parameter instances × 2 exact methods (msolve, Singular/Hermite), 6 homotopy
runs (384 paths), 18 + 18 + 18 + 18 + 14 + 16 + 16 + 8 = 126 real msolve boxes checked for disjointness/circle
consistency. Raw outputs: `replication_2026-10-03/run_all.out`, `homotopy.out`.

## Hidden assumptions / misreadings checked
* The equations are the lossless PV / Kuramoto equilibrium equations with zero injections. At P = 0 the sign
  convention for b, the overall scaling and the choice of reference node do not matter, and the relabelling
  and scaling controls confirm this numerically.
* MNMH's conjecture, as I re-read it in my own pdftotext of arXiv:1603.05908: "no choice of parameters will
  produce more than 16 isolated real solutions", stated for lossless four-bus PV systems with unity voltage
  magnitudes and zero injections. Section III extends it to general four-bus PV systems. F02 lies in exactly
  that setting, with all 18 solutions isolated (non-singular), so it does contradict the conjecture as worded.
  The 18 = 8 trivial + 2·5 structure fits their sextic reduction (8 + 2·#positive roots, at most 6 positive
  roots), so the sextic argument does not exclude 18 by itself.
* Fragility: the minimum inverse-Jacobian norm is about 7e4, the closest pair of solutions is 0.021 apart,
  and the instance gives 14 when rounded to 1e-3. So the 18-real region is thin at this point. That is fine
  for an exact rational certificate, but any floating-point restatement of the parameters must keep the full
  rationals.
* Pitfall seen and fixed: my first naive tracker (larger step, loose acceptance) lost paths and returned 12
  or 15 real. Cheap homotopy screens can undercount at this instance.

## Caveats
* Correlated evidence: I am from the same model family as the discovery agent, and our agreement is not fully
  independent. The tool chain is independent (msolve and Singular as opposed to sympy, Hermite signature as
  opposed to Sturm), but I am not an independent mind.
* HomotopyContinuation.jl was not run, as the task requested. Its numerical role was covered by my own tracker.
* Environment side effects outside the repo: apt-installed `msolve` and `singular`. I also downloaded the
  MNMH PDF into the shared session scratchpad (`mnmh.pdf`, same arXiv file; `rt_mnmh_mine.txt`).
* No refutation found.
