# PS-L025 deep dive: asymptotics of bucket brigades with n >= 4 workers

Run claude/jolly-faraday-7qhvlh, deep-dive agent, 2026-10-03. Sources: literature/SOURCES.md (S1..S10).

## 1. Frozen statement
Model (ADLM 2026 [S1], Sec. 1.2, read in full): line [0,1], work uniform (no stations); workers 1..n upstream to
downstream with constant speeds v_i > 0; worker i moves at v_i unless he is at the position of worker i+1, in which
case at min(v_i, velocity of i+1) (no overtaking); when worker n reaches 1, instantaneously worker n takes over from
n-1, ..., worker 1 starts a new item at 0 ("reset"). The reset function maps (x_2..x_n) in the simplex
0 <= x_2 <= ... <= x_n <= 1 to the positions after the next reset. Verified closed form (F01):
x'_{i+1} = min_{j>=i}(x_j + (v_j/v_n)(1 - x_n)).

Open question, verbatim (S1, p. 9, Sec. 3.3): "Describing the asymptotic behavior of bucket brigades for four workers
and more (still assuming constant velocities and instantaneous walk-balks) seem to be a challenging open problem."
Companion open items (S1 p. 9, Sec. 3.2): convergence in 3-worker Region 1 outside v1 < v2 < v3 "deserves future
work"; (S1 p. 4) the Region-2 dichotomy "a proof remains elusive".

Ambiguity: "describing the asymptotic behavior" has no precise success criterion. We take as a solution for an
ordering class a theorem of the form of S1 Theorem 1.3: a list of all possible asymptotic behaviours (with existence
conditions). Boundary cases (equal speeds) are part of S1's statements (v3 <= v2 < v1); ours is strict for now.

## 2. Prior-art audit (§12)
| step | done? | what was searched / read (inspection level, date) | finding |
|---|---|---|---|
| earliest relevant work | yes | BE96 [S3] preprint (skimmed full text), BBE99 [S2] author preprint (full text), 2026-10-03 | BE96: slowest-to-fastest convergence; BBE99: n=3 regions, informal/computational, "more than three workers ... examples to the contrary are easily found" |
| strongest current work | yes | ADLM 2026 [S1], full text (pdf + html), 2026-10-03 | n=3 fastest-to-slowest classified; uniqueness of FP for all n; n>=4 open |
| papers citing the strongest work | partial | Semantic Scholar + OpenAlex APIs blocked (429 / budget); substitute: arXiv listing of all "bucket brigade" papers by date (50 newest), web searches | only S7 (robots, different model, Aug 2026) is new; no follow-up on n>=4 found. **Gap: redo with a citation index.** |
| exact equations / distinctive numbers searched | partial | "theta = v1(v2-v3)/(v1v2-v3^2)", cycle lengths 63,667 / 20345 not searchable usefully; web search for "four workers" bucket brigade asymptotics | nothing |
| equivalent formulations / older terminology | yes | "self-balancing production line", "TSS (Toyota Sewn Products)", "hand-off map", "walk-back" | survey S9 (metadata), Armbruster-Gel S5 (metadata), Gurumoorthy S4 (full text, 2 workers) |
| recent preprints (last 24 months) | yes | arXiv API 2024-2026 | S1, S7 only |
| theses / dissertations | no | not searched (no index access today) | gap |
| code and data repositories | partial | Bartholdi's site (simulators bb.java etc., no n>=4 analysis) | none relevant |
| author pages / errata | partial | Bartholdi's paper directory; S1 has v1 only | none |
| negative results that could rule out the idea | yes | BBE99 Sec. 7; S1 Sec. 3.1 (complexity for v3<v1<v2) | complexity is expected in other orders; does not touch fastest-to-slowest n=4 |
| source that poses the question verbatim | yes | S1 p. 9 (quoted in Sec. 1) | |
| competition (date checked 2026-10-03) | yes | arXiv, web; ADLM authors' names | ADLM group (Meunier, ENPC) likely to continue; no public follow-up yet. Not an AI-contribution list problem. |
| "assume it is already solved": most likely sources read in full | partial | S1 and S2 in full; S3 skimmed; S9 survey not accessible | not found solved |

Openness label: `OPEN_CONFIRMED_AS_OF_20261003` for the n >= 4 question (with the forward-citation gap noted).

## 3. Feasibility pilot (about 1 CPU-hour in total, 1 core)
- Model and map: work/A1_exact_reset_map/bb.py; independent event-driven simulator verification/event_sim.py;
  agreement on 3,000 random instances (n = 2..6) and with ADLM Lemma 2.1 (3,000 instances).
- Baselines reproduced (F01): ADLM Thm 1.3 orbit list (exact enumeration up to period 6), BBE99 Region 2, BBE99
  Region-k cycle-length list (89/89 values).
- n = 4 sweep over all 24 orders x 5 speed multisets (F02): attracting cycles certified exactly with periods
  2, 5, 6, 8, 9, 14, 23, 39, 65, 184; coexisting attractors; same order pattern gives different attractors.
