# PS-L081 deep dive: certified crystal structure prediction (lattice allocation IP)

## 1. Frozen statement
Periodic lattice atom allocation (Gusev et al. 2023): fixed cubic cell L, uniform g^3 grid, composition counts; binary
x_{site,species} (or x_{orbit,species} under a space-group constraint); at most one ion per site; exact stoichiometry;
objective = periodic Coulomb (Ewald) + Buckingham pair energy; closeness rule (min image distance >= 0.75(R_a+R_b),
in ipcsp a 300 eV penalty). A solution is a certified global minimiser of this finite problem. Lead asks: new
compositions, symmetry reduction, open solvers, and a rigorous bound E_discrete* - E_continuous*.
Ambiguity: "continuous global minimum" (fixed cell? free cell?) is not defined in the lead; the Nature paper follows
the IP with a local GULP relaxation only.
Well-posedness (red team 2026-10-03, F08): the Buckingham term -C/r^6 (C > 0, e.g. O-O C = 175) diverges to -infinity
as r -> 0, so the continuous problem has no minimum unless the closeness (hard-core) constraint is carried into the
continuum. On the SrTiO3 g=4 grid, dropping closeness lowers the minimum from -158.42 to -301.06 eV (O-O 0.975 A).
Any gap bound E_discrete* - E_continuous* must be stated with the hard-core constraint.

## 2. Prior-art audit (§12)
| step | done? | what was searched / read (inspection level, date) | finding |
|---|---|---|---|
| earliest relevant work | partly | Adamson et al. arXiv:1910.12026 (hardness), Antypov et al. SEA 2020 (metadata, 2026-10-03) | group's own earlier work |
| strongest current work | yes | Gusev et al. Nature 2023 (metadata; full text read by scout 2026-10-02, not re-read) + full ipcsp code | baseline; already uses space-group orbits |
| papers citing the strongest work | yes | Semantic Scholar: 54 citing works (literature/s2_citing.txt); OpenAlex BLOCKED (rate limit) | no certified extension, no open-solver work, no gap bounds found |
| exact equations / distinctive numbers | yes | -158.758 / -158.76 found in ipcsp summary and arXiv:2604.23921 Table 2 | led to F04 |
| equivalent formulations / older terminology | partly | QUBO/HUBO CSP (Couzinie 2023-25), Ising machines (CRYSIM 2025; Ichikawa 2023-26), "periodic lattice allocation" | heuristics only, no certificates |
| equivalent formulations: exact lattice ordering (added after red team) | yes (metadata) | Huang et al. PRB 2016 arXiv:1604.06722 (MAX-SAT, open code); Larsen, Jacobsen, Schiøtz PRL 2018 arXiv:1712.07427 (exact MIP); pymatgen EwaldMinimizer (open B&B); GOAC npj 2025; Saquai et al. arXiv:2605.24557 (May 2026) | missed by discovery audit; exact open methods for close relatives exist since 2016, so "open-source exact solver" has little novelty value (S14-S18) |
| recent preprints (24 months) | yes | arXiv:2604.23921 (full text), 2606.07927 (abstract), 2504.06878 (abstract), 2506.04195 (metadata) | group active; no certified extension |
| theses / dissertations | no | not searched (time) | gap in audit |
| code and data repositories | yes | lrcfmd/ipcsp (last commit 2023-05-15), StavGer/CSP-with-GNNs (cited, not inspected) | ipcsp frozen |
| author pages / errata | no | Nature errata not checked | gap |
| negative results | yes | arXiv:2604.23921: Gurobi in P1 fails to reach optimum within 24 h for all but SrTiO3 Z=1 | P1 certification hard even with Gurobi |
| source posing the question verbatim | partly | Nature AAM (via scout): "Further development will integrate this configuration space screening with the space group symmetry and unit cell metric determination" | future-work sentence only |
| competition (last 12 months, 2026-10-03) | yes | Gusev et al. GNT-CSP (Apr 2026), Adamson CCIS (Nov 2025), MACS (NeurIPS 2025), Koshoji (Jun 2026), CRYSIM (2025) | moderate; the original group continues the line |
| assume already solved | partly | read GNT-CSP full text; Nature paper not re-read | no evidence it is solved; also no evidence anyone wants it |

Openness label: `OPEN_CONFIRMED_AS_OF_20261003` (for the incremental direction: certified new compositions with open
solvers / gap bounds). Audit written before >1 CPU-h was spent (total compute ~0.6 CPU-h).

## 3. Feasibility pilot
- A1 (work/A1_exhaustive_P1_g4): exhaustive enumeration reproduces the SrTiO3 g=4 P1 optimum, -158.4196662083 eV,
  unique, gap 4.87 eV (F01); independent checker + second enumeration + negative controls pass.
