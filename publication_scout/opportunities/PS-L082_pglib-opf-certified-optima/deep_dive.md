# PS-L082 deep dive: PGLib-OPF v23.07 certified optima (2026-10-04, run claude/jolly-faraday-7vsbpx)

## 1. Frozen statement
Lead PS-L082 (quoted in `STATUS.md`): for small/medium PGLib-OPF v23.07 instances (typ/api/sad), give the certified
global optimum (relative gap <= 1e-4 or exact enclosure) with (a) a lower bound validated in exact/interval arithmetic
and (b) an AC-feasible incumbent verified by interval methods; identify inconsistent published gap figures (case14_ieee__sad
3.89%). Model: PowerModels ACP formulation as used for BASELINE.md (|S| thermal limits at both branch ends, angle
difference limits, polynomial costs). Ambiguity: model conventions differ between groups (e.g. Oustry's repository values
for case3/case5/case30 TYP differ from BASELINE), so "the" optimum is convention-dependent. Self-posed by the scout; no
paper poses it verbatim.

## 2. Prior-art audit (§12)
| step | done? | what was searched / read (inspection level, date) | finding |
|---|---|---|---|
| earliest relevant work | yes | Gopinath et al. arXiv:1910.03716 (full text, 2026-10-04); Kocuk-Dey-Sun cited in S7 (not read) | v19.05 small cases closed (SDP-BT), case14 sad 0.11% root, Lasserre-2 0.00% |
| strongest current work | yes | Oustry OJMO 2022 Table 2 (full text) | all v21.07 instances < 57 buses GOPT at 0.01% incl. case14_ieee_sad |
| papers citing the strongest work | partial | web searches only; OpenAlex/Semantic Scholar citation list NOT checked | Tang et al. 2025 (2506.13402), Iranpour-Narimani 2025 |
| exact equations / distinctive numbers searched | yes | "3.89" located in 2505.18435 Table I (full text) | F02 |
| equivalent formulations / older terminology | partial | "verified"/"directed rounding"/"certified" SDP bounds OPF | Oustry et al. PSCC 2022 certified LBs |
| recent preprints (last 24 months) | yes | arXiv 2505.18435, 2506.13402 (abstract), 2511.15624 (snippet), LAPSE 2026.0277 (scout record) | no interval-verified v23.07 table |
| theses / dissertations | no | Oustry PhD thesis not read (owner task) | open risk (K2) |
| code and data repositories | yes | pglib-opf repo (BASELINE, CHANGELOG, tags), aoustry/dualACOPFsolver results table (full file) | certified LBs for TYP in repo |
| author pages / errata | no | - | - |
| negative results that could rule out the idea | yes | Iranpour-Narimani curse-of-dimensionality remarks | not a rule-out |
| source that poses the question verbatim | no | none found | self-posed |
| competition (date checked) | yes, 2026-10-04 | 2025: Iranpour-Narimani (QC-B&B), Tang et al. (dynamic relaxations); 2026: Yin-Charitopoulos robust AC-OPF | active, several groups; no AI-lab activity seen |
| "assume it is already solved" | yes | Oustry OJMO 2022 and PSCC 2022 read in full (sections with results) | largely solved in floating point; certified LB exists for TYP |

Openness label: `PARTIAL_PRIOR_ART` (F01). The only open residue is a rigorously certified (LB and UB) table for v23.07,
whose entries all agree with published values so far.

## 3. Feasibility pilot
`work/A1_pilot_case14/` (one block, < 5 CPU-minutes for the 14-bus and 5-bus cases): Shor SDP via cvxpy/Clarabel,
exact-rational Lagrangian certificate (Fraction arithmetic, exact LDL^T for lambda_min), SLSQP local solve with 1e-6
margins, Krawczyk existence/uniqueness proof in arb, all limits checked on the enclosure. Certified gaps:
case14_ieee 8.1e-7, case14_ieee__api 6.3e-6, case14_ieee__sad 9.2e-4, case5_pjm 5.2e-2, case5_pjm__sad 1.2e-5 (F03).
Negative controls detect tightened angle and voltage limits; perturbed multipliers give a weaker valid bound.
case30_ieee: exact Fraction LDL^T of the 60x60 matrix is too slow (see `run_case30_ieee.log`); needs interval Cholesky.

## 4. Scores (0–5, each with one evidence sentence)
| criterion | score | evidence |
|---|---|---|
| Novelty opportunity | 1 | Oustry OJMO 2022 Table 2 closes all v21.07 cases < 57 buses and Oustry et al. PSCC 2022 already certify SDP LBs rationally (F01). |
| Significance (§8.2 scale) | 1 | A certified table re-confirms known values (F03 matches every published figure) - "an extra table entry". |
| Agent comparative advantage | 2 | Certification post-processing is cheap for an agent (seconds per case), but closing gaps rigorously needs certified OBBT/B&B, which experts already run. |
| Verification strength | 4 | LB is an exact rational with exact PSD proof; UB is a Krawczyk enclosure with limit checks and negative controls. |
| Compute feasibility | 4 | 5/14-bus cases take seconds; 30-118 buses need interval Cholesky instead of exact LDL^T (engineering, not compute). |
| Data accessibility | 5 | PGLib-OPF files are public (license CC BY 4.0 per lead record - to confirm) and versioned by tag. |
| Time to first falsifiable result | 5 | First certified gap obtained within the first hour. |
| Path to minimum publishable unit | 2 | Only a data note / open table (track O); no correction-grade discrepancy found (F02). |
| Prior-art saturation (5 = low risk) | 1 | LANL, Oustry/Liberti, Magron/Lasserre, Narimani groups all active 2020-2026. |
| Venue fit | 2 | Possible as a short data note or GitHub release; weak for IEEE TPWRS letters given F01. |
| Reproducibility | 5 | One command per instance, pure Python, < 10 s each (`reproduction/REPRODUCTION.md`). |
| Human-expert dependency (5 = low) | 3 | Model-convention matching with PowerModels needs a power-systems reviewer's check. |

Lead class (§5.1): rank 2 with rank-1 flavour (re-check of printed figures). Track-P gate fails (comparative advantage
2 < 3). EV per run: P(correct and novel) low (~0.1, novelty mostly pre-empted) x value low (significance 1) x
P(terminal) moderate -> among the lowest in the portfolio.

## 5. Decision
Gates: safety PASS (benchmark verification); data ethics n/a; IP none; licenses: PGLib CC BY 4.0 (to confirm), code ours.
High-ceiling test: fails (no verbatim open question; significance 1).

**PARK.** Reason: the lead's central inconsistency is a weak-B&B residual (F02), global closure of these instances is
published (F01), and certified SDP lower bounds already exist (F01); our certificates (F03) confirm known values. A track-O
certified table remains possible but low value. Kill criteria K1-K3 in `STATUS.md`.
