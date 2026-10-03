# F04 The IOLab JSON instances round the Mankowska distances to 3 decimals; under the original distances no A-D best-known solution is strictly feasible

Opportunity: PS-L069 · Date found: 2026-10-03 · Label: `OBSERVED_PATTERN` · Track(s): O

## Claim
This is an exact, finite comparison of two data files. It is labelled conservatively because it is a data-hygiene
observation, not a research result.

The reference data are the original Mankowska et al. instance files: HHCRSP.zip, dated 05.05.2015, from the authors'
Halle research-data page, sha256 e588db2c.... Compared with them, the IOLab JSON (commit d4b8e9b) behaves as follows.

**Sets A-D (40 files).** Time windows, required services, skills, durations and min/max gaps all match exactly.
Distances do not: IOLab rounds the original 6-7-decimal values to 3 decimals. The maximum error is exactly 1/2000, over
91,740 entries.

**Best-known solutions under the original distances.** Re-checked in exact rationals, **0 of the 40 A-D IOLab
best-known solutions are feasible**. Each violates at least one travel-time constraint by less than 0.0005 (e.g. A1:
start 159.161 < required 159.16148). Costs move by less than 0.003.

**Sets E-G (30 files).** The originals store only coordinates. The IOLab matrices equal the Euclidean distances rounded
to 3 decimals: the maximum deviation is 0.000500 over 1,412,030 entries.

**Consequence.** Values printed to 0.1 and the open/closed status are unaffected. However, any "exact", "certified" or
"optimal" claim on this benchmark must name the instance version.

## Evidence
- Red-team scripts and outputs: `red_team/replication/orig_diff/diff_orig.py`, `diff_orig.out`, `diff_vns.py`,
  `diff_vns.out`.
- The finalizer re-executed `diff_orig.py` against the re-hashed zip (same sha256) and obtained identical output:
  `verification/orig_diff_rerun_finalizer.txt`, "BKS checked under original distances: 40, feasible: 0",
  `d_mismatch_beyond_round 0`, `numbers 91740`.

## Verification
- The A-D comparison was implemented once, by the red team, and re-executed once, by the finalizer. The re-execution is
  not an independent implementation.
- The E-G comparison was implemented and run once (red team).
- The arithmetic is exact (Fraction).
- Correlated-agent caveat: all runs were done by agents of the same model family.

## Novelty
Novelty class (§10): rediscovery. The rounding is a property of a public file; no source was found that documents it,
but nothing was searched specifically, and no novelty is claimed.

## Caveats and open questions
- We do not know which version Kummer et al. (S1's MILP LB column) or S4 used.
- The IOLab README was not checked for a statement about the rounding.

## Provenance
Found by the red team on 2026-10-03 (claude/jolly-faraday-03q2px) and recorded as a finding by the finalizer.
Reproduce: unzip HHCRSP.zip, then from `red_team/replication/orig_diff/` run
`python3 diff_orig.py <unzipped> ../../../work/data/instances_mankowska ../../../work/data/solutions_iolab_mankowska`.

## Promotion
Not promoted (a candidate one-line note for a track-O release of the checker, if the owner ever wants one).
