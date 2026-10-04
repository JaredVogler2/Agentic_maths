# PS-L012 deep dive: online-list P||Cmax, small m (2026-10-04)

## 1. Frozen statement
Online-list makespan minimisation on m identical machines (P||Cmax, online over list, deterministic, non-preemptive):
jobs with processing times arrive one by one and must be assigned irrevocably to a machine before the next is seen;
rho*(m) = inf over deterministic online algorithms of sup over job lists of ALG makespan / OPT makespan.
Megow–Wiese (arXiv:1303.1912, §1.1): "The currently best known bounds on the optimal competitive ratio ρ∗(m) for some
particular values of m are ρ∗(4) ∈ [1.732, 1.733], ρ∗(5) ∈ [1.770, 1.746], ρ∗(6) ∈ [1.8, 1.773]" (intervals for m = 5, 6
printed upper-first — an ambiguity resolved by Sgall 1998, Table 1: LB 1.7462 / UB 1.7708 for m = 5, LB 1.7730 / UB
1.8000 for m = 6). Partial result: any certified lower bound > 1.7462 (m = 5), > 1.7730 (m = 6), > 1.7910 (m = 7), or an
algorithm with ratio < the UB. Ambiguity: "competitive ratio" here is strict (no additive constant); the
Braun–Chung–Graham 2025 result is asymptotic (additive 2 − sqrt3), Rudin–Chandrasekaran 2003 is strict sqrt3 (per
Huang et al. and Dwibedy–Mohanty, who state "LB sqrt3 − ε" for m = 4; exact form not read).

## 2. Prior-art audit (§12)
| step | done? | what was searched / read (inspection level, date) | finding |
|---|---|---|---|
| earliest relevant work | yes | Faigle–Kern–Turán 1989 via Dwibedy–Mohanty (full text) and Sgall 1998 (full text), 2026-10-04 | LS optimal for m = 2, 3; 1.7071 for m ≥ 4 |
| strongest current work | partly | Sgall 1998 Table 1 (full); Megow–Wiese 2013 (full); Huang et al. 2018 (full); Braun–Chung–Graham 2025 (abstract + refs); CvVW 1994 and Rudin–Chandrasekaran 2003 (metadata only, 403) | F01 table; m = 5..7 LBs are 1994 values |
| papers citing the strongest work | yes | Semantic Scholar: 108 works citing Rudin–Chandrasekaran 2003, titles 2003–2026 (metadata) | only BCG 2025 (m = 4) touches small-m deterministic bounds |
| exact equations / distinctive numbers searched | yes | "1.7462", "1.7708", "1.7333", "1.746", "1.773" web searches | only the 1998/2013 tabulations and the 2018 m = 4 statement |
| equivalent formulations / older terminology | yes | "on-line scheduling", "ancient scheduling problem", "load balancing" (searches; Chen–Ye–Zhang full text) | nothing newer |
| recent preprints (last 24 months) | yes | WebSearch extended + arXiv API (abs: online scheduling AND makespan AND lower bound), 2026-10-04 | ESA 2025 scenarios paper, BCG 2025; nothing on m = 5..7 |
| theses / dissertations | no (blocked) | Rudin 2001 UT Dallas: metadata only; Lhomme 2025 thesis not checked for this problem | owner task |
| code and data repositories | partly | GitHub/web search for online makespan adversary code: none found; bin-stretching code (Böhm binstretch) known from PS-L007 | — |
| author pages / errata | partly | Sgall author page (survey copy); Woeginger deceased 2022 | no errata found |
| negative results that could rule out the idea | partly | Tan–Li 2015 "pseudo lower bounds" (snippet): UBs for m = 4..6 coincide with the limit of standard analysis | UB side needs new analysis; LB side unaffected |
| source that poses the question verbatim | yes | Dwibedy–Mohanty 2020 research challenges ("Finding the exact competitiveness achievable by deterministic online algorithms.", full text, Sec. 5.1 research challenges); Megow–Wiese conclusion (computational schemes impractical) | |
| competition (date checked 2026-10-04) | yes | Böhm/Lieskovský/Simon/Tichý searches; AI-agent efforts: none found on this problem | low visible activity; bin-stretching groups could pivot |
| "assume it is already solved" | partly | Sgall 1998, Dwibedy–Mohanty 2020, Megow–Wiese 2013 read in full; CvVW 1994, Rudin thesis, Tan–Li 2015 not accessible | no evidence of later improvement |

