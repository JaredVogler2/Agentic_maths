# PS-L004 deep dive: open-shop normality threshold eta(3)

Date: 2026-10-02. Template: `publication_scout/templates/deep_dive.md`.

## 1. Frozen statement
See `STATUS.md` (frozen 2026-10-02). In short: O3||Cmax; LB = max(Lmax, dmax); an instance is normal iff OPT = LB;
eta(3) = inf{x : Lmax >= x * omax implies normal}. Known: 4 <= eta(3) <= 7.
A **solution** is the exact value of eta(3). **Partial results:** (a) a certified abnormal instance with
Lmax/omax > 4, which would be a new lower bound; (b) a proof of eta(3) <= r for some r < 7; (c) a certified
classification of a finite class, with its extremal instances. (c) is supporting evidence only.

## 2. Prior-art audit (§12)
| step | done? | what was searched / read (inspection level, date) | finding |
|---|---|---|---|
| earliest relevant work | partly | Sevastyanov 1995 MOR 20(1) 90–103 (abstract via OpenAlex, scout 2026-09-27) | defines eta(m); 2m-2 <= eta(m) <= m^2-1+1/(m-1) |
| strongest current work | partly | Sevastyanov 2019 SEMR 16:406–426 (full text, scout 2026-09-27); Sevastianov 1998 Ann. Oper. Res. 83 (metadata only; the Springer page is blocked) | eta(3) <= 7 (1998, as reported in 2019); the exact value is "still open" (2019 §3.1) |
| papers citing the strongest work | partly | scout: all 52 OpenAlex citers of the 1995 paper checked by title (2026-09-27). 2026-10-02: an OpenAlex re-query for citers since 2022 was refused (HTTP 429, daily budget used up); Semantic Scholar also HTTP 429 | nothing new by title as of 2026-09-27; re-check pending |
| exact equations / distinctive numbers searched | yes | WebSearch 2026-10-02: "open shop normality threshold three machines Sevastyanov normal instances 2024"; "Sevastyanov open shop 2023 OR 2024 OR 2025 vector summation normal class"; "Chernykh routing open shop normality 2024 2025 three machines" (snippets) | only pre-2022 classical results, plus routing-open-shop work by Chernykh et al. (2020–2025, mostly m = 2, and m = 3 optima localization on 2 nodes) |
| equivalent formulations / older terminology | partly | "normalizing vector of differences" (Kononov–Sevastianov–Tchernykh 1999, TLDR/snippet), "dense schedules" (snippet: Lakehead thesis on dense-schedule ratio) | different parameterisations; none gives eta(3) |
| recent preprints (arXiv 2024–2026) | partly | WebSearch 2026-10-02 "arXiv open shop dense schedules / normal schedule machine load three machines 2023–2026" (snippets) | nothing relevant found |
| theses / dissertations | no | — | — |
| code and data repositories | no | — | — |
| author pages / errata | partly | NSU pure pages for Chernykh (snippets, 2026-10-02); dblp page refused (Access Denied) | routing open shop only |
| negative results that could rule out the idea | partly | Sevastyanov 2019 Thm 3: for the PROPORTIONATE open shop, normality holds for ML >= (2m-2) pmax = 4 pmax at m = 3, and this is tight | so a counterexample to eta(3) = 4 must be non-proportionate |

Openness label: `OPEN_CONFIRMED_AS_OF_2026-09-27` (scout, full text of Sevastyanov 2019). Today's re-check was at
snippet level only and found nothing contradicting it. Before any novelty claim, read Sevastianov 1998, Strusevich
2022 (C&OR 144:105732) and Ahmadian–Khatami–Salehipour–Cheng 2021 (EJOR 295) in full.

## 3. Feasibility pilot
* A0 (orchestrator, 2026-09-27; `work/A0_pilot/` after the move): CP-SAT oracle; 1–3 big jobs + uniform fillers;
  random hill climbing at K = 24, 30. Best abnormal ratio 3.75 at K = 12, the known family only.
