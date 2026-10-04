# F03 S1 Table 1, n = 12, k = 15: the printed average 12.51 is inconsistent with the stated sampling model

Opportunity: PS-L017 · Date found: 2026-10-04 · Label: `OBSERVED_PATTERN` · Track(s): P

## Claim
S1 Table 1 reports the average of r_II = 100 |V_II|/|V_I| over random instances "randomly generated from set
{1, 2, ..., 99} without repetition", for n = 6..16 and k = 5 or 15 instances.

Under that model, with exact |V_II| for 20,000 random instances per n (n in the examples' convention, which reproduces
the table's odd/even pattern), the published entry r_II(15) = 12.51 at n = 12 is not plausible:
- the sampling mean is 21.66 (pool {1..99}) or 22.12 (pool {2..99}), with sd 3.75 / 3.27;
- in 10^6 Monte Carlo resamples of 15-instance means, none was <= 12.51 in either pool.

The other 21 cells are consistent. The next most extreme is n = 16, k = 15 (13.63), with P = 3.4e-3 (pool {1..99}) and
1.3e-4 (pool {2..99}). That is weak after allowing for 22 cells.

This is a statistical observation, not a certified contradiction: S1's instances and random generator are not
published. A transposition typo (21.51) would fit our mean, but that is speculation.

## Evidence
- `work/A1_exact_enum/table1_all.py`, with outputs `table1_all_pool1.txt` (seed 4242) and `table1_all_pool2.txt`
  (seed 4343).
- `table1_tail.py` → `table1_tail_pool1.txt` (independent seed 777: 0/200,000).
- `table1.py` → `table1_pool1_99.txt` (K = 1,000, z = −9.3).
- Exact counts come from `venum`, whose |V_II| agrees with the literal (17)/(18) formulas in `pdef.py` on 990
  instances and on Examples 1-5.

## Verification
- The |V_II| counts are exact.
- The p-values are Monte Carlo estimates from an empirical distribution of 20,000 instances, and may underestimate
  extreme tails.
- Agent-only check.

## Novelty
Novelty class (§10): correction of a published claim. It is a candidate only, and minor: it concerns an illustrative
average, not a theorem.

## Caveats and open questions
- The authors may have used a different generator or a different n convention for this row. Their k = 5 runs at n = 12
  (18.44, P = 0.04 / 0.015) are also low.
- Only the authors can settle it. Contacting them is an owner decision (§3.4), and probably not worth it alone.

## Provenance
claude/jolly-faraday-q88f9i, 2026-10-04. Reproduce: `python3 work/A1_exact_enum/table1_all.py 4242 20000 1 1000000`.

## Promotion
Not promoted (too small for a unit of its own; could be a remark in a note).

## Red-team update (integrated 2026-10-04 by salvage run claude/jolly-faraday-yp0iq0)
The q88f9i red team replicated the anomaly independently (Rust, exact |V_II|, 200k instances at n <= 12; FFT tail
probabilities ~5e-15 / 9e-17; `red_team/replication/rt_table1_stats.txt`). Correction: "the other 21 cells are
consistent" should read "20 consistent; n = 16, k = 15 (13.63) borderline, z = -2.8 to -3.8 depending on the pool
(after a x44 multiplicity correction p = 0.14 / 0.005)". Label unchanged (`OBSERVED_PATTERN`, statistical only).
