# F04 The published ZZ polynomial of C44 isomer 44:38 (Witek–Kang 2020) has a spurious x³ term

Opportunity: PS-L077 · Date found: 2026-10-03 · Label: `VERIFIED_FINITE_RESULT` · Track(s): P, O

## Claim
Computationally certified. Witek & Kang, "ZZ polynomials for isomers of (5,6)-fullerenes Cn with n = 20–50", Symmetry
12 (2020) 1483, list for "C44 38 D3d" the Zhang–Zhang (Clar covering) polynomial 765 + 888x + 267x² + x³, which implies
Clar number 3. The correct polynomial is **765 + 888x + 267x²** (Clar number 2). There is no Clar cover with three
hexagons: all 76 triples of pairwise disjoint hexagonal faces leave a graph with no perfect matching.

## Evidence
`verification/zz_poly.py`: brute-force ZZ polynomial (sum over disjoint hexagon sets of the number of perfect
matchings of the remainder, counted by exact recursion). Inline run log in `LOG.md` (2026-10-03). The isomer is
identified by its canonical spiral 1 2 3 5 7 9 17 19 21 22 23 24 (rank 38) and |Aut| = 12. The coefficients c0, c1, c2
agree with the published ones, which confirms it is the same graph. Using all 6-cycles instead of faces gives the same
polynomial, since the graph has no non-facial 6-cycle.

## Verification
CP-SAT, brute force (`verification/clar_bruteforce.py`) and the definition-level verifier all give C = 2 (F01).
Fowler et al. (ADAM 9 (2026) #P1.02, Fig. 1) independently report C(44:38) = 2 and K = 765. They also note that
Ahmadi et al. 2016's minimum 3 for n = 44 is wrong, but they do not mention Witek–Kang.

## Novelty
Novelty class: **correction of a published claim** (minor). It is implied by Fowler et al.'s value C(44:38) = 2, but
the Witek–Kang table entry itself has not been flagged anywhere we found. We scanned the other Witek–Kang entries
(`verification/scan_witek_kang.py`, output `scan_witek_kang.out`): 810 of the 812 isomers with n ≤ 50 parsed from the
PDF text, and the Clar number implied by each polynomial's degree equals our CP-SAT value for all of them except
44:38. (Two entries did not parse, probably because of line wraps.)

## Caveats and open questions
The cause is unknown (a typo, or a bug in ZZPolyCalc). The 2024 follow-up (n = 52..70) agrees with us exactly.

## Provenance
PS-L077 discovery agent, 2026-10-03. Reproduce: in `verification/`, run
`python3 -c "import subprocess;from clar_bruteforce import parse_planar_code;from zz_poly import zz;G=parse_planar_code(subprocess.run(['../work/buckygen/buckygen-1.1/buckygen','-d','44d'],capture_output=True).stdout);print(zz(G[79]))"`
→ `[765, 888, 267]`. Private.

## Promotion
Not promoted (a remark in the F01 note).
