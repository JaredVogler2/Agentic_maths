# F02 Independently checked rigorous eps-certificate: V*_5 >= -9.113852 (eps = 1e-2), interval B&B baseline

Opportunity: PS-L074 · Date found: 2026-10-04 · Label: `REPRODUCED_BASELINE` · Track(s): P, O

## Claim
Every configuration of 5 points in R^3 has E_5 = sum V(r_ij) >= -9.113852 (V(r) = r^-12 - 2 r^-6). Together with F01,
-9.113852 <= V*_5 <= -9.103852415708.

The claim is computationally certified: a bisection-tree certificate is checked exactly. The argument from leaves to
V*_5 is in `verification/SPEC.md` §2 and uses the Kuznetsov-Sahinidis slice lemma (S1 §2), re-derived here.

The result is weaker than the known ones: Charibde (S6) proved eps = 1e-9 and S1 proved optimality with BARON. It
reproduces the method class, not the strength.

## Evidence
- Certificate: `cert_N5_eps0.01.bin.xz` (decompressed sha256 c8ed67c34f2034eef6d69e0a71cb297f9e9b750ba835bd57f1962380a85834b1;
  4,053,893 nodes: 2,026,946 splits, 1,330,081 bound leaves, 696,866 gauge-infeasible leaves).
- Produced in 1.4 s by `work/A1_interval_bnb/ljbb.c` with `ljbb 5 3 -9.113852 -6 -3 3000000000 cert 0 0.03`. No
  mean-value leaves were needed.
- Root box: a in [0,3], y3, z4 in [0,3], other coordinates in [-3,3]. The diameter bound diam < 3 comes from S1, and
  `work/A0_local_opt/diameter_bounds.txt` re-derives it.

## Verification
- `verification/check_cert.py` replays the tree in exact rationals (fmpq). It recomputes each leaf from the
  definition: exact squared-distance ranges, W in 160-bit arb balls, gauge constraints F1-F4. Result: "nodes=4053893 ...
  failed_leaves=0 PASS" in 2 min 12 s (`verification/check_N5_eps0.01.txt`).
- Negative controls (`verification/negative_controls_out.txt`): 9/9 rejected. They cover a raised target, a target
  above the putative energy, truncation, a root claimed pruned, a mid-tree split replaced by a leaf, leaf-type
  relabelling in both directions, changed split dimensions, and a search with a target above the putative energy.
- Caveat: the search and the checker were written by the same agent in one session. The soundness argument (gauge
  validity, subset bounds, diameter lemma) is agent-only reasoning and has not been red-teamed (correlated evidence).

## Novelty
Novelty class (§10): rediscovery (a weaker version of S6/S1).

Audit note, worth an owner or red-team check: S6 (Vanaret thesis Ch. 7, full text) states the LJ5 proof over the domain
(x_i, y_i, z_i) in [-1.2, 1.2] (CCD units) with gauge (7.6), including "the fourth atom in the first octant". No
justification is given in Ch. 7 that every configuration with energy below the putative value has a gauge copy inside
this box. For example, x4 >= 0, y4 >= 0 is not obtainable by isometries alone once atoms 1-3 are fixed. The GECCO 2014
paper (S7, not read) may contain the argument. S1's N = 5 proof uses BARON, which is not rounding-safe (S6 Table 7.4
itself shows BARON's LJ5 value wrong after the 5th digit). So a rounding-safe proof of LJ5 over a justified domain at
small eps may not exist in print. UNVERIFIED: this rests on reading S6 Ch. 7 only.

## Caveats and open questions
eps = 1e-2 only. The search reaches eps = 1e-3 in 27 s (1.19e8 nodes), but that certificate was not exactly checked
(the Python checker would need about 70 min). eps = 3e-4 did not close in 600 s. Exact optimality needs a
convexity/Krawczyk neighbourhood argument (not implemented).

## Provenance
claude/jolly-faraday-q88f9i, 2026-10-04. Reproduce: `bash verification/verify_publication.sh` (checks the committed
certificate as committed, about 2.5 min).

## Promotion
Not promoted.
