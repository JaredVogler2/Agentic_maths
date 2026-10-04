# PS-L043 deep dive: rigorous listing of equal-mass central configurations (planar n = 8 / symmetric class)

Run: claude/jolly-faraday-ydip6g, 2026-10-04. Sources: `literature/sources.md` (S1-S11).

## 1. Frozen statement
Lead (verbatim): "Give a computer-assisted proof of the complete list (count up to similarity/symmetry) of central
configurations (CCs) of the planar Newtonian n-body problem with n = 8 equal masses (and/or the spatial problem with
n = 7 equal masses). Weaker unit: the complete rigorous list of reflection-symmetric planar CCs for n = 8, 9, 10."

Definitions (S1 eq. (2)-(3)): q_i in R^2, masses m_i; q is a CC if lambda (q_i - c) = sum_{j != i} m_j (q_i - q_j)/r_ij^3
for all i, some lambda in R; normalised CC: c = 0, lambda = 1. Equivalence (S1 §1.2, "second criterion"): two CCs are
the same class if related by translation, rescaling, rotation, reflection and permutation of bodies. Count to beat:
S1 Theorem 1 gives 5, 9, 14 classes for n = 5, 6, 7 (App. A.2; n = 3: 2, n = 4: 4). For n = 8 only non-rigorous
counts exist: 20 (S3 Table 1, Doicu–Zhao–Doicu; "no guarantee that the list is complete"); S1 App. A.3 certifies
existence of 2 asymmetric n = 8 CCs.

Weaker unit, made precise here: "reflection-symmetric" = there is a line l through the centre of mass such that the
reflection in l maps the configuration to itself (as a set). For equal masses such a CC has a bodies on l and p mirror
pairs, n = a + 2p, giving one reduced system of n unknowns per (a, p) subclass. Ambiguity noted: the lead does not say
whether "complete list of symmetric CCs" means classes that have at least one axis (our reading) or classes counted
per axis; the count differs, the enumeration does not.

## 2. Prior-art audit (§12)
| step | done? | what was searched / read (inspection level, date) | finding |
|---|---|---|---|
| earliest relevant work | yes | Moeckel 1989, Ferrario 2002 cited in S1/S3 (UNVERIFIED_FROM_MEMORY, not read); Albouy 1996 (n=4) via S1 | non-rigorous listings n<=8 (Moeckel), n<=10 (Ferrario) |
| strongest current work | yes | S1 full text (2026-10-04); S2 abstract; S3 full text | rigorous planar n<=7, spatial n<=6; non-rigorous n<=12 |
| papers citing the strongest work | partial | Semantic Scholar citations of arXiv:1812.07279: 18 works listed (2020-2025), titles checked; OpenAlex rate-limited (cited_by 17) | none is an n=8 or symmetric-class listing |
| exact equations / distinctive numbers searched | partial | P values (Moeckel potential) of S1 used for reproduction; web search for "n = 8" equal masses listing | nothing found |
| equivalent formulations / older terminology | yes | "relative equilibria" equal masses rigorous (arXiv API) | nothing |
| recent preprints (last 24 months) | yes | arXiv API, newest 40 with "central configurations" AND "equal masses" (to 2026-09-28), + "interval", "computer-assisted", "reflection", au:Moczurad | S6 (MZ 2026, five unequal bodies), S7 (Santoprete 2026, Hessian/symmetry reduction n=4), S8 (Tomar 2026, n=4 convex uniqueness with interval arithmetic + formalization), S9 (n=4 kites). No n=8 listing |
| theses / dissertations | partial | web search for Moczurad thesis / Jagiellonian repository | only the papers found; repository page failed (connection reset) |
| code and data repositories | partial | Zgliczyński directory /papers/cc/: nbodies.zip (2020), cc-symmetric.pdf (= S1, diffed) | code public (zip not opened) |
| author pages / errata | yes | Zgliczyński page and FoCM 2023 abstract (S4) | group's 2023 summary still n=5,6,7 planar, 5,6 spatial |
| negative results that could rule out the idea | yes | S1 §1.2: exclusion cost x4e4 per body, n=7 = 98.9 h wall / 8.5e6 CPU-s | full n=8 by the same method infeasible (~1e6+ CPU-h by naive scaling) |
| source that poses the question verbatim | yes | S1: "For this reason we were not able to obtain a rigorous listing of CCs for n = 8." | the gap is stated in print by the authors themselves |
| competition (date checked) | yes, 2026-10-04 | MZ active 2026 (S6); interval/AI-era CC papers 2026 (S8 n=4 with formalization) | medium-high: incumbents own the code; S8 suggests other computational groups entering CC area |
| "assume it is already solved" | partial | S1 and S3 read in full; S2 not fully read; Moeckel 1989 / Ferrario 2002 not obtainable | no listing found; Google Scholar not accessible (owner task) |

