# PS-L072 deep dive: certified dual (lower) bounds for open PESPlib instances

Run: 2026-10-03 (claude/jolly-faraday-tnc5k0). Template: `templates/deep_dive.md`. Sections 1-2 were written before
any bound computation (novelty before compute, brief §8.1); total CPU before §2 was written: < 2 CPU-minutes
(downloads, solution checks).

## 1. Frozen statement
Source (lead record TCPE-02, `raw_leads.json` PS-L072): "Raise the best known lower (dual) bound of any PESPlib
instance (R1L1..R4L4, BL1..BL4, R1L1v..R4L4v and the other set-01..03 instances), ideally the bus instances BL1-BL4
whose dual bounds have received the least attention, with a bound that is independently checkable."

Definitions (PESPlib page, https://timpasslib.aalto.fi/pesplib.html, full page re-read 2026-10-03, saved as
`literature/pesplib.html` and `literature/pesplib_text_20261003.txt`): instance line `N; O; T; L; U; W` = activity,
origin event, target event, lower bound, upper bound, weight; "The periodid is given by T=60 in all cases"; solution
line `N; D` = activity and duration; "We seek to minimize the weighted slack", i.e. minimise
sum_a W_a (x_a - L_a) over periodic tensions x (x_a = pi_T - pi_O mod 60 for an event potential pi, L_a <= x_a <= U_a).
A lower bound is a number LB with LB <= optimum weighted slack. The page states verbatim: "Lower bounds are not
verified."

Ambiguities found and resolved:
* The page's "Best lower bound" column is **stale**: e.g. BL1 3,668,148 (Borndörfer, Lindner and Roth 2020) whereas
  Lindner and Masing (arXiv:2306.02746, Table 4, full text read 2026-10-03) report 4,252,778 for BL1 by split cuts;
  R1L2 page 19,414,800 vs 19,886,799 (Masing et al. 2023). The comparison target for "improve the best known LB" is
  therefore the literature maximum, not the page column (table in §2).
* Objective is weighted slack (sum W(x-L)), not weighted tension; all bounds below are in weighted slack.
* Published BL solution files omit zero-weight activities (F01); feasibility of such files needs a completion
  convention. This does not affect the objective.

## 2. Prior-art audit (§12) and competition check (dated 2026-10-03)

Best known dual bounds (weighted slack) per the strongest sources read:

| instance | page LB (2026-10-03) | best literature LB found | source of best | best primal (page) | gap vs best LB |
|---|---|---|---|---|---|
| BL1 | 3,668,148 | 4,252,778 | Lindner & Masing arXiv:2306.02746 Tab. 4 (split closure, 4 h) | 6,134,104 (Ramos 13/08/2026) | 30.7% |
| BL2 | 3,943,811 | 4,299,517 | same | 6,282,830 (Ramos 13/08/2026) | 31.6% |
| BL3 | 3,571,976 | 4,290,946 | same | 6,337,431 (Ramos 13/08/2026) | 32.3% |
| BL4 | 3,131,491 | 3,923,974 | same | 5,775,151 (Ramos 13/08/2026) | 32.1% |
| R1L1 | 20,230,655 | 20,901,883 | "N. Lindner et al. (2021)" as cited in 2306.02746 Tab. 4 (UNVERIFIED_FROM_MEMORY for the original) | 29,824,049 (Ramos 02/08/2026) | 29.9% |
| R4L4v | 32,296,041 | 38,307,814 | Lindner & Masing 2306.02746 Tab. 3/4 | 60,097,211 (Ramos) | 36.3% |

(Gap = 1 - LB/primal, computed here from the numbers above.)