- Fastest-to-slowest (F03): 4,600 exact orbits (n = 3, 4, 5) all reach the standard n-cycle; glue-count
  monotonicity lemma (all n); symbolic face return maps for n = 4 all expanding -> proof draft of a complete
  n = 4 analogue of ADLM Thm 1.3 (standard cycle, fixed point, and at most three further exceptional cycles,
  including a 2-cycle). General n reduced to an algebraic expansion lemma E_n (numerically true n <= 7).
- Linear stability (F04): n = 4 Jury region; flip hyperplane v1+v3 = v2+v4 with neutral 2-cycle families.
Pilots are exploratory; the proof draft needs independent review.

## 4. Scores (0-5, each with one evidence sentence)
| criterion | score | evidence |
|---|---|---|
| Novelty opportunity | 4 | Posed open verbatim in ADLM 2026 p. 9 (v1 only, April 2026) and no follow-up found on arXiv/web on 2026-10-03; forward citations not checked in a citation index (-1). |
| Significance (brief §8.2 scale) | 3 (red team: lowered from 4) | A complete classification for the fastest-to-slowest class at n = 4 is a substantial special case of the question ADLM (2026, p. 9, Sec. 3.3) call "a challenging open problem"; red team: but it is the easiest order class (glue monotone) and its generic outcome is 1998 folklore (Bartholdi-Eisenstein teaching note), so 3. |
| Agent comparative advantage | 4 | The decisive steps were exact enumeration and symbolic face-map computations with positivity certificates (work/A3), exactly the tedious case analysis an agent does well. |
| Verification strength | 4 | Every computational claim is exact (Fractions/sympy) with an independent event-driven verifier and negative controls; the proof skeleton is short but needs a human reading. |
| Compute feasibility | 5 | Everything so far ran in about one CPU-hour on one core. |
| Data accessibility | 5 | Purely mathematical; no data. |
| Time to first falsifiable result | 5 | First signals (F02, F03) within this run. |
| Path to minimum publishable unit | 4 | Theorem A (n = 4, fastest-to-slowest) plus F02/F04 is a short-note-sized unit; general n via Lemma E_n would be a full paper. |
| Prior-art saturation (5 = low risk) | 3 | Tiny literature, but the ADLM group is active and the most natural next step for them is exactly this case. |
| Venue fit | 4 | Operations Research Letters, Operations Research, Math. of OR, or a dynamical-systems journal (ADLM chose math.DS). |
| Reproducibility | 5 | `python3 verification/verify_all.py` re-checks all exact claims in under a second. |
| Human-expert dependency (5 = low) | 3 | A dynamics/OR expert must read the proof (tie cases, measure-zero part) before any claim leaves draft status. |

Lead class (brief §5.1): explicit open problem in a small community, exact finite-dimensional dynamics (computer-
assisted case analysis). Track-P gates: comparative advantage 4 >= 3, verification 4 >= 3: pass.
EV per run (ordinal): P(correct and novel) moderate-high (the n = 4 argument is short and every computational step is
exact; main risk is a parallel ADLM follow-up) x value 4 x P(terminal) moderate-high / about 3-5 remaining runs:
high relative to typical leads.

## 5. Decision
Gates: safety pass (pure mathematics); data ethics n/a; IP/employment: no issue identified; licenses: arXiv
perpetual non-exclusive (S1), no PDFs committed.

High-ceiling test: significance 4, but the horizon is short; not a high-ceiling campaign.

**Decision: GO** (track P). Reason: an open problem posed verbatim in April 2026; the pilot produced a proof draft of
a complete n = 4 classification for one natural ordering class, with exact verification, plus certified counterexamples
to natural extrapolations; cheap compute.

Pre-registered kill criteria (2026-10-03):
1. KILL (PRIOR_ART_COLLISION) if a citation-index check or new preprint shows an n >= 4 fastest-to-slowest
   classification (by ADLM or others) dated before our draft.
2. RETIRE_OR_REFRAME if an independent re-derivation finds a gap in Lemma 2 (rigid phase) or in the n = 4 face
   computation that cannot be repaired within 2 runs.
3. PARK if, after 3 more runs, neither the measure-zero statement nor the tie cases (v_i = v_{i+1}) nor Lemma E_5 can
   be proved (the remaining unit would be too thin).
4. FALSIFIED if any exact orbit with v1 > v2 > v3 > v4 is found that neither reaches the standard cycle nor lands on
   one of the four exceptional orbits.

## 6. Red-team addendum (2026-10-03)
See red_team/REDTEAM_2026-10-03.md. All exact claims of F01-F04 were replicated with independent code, and no
finding was refuted. Significance is lowered from 4 to 3 (easiest order class; generic outcome is informal folklore
since 1998, a source not in the original audit). GO is kept. New boundary result F05: ties (v2 = v3 = v4) produce
neutral families, so any tie extension must change the statement. Semantic Scholar shows 0 forward citations of S1;
OpenAlex is still unchecked.
