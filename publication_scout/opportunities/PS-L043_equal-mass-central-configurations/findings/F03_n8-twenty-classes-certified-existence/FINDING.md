# F03 n = 8: 20 classes found by multistart, each Krawczyk-certified; 18 numerically symmetric, 2 asymmetric

Opportunity: PS-L043 · Date found: 2026-10-04 · Label: `REPRODUCED_BASELINE` · Track(s): P

## Claim
Computationally certified (arb Krawczyk, 128-bit, box radius 1e-9 on the augmented system): there exist at least 20
pairwise distinct classes (up to isometry, scaling and permutation) of planar CCs of 8 equal masses; their Moeckel
potentials P = U I^{1/2} (unit masses) are 61.205102, 61.667904, 61.723054, 62.410790, 62.448581, 62.451937,
63.180802*, 63.181566, 63.401537, 63.466869, 63.784515, 64.329815, 65.050852, 65.555466, 66.673405*, 69.096263,
69.984399, 72.086401, 77.321497, 88.483509 (float midpoints). The two marked * have no reflection axis (numerical
check) and match S1 App. A.3.1 (P = 63.18080222, 66.67340501). The other 18 have >= 1 axis (numerical check, not
certified). Distinctness: the 20 P values are separated by more than the certified box widths (closest pair
63.180802 vs 63.181566, gap 7.6e-4, boxes of radius 1e-9; separation argued, not computed in ball arithmetic).
NOT claimed: completeness. The count equals the non-rigorous count 20 of S3 (Doicu–Zhao–Doicu, Table 1), which is
consistent with but not evidence of completeness. This is existence-level, a known type of result (S1 states it had
"no difficulty proving" existence for every listed n >= 8 CC; S3 says MZ's code tested existence for n <= 12).

## Evidence
`work/A1_multistart_krawczyk/out/n8_s1.txt` / `.json` (coordinates of all 20 classes); 60000 starts, seed 1, 56692
converged, 620 s on one core; every class hit >= 187 times, so the multistart saturates (all 20 first hit within the
first 131 starts).

## Verification
As F02 (single agent, correlated). Not done: an independent Krawczyk implementation (e.g. mpmath.iv or CAPD), a
certified symmetry check, ball-arithmetic proof of distinctness of the two nearly equal P values.

Red team 2026-10-04: 20/20 certified independently (mpmath.iv, different gauge); distinctness now certified: 190 pairs of interval P enclosures, 0 overlapping, min gap 7.64e-4; 28 controls (25 mutated inputs rejected incl. a 1e-8 shift, regular 8-gon and 7-gon+centre accepted, an equivalent copy detected as duplicate); float axis counts agree (18/2). Command: `cd red_team && python3 rt_krawczyk_mpiv.py ../work/A1_multistart_krawczyk/out/n8_s1.json ../work/A1_multistart_krawczyk/mz2019_P_values.json && python3 rt_controls.py`. Correlated evidence (same model family).

## Novelty
Novelty class (§10): rediscovery / stronger verification at most: existence of these classes was previously certified
or tested by MZ (S1, S3 §5). The new piece is only a public, re-checkable arb certificate list, which is not a
publishable unit.

## Caveats and open questions
Symmetric subclass counts per (a, p) were not tabulated (open for the next run; needed for the symmetric-class
listing target).

## Provenance
claude/jolly-faraday-ydip6g, 2026-10-04. Reproduce: `cd work/A1_multistart_krawczyk && python3 multistart.py 8 60000 1
out/n8_s1 && python3 compare.py` (about 10 minutes, one core). Private.

## Promotion
Not promoted.
