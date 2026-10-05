# F05 Hand re-derivation of every proof step found no gap; the only remark is that the Table 5 magnitude exponents are loose (valid) upper bounds

Opportunity: PS-L018 · Date found: 2026-10-04 · Label: `OBSERVED_PATTERN` · Track(s): P

## Claim
- **Re-derived steps.** These steps of arXiv:2609.28751v1 were re-derived by hand on 2026-10-04:
  - Lemma 1;
  - Lemma 2 (guard and charge placement);
  - the compaction bound (21);
  - Lemma 3 (suffix condition (22) and its converse slot assignment);
  - Lemma 4 (insert A_g and remove a lower-rank job; the saving bound U L - V(2M+1)P > F_sum);
  - Lemma 5 (rank forcing rho_g = g; mixed-to-B conversion saving (24));
  - Proposition 1;
  - the edge-cost algebra (25)-(28), including the cancellation of the linear mode terms;
  - (29)-(31) and Theorem 1 (both directions; threshold integrality; d_j >= r_j + P);
  - Lemma 6 and Lemma 7;
  - the phase-averaging argument of Theorem 2, with delta_j(a_i) + delta_i(a_j) = p when a_i != a_j;
  - Proposition 3.
- **No gap.** We found no logical gap. That is a negative result for the audit's goal of finding a flaw.
- **The only remark: Table 5 exponents are not tight.** For the complete graph K_n, n = 5..80, the observed growth is
  log_n P ~ 7.2, log_n H ~ 9.2, log_n K ~ 18.9 and log_n Q ~ 5.0. The paper states O(n^16), O(n^18), O(n^28) and
  O(n^14). These are valid upper bounds, so this is not an error and does not affect strong NP-hardness.
- **K bits.** The bit length of K is 43 at n = 5 and 120 at n = 80.

## Evidence
`deep_dive.md` §3; `work/A1_reduction_audit/results/magnitudes.txt`.

## Verification
- The proof reading was done by a single agent, so it is weak evidence and correlated with the computational checks
  (same reader).
- The magnitudes are exact integer computations.

## Novelty
Novelty class (§10): rediscovery (no new content). The reading is recorded so that the next reviewer does not repeat it.

## Caveats and open questions
A human expert in scheduling complexity should read Proposition 1 and Lemma 4 independently. Agent reading is not a
substitute.

## Provenance
claude/jolly-faraday-q88f9i, 2026-10-04.

## Promotion
Not promoted.
