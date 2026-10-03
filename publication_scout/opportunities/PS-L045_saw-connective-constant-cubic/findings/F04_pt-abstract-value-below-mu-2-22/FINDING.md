# F04 The 9-digit Z^2 value 2.679192495 in Pönitz–Tittmann's abstract is below their memory-22 constant

Opportunity: PS-L045 · Date found: 2026-10-03 · Label: `CANDIDATE_COUNTEREXAMPLE` · Track(s): P

## Claim
Exact integer certificates give 2876761149/2^30 = 2.6791925998 <= mu(2,22) <= 44949396/2^24 = 2.6791927814,
where mu(2,22) is the growth constant of square-lattice walks with no loop of length <= 22, the quantity PT (2000)
compute for their 2D bound. PT's abstract states "The upper bound in dimension two is 2.679192495", which is
1.05e-7 below our certified lower bound, so it is not an upper bound for mu(2,22) and is not established by their
method (it under-shoots by about 1.5e-7; a non-converged power iteration from below is a plausible cause, not checked).
PT's Table 2 value 2.6792 is correct. The value 2.679192495 is repeated as "the best upper bound" by Couronné (2022,
S2) and MathWorld (fetched 2026-10-03). The inequality mu(Z^2) <= 2.679192495 itself remains TRUE (because
mu(Z^2) <= 2.6624 by S2), so the consequence is only bibliographic.

## Evidence
`work/A1_pt_automaton/RESULTS_SUMMARY.txt` (d=2 k=22: 11,778,632 states, power bracket 2.679192649407..416);
`verification/check_lower_d2k22.out` (11,778,632 rows, PASS, 2/2 negative controls rejected);
`verification/check_cert_d2k22.out` (upper, PASS, 3/3 negative controls).

## Verification
Same builder as F02/F03; all other PT 2D entries agree (F02). Counts agree with OEIS A001411 for n <= 16.
Independent algorithm-level check at k = 22 not done (window automaton infeasible); one implementation family.

## Novelty
Novelty class (§10): correction of a published claim (minor, 9th-digit level; the 4-digit table is right).

## Caveats and open questions
Could PT's k = 22 count a different set of walks? Their definition (Sect. 1: walks with no loop of length k or less)
is the one used here, and their k = 4..20 values all match ours, so this is unlikely.

## Provenance
claude/jolly-faraday-tnc5k0, 2026-10-03. Reproduce: `./build 2 22 out/d2k22 && ./lowcert out/d2k22 out/d2k22_vec.bin 2876761149`.

## Promotion
Not promoted (a footnote in any F03 note).
