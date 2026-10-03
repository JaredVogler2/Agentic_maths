# F05 Exhaustive search over profiles invariant under a regular group action (orders 3-7)

Opportunity: PS-L041 · Date found: 2026-10-03 · Label: `OBSERVED_PATTERN` · Track(s): P

## Claim
Consider profiles invariant under a group G of order n acting regularly and simultaneously on men and women (man g's
list is g*L, woman g's list is g*W for fixed lists L, W; WLOG L starts with e). Exhaustive enumeration (search code,
all (n-1)! * n! pairs (L, W)) gives the maximum number of stable matchings:

| n | G | profiles | max | multiplicity of max |
|---|---|---|---|---|
| 3 | Z3 | 12 | 3 | 2 |
| 4 | Z4 | 144 | 8 | 2 |
| 4 | Z2xZ2 | 144 | 10 | 6 |
| 5 | Z5 | 2880 | 5 | 24 |
| 6 | Z6 | 86400 | 28 | 2 |
| 6 | S3 | 86400 | 48 | 12 |
| 7 | Z7 | 3628800 | 7 | 720 |

So within this symmetric class the order-6 maximum is the known 48 (attained by the S3 = D3 template, matching the
A351413 dihedral Latin example), and for prime n the maximum observed is n (each Z_p-invariant profile has at most p
stable matchings for p = 3, 5, 7). Observed by computation; the prime-order pattern is a conjecture for general p.

## Evidence
`work/A2_group_symmetric/grp.c`; outputs `grp_6_cyc.out`, `grp_6_dih.out`, `grp_7_cyc.out` (with histograms) and
best instances `best_<n>_<group>.txt` (recounted by `verification/verify_all.py` V4 with both independent counters).

## Verification
The best instance of each run is recounted by both Python counters (V4). The histogram counts themselves rely on the
search code only (not independently re-run). Correlated-evidence caveat applies.

## Novelty
Ishida 2026 (arXiv:2607.10306, abstract only) studies "regular anti-phase templates" P(G, A) built from regular group
actions, proves an "n stable matchings iff each adjacent quotient generates the group" criterion and a subgroup-index
lower bound sharp for orders <= 5. Our class (arbitrary L and W, not only anti-phase) contains theirs; the prime-order
observation is plausibly implied by or close to that paper. Novelty class (§10): not claimed (probably rediscovery /
consequence of Ishida 2026; full text not read).

## Caveats and open questions
Groups of order 8 (5 groups) were not enumerated (7! * 8! = 2e8 profiles each, too slow for this run).

## Provenance
PS-L041 probe agent, 2026-10-03. Reproduce: `cd work/A2_group_symmetric && gcc -O3 -o grp grp.c && ./grp 6 dih x.txt`.
Disclosure status: private.

## Promotion
Not promoted.
