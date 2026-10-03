# PS-L007 deep dive: online bin stretching, tight stretching factor for small m

Run claude/jolly-faraday-rc4neg, 2026-10-03. Sources: `literature/sources.md` (S1–S16; S14–S16 added after the red team,
`red_team/RED_TEAM_2026-10-03.md`). Pilot: `work/A1_minimax/`.

## 1. Frozen statement
Online Bin Stretching (Azar–Regev; S1 wording): "packing various-size elements (items) arriving in an online fashion
into m different bins ... there is a guarantee (known beforehand) that all the input items can be packed into m bins
of a given size g. The objective is to minimize the load of the largest bin. The performance measure (here named the
stretching factor) of an online algorithm is the maximum for all inputs of the load of the largest bin divided by g."
Let s*(m) be the optimal deterministic stretching factor. Question: determine s*(m) for each fixed m ≥ 3 (s*(2) = 4/3
is known), or narrow [LB(m), UB(m)].

Computational lower-bound game (S1 §2, S2 §2): fix integers (m, g, t); items are integers in [1, g]; after every item
the multiset sent must fit into m bins of capacity g; the algorithm must keep every load ≤ t − 1; if the adversary can
force an item that fits nowhere, s*(m) ≥ t/g. A partial result is any certified (m, t/g) cell above the current LB, or
a certified UB below the current one. Ambiguities: none material; "monotonicity" in S1 is a search restriction whose
exact convention differs from ours (see §3).

## 2. Prior-art audit (§12)
| step | done? | what was searched / read (inspection level, date) | finding |
|---|---|---|---|
| earliest relevant work | yes (metadata) | Kellerer et al. 1997, Azar–Regev 1998/2001 via S1/S4 reference lists (2026-10-03) | 4/3 tight for m = 2; LB 4/3 for all m |
| strongest current work | yes (full text) | S1 (Böhm–Simon), S2 (Lhomme et al.), S3 arXiv (Lieskovský), S4 intro table, S6 remark, S9 README | table in `lead.md`: LB 56/41 (m = 3), 19/14 (m = 4, 5), 15/11 (m = 6–8), 4/3 (m ≥ 9); UB 11/8, 39/28, 31/22, 20/14, 16/11, 19/13 (m = 3..8; LATIN fractions via S14), 3/2, 139/93 (large m) |
| papers citing the strongest work | partial | OpenAlex/Semantic Scholar/dblp blocked (429 / connection reset); replaced by arXiv full-text search for "bin stretching" and author queries | arXiv citing works found: S4 (2024), S5 (2024), S6 (2025). Finalizer pass via HAL API + Crossref: S14 thesis (defended 2025-12-08, deposited 2026-08-31), S16 deposits (2025); no new bound |
| exact equations / distinctive numbers | yes | "15/11", "19/14", "41/30", "112/82" in web search and arXiv | only S1, S2, S7, S9 |
| equivalent formulations / older terminology | yes | "online load balancing with known makespan", "semi-online scheduling known optimum" (arXiv) | S4 only; makespan-scheduling formulation P_m|online, OPT=1|C_max is noted in S6 |
| recent preprints (last 24 months) | yes | arXiv API 2024-10..2026-10 | S6 (2025-06, convergence theory, no new bounds); S4 (2024-07, large m); S14 thesis (2025-12 / HAL 2026-08, no new deterministic bound); no new small-m bound since 2022 in print |
| theses / dissertations | partial → yes (after red team) | Deep-dive pass missed the Lhomme thesis. Finalizer: S14 Lhomme thesis (UGA 2025, HAL tel-05732592) read in the relevant parts (§1.3, Table 2.1, §2.2, Ch. 6); S15 Böhm dissertation located (dspace.cuni.cz, metadata only, predates S1/S2/S9); no Lieskovský thesis located | S14: no new deterministic LB, Table 2.1 = S2 Table 2; exact LATIN UB fractions; "still open for 3 bins" |
| code and data repositories | yes (READMEs) | S9 bohm/binstretch README (table dated 2023-06-29); S10 lhommeant README; GitHub API/HTML blocked so commit dates unknown | S9 claims unpublished 41/30 (m = 3) and 19/14 (m = 9–12) |
| author pages / errata | no | Böhm's Google site, Lieskovský's page not fetched | — |
| negative results that could rule out the idea | yes | S1 Table 3–4, S2 Table 2, S7 Table 1 | many (m, t/g) cells are published as "No" (e.g. m = 4: 30/22, 34/25, 45/33; m = 3: 41/30, 56/41, 82/60 at those granularities) |
| source that poses the question verbatim | yes | S2 §6: "the bounds of the online bin stretching problem [could be improved] even further ... our implementation could be parallelized, the algorithm to find bounds could be run for longer and on better computers"; S6 §1: "Optimal algorithms ... for various numbers of available bins are still unknown" | open, but posed as "run our code longer" |
| competition (date checked 2026-10-03) | yes | arXiv 2024–2026; S9/S10 READMEs | ACTIVE: Grenoble group (S5 2024, S6 2025, SSRN/HAL deposits 2025 (S16), PhD thesis defended 2025-12-08 and deposited 2026-08-31 (S14)), Prague/Wrocław group (S3 LATIN 2024, S4 2024, S9 unpublished claims 2023); both hold public specialised code |
| "assume it is already solved" | partial | S1, S2, S7 read in full where relevant; S9 shows unpublished claims beyond print | m = 9–12 stepping stone already claimed (19/14, unverified); m = 3 above 56/41 already claimed (41/30, Coq-verified) |

