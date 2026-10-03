# PS-L077 deep dive: Carr–Wang–Ye lower bound for the Clar number of fullerenes (2026-10-03)

## 1. Frozen statement
Source (full text read): Graver & Hartung, MATCH 87 (2022) 629–644, Sec. 4, quoting Carr, Wang & Ye, Discrete
Optim. 13 (2014) 49–54:

> "Conjecture 2.6 [4]: Let G be a fullerene graph with v vertices. Then C(G) ≥ (v−20)/10 and equality holds if and
> only if G contains a non-trivial cyclic 5-edge-cut."

Definitions used. A fullerene is a 3-regular plane graph whose faces are pentagons and hexagons (there are exactly 12
pentagons). C(G), the Clar number, is the maximum |H| over sets H of pairwise vertex-disjoint hexagonal faces such
that G − V(H) has a perfect matching. A cyclic 5-edge-cut is a set of 5 edges whose removal leaves two components that
both contain a cycle. It is trivial when one component is a single pentagonal face.

What counts:
* a counterexample to part (a) is a fullerene with C(G) < (v−20)/10, i.e. 10·C(G) < v − 20 (integer comparison);
* a counterexample to part (b) is a fullerene with 10·C(G) = v − 20 and no non-trivial cyclic 5-edge-cut, or one with
  such a cut and 10·C(G) ≠ v − 20.

Partial results: exhaustive verification for all v up to some bound; classification of equality cases.

Ambiguities: see `lead.md` (original CWY wording not read, as the paper is paywalled; a floor reading; whether small v
are excluded).

## 2. Prior-art audit (§12)
| step | done? | what was searched / read (inspection level, date) | finding |
|---|---|---|---|
| earliest relevant work | yes | Carr–Wang–Ye 2014 (metadata, snippet of abstract; paywalled, 2026-10-03) | conjecture source; proves C ≥ (n−380)/61 and C = (n−20)/10 for non-trivial cyclic 5-cuts |
| strongest current work | yes | Graver–Hartung 2022 (FULL); Fowler–Myrvold–Vandenberg–Hartung–Graver, ADAM 9 (2026) #P1.02 (FULL) | GH: conjecture holds for long nanotubes and is still called open. Fowler et al.: exhaustive Clar ranges for all n ≤ 84 (and IPR n ≤ 100), whose minima violate the conjecture; they do not mention the conjecture |
| papers citing the strongest work | yes | Semantic Scholar citations of CWY (12), GH (1), Fowler et al. (2), 2026-10-03; titles all checked, L5/L6/L7 read | none discusses the lower-bound conjecture being false |
| exact equations / distinctive numbers searched | yes | "(n-20)/10", "(n-380)/61", "44:38", "Clar number C80 Ih" (WebSearch) | only the GH restatement, and Fowler et al. for 44:38 |
| equivalent formulations / older terminology | yes | "independent resonant hexagons", "Clar sextets", "ZZ polynomial", "Clar covering polynomial" | Witek–Kang 2020 and Witek–Podeszwa 2024 tables (FULL) |
| recent preprints (last 24 months) | yes | WebSearch with 2025/2026 terms; arXiv hits (2410.19322 survey, abstract only) | nothing on this conjecture |
| theses / dissertations | partial | Kimbrell 2025 Syracuse PhD (abstract); Hartung 2012 thesis not located (UNVERIFIED_FROM_MEMORY that it exists) | no exhaustive lower-bound check in what was read |
| code and data repositories | yes | buckygen 1.1 (downloaded); House of Graphs not queried | used for generation |
| author pages / errata | partial | Dong Ye publication page (MTSU), no preprint link | no erratum found |
| negative results that could rule out the idea | yes | Ahmadi et al. 2016 (FULL): sampled C72–C300 minima all ≥ (n−20)/10, but their exhaustive C24–C70 minima are wrong (per Fowler et al. and us) | sampling misses the rare low-Clar isomers |
| source that poses the question verbatim | yes | GH 2022 Sec. 4 (quoted in §1) | — |
| competition | yes | no forum or problem list carries this conjecture (searched); no AI-assisted preprint found | low competition |
| "assume it is already solved" | yes | read Fowler et al. 2025/26 and Witek–Podeszwa 2024 in full | the numbers are published; the link to CWY is not |

Openness label: the conjecture is **refuted by data already in print** (Fowler et al. Table 1 minima at n = 44, 62,
68, 72, 74, 78, 80; Witek–Podeszwa Table 1 at n = 62, 68), but no source found says so. The refutation is therefore a
*literature identification* backed by our independent certified recomputation, not a new counterexample discovery.
Label for the card: `CANDIDATE_COUNTEREXAMPLE` was skipped because certificates were verified the same day.
Finding label `VERIFIED_FINITE_RESULT`; openness of the corrected question (C ≥ (v−20)/10 for v ≥ 82):
`OPEN_CONFIRMED_AS_OF_20261003` (nothing in print beyond n = 84).

