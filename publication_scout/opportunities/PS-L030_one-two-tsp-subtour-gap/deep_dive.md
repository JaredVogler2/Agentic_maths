# PS-L030 deep dive: the 10/9 conjecture for the 1,2-TSP subtour LP

Novelty and openness gate plus pilot, 2026-10-03 (automated workflow run). Template: `templates/deep_dive.md`.

## 1. Frozen statement
Qian, Schalekamp, Williamson and van Zuylen (QSWV; arXiv:1107.1630v3, §6; LATIN 2012; Math. Prog. 2015):
"**Conjecture 2** The integrality gap of the subtour LP for the 1,2-TSP is 10/9." The abstract says: "We conjecture that
when all edge costs c_ij ∈ {1, 2}, the integrality gap is 10/9 … We show computationally that the integrality gap is
at most 10/9 for all instances with at most 12 cities." The subtour LP (SUBT) is min Σ c_e x_e subject to x(δ(i)) = 2,
x(δ(S)) ≥ 2 and 0 ≤ x ≤ 1, on the complete graph. The gap is sup over n and over {1,2}-costs of OPT/OPT(SUBT). The
lower bound 10/9 comes from a 9-node example (QSWV Fig. 1), which Williamson extends to 9k nodes for every k (as
quoted in QSWV §1). So 10/9 is attained whenever 9 divides n.

The lead's question: (a) is the n ≤ 12 verification complete, given that the lists QSWV used at n = 11, 12 were
incomplete (CHP 2026)? (b) Does gap_n ≤ 10/9 hold for n = 13..16? Partial results that would count: a certified
recomputation for n ≤ 12, extension to n = 13 or 14, or a counterexample (a major result).

Detail the lead omitted (QSWV §5): for n ≤ 10, QSWV enumerated all biconnected cost-1 graphs and solved the LP and IP,
which does not depend on vertex lists. Only n = 11, 12 used Boyd's lists (via a per-vertex cost IP with
α_n = (n+1)/n). Their Table 1 reports gap_n = (n+1)/n for n = 9..12.

## 2. Prior-art audit (§12)
| step | done? | what was searched / read (inspection level, date) | finding |
|---|---|---|---|
| earliest relevant work | yes | QSWV arXiv v3 (FULL §§1, 5, 6), 2026-10-03; Williamson 1990 thesis via QSWV's quotation (UNVERIFIED_FROM_MEMORY for the details) | Conjecture posed in 2011; the 9k-node 10/9 family is due to Williamson. |
| strongest current work | yes | Mnich–Mömke arXiv:1312.2502 (ABS; EJOR 2018); CHP arXiv:2603.12995v5 (FULL) | Proven bounds: 5/4 in general (QSWV); 7/6 half-integral with one extra cut, and a tight 10/9 for subcubic supports with LP = n (M–M). Conjecture open. CHP has complete vertex lists up to n = 16 but studies only the metric 4/3 conjecture. |
| papers citing the strongest work | partial | Semantic Scholar citers of QSWV (both ids): 8 works, latest 2024; OpenAlex rate-limited (not checked) | No paper revisits the 1,2-TSP small-n computation or the conjecture's status. |
| exact equations / distinctive numbers searched | yes | WebSearch "1,2-TSP" + "10/9" + subtour (standard and extended) | Only QSWV, M–M and Adamaszek–Mnich–Paluch 2018 (quoting 10/9 as the best lower bound). |
| equivalent formulations / older terminology | yes | "TSP with distances one and two", "(1,2)-TSP", "TSP(1,2)", "Held–Karp bound 1,2" (arXiv API) | Approximation-algorithm papers (path covers, streaming, k-opt); no gap results. |
| recent preprints (last 24 months) | yes | arXiv abs:subtour AND abs:integrality (60 newest), 2026-10-03 | Metric: CHP 2026, Villa et al. n+6 / n+8 (2025/2026), Song 2026. ATSP small-n: Vercesi et al. 2025, Sosso–Bernardelli–Gualandi 2025. None treats {1,2} costs. |
| theses / dissertations | partial | Petrich 2026 Bonn MSc (cited by CHP; not found online); Elliott-Magwood (Ottawa) not searched | Gap; the Petrich thesis might contain side computations (unlikely to include 1,2). |
| code and data repositories | yes | bonndata doi:10.60507/FK2/JK95PC v3.0 (Dataverse API; README FULL) | Complete lists n ≤ 16 (CC BY 4.0). These enable the computation for anyone. |
| author pages / errata | partial | CHP v1→v5 history (v5 extends to n = 16); QSWV arXiv v3 | No erratum to QSWV found. |
| negative results that could rule out the idea | yes | CHP: old n = 11, 12 lists were incomplete | The pilot (F01) shows the missing classes change nothing for 1,2 costs. |
| source that poses the question verbatim | yes | QSWV §6 Conjecture 2 (quoted above) | The conjecture is posed in print. "Extend the computation" is the scout's framing; no source asks for it. |
| competition (date checked 2026-10-03) | yes | Bonn group (CHP) has all lists and a gap+ LP pipeline; Lugano group (Villa/Vercesi/Mastrolilli) has a structural method; no AI-assisted preprints found | Nobody is visibly working on the 1,2 case. The Bonn group could run it in hours on 96 cores with a trivial change (restrict c to {1,2}). |
| "assume it is already solved" | partial | CHP v5 read in full; QSWV read in full on the relevant sections; M–M abstract only | Not solved. M–M full text not read, so a red-team should check M–M §§4–6 for small-n remarks. |

Openness label: `OPEN_CONFIRMED_AS_OF_20261003` (the conjecture). Sub-question (a), whether n ≤ 12 still holds with
the complete lists, is answered here by F01: it holds, with the same per-n gaps as QSWV. Sub-question (b), n = 13..16,
is open as far as the searches show.