| step | done? | what was searched / read (inspection level, date) | finding |
|---|---|---|---|
| earliest relevant work | yes | Serafini & Ukovich 1989 (cited on PESPlib page; not re-read); Goerigk & Schöbel C&OR 2013 (page citation, not re-read) | PESP definition; PESPlib origin 2012 |
| strongest current work | yes | Lindner & Masing, "On the split closure of the periodic timetabling polytope", arXiv:2306.02746 v1 (full text PDF, 2026-10-03, `literature/lm2306.txt`) | split = flip inequalities; 4 h SCIP runs; improved dual bounds on 5 instances (BL1-BL4, R4L4v); Tables 3-4 give all 22 instances |
| papers citing the strongest work | partial | arXiv:2510.12466 (Riedmüller & Lindner, Oct 2025, full text) cites it as "Lindner and Masing 2025" (journal version, venue not checked) | no newer full-instance dual bounds in that paper |
| exact equations / distinctive numbers searched | partial | WebSearch for PESPlib dual bounds 2025/2026 (snippets) | no hit beyond ZIB 2020-2023 papers |
| equivalent formulations / older terminology | yes | cycle periodicity formulation, cycle / change-cycle / flip inequalities, time-expanded XPESP (Kinder 2008, via 2510.12466) | all known to the ZIB line |
| recent preprints (last 24 months) | yes | arXiv API, abstract search "PESPlib" and "periodic timetabling", sorted by date (`literature/arxiv_abs_*_20261003.xml`) | 2510.12466 column generation (LP bound "best known to date" only on small R1L1 sub-instances up to 10 lines, R1L1-10 LP needs 17,000 s); 2507.17566 multiperiodic cycle formulation; 2507.11489 SMT railway timetabling; 2511.09892 Benders. None reports full-instance PESPlib dual bounds |
| theses / dissertations | blocked | FU Berlin Refubium items fub188/45210 and fub188/47497 (likely Masing / Lindner related) returned HTTP 429 | NOT CHECKED: a Masing dissertation may contain newer bounds (UNVERIFIED) |
| code and data repositories | partial | PESPlib page links github felix1717-r/PESP_solver (Ramos, primal); ConcurrentPESP (ZIB, not public as far as seen) | primal side only |
| author pages / errata | partial | ZIB OPUS listing for N. Lindner (2024-2026 entries via WebFetch summary) | no 2024-2026 PESP dual-bound paper listed (summary-level) |
| negative results that could rule out the idea | yes | 2306.02746 §6: even the full split closure leaves 33-55% gaps; "the split closure is not enough to close the dual gap entirely"; µ=25 and µ=100 sub-instance experiments | rank-1 split cuts saturate; any improvement needs stronger (multi-cycle / branching) reasoning |
| source that poses the question verbatim | yes | PESPlib page: "Lower bounds are not verified"; 2510.12466: instances "remain to be unsolved for more than a decade" | open benchmark, not a posed conjecture |
| competition | yes | ZIB group active (Riedmüller & Lindner Oct 2025; Ebert, Masing, Lindner & Gleixner primal entries 18/09/2024; Heidemann primal entries Jan 2026; Ramos primal entries Aug 2026). No dual-bound entries on the page since 2021 | dual side: one group, last full-instance improvement found 2023 |
| "assume it is already solved" | partial | read 2306.02746 full text (Tables 3-4); 2510.12466 full text | not solved; gaps ~30% (BL) to ~36% (R4L4v) persist |

Openness label: `OPEN_CONFIRMED_AS_OF_20261003` (no instance proven optimal; best dual bounds found are 2023; Masing
dissertation unchecked, so the exact best LB could be higher than listed).

## 3. Feasibility pilot
All code under `work/`, verifiers under `verification/` (SPEC.md has the written validity proof). Seed 1, HiGHS
1.15.1, at most 2 cores, every job <= 20 minutes. Total about 1.2 CPU-hours.

* **A0 primal check (F02):** six best published solutions verified exactly (two independent checkers for the objectives; BL feasibility only after completing omitted zero-weight activities, which the official verifier does not do).
* **A1 Lagrangian decomposition on one fundamental cycle basis (F03):** BL1 float bound <= 70,439 after 120
  supergradient iterations. Dead end as implemented.
* **A2 cutting-plane LP, simple cycle inequalities, exact certificate (F04):**

  | instance | run | certified integer LB (this run) | page LB | best literature LB | best primal |
  |---|---|---|---|---|---|
  | BL1 | A2, 1,080 s | 3,636,152 | 3,668,148 | 4,252,778 | 6,134,104 |
  | BL2 | A2, 480 s | 3,495,468 | 3,943,811 | 4,299,517 | 6,282,830 |
  | BL3 | A2, 480 s | 3,131,082 | 3,571,976 | 4,290,946 | 6,337,431 |
  | BL4 | A2, 480 s | 2,825,542 | 3,131,491 | 3,923,974 | 5,775,151 |
  | R1L1 | A2, 840 s | 14,568,537 | 20,230,655 | 20,901,883 | 29,824,049 |

  The certified values are checked by `verification/check_lb_certificate.py` in exact rationals; the verifier is
  sound on 60 brute-forced random instances (simple and flip cuts) and rejects 5/5 mutated certificates.
