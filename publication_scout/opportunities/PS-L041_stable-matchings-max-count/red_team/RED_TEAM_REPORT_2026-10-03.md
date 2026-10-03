# PS-L041 red team and independent replication report, 2026-10-03

Role: red team plus independent replicator (brief §9.4). Agent: Claude (AI), the same model family as the
discovery agent, so agreement between us is **correlated evidence**, not independent human confirmation.
I did not read the discovery's search or verifier code (`work/`, `verification/`, `reproduction/*.py`). The only
discovery files I read were the instance files, the stable-matching listings, the OEIS text copies, opportunity.json,
STATUS.md and the F03 FINDING.md tail. No git commands were run and no public actions were taken.

## Verdict

**SURVIVES.** F03 (order 7: exactly 85 stable matchings, plus 83 for the superseded instance) and F04 (order 9: exactly
388) are confirmed by two new counters that use different algorithms. Neither counter shares code with the discovery.
The statement matches A357269. The literature search, capped at 30 minutes, found no earlier order-7 instance with at
least 85 or order-9 instance with at least 388. I recommend level 4 ("survived adversarial attack") and leave the
decision to the orchestrator. I have changed no labels.

## 1. Independent recount

Code (all in `red_team/`):
* `rt_count.py`: a depth-first assignment of men to women that prunes any partial matching which already has a
  blocking pair among the people assigned so far. The pruning is exact, because such a pair still blocks in every
  completion. It also contains `is_stable_full` (the plain definition checked over all n² pairs) and its own parser
  for the raw Ong et al. "a,b" pair tables in the OEIS file. It does not use the discovery's converted instance files.
* `rt_brute.c`: C brute force over all n! perfect matchings (next_permutation), testing every pair. It prints how many
  matchings it checked.
* `rt_checks.py` (output `rt_checks.out`, 0 FAILS), `rt_calib_n3.py` (output `rt_calib_n3.out`), `rt_zp.py` (output `rt_zp.out`).

Stability definition used (Gale and Shapley 1962; Knuth 1976): n men and n women, each with a complete strict
preference list. A perfect matching is stable iff no man m and woman w who are not matched to each other both strictly
prefer each other to their assigned partners.

| object (sha256 prefix) | claimed | DFS counter | C brute force (matchings checked) |
|---|---|---|---|
| F03 `instance_n7_85.txt` (91b7d160) | 85 | 85 | 85 (5040) |
| F03 `instance_n7_83_superseded.txt` (1c7c6ae9) | 83 | 83 | 83 (5040) |
| F04 `instance_n9.txt` (6250a9a2) | 388 | 388 | 388 (362880) |
| Ong 2025 order 7, parsed from the raw OEIS pair table | 81 | 81 | – |
| Ong 2025 order 9, same | 365 | 365 | – |
| Ong 2025 order 11, same | 1690 | 1690 | – |

Further checks, all passing:
* **Calibration.** On 300 random instances with n = 2..6, the DFS counter and the brute-force definition agree
  exactly. An exhaustive scan of all 6^6 = 46656 order-3 profiles gives a maximum of 3, which is M(3) = 3 (A357269).
* **The listings match exactly.** The discovery's files `instance_n7_85_stable_matchings.txt` (85 lines) and
  `instance_n9_stable_matchings.txt` (388 lines) are the same sets as the ones I enumerated. Each listed matching
  passes the full O(n²) stability test.
* **Role-swap invariance.** Swapping men and women leaves the counts at 85, 83 and 388.
* **Format and transposition attack.** Each input line is checked to be a permutation of 1..n. If the files are
  misread as ranking tables (row m, column w = rank), the counts become 6, 2 and 6. So the claimed counts hold only
  under the preference-list reading, and that is the format each file header declares. The published 81, 365 and
  1690 came out right from the raw "a,b" pair tables, which confirms that I read the Ong et al. convention correctly
  ("Man 3 ranks Woman 4 as his 1st choice, and she ranks him as her 5th choice").
* **Negative controls.** Swapping the partners of any two men in a stable matching (1785 mutants for n = 7, 13968 for
  n = 9) never produces a stable matching outside the enumerated set, so the enumeration is complete with respect to
  these neighbours. Fifty random single-transposition mutants of each instance all change the count (50/50 for both).
  The identity matching is correctly rejected as unstable.
* **No precision issues.** The work is exact integer combinatorics; no floating point affects the counts.
* **Provenance of F04.** Compared with the Ong n=9 instance, 56/81 of the men's rank entries and 25/81 of the women's
  rank entries differ. F04 is therefore a genuinely different instance that was seeded from the published one, as the
  discovery stated.

## 2. Statement fidelity

A357269 (full text, 2026-10-03): "Maximum number of stable matchings in the stable marriage problem of order n";
"Finding a(n) (denoted f(n) in the literature) is a research problem posed by Knuth in 1976 and reiterated by
Gusfield and Irving in 1989." The standard model is n men, n women, complete strict lists, with stability meaning no
blocking pair. That is exactly the model I counted. An explicit instance with exactly k stable matchings proves
M(n) ≥ k. The comparison values are A357271, rev #23 (May 26 2025), which gives a(7)=71 and a(9)=330 and
points to the Ong et al. 2025 file (lb(7)=81, lb(9)=365). The OEIS draft pages for A357271, A357269 and A351413
show "No pending changes" as of 2026-10-03. The statement is faithful.

