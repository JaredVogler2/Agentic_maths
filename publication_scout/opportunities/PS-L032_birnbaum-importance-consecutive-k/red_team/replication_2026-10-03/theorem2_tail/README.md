Independent replication of the PS-L032 Theorem 2 tail bound (2026-10-03). See ../../REPLICATION_2026-10-03_theorem2-tail-bound.md.
- tail_mp.py   : rigorous constants without python-flint (mpmath.iv + Smith root enclosure + exact-integer phi bracket) -> tail_mp_3-40.log
- scan.mjs     : exact BigInt scan in Node (prefix-max formulation + brute-force cross-check n<=400) -> scan_F.log, scan_C.log
- controls.py  : k=2 control, bound-validity on exact gaps, two mutations -> controls.log
- ties.py      : strict vs non-strict reading of >c -> ties.log
- compare_certs.log, compare_scan.log : row-by-row comparison with the committed certificates
