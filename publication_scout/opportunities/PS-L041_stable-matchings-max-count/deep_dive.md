# PS-L041 deep dive: maximum number of stable matchings, small n (high-ceiling probe, brief §8.5)

Run: 2026-10-03, branch claude/jolly-faraday-hmxakl. Every number below was re-read on 2026-10-03 from the OEIS
text format (copies in `literature/`) or recomputed in this folder, unless marked UNVERIFIED_FROM_MEMORY.

## 1. Frozen statement

OEIS A357269 (NAME, read 2026-10-03): "Maximum number of stable matchings in the stable marriage problem of order n."
DATA: 1, 2, 3, 10, 16 (keyword `more`). Comment: "Finding a(n) (denoted f(n) in the literature) is a research problem
posed by Knuth in 1976 and reiterated by Gusfield and Irving in 1989." Comment: "a(5)=16 was found by Eilers using a
MiniZinc constraint satisfaction model, showing previous lower bound of Eilers reported by Thurber to be exact."

Definitions (standard, complete strict preference lists): n men, n women, each with a strict total order on the other
side. A perfect matching mu is stable if no pair (m, w) has m preferring w to mu(m) and w preferring m to her partner.
M(n) = max over all (n!)^(2n) profiles of the number of stable matchings.

Probe targets (in decreasing ceiling): (a) M(6) exactly; (b) a certified order-6 instance with more than 48 stable
matchings (would refute the A357271 conjecture "a(6) ... conjectured to be exact"); (c) any instance for 7 <= n <= 12
beating the best published lower bound (table below). Anything at or below the published value is a reproduction, not a
result. No ambiguity in the statement was found (complete lists, no ties, equal numbers).

## 2. Prior-art audit (§12; 30-minute probe check, brief §8.5 step 2) — written before the search compute

Best known lower bounds as of 2026-10-03 (all re-read today; reproduced = we rebuilt the instance and counted it with
two independent counters, `reproduction/build_baselines.out`):

| n | best known | source (inspection) | instance reproduced here? |
|---|---|---|---|
| 5 | 16 (= M(5), exact) | A357269, Eilers 2022 MiniZinc, unpublished "in preparation" (OEIS full text) | no published instance file; we re-find one by search (A1) |
| 6 | **48** | A357271 (Thurber 2002 App. C); A351413 Latin dihedral example (OEIS full text) | yes, 48 (Latin example) |
| 7 | **81** (prev. 71) | Ong, Ang, Ho, Eilers, Marks, Buzi, IFoRE 2024 poster; OEIS file a357271_1.txt (2025) (full text of file) | yes, 81 |
| 8 | **268** | A357271 / A005154 (power-of-2 Latin, Irving-Leather recursion) (OEIS full text) | not rebuilt (formula value) |
| 9 | **365** (prev. 330) | Ong et al. 2025 file (full text) | yes, 365 |
| 10 | **1000** | A357271; A351413 / A065982 Latin (OEIS full text) | no |
| 11 | **1690** (prev. 1231) | Ong et al. 2025 file | yes, 1690 |
| 12 | **6472** | A357271 / A351413 (OEIS full text) | no |
| 13 | 7123; 15: 27059 | Ong et al. 2025 file | yes, 7123 and 27059 |

**The lead record's bounds for n = 7 and 9 (71, 330) are stale**: Ong et al. (2025) improved n = 7, 9, 11, 13, 15
by hill climbing; their file does **not** improve n = 6, 8, 10, 12, and A357271 states "a(6), a(8), a(10), a(12), and
a(16) are also conjectured to be exact." So an order-6 instance with > 48 would refute a stated (OEIS-level, not
peer-reviewed) conjecture, which a hill-climbing team with Eilers already attacked and failed to beat.

