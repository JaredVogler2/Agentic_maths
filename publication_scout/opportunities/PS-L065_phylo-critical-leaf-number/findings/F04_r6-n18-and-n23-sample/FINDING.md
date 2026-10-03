# F04 Pilot probes at the tight values: no counterexample to n_6 = 19 / n_7 = 22 in samples at n = 23 (r = 6) and n = 27 (r = 7)

Opportunity: PS-L065 · Date found: 2026-10-03 · Label: `OBSERVED_PATTERN` · Track(s): P

## Claim (sampled, not exhaustive)
The first value at which Conjecture 7.1 (S1) could fail "for a counting reason" is the tight value n = 4r-1, where
m = 4 characters must each distinguish exactly r-1 internal edges (n-3 = 4(r-1)). For r = 4, 5 the tight value
(n = 15, 19) is fully definable (F01). Probes:

| r | n | m | tight | trees tested | how chosen | definable (closure certificate) | tries needed |
|---|---|---|---|---|---|---|---|
| 6 | 23 | 4 | yes | 400 | uniform random labelled trees (seed 1001) | 400 | 1 for all |
| 6 | 23 | 4 | yes | 200 | adversarial: the 200 shapes with most internal-3-star centres (8-9) and snowflake centres among 15377 distinct pendant-insertion shapes (seed 7) | 200 | 1 (194), 2 (5), 3 (1) |
| 7 | 22 | 4 | no | 200 + 100 | uniform random + adversarial (7-9 three-star centres) | 300 | <= 2 |
| 7 | 27 | 4 | yes | 60 | adversarial (9-10 three-star centres) | 60 | small |
| 6 | 18 | 3 | yes | 2410 (all shapes) | exhaustive list, random search only (100 tries) | 2213; 197 unresolved = all 159 snowflake shapes + 38 non-snowflake shapes with 6-7 three-star centres | n/a |

Interpretation: at n = 3r+1 and beyond, defining sets were found immediately for every tested tree, including the
most "branchy" shapes, which are the ones that obstruct at n = 3r (F03). This is weak (sampled) evidence for
Conjecture 7.1 at r = 6, 7. There are 114796 shapes at n = 23 (OEIS A000672 value as recalled; not yet enumerated
here), so the tight case r = 6 is NOT settled.

## Evidence
`work/results/r6_n23_sample400_s1.jsonl`, `work/results/r6_n23_targeted.jsonl`, `work/results/r7_n22_*.jsonl`,
`work/results/r7_n27_targeted.jsonl`, `work/results/r6_n18.jsonl.gz`; generators `work/search.py` (sample mode),
`work/targeted.py`; tree pickles hashed in `work/pickle_hashes.sha256`.

## Verification
10 of the 200 adversarial n = 23 certificates re-checked by the independent verifier (all confirmed; dropping a
character rejected) — `verification/independent_and_n23.log`. Correlated verification caveat applies.

## Novelty
Pilot data only; no novelty claim.

## Caveats and open questions
The adversarial heuristic (maximize internal-3-star centres) is a guess at what makes trees hard; a better probe is
the full enumeration of n = 21, 22, 23 shapes (estimated ~16, ~45, ~120 CPU-minutes with the current code).

## Provenance
Agent session 2026-10-03, PS-L065 pilot. Reproduce: `cd work && python3 targeted.py 23 200 20000 7 && python3 search.py 6 23 300 1 0 200 targeted`.
Private.

## Promotion
Not promoted.
