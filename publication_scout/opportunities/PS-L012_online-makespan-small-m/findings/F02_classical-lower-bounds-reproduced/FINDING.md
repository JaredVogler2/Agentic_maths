# F02 Classical lower bounds reproduced by an exact discretised adversary search

Opportunity: PS-L012 · Date found: 2026-10-04 · Label: `REPRODUCED_BASELINE` · Track(s): P

## Claim
Computationally certified (finite adversary trees, exact integer OPT): every deterministic online algorithm for
online-list P||Cmax has competitive ratio at least 3/2 (m = 2), 5/3 (m = 3), 17/10 (m = 4) and 17/10 (m = 5).
The m = 2, 3 values equal the known tight values 2 − 1/m (Faigle–Kern–Turán 1989); the m = 4, 5 trees are the
Faigle–Kern–Turán sequence (m jobs of 2, m jobs of 5, then jobs of 10), a grid approximation of their
1 + 1/sqrt2 ≈ 1.7071 bound. All are weaker than the published bounds for m ≥ 4 (F01): baseline, not an improvement.

## Evidence
`work/A1_minimax/game.cpp` (memoised AND/OR search; adversary sizes 1..G, at most N jobs, optionally non-decreasing;
OPT by branch and bound), trees `work/A1_minimax/t_m2.json`, `t_m3.json`, `t_m4_17_10.json`, `t_m5_17_10.json`,
hashes in `work/A1_minimax/manifest.sha256`.

## Verification
`work/A1_minimax/check_tree.py` (independent: Python, OPT by a forward DP over sorted load vectors, no shared code)
replays each tree against all m machine choices at every request: output `work/A1_minimax/check_tree.out`
(request nodes visited 5 / 106 / 1601 / 39326; algorithm branches checked 10 / 318 / 6404 / 196630; all VALID).
Negative controls rejected: ratio raised to 17/10 on the m = 3 tree (false W leaf), mutated job size in the m = 4
tree (missing child). Agent-only verification (same model family): correlated evidence.

## Novelty
Novelty class (§10): rediscovery (reproduction of known bounds; counts only as a baseline).

## Caveats and open questions
Rational grids cannot reach irrational bounds (1 + 1/sqrt2, sqrt3) exactly; the published 1.7310 (m = 4,
CvVW 1994) was not reproduced (see F03).

## Provenance
Run claude/jolly-faraday-yp0iq0, 2026-10-04. Reproduce: `bash work/A1_minimax/run_all.sh` (seconds, 1 core).
Disclosure status: private.

## Promotion
Not promoted.