## 3. Feasibility pilot
* `work/A1_cpsat/clar_cpsat.py`: CP-SAT (1 worker) exact Clar number for every isomer, v = 20..70 (30 410 graphs,
  ~6 CPU-min). Histograms match Witek–Podeszwa Table 1 exactly for n = 52..70 and the Fowler et al. min/max ranges
  for n ≤ 70.
* `verification/clar_bruteforce.py`: brute force from the definition (networkx faces and Edmonds matching), all
  2 753 isomers v ≤ 56, agrees with CP-SAT on every graph (`verification/crosscheck_small_56.out`).
* `work/A2_cengine/clarbound.c`: DFS over resonant hexagon sets (resonance is closed under taking subsets) with
  incremental Edmonds matching. Exact mode agrees with CP-SAT on all 11 620 isomers v ≤ 64. Capped mode
  (cap = ⌈(v−20)/10⌉+1) sweeps all isomers v = 20..112 (see `work/results/sweep_table.json`).
* Result: violations at v = 44, 62, 68, 72, 74, 78, 80 only, with none for 82 ≤ v ≤ 112 (all 4 892 495 witnesses
  independently checked). The equality clause fails at every v ∈ {40, 50, …, 100} and holds at v = 110.

## 4. Scores (0–5, each with one evidence sentence)
| criterion | score | evidence |
|---|---|---|
| Novelty opportunity | 2 | The counterexample values are in print (Fowler et al. 2026 Table 1); only the link to the conjecture and the range v = 82..110 are new. |
| Significance | 4 | Refutes Conjecture 2.6 as quoted by Graver–Hartung 2022 (p. 641), which they called a "sharp lower bound". It is scored 4, not 5, because the data were already published; the corrected statement for v ≥ 82 is a natural successor question. |
| Agent comparative advantage | 4 | Exhaustive enumeration plus exact certification across two literatures (math and chemistry) that did not cross-reference each other. |
| Verification strength | 5 | Each Clar value has an explicit witness plus an exhaustive resonant-set refutation, checked in seconds by an independent verifier; there are three independent solvers. |
| Compute feasibility | 5 | All isomers v ≤ 112 (4.9 M graphs) take about 1.5 CPU-hours on one core, witness checks included. |
| Data accessibility | 5 | buckygen is public, and everything else is synthetic. |
| Time to first falsifiable result | 5 | A counterexample was found within 30 minutes. |
| Path to MPU | 3 | A short note (counterexamples + exhaustive range + corrected conjecture + equality-case failures) fits MATCH or Discrete Applied Math; it may be judged too slight unless the corrected statement is extended or proved. |
| Prior-art saturation risk | 3 | Fowler et al. hold the numbers; the conjecture's authors or Graver–Hartung could notice them at any time. |
| Venue fit | 4 | MATCH, J. Math. Chem., Discrete Appl. Math., ADAM. |
| Reproducibility | 5 | `verification/` scripts rerun in minutes from a clean checkout plus buckygen. |
| Human-expert dependency | 4 | Needs only a reading of the original CWY statement (paywalled) and an expert sanity check. |

Lead class (§5.1): class 4 (unreproduced conjecture, exact small-case check). Gates for track P pass: comparative
advantage 4 ≥ 3 and verification 5 ≥ 3. EV/run: P(correct and novel as identification) ≈ 0.8; the value is a short
note; P(terminal) is high; about 2–3 remaining runs (statement fidelity, red team and replication, extending the sweep
to v = 120–130, a write-up).

## 5. Decision
Gates: safety pass (pure combinatorics); data ethics pass; IP none; licenses: buckygen is distributed freely for
research (no license file in the zip, noted).

High-ceiling test: significance 4; this is a finishing task, not a campaign.

**GO** (finish as a short verified note), with these kill criteria (pre-registered 2026-10-03):
* K1: the original Carr–Wang–Ye paper states the conjecture with a restriction that excludes every listed
  counterexample (e.g. v ≥ 82, or a floor), **and** a published source already records the exhaustive range we
  report. Then relabel `PRIOR_ART_COLLISION` and close.
* K2: a published or preprint source found later already observes that the conjecture fails. Then relabel as a
  rediscovery or literature identification and close after archiving the certificates.
* K3: any certificate fails an independent re-check (a human or blind replicator). Then `FALSIFIED` for the affected
  claim.
