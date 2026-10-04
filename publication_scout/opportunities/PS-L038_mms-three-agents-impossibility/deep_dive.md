# PS-L038 deep dive: MMS impossibility for three agents with 10-12 items

Run: 2026-10-03 (claude/jolly-faraday-tnc5k0). Section 2 was written before any search compute (brief §8.1).

## 1. Frozen statement
Source wording (Feige, Sapir, Tauber, arXiv:2104.04977v2, §7, full text read 2026-10-03):
"Let δn denote the largest value such that for n agents, there is an allocation instance with additive valuations
for which no allocation gives every agent more than a 1 − δn fraction of her MMS. [...] As to δ3, the combination of
our Theorem 1 and the results of [7] imply that 1/40 ≤ δ3 ≤ 1/9. It would be interesting to determine the exact value
of δ3, or at least to narrow the gap between its lower bound and upper bound. Computer assisted techniques, such as
those used in the proof of Theorem 3, may turn out useful for this purpose."

Definitions (FST Def. 6 and §6): agent i's MMS is max over 3-partitions of the items of the minimum bundle value under
v_i (goods); for chores, min over 3-partitions of the maximum bundle cost. Gap(n, m) is the largest δ such that some
instance with n agents and m items has every allocation giving some agent at most (1 − δ) MMS_i.

Frozen target for this lead: an explicit 3-agent additive instance with m ∈ {10, 11, 12} goods whose best achievable
alpha = max_A min_i v_i(A_i)/MMS_i is < 39/40 (i.e. Gap(3, m) > 1/40), or a 3-agent chores instance with
beta = min_A max_i c_i(A_i)/MMS_i > 44/43. Secondary: n = 4 beating Ezra-Garbuz 20/21 (goods) / 31/30 (chores).

Current bounds for n = 3 (as of 2026-10-03): goods 11/12 ≤ alpha_3 ≤ 39/40 (Feige-Norkin 2022 positive; FST 2021
negative); chores 44/43 ≤ beta_3 ≤ 19/18. FST Theorem 3: Gap(3, 9) = 1/40 exactly (computer-assisted LP over finitely
many classes); FST also state (details omitted) that 1/43 is the largest gap for nine chores. Theorem 2: no negative
example with m ≤ n + 5, so m = 9 is minimal for n = 3. Hummel (arXiv:2302.00264) adds: for n ≠ 3 all instances with
n + 6 goods have an MMS allocation.

Ambiguity / framing note: Ezra-Garbuz (arXiv:2609.15085) already improved the *universal* (all-n) impossibility from
39/40 to 20/21 using n = 4. So an n = 3 improvement would no longer move the universal constant; its value is to
narrow δ3 (the question FST pose verbatim). This lowers significance relative to the lead record's framing.