- Discrepancies found and explained exactly: ipcsp IP objective double-counts same-species Buckingham self-image
  energy (-0.338180 eV, reproduces published -158.758; F04); GULP Coulomb constant (-0.001435 eV per formula unit).
- A2: 62/246 ipcsp orbit files are strict refinements of true orbits, incl. 6 Table-1 settings (F05).
- A3: HiGHS certifies SrTiO3 Z=8 (P23, 66 s) and Z=27 (Pm-3m, 208 s) optima (F02); fails on 5-atom P1 (F03).

## 4. Scores (0-5)
Revised by the finalizer on 2026-10-03 after `red_team/RED_TEAM_2026-10-03.md` (original scores in the LOG).
| criterion | score | evidence |
|---|---|---|
| Novelty opportunity | 1 | Symmetry reduction is already in the baseline, exact open lattice-ordering methods exist since 2016 (S14-S16), and plain enumeration certifies the hardest symmetric rows (F07), so "open certificates" is not new in kind. |
| Significance (§8.2 scale) | 2 | For the track-P extension: certifying further symmetric compositions is cheap (F07) and only valued relative to a fixed cell and force field. A track-O reproduction note could reach 3, because F04 changes a cited number (-158.76 IP value in arXiv:2604.23921 Table 2). |
| Agent comparative advantage | 3 | Corrected (was 2): exhaustive orbit enumeration certifies MgAl2O4_4 and SrTiO3_5 (Gurobi 5326 s and 5263 s) in about 3.5 s on one core (F07), so open tools do reach the published range in symmetric settings; F03 only shows one HiGHS formulation fails in P1, where every method struggles. |
| Verification strength | 4 | Allocations and energies are checkable from definitions in seconds (check_energy.py); enumeration certificates are complete searches; HiGHS optimality has no proof log. All checks agent-written (correlated). |
| Compute feasibility | 3 | Symmetric settings run in seconds (F07); P1 at Z >= 8 is beyond enumeration and beyond Gurobi in 24 h per arXiv:2604.23921. |
| Data accessibility | 5 | ipcsp MIT code and published force fields suffice; no ICSD needed. |
| Time to first falsifiable result | 4 | First reproduction in one run. |
| Path to minimum publishable unit | 2 | A reproduction/audit note (F01-F05, F07 timings) is at best a short software/reproducibility note. |
| Prior-art saturation (5 = low risk) | 2 | Original group active (Apr 2026); exact lattice-ordering line (2016-18) and recent heuristics (2025-26). |
| Venue fit | 2 | Digital Discovery / JOSS-type note plausible; no solver contribution for Math. Prog. Comp. |
| Reproducibility | 5 | Everything reruns in under 10 minutes from this folder. |
| Human-expert dependency (5 = low) | 2 | Choice of compositions, force fields and cells, and any upstream report, need a materials chemist and owner authorisation. |

Lead class (§5.1): computational reproduction / optimisation benchmark. Track-P gates: comparative advantage 3 -> the
gate passes; the high-ceiling test fails (significance 2, novelty 1). EV/run: low.
Note on the Table-1 count: the "13 of 16 non-P1 rows" figure (discovery, lead.md) could not be reconciled with ipcsp
`typical_results/summary.txt`, where 15 of the 16 Gurobi rows use a non-P1 group (only SrTiO3_1 is P1). The Nature
Table 1 itself was not re-read; either way most published rows are symmetric.

## 5. Decision
Gates: safety PASS; data ethics n/a; IP: MIT code, method published (no patent check needed for track P/O);
licences: ipcsp MIT, GULP not used (licence not accepted).
High-ceiling test: fails (significance 2).

**PARK** (reason revised after the red team, 2026-10-03). The original reason (comparative advantage 2 because open
tools cannot reach the published range, citing F03) is withdrawn: F07 shows the opposite for symmetric settings.
PARK now rests on (i) low novelty and significance: certified optima in fixed symmetric cells are cheap by exhaustive
orbit enumeration (F07), and exact open lattice-ordering methods exist (S14-S16), so new certificates of this kind
are not a contribution; (ii) P1 certification, the genuinely hard part, is out of reach for every method tried here and
for Gurobi in 24 h (arXiv:2604.23921, F03); (iii) the discrete-to-continuous gap needs the hard-core constraint (F08)
and no finite reduction is in sight; (iv) new compositions need a chemist's choice of cell and force field. The
realistic output is a track-O reproducibility/benchmark note (F01-F05, F07), whose upstream report is a public action
needing owner authorisation. Kill criteria (K1 replaced) and unpark conditions are in STATUS.md. All verification is
agent-written and therefore correlated evidence.
