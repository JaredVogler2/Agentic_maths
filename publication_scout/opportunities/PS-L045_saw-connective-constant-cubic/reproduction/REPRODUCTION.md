# PS-L045 reproduction: Pönitz–Tittmann (2000) Table 2, memory-k constants mu(d,k)

- Source: A. Pönitz, P. Tittmann, Electron. J. Combin. 7 (2000) #R21, Table 2 and abstract (full text read 2026-10-03).
- Quantity: mu(d,k) = growth rate of walks on Z^d with no loop of length <= k (w_i != w_j whenever 0 < j-i <= k).
  It does not depend on the automaton used to compute it, so any exact automaton must reproduce Table 2.
- Implementation: `work/A1_pt_automaton/build.cpp` (C++17, g++ 13.3 -O2). State = shortest suffix of the walk whose
  first vertex can still be closed into a loop of length <= k under the Manhattan relaxation (PT's practical rule),
  quotiented by the 2^d d! signed axis permutations. Power iteration in double; exact integer Collatz–Wielandt
  certificates (upper: `build.cpp` / `repair.cpp`, denominator 2^24; lower: `lowcert.cpp`, denominator 2^30).
- Hardware: shared 4-CPU Linux VM, 1 core per job, 15 GB RAM. Runtimes: d=3 k=14 4 s, d=3 k=16 117 s
  (13.0M states, peak about 1.2 GB), d=2 k=22 67 s (11.8M states).
- Exact-arithmetic policy: acceptance only through integer certificates checked by `verification/check_cert.py` and
  `verification/check_lower.py` (Python ints / overflow-guarded int64). Floating point is used only to find vectors.

| d | k | PT Table 2 | this work, power-iteration bracket | certified (exact) | agrees? |
|---|---|---|---|---|---|
| 2 | 4..22 (10 rows) | 2.8312 2.7756 2.7445 2.7248 2.7113 2.7014 2.6939 2.6880 2.6832 2.6792 | 2.831177 2.775591 2.744458 2.724799 2.711252 2.701374 2.693849 2.687924 2.683139 2.679193 | upper certs for all k (RESULTS_SUMMARY.txt) | yes, every PT value is our value rounded up at the 4th decimal |
| 3 | 4..14 (6 rows) | 4.8646 4.8075 4.7780 4.7599 4.7476 4.7387 | 4.864537 4.807411 4.777970 4.759838 4.747525 4.738631 | 4.7386306999 <= mu(3,14) <= 4.7386308312 | yes (rounded up) |

Discrepancy: PT's abstract gives the 2D bound as 2.679192495 (k = 22). We certify mu(2,22) >= 2876761149/2^30 =
2.6791925998 (exact lower certificate), so 2.679192495 is below mu(2,22) and is not what their method proves; their
4-decimal Table 2 value 2.6792 is fine. See finding F04.

Further checks: f_k(n) from the automaton equals OEIS A001412 / A001411 (SAW counts, b-files fetched 2026-10-03) for
all n <= min(k+1, 16) and first differs at n = k+2, as it must; an independent Python window automaton
(`verification/independent_window.py`, no trimming, no symmetry) reproduces counts and mu(d,k) for (3,4), (3,6),
(2,8), (2,10). Strong enough to trust the extension to k = 16.