* **A3 flip-inequality separation (residue DP):** 40 s BL1 test certified 1,774,163 (301 of 1,173 active cuts use
  flipped arcs); slower per second than A2 in this implementation; not run longer.

What the pilot shows: the certified simple-cycle LP climbs fast at first and then slows sharply (BL1: 2.81 M after
65 s, 3.15 M after 312 s, 3.64 M after 1,080 s), staying below the page's stale 2020 value for BL1 and far below
the 2023 split-closure bound. Matching or beating 4,252,778 would require at least the full flip/split closure
(4 h of SCIP in the source) plus something stronger than rank-1 split cuts, which the source shows still leaves a
~33% gap.

## 4. Scores (0-5, each with one evidence sentence)

| criterion | score | evidence |
|---|---|---|
| Novelty opportunity | 3 | Gaps of 30-50% are open [red team 2026-10-03c: was "30-36%"; R4L4 49.8%, R3L4 44.8%] and the last full-instance dual improvement found is 2023 (F01). |
| Significance / impact | 2 | A better dual bound on a maintained benchmark table is a modest, incremental OR result (ATMOS-type). |
| Agent comparative advantage (§5) | 1 | ZIB already optimises over the whole split closure in 4 h per instance; our 18-minute certified LP is below even the stale page value (F04). |
| Verification strength | 4 | Cycle-inequality certificates are exactly checkable in < 1 s (verification/, F04). |
| Compute feasibility | 1 | Reaching the published bounds alone needs hours of LP/MIP per instance; beating them needs more (F04, 2306.02746 §6). |
| Data accessibility | 5 | Instances and solutions are public downloads (data_manifest.sha256). |
| Time to first falsifiable result | 5 | Certified bounds within minutes (F04). |
| Path to minimum publishable unit | 1 | A certified bound below the literature is not publishable; checker artifacts are track-O only. |
| Prior-art saturation risk (5 = low) | 2 | One expert group owns the dual side with mature tooling (ConcurrentPESP, split closure, column generation 2025). |
| Venue fit | 3 | ATMOS / Public Transport would accept a real improvement. |
| Reproducibility | 5 | One-command checks; exact verifier. |
| Human-expert dependency (5 = low) | 3 | Bound claims are self-certifying, but any new theory would need PESP expertise. |

Competition (checked 2026-10-03): ZIB group active (Riedmüller & Lindner Oct 2025; primal entries 2024); primal
race active (Heidemann Jan 2026, Ramos Aug 2026); no dual-bound entry on the page since 2021.

Lead class (brief §5.1): open benchmark instances (pattern 5) with tedium (pattern 2). Gates for track P: comparative
advantage 1 < 3 -> FAIL; verification strength 4 >= 3 -> pass. EV per run: low (P(beating split closure in the
budget) well under 5%, value modest).

## 5. Decision
Gates: safety PASS (benchmark data); data ethics n/a; IP none; license: no license text on the PESPlib page, files
kept in this private folder only.

High-ceiling test: significance 2, does not qualify.

**PARK.** Reason: dual bounds at the published level need ZIB-scale cutting-plane / branch-and-cut effort (hours per
instance over the full split closure, which itself leaves ~33% gaps); agent comparative advantage 1 < 3. The track-O
artifacts (exact solution checker with zero-weight completion, exact cycle/flip-cut certificate verifier, stale-LB
and solution-file observations F01/F02) are ready if the owner wants a maintainers' note (public action; owner
approval required).

Kill criteria (pre-registered 2026-10-03, apply if unparked):
* K1: if a 2-core, <= 4 h certified run (flip cuts + any strengthening) does not reach the split-closure value
  4,252,778 on BL1, KILL the track-P route (no comparative advantage even for reproduction).
* K2: if a ZIB publication or the PESPlib page posts improved dual bounds beyond the split closure for BL1-BL4,
  KILL track P for those instances (prior art).
* K3: if no exact multi-cycle sub-PESP (e.g. a 2-3 cycle subnetwork solved by enumeration) is found whose bound
  exceeds its split closure on a real BL1 subnetwork within one work block, drop the decomposition idea.
