# PS-L005 deep dive: Om‖Cmax ≤ (3/2)β* (Woeginger open problem 10), focus m = 4

Run 2026-10-04 (claude/jolly-faraday-7vsbpx). Template: `../../templates/deep_dive.md`. Sections 1–2 (novelty
gate) were written at about 0.3 CPU-hours of compute, before the production searches (brief §8.1).

## 1. Frozen statement
Instance of Om‖Cmax: m machines, n jobs, p_ij ≥ 0 (job j on machine i); open shop, no preemption, a machine
processes one operation at a time, a job is on at most one machine at a time. L_i = Σ_j p_ij, d_j = Σ_i p_ij,
β* = max(max_i L_i, max_j d_j) (Woeginger's (1): "β* = max{Lmax, pmax}" with pmax the longest job). C* = optimal
makespan. β* ≤ C* ≤ 2β* (greedy, Theorem 8 of S1).

Source wording (S1, Woeginger STACS 2018, p. 4:8): **"Open problem 10. Prove that any instance of Om‖Cmax satisfies
Cmax* ≤ 3β*/2."** Same text as Open problem 11.5 in S2 (Elements of Scheduling, Ch. 11).

Define ρ(m) = sup over Om instances of C*/β*. Known (S1, S2): ρ(3) = 4/3 (Sevastianov–Tchernykh 1998, computer
case enumeration, "more than 200 hours"); ρ(m) ≥ (⌈m/2⌉ + m − 1)/m for every m (family W(m)); ρ(m) is
non-decreasing in m (add an empty machine); ρ(m) ≤ 2.
**Best known lower bound for m = 4: ρ(4) ≥ 4/3**, from W(3) plus an empty machine. W(4) itself only gives 5/4.
No source read or found gives an m = 4 instance with ratio above 4/3, and no source states an upper bound for m = 4
below the general 2 (Chernykh–Krivonogova 2020, S3, snippet: the O4 "optima localization interval is still
unknown"). A conjecture attributed to Sevastyanov–Tchernykh (S4, snippet only, UNVERIFIED) says ρ(m) = 3/2 − 1/(2m)
for odd m; it says nothing about m = 4 in the snippet; W(m) attains that value for odd m.

Ambiguity notes: (a) "any instance of Om‖Cmax" with m fixed: the problem is open for every fixed m ≥ 4 and for O‖Cmax
with m in the input; (b) β* uses the job length d_j, not the largest single operation; (c) a counterexample to the
3/2 statement for some m would need C* > 1.5 β*; the integer data search here is also a search for a lower bound on
ρ(4) above 4/3, which would be a new signal even if 3/2 holds.

What counts: a proof for m = 4 (not in reach in one stage); an O4 instance with C*/β* > 4/3 (new lower bound,
certified by exact optimality proof); exact values M(4, B) = max{C* : integer instance, β* = B} for small B
(a finite, certifiable stepping stone; it is a discretised lower-bound table and proves nothing about ρ(4) itself).

## 2. Prior-art audit (§12)
| step | done? | what was searched / read (inspection level, date) | finding |
|---|---|---|---|
| earliest relevant work | partly | Sevastianov–Tchernykh ESA 1998 (S4, metadata/snippets 2026-10-04) | O3: C* ≤ 4/3 β*, tight; computer-aided |
| strongest current work | yes | Woeginger 2018 (S1) and EoS Ch. 11 (S2), full text 2026-10-04 | open for m ≥ 4; family W(m) → 3/2 |
| papers citing the strongest work (OpenAlex/Semantic Scholar list checked) | no | both APIs rate-limited 2026-10-04 | owner task O1 |
| exact equations / distinctive numbers searched | yes | searches 1–10 in `literature/SOURCES.md` ("3/2", "4/3", "7/5", "odd number of machines", "optima localization" four machines) | nothing on m = 4 beyond "still unknown" |
| equivalent formulations / older terminology | partly | "optima localization interval", "standard lower bound", "dense schedules", "normal instances" (snippets) | the Novosibirsk school calls ρ(m) the tight optima localization interval; dense-schedule ratios are a different question (S5) |
| recent preprints (last 24 months) | partly | WebSearch arXiv 2024–2026 queries (snippets) | none found on Om‖Cmax vs β* |
| theses / dissertations | partly | Jurcik (S8) full-text grep; no Novosibirsk thesis found | none relevant |
| code and data repositories | no | not searched on GitHub (low prior) | — |
| author pages / errata | partly | NSU pure page (Chernykh), sciact.math.nsc.ru snippets | routing open shop work only (m = 2, 3) |
| negative results that could rule out the idea | partly | S1/S2 remark that the 1998 method does not extend to m ≥ 4 | supports openness; no negative result on search |
| source that poses the question verbatim (quote it) | yes | S1 p. 4:8 | "Open problem 10. Prove that any instance of Om‖Cmax satisfies Cmax* ≤ 3β*/2." |
| competition: forum/AI pages, recent AI-assisted preprints (date checked) | yes (2026-10-04) | WebSearch for 2024–2026 computational / AI attacks | none found; not on Erdős / formal-conjectures style lists; small community (Novosibirsk group) |
| "assume it is already solved": 2–3 most likely sources read in full | partly | S1, S2 read in full; S6 (EJOR 2021 survey) and S5 blocked | owner tasks O2, O3 |

Openness label: `OPEN_CONFIRMED_AS_OF_20261004` for the m = 4 case of open problem 10, at the level "full text of S1
and S2 + snippet-level search for 2019–2026 work + 2020 abstract/snippet (S3) saying O4 is still unknown". The
forward-citation check is outstanding (O1), so this is weaker than a full §12 audit.

## 3. Feasibility pilot
Tools (`work/A0_tools/`): CP-SAT oracle (`cpsat_solver.py`, interval vars + NoOverlap per machine and job, single
worker), an independent pure-Python exact oracle (`dfs_oracle.py`: complete enumeration of semi-active schedules in
start-time order with load pruning and memoisation; returns a schedule), and a definition-level checker
(`checker.py`, shares no code with either oracle; negative controls: 71/71 mutants rejected,
`negative_controls_output.txt`).

Reproduction (`work/A0_tools/reproduce.py`, output `reproduce_output.txt`): W(m) for m = 2..7 gives exactly
C* = ⌈m/2⌉ + m − 1 and β* = m under CP-SAT (optimal, and infeasible at C*−1), under the DFS oracle (m ≤ 6) and the
checker: ratios 1, 4/3, 5/4, 7/5, 4/3, 10/7. W(3) plus an empty machine gives 4/3 at m = 4.

A2 reduction (used by `work/A2_exhaustive/enumerate.py`; elementary, to be attacked by the red team):
(R1) increasing a processing time never decreases C*; (R2) merging two jobs with d_j + d_k ≤ β* keeps β* and does not
decrease C* (split the merged operation into two consecutive pieces); (R3) adding a one-unit job on a machine with
L_i < β* keeps β* and does not decrease C*. Iterating terminates, so
M(m, B) := max{C* : integer instance with β* = B} is attained on instances with every machine load = B and every pair
of jobs with d_j + d_k > B (which bounds n). The enumeration is up to machine permutation.

Results: see section 3a (filled after the runs) and `findings/`.

## 3a. Pilot results (2026-10-04)
* Reproduction (F02): W(m) exact for m = 2..7.
* A1 local search (F04): m = 4, β* ≤ B ∈ {7, 8}, n ≤ 7, 14 runs, 217,925 evaluations: best 4/3. Validation at m = 3
  showed the search is weak (unseeded, reaches 4/3 in 1 of 3 runs).
* A2 exhaustive (F03): M(4, B) = ⌊4B/3⌋ for B = 1..7 (548,440 canonical instances at B = 7, each with a checked
  schedule; maxima confirmed by CP-SAT optimality + infeasibility at C* − 1; reductions cross-checked by a
  reduction-free brute force for (m, B) ∈ {(3,2), (3,3), (3,4), (4,2), (4,3)}). Same values as m = 3.
* Total compute this stage ≈ 0.6 CPU-hours.
Interpretation: on all integer data with β* ≤ 7 the fourth machine buys nothing over m = 3. This is weak evidence
for ρ(4) = 4/3 (a conjecture this program does not state as such; S4's odd-m conjecture is silent on m = 4). It does
not touch Open problem 10's 3/2 question, which needs an upper-bound argument.

## 4. Scores (0–5, each with one evidence sentence)
| criterion | score | evidence |
|---|---|---|
| Novelty opportunity | 3 | Open for m = 4 per Woeginger 2018 (full text) and Chernykh–Krivonogova 2020 (abstract/snippet), but forward citations and the 2021 EJOR survey are unread (owner tasks O1, O3). |
| Significance / impact if correct | 3 | A proof for m = 4 would be a 5 (answers Woeginger 2018 Open problem 10 for a named case), but the realistic outputs of this program are new exact small values or a lower bound above 4/3 if one exists (3), and F03 makes the latter look unlikely at small sizes. |
| Agent comparative advantage (§5) | 2 | The lower-bound search is cheap and certifiable but returned only 4/3 (F03, F04); the upper-bound side needs a real-valued finite reduction like the 1998 method, which Woeginger judged infeasible for m ≥ 4 and which this pilot did not find. |
| Verification strength | 4 | Every instance carries a checked schedule and maxima have two exact oracles (F02, F03); a proof-side result would need much more. |
| Compute feasibility | 3 | B = 7 exhaustive took 9 min in Python; B = 8–9 needs a C port; a proof-side enumeration is of unknown size (1998 m = 3 needed 200 h). |
| Data accessibility | 5 | Purely synthetic. |
| Time to first falsifiable result | 5 | First certified results within one hour (this run). |
| Path to minimum publishable unit | 2 | Small exact tables M(4, B) for B ≤ 9 are unlikely to be publishable alone (the scout already flagged "small-n results alone may be judged minor"). |
| Prior-art saturation risk (5 = low risk) | 4 | Small dormant community (Novosibirsk group), no 2019–2026 activity found on O4; the risk is an unpublished computation. |
| Venue fit | 2 | A full m = 4 proof fits J. Scheduling / ORL / Discrete Optimization; small tables would at best be a note. |
| Reproducibility | 5 | One command per result, minutes on one core. |
| Human-expert dependency (5 = low dependency) | 3 | The negative side is self-contained; any proof-side progress would need expert review of a reduction and the 1998 paper. |

Competition (checked 2026-10-04): none found in 2024–2026 (searches 1–10, snippet level).
Lead class (brief §5.1): rank 1 for the lower-bound side; the open problem itself behaves like rank 5 (named
problem, proof needed). Gates for track P: comparative advantage 2 < 3 → fails. EV per run: low; P(an O4 instance
above 4/3 exists at moderate size) looks small after F03, and P(proof) in a few runs is near zero.

## 5. Decision
Gates: safety pass; data ethics n/a; IP/employment pass (pure mathematics); licenses: OR-tools Apache-2.0.
High-ceiling test: posed verbatim (yes); finite witness for a "no" answer (a counterexample to 3/2 is finite, yes),
but the interesting direction (the proof) has no finite reduction in hand; small cases computable (yes); community
small (yes); stepping stone publishable (weak). Not added to the high-ceiling shortlist.

**PARK.** Reason: the track-P gate fails (comparative advantage 2); the certified search side is negative
(M(4, B) = ⌊4B/3⌋ for B ≤ 7, no O4 instance above 4/3 found) and the proof side needs a reduction the program does
not have. Kill criteria K1–K3 in `STATUS.md`. Unpark on: (a) owner obtains Sevastianov–Tchernykh 1998 and a finite
reduction for m = 4 can be written down, or (b) the red team or a C port (B = 8, 9) / structured real-valued search
finds a certified O4 instance with C*/β* > 4/3.