Openness label: `OPEN_CONFIRMED_AS_OF_20261003` for the general question (no m ≥ 3 is tight), with the caveat that the
competitor's unpublished claims (S9) pre-empt the cheapest stepping stones. Not a literature-identification case.

## 3. Feasibility pilot
`work/A1_minimax/bs.cpp`: my own exact minimax solver, written from the definition (offline feasibility by exact DFS bin
packing with memo; only one pruning, GS1 = "a bin can absorb all remaining volume"; optional monotonicity restriction).
Adversary DAGs are checked by `verification/check_tree.py` (stdlib only, recomputes every state from the root, checks
offline feasibility by a configuration-set DP, a different algorithm, and every algorithm response; negative controls).

Results (1 core each; `work/A1_minimax/*.out`, `verification/check_tree.out`):
- m = 2, 4/3 (g = 3): adversary wins, 5-node tree (matches S1 Table 2 "5 nodes"); checker VALID.
- m = 3, 19/14: adversary wins in 0.83 s, 466k states, 160-node DAG; checker VALID (160 nodes, 48 leaves, 176 edges).
- m = 4, 19/14: adversary wins in 40 s, 9.5M states, 182-node DAG; checker VALID.
- negative controls of the game: m = 2 at 13/9 and 9/6 (above the tight 4/3) → algorithm wins, as it must;
  m = 3 at 22/16 (3.0 s) and 26/19 (34.5 s) → algorithm wins, matching S7 Table 1 "No".
- scaling wall: m = 3 at 30/22 was stopped at 1.7 CPU-min with 2.9 GB resident and growing; m = 5 at 19/14, m = 4 at
  30/22 and m = 6 at 15/11 ran out of memory (5 GB cap) within 300 s (published codes: 10–18 s). See
  `work/SEARCH_LEDGER.md`. Our states grow about 1.7–1.8× per unit of granularity (0.466M → 1.31M → 8.15M at
  g = 14, 16, 19); S2's code does 19/14 (m = 3) in < 0.1 s (S1 reported 2 s, slower than ours) and 15/11 (m = 8) in
  1 h on a 16 GB i5-4690 desktop. The wall is this solver's, not the hardware's (F03, rescoped after the red team: an
  independent red-team solver needed 55k states for G(3, 14, 19) versus our 466k).
- monotonicity: with our convention (each item ≥ previous − mon) 19/14 for m = 3 needs mon = 2, whereas S1 reports
  monotonicity 0. The conventions evidently differ (S1 measures monotonicity from the second item / with its own
  definition); recorded, not interpreted as a discrepancy in the published result.
- an attempted probe with Lhomme et al.'s public code (S10) was not run (external code execution was not permitted in
  this session; source not kept in the folder, no LICENSE file in that repository).

## 4. Scores (0–5, each with one evidence sentence)
| criterion | score | evidence |
|---|---|---|
| Novelty opportunity | 2 | Every m ≥ 3 is open (S2 §6, S6 §1), but the cheapest new cells (m = 9–12 at 19/14; m = 3 at 41/30) are already claimed in S9, and the next cells (m = 4/5 above 19/14) were searched negatively by S1/S2. |
| Significance (§8.2 scale) | 1 | A new (m, t/g) cell is "an extra table entry or parameter value" (scale 1); only closing a gap (s*(3)) would be higher, and that needs both LB and UB work at granularity ≥ 120. |
| Comparative advantage (§5) | 1 | Two groups own a decade of optimised minimax code (pruning, sparse DP) and a Coq pipeline — a software, not hardware, edge (their 15/11 runs used a 16 GB desktop); our from-scratch solver is slower than Lhomme et al.'s code and memory-bound at g = 22 (F03). |
| Verification strength | 4 | Adversary trees are finite certificates checked in seconds by a stdlib checker from the definition (pilot: 160–182-node DAGs, negative controls rejected), and a Coq checker exists (S1). |
| Compute feasibility | 2 | Raised from 1 after the red team: the last new cells needed 1 h on a 16 GB desktop (m = 8, 15/11, S2/S14) up to 3.4 h on 109 MPI workers (m = 3, 112/82, S1), so the hardware is adequate in principle with competitor-grade software, but the next cells are larger and our own solver cannot reach them. |
| Data accessibility | 5 | Purely synthetic; public papers and READMEs. |
| Time to first falsifiable result | 4 | A reproduced baseline (19/14 for m = 3, 4) took minutes. |
| Path to minimum publishable unit | 1 | A single new table cell is not a paper on its own unless it is a large jump; the groups publish such cells inside method papers. |
| Prior-art saturation (5 = low risk) | 1 | Heavily worked for a decade by two groups, with unpublished claims beyond print (S9). |
| Venue fit | 3 | TCS / 4OR / ESA-type venues accept new computational bounds (S1 TCS, S3 LATIN), but only with method novelty. |
| Reproducibility | 4 | Our pilot reproduces from one command in under a minute; larger cells would need hours. |
| Human-expert dependency (5 = low) | 4 | Certificates are mechanically checkable; little expert work needed. |

