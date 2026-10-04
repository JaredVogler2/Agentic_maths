# PS-L048 reproduction (2026-10-04)

Sources: Bui arXiv:2412.20143 v1; Bui arXiv:2511.00461 v2 (TeX source, e-print fetched 2026-10-04, sha256 of
fewtwigs.tex in literature/source_hashes.sha256); OEIS A001168 b-file, A071356.

| item | result | script / output |
|---|---|---|
| 2+2sqrt2 (2412.20143) | GF coefficients = recurrence (n <= 40); radius (sqrt2-1)/2 exact (sympy); growth 2+2sqrt2 | work/A0_reproduce/repro_2plus2sqrt2.py/.out |
| lambda <= 4.63 (2511 Sec. 2) | 6/6 inequalities hold exactly | work/A0_reproduce/check_bui_certs.py/.out |
| lambda <= 4.5238 (2511 Sec. 4) | 17/17 hold exactly (5 with equality) | same |
| threshold of Bui's 17-type system | about 4.52354 (float, uncertified) | work/A1_initial_terms/threshold_baseline.out |
| A001168, n <= 18 | identical to OEIS b-file | work/A2_enum/hist18.txt; check in check_lemmas / check_cert |
| Bui's inequalities at n <= 18 | 468 instances, 0 violations | work/A2_enum/check_lemmas_n18.out |

Implementation: Python 3.11.15, sympy 1.14.0, numpy 2.4.6, fractions.Fraction; C enumerator compiled with gcc 13.3.0
-O2 (binary not kept). Hardware: shared 4-CPU container, 1 core used. Runtime: enumeration n <= 18 10 min 48 s;
everything else < 4 min each. No randomness. Exact-arithmetic policy: every claimed inequality checked with
Fraction/sympy rationals; floats used only to *find* certificates and to explore thresholds.
Discrepancies: none (only the harmless typo G(l)g(m) in 2412.20143 eq. (1)).
Strength: strong enough to build on (the certificates are exact; the counts match OEIS where comparable and a second
algorithm for n <= 12).