## 3. Hidden assumptions and other targets

* **CP-SAT symmetry argument (target 5).** The argument is correct. Suppose a pair (m,w) lies in every stable
  matching. Deleting it maps each stable matching injectively to a stable matching of the order-(n-1) instance,
  because any blocking pair in the reduced instance would also block in the original. So the count is at most M(n-1).
  If K > M(n-1), there are no fixed pairs. Each man's partner in any stable matching lies between his man-optimal and
  woman-optimal partners in the lattice, so M_z(m) ≠ M_0(m) for every m: a derangement. Relabelling the women gives
  M_0 = id. Relabelling men and women by the same permutation σ keeps M_0 = id and conjugates the derangement, so only
  its cycle type matters. Caveat: only cycle type (2,2,2) was run, and it returned UNKNOWN. Nothing about M(6) is
  claimed, and this run did not check proof logs.
* **F05 (target 6).** I re-derived it for p = 3 and p = 5 by enumerating all p!·p! Z_p-invariant profiles (action
  m→m+g, w→w+g). The maxima are 3 and 5, with histograms p=3 {1:12, 2:18, 3:6} and p=5 {1:2880, 2:6000, 3:4200,
  4:1200, 5:120}. I did not check p = 7 (25.4M profiles). This fits the Ishida 2026 abstract (arXiv:2607.10306: "the
  stable set has size n if and only if each adjacent quotient generates the group"). F05 is plausibly a consequence of
  that paper, so it stays OBSERVED_PATTERN with no novelty claim.
* **Significance and signal wording.** STATUS.md calls this a §9.6 "high-value signal" while it also rates the
  significance "about 3". §9.6 reserves "signal" for questions of significance 4–5. The certified-object criterion is
  met, but the improvements are small (+4 at n=7, +23 at n=9). The orchestrator should weigh this. It does not affect
  the correctness of F03/F04.

## 4. Literature collision search (about 25 minutes, using the discovery's own terms)

| source | access | result |
|---|---|---|
| OEIS A357271 (#23, May 26 2025), A357269 (#30), A371810, drafts of A357271/A357269/A351413 | full text, 2026-10-03 | best values 81 / 365; no pending edits |
| OEIS searches "stable marriage" (53 hits), "stable matchings" (226), "1,2,3,10,16,48,85", "2,3,10,16,48,81" | titles/data | no sequence lists 85 at n=7 or 388 at n=9 |
| arXiv API: abs "number of stable matchings" (newest first); "stable matchings"+"lower bounds"; "stable marriage"+"lower bound"+maximum | metadata/abstracts | newest relevant: Ishida 2607.10306 (group templates; n ≤ 5 sharpness, no n=7/9 records) |
| Semantic Scholar: the 36 works citing Thurber 2002 | titles | none reports n=7/9 records; checked Borodin et al. "Stable Marriage Problem and Sudoku" (arXiv 2108.02654, full text grep): no counts above Thurber's |
| OpenAlex citing-works filter | **blocked** (daily rate limit, again) | Semantic Scholar used in its place |
| Biola news item (Mar 10 2025) and Biola QCC projects page | full page | IFoRE 2024 hill-climbing record (no new numbers); a Fall 2023 "Order 6, Phase 1" project pointing to A368419 |
| Web searches: Eilers/Ong/Biola + "hill climbing"/"stable marriage"/85/388; small-n records | snippets | no hit |

I did not read the JSTOR poster (community.39515645) itself; its numbers are the ones in the OEIS a357271_1.txt file.
Eilers' n=5 manuscript is "in preparation" and not accessible. I found **no collision**. There is a **priority risk**:
the Eilers/Biola group is active, its search method is similar (hill climbing from good seeds), and its QCC project line
aims at order 6. An unpublished improvement by them cannot be ruled out. Any contact or OEIS edit is a public action
for the owner (§3.4).

Novelty class (if it holds): *new result*, specifically improved lower bounds M(7) ≥ 85 and M(9) ≥ 388. These are
minor on their own.

## 5. Issues found
1. None that refutes the counts.
2. Evidence from the same model family is correlated. A human or a non-Claude tool (for example the MiniZinc
   stable-marriage.mzn counter used by Ong et al.) would make an uncorrelated check. It takes a few minutes.
3. The OpenAlex forward-citation check is still blocked. The Semantic Scholar substitute covers 36 citing works.
4. "Signal" wording versus significance about 3 (see §3).
5. The JSTOR poster and Eilers' private work are unread, which leaves a priority risk.

## Reproduce
```
cd red_team && gcc -O2 -o rt_brute rt_brute.c
python3 rt_checks.py; python3 rt_calib_n3.py; python3 rt_zp.py
./rt_brute ../findings/F03_order7-lower-bound/instance_n7_85.txt   # etc.
```
Compute used: under 1 CPU-minute on 1 core.