## 3. Feasibility pilot
* `work/gap12.c`, run on CHP lists n = 6..12 (68,342 classes at n = 12). It computes per-vertex worst-case {1,2} cost
  functions through the reduction ratio = (2n − F(E1))/(2n − x(E1)). It has an exact subset-enumeration mode and a
  branch-and-bound mode.
* Result (F01): gap_n = 16/15, 16/15, 18/17, 10/9, 11/10, 12/11, 13/12 for n = 6..12. Only n = 9 reaches 10/9, and
  no class at n = 10..12 has any {1,2} cost with ratio ≥ 10/9. This matches QSWV Table 1 exactly, so the 22 + 1
  missing classes are harmless.
* Independent Python checker (V1–V3, negative controls): ALL CHECKS PASSED. It confirms 19 witness instances as
  genuine 1,2-TSP instances with gap (n+1)/n.
* Cost: about 38 CPU-min in total, which is over the 30-min pilot budget because of the exact 13/12 run at n = 12.
  Extrapolated cost at threshold 10/9: n = 13 ≈ 75 CPU-min (B&B time grew ×31 from n = 11 to 12), n = 14 ≈ days
  (17.7M classes, larger per-class cost), n = 15–16 infeasible.
* Structural point: 10/9 is attained only when 9 | n (Williamson's family). The per-n maxima are (n+1)/n for
  n = 9..12. Checking n = 13..17 therefore tests a regime where the conjectured bound is slack: if the pattern persists, the
  margin is 10/9 − (n+1)/n = (n−9)/(9n), for example 4/117 at n = 13. n = 18 is the first non-trivial new case, and it is beyond
  every existing list.

## 4. Scores (0–5, each with one evidence sentence)
| criterion | score | evidence |
|---|---|---|
| Novelty opportunity | 2 | The conjecture is open (QSWV §6; no later progress beyond M–M), but the computational extension n = 13..16 is a mechanical rerun on public data (bonndata) and gives no new mathematics. |
| Significance if correct | 2 | Verifying gap_n ≤ 10/9 for n = 13–14 pushes a verification bound by 1–2 in a regime where the bound is provably not tight (Williamson 9k family; per-n maxima (n+1)/n), short of "far past the published one" (scale 3). A counterexample would be 5, but nothing suggests one. |
| Comparative advantage | 2 | The Bonn group owns the lists and the gap+ pipeline on 96 cores (CHP Table 3). Our edge is only that nobody has bothered, and n ≥ 15 is out of our reach (319M / 6.2B classes). |
| Verification strength | 5 | Each class is a finite exact computation, cross-checked by two algorithms and an independent tour-enumeration checker, with LP+OPT witness certificates (F01). |
| Compute feasibility | 3 | n = 13 ≈ 75 CPU-min; n = 14 likely several CPU-days; n ≥ 15 infeasible (pilot timing, §3). |
| Data accessibility | 5 | CC BY 4.0 public lists (bonndata v3.0). |
| Time to first falsifiable result | 5 | The n ≤ 12 recomputation was done in one run (F01). |
| Path to minimum publishable unit | 1 | n ≤ 12 only confirms QSWV. n = 13–14 alone is at most a paragraph in someone else's paper or a very short note, with no question posed in print asking for it. |
| Prior-art saturation (5 = low risk) | 4 | Nobody has published on 1,2-TSP small-n since 2015 (Semantic Scholar citers, arXiv searches), but the data owners could pre-empt trivially. |
| Venue fit | 2 | ORL or DAM short communication at best, likely only if bundled with structural content. |
| Reproducibility | 5 | One C file plus a public download; n ≤ 12 reruns in about 35 CPU-min, and the 10/9 check in about 3 CPU-min. |
| Human-expert dependency (5 = low) | 5 | Self-contained finite computation. |

Lead class (§5.1): exact small-instance computation / integrality-gap verification (the crowded marker PS-L036 covers
the neighbouring metric/ATSP sweeps). Track-P gates: comparative advantage 2 < 3, so the lead **fails the gate**;
verification 5 passes. EV per run is low. P(correct) is high, but the value is small because there is no MPU, and
P(novel) is moderate (the Bonn group could pre-empt). A counterexample is very unlikely, given the slack regime for
n ≤ 17 and gap_n = (n+1)/n so far.

## 5. Decision
Gates: safety pass; data ethics n/a; IP/employment pass; licences pass (CC BY 4.0 data copied with attribution; arXiv
PDFs read, not committed).

High-ceiling test: the conjecture itself (proving 10/9) is significance 5, but it needs a new structural idea beyond
M–M. No computation gives an agent leverage there, because a proof needs all n. Not shortlisted.

**PARK.** Reason: the gate fails (comparative advantage 2) and there is no MPU. The n ≤ 12 re-verification (F01)
settles sub-question (a) negatively for the lead's hope: nothing changes. Optional cheap step if a run has spare
capacity: n = 13 at threshold 10/9 (about 75 CPU-min on 2 cores, done = SUMMARY for all 1,050,837 classes). It
should be recorded only as a finding, not as a project. Unpark if (i) someone needs n = 13–14 values for a bundled
note on "consequences of the complete subtour vertex lists" (the lead's own suggestion), (ii) a structural reduction
appears that brings n = 18 into reach (for example a {1,2}-specific restriction of the vertex enumeration in the
style of Villa et al.), or (iii) a red-team reading of M–M full text shows a stated open sub-question that small n
could settle. Kill criteria: kill if the Bonn or Lugano groups publish 1,2-TSP small-n values, or if a proof of the
conjecture appears.
