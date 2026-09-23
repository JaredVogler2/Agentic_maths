# P01 Research Dossier — Baillie–PSW pseudoprime
Status checked 2026-09-23: UNSOLVED in FrontierMath Open Problems.

## Exact target
Find an odd composite n>1 that simultaneously passes (i) the strong Fermat/Miller–Rabin probable-prime test to base 2 and (ii) the strong Lucas probable-prime test using the standard Selfridge parameter selection. A submission can be n represented by two nontrivial factors y,z with yz=n. FrontierMath states no composite passing the combined test is known and none exists below 2^64.

## Why computationally attractive
Acceptance is extremely cheap compared with discovery: multiplication certifies compositeness and exact modular arithmetic checks both probable-prime components. Search should therefore focus on algebraically constrained families rather than scanning consecutive integers.

## Known information
OEIS A217255 is the sequence of strong Lucas pseudoprimes using Selfridge Method A. Its early terms include 5459, 5777, 10877, 16109, 18971, 22499, ... . These pass the Lucas component but are not BPSW counterexamples. OEIS links Baillie & Wagstaff (1980), pseudoprime tables, and implementation references.

The FrontierMath problem statement explicitly uses arbitrary precision and requires factor1,factor2 >1.

## Agent implications
Use exact implementations of Jacobi symbols, Selfridge D selection and Lucas sequences. Validate against A217255. Search structured strong-base-2 pseudoprimes and impose Lucas constraints, or reverse the direction. Factor-structure/order constraints and CRT/Carmichael-style constructions are preferable to raw enumeration.

## Sources
- Samaritan Research, "A Baillie–PSW Pseudoprime" (2026): https://samaritan-research.org/frontiermath/open-problems/baillie-psw
- OEIS A217255, Strong Lucas pseudoprimes: https://oeis.org/A217255
- Baillie & Wagstaff, "Lucas Pseudoprimes", Mathematics of Computation 35 (1980), 1391–1417.