Competition (checked 2026-10-03): HIGH and current (S3 LATIN 2024, S4 2024, S5 2024, S6 2025, S16 deposits 2025,
S14 thesis defended 2025-12-08 / deposited 2026-08-31, S9 2023 unpublished claims). Lead class (§5.1): computational search with certificates in a crowded niche. Gates for track P: comparative
advantage 1 < 3 → FAIL; verification 4 ≥ 3 → pass. EV/run: P(correct and novel) low (~0.05: any new cell is likely
either pre-empted by S9-style unpublished results or out of compute reach) × value low (scale 1) × P(terminal) low →
near zero.

## 5. Decision
Gates: safety pass; data ethics n/a; IP/employment pass; licenses: our code is our own; S10 code has no license and was
not used.

High-ceiling test: significance 1, not a high-ceiling candidate.

**PARK** (track P). Reason: the comparative-advantage gate fails (score 1 < 3): the remaining cells are the next runs of
two groups' specialised codes (a software edge — their recent bounds ran on a 16 GB desktop), the cheapest stepping
stones are already claimed (S9), the Grenoble group was active within the last 12 months (S14), and our from-scratch
solver hits a memory wall at granularity 22 on m = 3 (F03, implementation-specific). The reproduced baselines (F01) and the independent checker are kept; a
literature-correction finding (F02) records that the lead record was stale. Not KILL because the problem is genuinely
open, verification is strong, and one cheap trigger (below) could change the comparative-advantage answer.

Kill criteria (pre-registered 2026-10-03): K1 a publication of Böhm's 41/30 (m = 3) or 19/14 (m = 9–12) appears, or
either group posts a new small-m bound (including a journal version of S2 or of the S14 thesis chapters that adds new
cells) → KILL (no stepping stone left). K2 if unparked, a from-scratch solver with
canonical state hashing cannot reach 15/11 for m = 6 within 25 min on 2 cores → KILL. K3 if unparked, any candidate
cell is found already listed in S9 or a newer README/paper → drop that cell.

Unpark trigger (falsifiable): an owner decision to allow running the public competitor codes (S10, S9) locally as a
calibration, AND a calibration showing 15/11 for m = 9 is within ~4 h on 2 cores (a cell not claimed anywhere as of
2026-10-03); otherwise remain parked. Re-check S9 README and arXiv in 2027-04.

## 6. Red-team review and finalizer corrections (2026-10-03)
Red team: `red_team/RED_TEAM_2026-10-03.md`, verdict SURVIVES_WITH_CORRECTIONS; PARK confirmed. The finalizer verified
each issue before applying it:
- **Major (applied):** the §12 audit missed the Lhomme PhD thesis (S14). Verified via the HAL API (tel-05732592,
  defended 2025-12-08, deposited 2026-08-31) and by re-downloading the PDF (SHA-256 identical to the red team's) and
  reading the quoted passages. Openness unchanged (no new deterministic bound; Table 2.1 = S2 Table 2); competition
  evidence strengthened. Added to §2, §4, F02, `lead.md`, `literature/sources.md`.
- **Minor (applied):** exact LATIN 2024 UB fractions 39/28, 31/22, 20/14, 16/11, 19/13 for m = 4..8 (verified in S14
  §1.3; secondary source). F03 rescoped to this solver and relabelled `OBSERVED_PATTERN`; "cluster/126 GB" removed as
  the reason; compute feasibility 1 → 2; growth stated per unit of granularity; F02→F03 reference in `lead.md` fixed;
  speed compared only with Lhomme et al.'s code. Böhm's dissertation (S15) and the 2025 SSRN/HAL deposits (S16)
  recorded at metadata level (verified via dspace landing page, Crossref and HAL APIs).
- No issue was rejected. The decision and the §8.2 gate outcome are unchanged (comparative advantage 1 < 3).
- Verification caveat: F01 is now supported by two solvers and three checkers, all written by agents of the same model
  family from the same frozen statement and tree format — correlated evidence, no Coq run.

**Final decision: PARK** — comparative advantage 1 < 3 (track P gate fails); problem open as of 2026-10-03 and
certificates cheap to check, so not KILL.