## 2. Prior-art audit (§12)
| step | done? | what was searched / read (inspection level, date) | finding |
|---|---|---|---|
| earliest relevant work | yes | Kurokawa-Procaccia-Wang JACM 2018 (via FST §1.2, full text of FST, 2026-10-03; KPW itself not re-read: UNVERIFIED_FROM_MEMORY beyond FST's description) | KPW: 3 agents, 12 items, gap ~1e-6, optimisable to ~1e-3 (per FST). |
| strongest current work | yes | FST arXiv:2104.04977v2 (full text, PDF sha256 9498f46d..., 2026-10-03); Feige-Norkin arXiv:2205.05363 (abstract, 2026-10-03); Ezra-Garbuz arXiv:2609.15085v1 (full text via arXiv HTML, WebFetch summary, 2026-10-03) | n=3 goods: 39/40 (m=9, tight for m=9); chores 44/43. EG: n=4, m=11, 20/21 and 31/30; EG "does not analyze three agents". |
| papers citing the strongest work | yes | Semantic Scholar citations of FST: 114 entries listed (`literature/s2_citing_fst.txt`, titles, 2026-10-03); abstracts read for 2302.00264, 2609.08954, 2609.15841, 2608.30267 | No citer reports a 3-agent MMS negative example with gap > 1/40 or a chores gap > 1/43. Closest: Gölz 2609.08954 (PMMS, n=3, m=9; PMMS ≤ 78/79 by exhaustive enumeration) - a different notion. |
| exact equations / distinctive numbers searched | yes | WebSearch "39/40", "gap larger than 1/40", "ten items" (2026-10-03, snippet level) | Only FST, EG, Wikipedia, slides. |
| equivalent formulations / older terminology | partial | "maximin fair allocation negative example", "MMS existence n+6 items" (Hummel) | Hummel 2023: for n ≠ 3, n+6 goods always admit MMS allocation; n=3 with m=9 is the exceptional case. |
| recent preprints (last 24 months) | yes | arXiv API query "maximin share" AND three AND agents, newest 40 (2026-10-03, titles; `literature/arxiv_q.xml`) | Sept 2026 cluster: EG 2609.15085, Gupta-Seetharaman 2609.15841 (complexity, not ratios, abstract), Gölz 2609.08954 (PMMS). None on δ3. |
| theses / dissertations | no | not searched this run (Sapir/Tauber theses, Hummel PhD thesis NTNU likely) | gap in audit; flagged for next run. |
| code and data repositories | partial | WebSearch only; no GitHub search done | none found. |
| author pages / errata | partial | Feige's Weizmann page not fetched this run | open item. |
| negative results that could rule out the idea | yes | FST Thm 3 (Gap(3,9)=1/40), FST §1.1 ("if the sum of item values is larger than 120, the gap cannot be larger than 1/40" - stated for ≤ 9 items) | Nothing rules out a larger gap at m ≥ 10. |
| source that poses the question verbatim | yes | FST §7, quoted in §1 above | "It would be interesting to determine the exact value of δ3". |
| competition (date checked) | yes, 2026-10-03 | arXiv listing above; EG 14 Sep 2026 (4 agents, discovery method undisclosed); Gölz Sep 2026 (computer enumeration, n=3, PMMS) | Moderate-high: two Sept 2026 groups use exhaustive computer checks around n=3/4 small instances; the n=3 MMS question with m ≥ 10 is the natural next target for them. |
| "assume it is already solved": 2-3 most likely sources read in full | partial | FST read in full; EG read in full via HTML summary (not line-by-line); Feige-Norkin only abstract | No report of Gap(3, m) > 1/40 found. |

Openness label: `OPEN_CONFIRMED_AS_OF_20261003` (search-level; theses and author pages not yet checked).

## 3. Feasibility pilot
See `work/SEARCH_LEDGER.md`, `verification/`, `reproduction/REPRODUCTION.md` and findings F01-F04.

- Reproduction (F02): `verification/mms_exact.py` on `verification/instances_fst.json`: goods MMS 40/40/40, best
  ratio 39/40; chores MMS 43/43/43, best 44/43; 19,683 allocations each; 0.3 s. C evaluator agrees. 12/12 substantive (14 counted, 2 vacuous; red team 2026-10-04) negative
  controls rejected; all 12 single-entry mutations give ratio 1.
- A1 (`work/A1_soft_annealing/mms_sa.c`, soft-max SA): random starts at m = 9 never find a negative example
  (4 x 40 s); from scaled FST seeds at m = 10, 11 (goods and chores, 5 x 90 s) never improve on the seed (F03).
- A2 (`work/A2_milp_cutgen/cutgen.py`, HiGHS big-M lazy cuts, FST partition structure, m = 9): delta stuck at its
  0.25 bound after 320 cuts; not converged in about 6 minutes (F04).
- Total compute about 0.3 CPU-hours on <= 2 cores. The pilot's falsifiable signal is negative: both search methods
  failed calibration, so the null at m = 10-11 says nothing about whether Gap(3, 10) > 1/40.

## 4. Scores (0-5, each with one evidence sentence)
| criterion | score | evidence |
|---|---|---|
| Novelty opportunity | 4 | FST §7 poses δ3 verbatim; no citer (114 checked by title) reports progress (F01). |
| Significance | 3 | Narrows a named constant δ3; no longer moves the universal bound after Ezra-Garbuz 20/21 (F01). |
| Agent comparative advantage | 3 | Exact checks are cheap, but negative examples are isolated (F03) and generic search failed calibration. |
| Verification strength | 5 | An instance is certified by exhaustive enumeration in seconds with exact integers (F02). |
| Compute feasibility | 3 | Evaluation is ms per instance at m = 12, but the structure space is large and naive MILP stalls (F04). |
| Data accessibility | 5 | Synthetic; no data needed. |
| Time to first falsifiable result | 4 | Calibration of a new method at m = 9 is a one-block test (K1). |
| Path to minimum publishable unit | 2 | A null over a structured class is weak; a positive instance is all-or-nothing. |
| Prior-art saturation risk (5 = low) | 3 | Few papers on negative examples, but two Sept 2026 groups use computer checks nearby (F01). |
| Venue fit | 3 | Short note (IPL, ORL, SAGT/WINE) if an instance is found. |
| Reproducibility | 5 | One-command exact verifier. |
| Human-expert dependency (5 = low) | 4 | Claim is a finite certificate; expert needed only for framing. |

Competition (checked 2026-10-03): moderate-high (Ezra-Garbuz 14 Sep 2026; Gölz 8 Sep 2026; Feige group owns n = 3).
Lead class: finite construction / extremal small instance. Gates: comparative advantage 3 ≥ 3, verification 5 ≥ 3:
pass. EV per run: low-moderate: P(an instance with gap > 1/40 exists at m ≤ 12 and we find it) is unknown and
probably small (FST's tight-at-m=9 analysis and the isolation of extremal instances), value moderate (significance 3).

## 5. Decision
Gates: safety pass (pure mathematics); data ethics n/a; IP/employment n/a; licences: arXiv PDF not committed.
High-ceiling test: significance 3, not added to the high-ceiling shortlist.

**PARK.** Reason: the frozen question is open and cheaply verifiable, but this run's two search methods both failed
calibration (neither could rediscover the known 1/40 gap at m = 9), so further compute with them is wasted; a working
method needs an FST-style per-class LP or CP-SAT formulation, which is a fresh work block with uncertain payoff, and the
significance dropped once Ezra-Garbuz moved the universal bound with n = 4. Unpark test and kill criteria: STATUS.md
K1-K3 (K1: the new method must rediscover 1/40 at m = 9 from scratch within 20 minutes on 2 cores, else KILL).