Openness label: `OPEN_CONFIRMED_AS_OF_20261004` (for m = 5, 6, 7 lower and upper bounds; caveat: primary 1994 paper
and Rudin's thesis unread).

## 3. Feasibility pilot
`work/A1_minimax/game.cpp` (exact AND/OR adversary game over integer sizes 1..G, ≤ N jobs, optional non-decreasing
sizes, exact OPT) + independent checker `check_tree.py` (OPT by forward DP; replays all m algorithm choices).
Reproduced 3/2 (m = 2), 5/3 (m = 3), and 1.70 for m = 4, 5 (FKT structure) with VALID trees and two rejected negative
controls (F02). Falsifiable step "does the discretised search beat 1.746 (m = 5)?": NO — in the restricted game it
does not even reach 1.72 (m = 5, G = 12, N ≤ 13) or 1.7069 (m = 4, G ≤ 24); memory wall at G ≈ 16–29 (F03).
≈ 0.15 CPU-hours.

## 4. Scores (0–5, each with one evidence sentence)
| criterion | score | evidence |
|---|---|---|
| Novelty opportunity | 4 | m = 5..7 lower bounds unchanged since CvVW 1994 per Sgall 1998 Table 1 and Megow–Wiese 2013, and no citing work after 2003 improves them (F01). |
| Significance | 4 | Improving rho*(5) or rho*(6) is a substantial special case of the question posed in Dwibedy–Mohanty 2020 (research challenges, §5.1) and of the m-specific bounds tabulated by Megow–Wiese 2013 §1.1; a classical problem with a 30-year-old table. |
| Agent comparative advantage | 2 | Certificates are cheap to check (F02), but the naive search walls out far below the bounds (F03) and the same wall was seen in PS-L007; specialists own better search software. |
| Verification strength | 4 | Adversary trees with exact integer OPT are replayed by an independent checker in seconds (F02); irrational bounds need parametrised trees, which are harder to certify. |
| Compute feasibility | 2 | 10^7 states already exhaust 5–6 GB at grids too coarse to reach 1.707 (F03); a useful search needs a re-engineered solver and probably days. |
| Data accessibility | 5 | Purely mathematical problem, no data. |
| Time to first falsifiable result | 3 | The first step ran in one block (F03), but the next meaningful step (reproduce CvVW 1.7310) needs solver engineering of 1–3 runs. |
| Path to minimum publishable unit | 2 | Only a bound beating 1.7462/1.7730/1.7910 publishes; reproducing old bounds or a solver alone does not. |
| Prior-art saturation (5 = low risk) | 3 | The specific values are untouched for decades, but the CvVW 1994 constructions and Rudin's thesis are unread and the bin-stretching groups could pivot. |
| Venue fit | 4 | J. Scheduling / ORL / DAM publish computer-assisted small-m bounds (e.g. Braun–Chung–Graham 2025 in J. Sched.). |
| Reproducibility | 4 | `run_all.sh` regenerates and checks all trees in seconds. |
| Human-expert dependency | 3 | Certified trees are self-contained, but locating the 1994 constructions and Rudin's thesis needs library access. |

Lead class (§5.1): computer-assisted finite certificates (lever 1/3). Track P gates: comparative advantage 2 < 3 →
fails the track-P gate as of today. EV per run (ordinal): low — P(correct and novel) moderate if a strong solver
existed, but P(terminal) small given the engineering gap; below PS-L007-like crowded niches only in competition risk.

## 5. Decision
Gates: safety pass; data ethics n/a; IP pass; licenses pass.
High-ceiling test: significance 4, but comparative advantage and compute feasibility fail; not added to the shortlist.

**PARK.** Reason: the openness gate passes (m = 5..7 bounds unchanged since 1994), but the pre-registered pilot step
(beat 1.746 for m = 5 with an exact discretised search) failed by a wide margin — the naive restricted search does not
reach 1.72 before its memory wall — and the track-P gate (comparative advantage ≥ 3) fails. Progress needs a
substantial solver-engineering investment with no evidence yet that it can reach even the 1994 values.
Kill criteria: see STATUS.md (K1–K3). Unpark condition: an engineered solver (canonical hashing, bounded tables,
scaled two-size grids) reproduces CvVW's 1.7310 for m = 4 or 1.7462 for m = 5 with a VALID tree in ≤ 25 min on 2 cores.