Openness label: `OPEN_CONFIRMED_AS_OF_20261004` for the planar n = 8 full rigorous listing and for a rigorous
symmetric-class listing for n = 8..10 (no source found; caveat: Google Scholar and the publisher citing lists not
checked, MZ's code archive not opened). Written before compute beyond the pilot (< 0.5 CPU-h).

## 3. Feasibility pilot
A1 (`work/A1_multistart_krawczyk/`): numpy multistart damped Newton on the normalised CC equations, classes deduplicated
by the sorted mutual-distance vector, each class certified by an arb (python-flint, 128-bit) Krawczyk test on the
augmented system G(q, mu) = (F(q) + mu Jq0, <Jq0, q - q0>) in R^{2n+1} (rotation removed; mu = 0 forced by the
angular-momentum identity). Result: n = 3..7 give 2, 4, 5, 9, 14 classes, all 34 Krawczyk-certified and all matching S1's P values (F02); n = 8 (60000 starts, 620 s) gives 20 certified classes, 18 numerically symmetric and the 2 asymmetric ones of S1 App. A.3.1, matching the non-rigorous count 20 of S3 (F03). This certifies existence and local uniqueness of each class
found, not completeness.

A2 (`work/A2_symmetric_bnb/`): vectorised numpy interval branch-and-bound (no directed rounding, so a cost
measurement only) on the reduced symmetric system with S1's a priori bounds (Thm 11 radius, Thm 6 distance). Measures
boxes needed to reach width 1e-2 per subclass for n = 3..6, to extrapolate the cost of the n = 8 symmetric subclasses.
Result (F04): n = 3 subclasses finish instantly with the right cluster counts; n = 4 needs 2e5-3.5e6 boxes; n = 5 subclass (3,1) needs 9e6 boxes (539 s) and leaves 3.4e5 near-collision residual boxes; (1,2) did not finish in the cap. Extrapolation: about 3e10 boxes per 8-dimensional n = 8 subclass with this naive exclusion, i.e. CPU-days in compiled code with MZ's extra tests. Total pilot compute about 0.4 CPU-hours.

## 4. Scores (0–5, each with one evidence sentence)
| criterion | score | evidence |
|---|---|---|
| Novelty opportunity | 3 | The n = 8 gap is stated verbatim in S1 and no 2019-2026 listing was found (arXiv API, S2 citations, web), but the weaker symmetric unit is not posed anywhere in print. |
| Significance / impact if correct | 3 | Full n = 8 listing would answer the case S1 names as not achieved (S1 p.4: "we were not able to obtain a rigorous listing of CCs for n = 8") and would be a 5, but the realistic unit (symmetric subclass) is "new exact values" level, scored 3. |
| Agent comparative advantage (§5) | 3 | Krawczyk verifier rebuilt from the definition in < 1 h and reproduces S1's lists for n <= 7 (F02); the symmetric reduction drops the dimension from 13 to 8, but the full n = 8 needs a new exclusion idea the agent does not have. |
| Verification strength | 4 | Existence boxes are arb Krawczyk certificates re-checkable in seconds; the exclusion part is a box tree that can be re-run independently (CAPD or arb), as S1 does. |
| Compute feasibility | 2 | F04: extrapolated cost for one 8-dimensional symmetric subclass is CPU-days in compiled code with directed rounding, not hours; full n = 8 is ~1e6+ CPU-hours (S1 scaling). |
| Data accessibility | 5 | Purely synthetic mathematics; S1's P lists are public in the arXiv PDF. |
| Time to first falsifiable result | 4 | The first signal (reproduced S1 counts with certified boxes) took under one hour (F02). |
| Path to minimum publishable unit | 2 | The symmetric-only listing for n = 8 is a narrow, unsolicited unit; it does not settle the n = 8 count (asymmetric CCs exist, S1 A.3), so its publishability as a CMDA note is uncertain. |
| Prior-art saturation risk (5 = low) | 2 | Small expert group (MZ) owns the method and public code, is active in 2026 (S6), and could produce a symmetric listing quickly. |
| Venue fit | 3 | CMDA / SIADS / Exp. Math. accept computer-assisted CC listings (S1, S2, S3 venues). |
| Reproducibility | 4 | Each pilot command reruns in minutes on 1-2 cores; a full exclusion run would be CPU-days. |
| Human-expert dependency (5 = low) | 3 | The a priori bounds and reduced symmetric system need careful checking (degenerate subclasses, collisions with the axis) that an expert should review. |

Lead class (brief §5.1): certified computational enumeration (exhaustive search with certificates). Gates for track P:
comparative advantage 3 >= 3 and verification 4 >= 3: pass. EV per run (ordinal): P(correct and novel) moderate
(about 0.4 for the symmetric unit given competition) × value low-medium (significance 3 at best for the realistic
unit) × P(terminal) low (compiled interval code with directed rounding + CPU-days + expert review) / many remaining
runs (>= 8) -> low EV per run compared with candidates that have a quick certified unit.

## 5. Decision
Gates: safety pass (pure mathematics); data ethics n/a; IP/employment: no issue identified; licenses: S1 text not
redistributed, only short quotes and numbers.

High-ceiling test (§5.1): significance of the full n = 8 listing would be 4-5, but no route to it is visible (needs a
new exclusion idea; naive scaling ~1e6 CPU-h), so it is not added to the high-ceiling shortlist.

Decision: **PARK**. Reason: the gap is real and confirmed open (F01), and the pilot shows the agent can reproduce
and certify the published lists (F02, F03), but (i) the headline n = 8 listing is infeasible with the published method
and no new exclusion idea is in hand, (ii) the weaker symmetric unit costs an estimated CPU-days per subclass in
compiled code with directed rounding (F04), is not posed in print, and does not settle the n = 8 count, and (iii) the
incumbent group owns the code and is active. Reopen if: the owner wants a symmetric-class listing as a methods note,
or a new exclusion strategy (e.g. Morse-theoretic counting with certified indices, a priori bounds that confine
clusters, or homotopy-continuation completeness certificates) becomes available.

Kill criteria (pre-registered 2026-10-04): K1 an n = 8 planar or symmetric-class rigorous listing is found in print ->
KILL (PRIOR_ART_COLLISION). K2 a compiled pilot of one n = 8 symmetric subclass needs > 200 CPU-hours -> KILL for the
symmetric unit. K3 owner judges the symmetric-only unit not publishable -> KILL.

## Red-team addendum (2026-10-04)
`red_team/RED_TEAM_2026-10-04.md`: F01, F02, F03 survive (independent mpmath.iv re-certification, distinctness of
the 20 n = 8 classes certified). F04 downgraded to `OBSERVED_PATTERN`: the "CPU-days per subclass" extrapolation is
for the naive method only; S1 Table 4 interpolation suggests order one CPU-hour per 8-dimensional subclass, so the
cost of the symmetric unit is undetermined (about 1-100 CPU-hours) and the compute-feasibility score of 2 above is
pessimistic for the symmetric unit (it stands for the full n = 8 listing). Decision PARK unchanged; its reason is the
full-n = 8 exclusion gap and the publishability of the symmetric-only unit (K3), not F04's cost.