* A1 (today): exhaustive classification of 8 classes. In total 531,968,197 canonical instances with Lmax/omax at or
  above the class cut (1.06e9 including C(6,4) if it completed; see findings). Certified C screen plus exact CP-SAT,
  about 30 CPU-minutes. In every class with K >= 3 the maximal abnormal ratio is exactly 4 - 3/K, the known family's
  value. For K = 2 there is no abnormal instance with ratio >= 5/2 (N <= 9). Cross-checked by an independent HiGHS
  MILP (`verification/crosscheck_report.json`).
* A2: the merge lemma (F07, proved) gives a rigorous reduction to merge-irreducible instances, but it prunes only about 3x.
* A3: certificate-guided local search at K = 8, 10, 12 (480 s each). See F08.

## 4. Scores (0–5, each with one evidence sentence)
| criterion | score | evidence |
|---|---|---|
| Novelty opportunity | 4 | Sevastyanov 2019 §3.1 (full text) says Nor(m) is still open and that nobody proved 7 is least possible; Woeginger 2018 lists it as Open problem 6. |
| Significance / impact if correct | 3 | Settling eta(3) answers a named 30-year-old open problem in scheduling theory, but the community is small (Novosibirsk school, approximation theorists). |
| Agent comparative advantage (§5) | 2 | Search is cheap (5e8 instances in 30 CPU-min), but today's data suggests that 4 - 3/K is extremal in small classes. Closing the gap then needs an upper-bound proof idea, which is not a computational strength. |
| Verification strength | 5 | Normal: an explicit schedule checked by a 20-line checker. Abnormal: two independent exact oracles (CP-SAT, HiGHS MILP), each taking seconds. |
| Compute feasibility | 4 | Classes up to about 3e8 instances run in 8 minutes on one core (C(5,5) took 489 s). Classes with N >= 7 and K >= 4 grow by about 10x per step. |
| Data accessibility | 5 | Synthetic. |
| Time to first falsifiable result | 5 | Hours (today). |
| Path to minimum publishable unit | 2 | A finite classification that confirms the known value is weak as a standalone note. The MPU needs either a better lower bound or a proved upper bound below 7. |
| Prior-art saturation risk (5 = low risk) | 3 | Dormant problem with few authors, but Sevastianov 1998 and the two surveys are unread, and the Novosibirsk group may have unpublished computations (Sevastianov–Tchernykh ran 200-hour computer case analyses in 1998). |
| Venue fit | 3 | J. Scheduling, ORL, DAM or Annals of OR would take a bound improvement. A classification alone fits at best as a short ORL/DAM note. |
| Reproducibility | 5 | One command per class (`work/A1_exhaustive/run_class.py`), C plus Python, minutes. |
| Human-expert dependency (5 = low dependency) | 2 | An upper-bound proof, or a judgment on whether eta(3) = 4 is plausible, needs a scheduling theorist. |

Competition (2024–2026): low. Chernykh and Sevastyanov work on routing open shop (mostly m = 2). No classical-O3 work
was seen (snippet level).

## 5. Decision
Gates: safety (§3.1) pass (pure scheduling theory). Data ethics (§3.2) n/a. IP/employment (§3.5): no invention angle;
P-track only. Licenses: OR-Tools (Apache-2.0) and SciPy/HiGHS (BSD/MIT) are used as tools only.

**Decision: GO, narrowed and time-boxed (at most 2 more runs), then re-decide against the kill criteria.**
Reason: the lower-bound route looks unpromising in small classes, since every class gives exactly 4 - 3/K. But two
cheap steps remain: (i) structured search where abnormality needs many jobs (N >= 8, which exhaustive search cannot
reach), and (ii) a written attempt at an upper-bound route (e.g. a lemma that reduces eta(3) <= r < 7 to a finite
check, using the merge lemma F07 and Sevastianov's vector-summation method). Step (ii) depends on reading
Sevastianov 1998.
Kill criteria: see `STATUS.md` (pre-registered 2026-10-02). If criterion 2 triggers, the decision becomes PARK; the
finite data stays as F01–F06 and F09.
