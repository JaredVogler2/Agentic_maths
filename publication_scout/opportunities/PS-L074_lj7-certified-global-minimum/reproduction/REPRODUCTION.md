# PS-L074 reproduction (brief §9.1)

## Sources and results targeted
1. S10 (Doye/Wales CCD table, full) putative energies LJ3..LJ8: -3, -6, -9.103852, -12.712062, -16.505384, -19.821489.
2. S1 (Kuznetsov & Sahinidis, JOGO 2025, doi:10.1007/s10898-025-01476-7): (a) diameter bounds by Algorithm 1 (code S2,
   commit 8585b76); (b) global optimality of LJ5 and LJ6 (BARON).
3. S6 (Vanaret thesis Ch. 7): LJ5 optimum -9.103852415707552 (Charibde, eps = 1e-9).

## What was reproduced
- (1) and the S6 value: `work/A0_local_opt/local_opt.py` (numpy 2.4.6, scipy 1.17.1, python-flint 0.9.0; seed 20261004;
  400 starts per N; 14.5 s single core). All six CCD values agree to < 1e-6; the exact-rational energy of the rounded
  LJ5 optimum is -9.103852415708 (S6: -9.103852415707552). Exact upper bounds in `putative.json`.
- (2a): S2's `distance_ub.c` (gcc 13.3, -O2) prints 3, 4, 5, 6 for N = 5..8; an independent exact brute force over all
  slice profiles with the conservative kernel gives the same (`work/A0_local_opt/diameter_bounds.txt`).
- (2b)/(3), partial: an independently implemented interval B&B (`work/A1_interval_bnb/ljbb.c`) proves V*_5 >= -9.113852
  (eps = 1e-2 below the CCD value). The certificate (4,053,893 nodes, sha256 c8ed67c3...) is re-checked by an exact
  rational/arb checker that shares no code with the search (`verification/check_cert.py`; result in
  `verification/check_N5_eps0.01.txt`). Smaller eps were reached by the search alone (eps = 1e-3 in 27 s, unchecked). N = 6
  is closed only at eps >= 0.3 (search only).
- NOT reproduced: S1's N = 6 optimality (eps ~ solver tolerance) and S6's eps = 1e-9 for N = 5. These would need the
  neighbourhood (convexity/Krawczyk) argument, which is not implemented.

## Exact-arithmetic policy
The search runs in plain double with a 1e-9 safety margin and is untrusted. Every claimed bound rests on the checker:
- box endpoints are exact dyadic fmpq values;
- squared-distance ranges are exact;
- W(s) is evaluated in 160-bit arb balls, and comparisons must hold for the whole ball.

Negative controls: 9/9 rejected (`verification/negative_controls_out.txt`).

## Discrepancies
None in the values. Two notes:
- S1 Table 3 BARON times for N = 5 (185-553 s) and Charibde's 1436 s at eps = 1e-9 are not comparable with our
  eps = 1e-2-1e-3 runs.
- S3's "1.5-2.0e6 nodes for N = 5" is with a best-first search to full optimality, a different stopping rule.

## Trust
The baseline is adequate to support the cost extrapolation in deep_dive.md §3. It is not a substitute for the S1/S6
certificates.