| step | done? | what was searched / read (inspection level, date) | finding |
|---|---|---|---|
| earliest relevant work | yes | Knuth 1976 Mariages Stables, research problem (metadata via OEIS refs, 2026-10-03) | origin of the question |
| strongest current work | yes | OEIS A357269, A357271, A351413, A368419, A069124, A069156 (full text, 2026-10-03); Ong et al. 2025 file (full text) | table above |
| papers citing the strongest work | partial | OpenAlex: Thurber 2002 has 25 citing works (metadata); citing list could not be fetched (OpenAlex daily budget exhausted) | BLOCKED partially |
| distinctive numbers searched | yes | web search "maximum number of stable matchings" order 6 / 48 / 2025-2026 (snippet) | nothing beyond OEIS |
| equivalent formulations | yes | "Latin marriage problem", "pseudo-Latin", "anti-phase templates", "rotation poset" (arXiv API, metadata/abstract) | Ishida 2026 (arXiv 2607.10306): group-template instances; bound sharp for order <= 5 and Klein group (abstract only); no claim for order 6 above 48 |
| recent preprints (24 months) | yes | arXiv API abs:"number of stable matchings" sorted by date; abs:"stable marriage" AND maximum (metadata) | no exact small-n paper since 2024 except Ishida 2026 (group templates) |
| theses | partial | Converse 1992 PhD thesis (OEIS ref only, not read); Biola 2023 project report (OEIS ref only) | not read (not online) |
| code and data | yes | OEIS b-files/links; Ong et al. instance file | instances rebuilt |
| author pages / errata | partial | Biola news page 2025 (full text): no n values; Eilers paper still "in preparation" in A357269 (rev. #30, May 2025) | no exact M(6) |
| negative results | yes | A357269 comment: order-5 Latin maximum is 14 < 16; A351413: Latin maxima 9 (n = 5), 48 (n = 6), 61 (n = 7) | Latin profiles are not extremal at n = 5 |
| source posing it verbatim | yes | A357269 comment quoting Knuth 1976 / Gusfield-Irving 1989 Open Problem #1 | quoted in §1 |
| competition | yes | Eilers + Biola group (Ong et al., 2024-2025) actively hill-climbing these bounds; Ishida 2026 on templates | moderate competition on lower bounds |
| assume solved: theses/surveys read | no | Gusfield-Irving 1989 and Manlove 2013 (not accessible); Thurber 2002 (ScienceDirect, not fetched) | UNVERIFIED |

Asymptotic context (metadata only, arXiv API 2026-10-03): Karlin, Oveis Gharan, Weber, arXiv:1711.01032 (c^n upper
bound); Palmer, Pálvölgyi, arXiv:2011.00915 ("At most 3.55^n stable matchings"; the lead record attributed 3.55^n to
KOW, which is wrong). The lower bound ~2.28^n via the power-of-2 recursion is UNVERIFIED_FROM_MEMORY (Irving-Leather 1986).

Openness label: `OPEN_CONFIRMED_AS_OF_20261003` for "is M(6) = 48?" (no source states M(6); OEIS A357269 has 5 terms,
keyword `more`), at OEIS/arXiv-metadata level; the citation-index forward check is incomplete.

## 3. Feasibility pilot (probe, brief §8.5 steps 3-5)

Verifier first: `verification/smp.py` (brute force over n! matchings; Gale-Shapley + rotation-lattice enumeration),
confirmed on every published instance (F01, `reproduction/build_baselines.out`). Then (details and parameters in
`work/SEARCH_LEDGER.md`):

* A1 annealing (C, `work/A1_backtrack_sa/sa.c`): re-finds M(4) = 10 and M(5) = 16 in seconds from random starts.
  n = 6: 22 completed restarts x 5M moves all end at 44 or 48, and every 48 has the dihedral-Latin structure (F02).
  n = 7: 85 (F03; 18 random-start restarts ended at 74-85) and 82 in a 12-second run; n = 9: 388 from the published 365 seed (F04). n = 8 (G(8) = 268 seed)
  and n = 11 (1690 seed): no improvement in short runs; n = 8 from a random start reached only 254 < 268, so annealing
  from random starts does not reach the structured even-order optima at n = 8.
* A2 regular-group exhaustive (F05): n = 6 max 48 (S3) / 28 (Z6); Z_p gives p.
* A4 CP-SAT: n <= 4 decided in < 1 s, n = 5 K = 16 found in ~80 s, n = 6 K = 49 (type (2,2,2)) UNKNOWN at 600 s.

Outcome of the probe: **signal** of the weak kind (certified objects beating the published best for n = 7 and 9, both
recounted by two independent counters; §9.6 steps 1-3 done in this run, step 4 left to the orchestrator), and **no
signal** for the headline question M(6).

## 4. Scores (0-5, each with one evidence sentence)

| criterion | score | evidence |
|---|---|---|
| Novelty opportunity | 3 | OEIS A357271 history (latest change May 2025) and arXiv/web searches on 2026-10-03 show 81 and 365 as the best order-7/9 bounds, and no M(6); the gap is real but the lower-bound slot is actively hill-climbed (Ong et al. 2025). |
| Significance (brief §8.2 scale) | 3 | Improving the order-7/9 lower bounds is "new values ... pushed past the published one" (scale 3); determining M(6) would be 5 (Knuth 1976 research problem, Gusfield-Irving 1989 Open Problem 1, quoted in OEIS A357269) but is not within reach. |
| Agent comparative advantage | 4 | A compiled annealer with a near-stability tie-breaker beat both odd-order bounds within minutes (F03: 85 > 81, F04: 388 > 365). |
| Verification strength | 5 | A claim is an explicit instance whose count is checked by brute force over all n! matchings in under a second for n <= 9 (`verification/check_claims.py`). |
| Compute feasibility | 4 | Lower bounds: minutes per order up to n = 9 on one core; exact M(6) is infeasible at this budget (CP-SAT UNKNOWN at 600 s for one of four cases, F02). |
| Data accessibility | 5 | Synthetic; published instances are in OEIS files (CC BY-SA). |
| Time to first falsifiable result | 5 | The first above-record instance (n = 7, 82) appeared after a 12-second run. |
| Path to minimum publishable unit | 2 | Small lower-bound gains are OEIS-update material; a note needs a family or much larger gains (Ong et al. published theirs only as a poster plus an OEIS file). |
| Prior-art saturation risk (5 = low) | 3 | Few papers, but an active group (Eilers, Biola) updates these exact bounds; their unpublished work might already exceed ours. |
| Venue fit | 2 | OEIS, J. Integer Sequences or a short arXiv note; not a strong venue on bound improvements alone. |
| Reproducibility | 5 | Two commands reproduce every count from plain-text instances using only the standard library. |
| Human-expert dependency (5 = low) | 4 | Counts are self-certifying; only the novelty check (unpublished Eilers/Biola results) needs a human contact. |

Lead class (brief §5.1): discovery expensive, verification cheap. Gates for track P: comparative advantage 4 >= 3,
verification 5 >= 3: pass. EV per run (ordinal): P(correct) is near 1 for the counts, P(novel) moderate (unknown
private results of the Eilers group); value is low (3) unless a family or an exact M(6) emerges; one or two runs
remain to turn this into an OEIS-ready table and a decision on M(6). Lower EV than a significance-5 target, but cheap.

## 5. Decision

Gates: safety pass (pure combinatorics); data ethics n/a; IP and employment: no issue (track P only); licenses: OEIS
CC BY-SA content is cited, not redistributed beyond short excerpts and data used for reproduction.

High-ceiling test (brief §5.1): M(6) passes the significance test (named open problem, cheap verification) but the
exact-value route failed this probe; keep it on the shortlist with the rotation-poset reformulation as the next idea.

**GO** (small): send F03/F04 to the red team; then at most one further run that either (a) pushes odd orders
(n = 11, 13, 15, and n = 7, 9 with longer runs) using an incremental counter and looks for a family, or (b) tries the
exact M(6) route via rotation-poset realizability. Kill criteria: see STATUS.md (rediscovery of >= 85 / >= 388 kills
the lower-bound line; no family and no exact progress after one more run means PARK as an owner OEIS-update item).
The M(6) question itself: **PARK** at this budget (no signal: nothing above 48 by three methods).
