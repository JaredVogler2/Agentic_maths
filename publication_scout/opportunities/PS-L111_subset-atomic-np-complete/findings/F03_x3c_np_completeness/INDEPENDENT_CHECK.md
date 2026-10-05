# Independent finite check

Executed 2026-10-04 in a separate Python implementation.

Coverage:
- all covering 3-uniform set families for universe sizes 3, 4 and 5;
- deterministic random sample of 10,000 3-uniform families for universe size 6 (discarding families that fail to cover U).

Total valid X3C instances tested: **10,335**
- exact-cover YES: **7,325**
- exact-cover NO: **3,010**
- reduction failures: **0**

Checks included exact subset enumeration for X3C truth, exact verification of the constructed A-atom witness on YES instances, and the structural twin argument excluding every non-A singleton anchor.

This is falsification support only; correctness rests on THEOREM.md.
