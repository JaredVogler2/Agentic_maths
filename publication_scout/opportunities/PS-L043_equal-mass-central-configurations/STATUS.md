# PS-L043 status

Track(s): P · Ladder level: 2 · Label: `OPEN_CONFIRMED_AS_OF_20261004` · Status: parked · Role: none · Lead class
(brief §5.1): certified computational enumeration
Responsible human: Jared Vogler · Conception record: `CONTRIBUTION_LOG.md`

**Frozen statement (quote the source's wording):** Lead: "Give a computer-assisted proof of the complete list (count
up to similarity/symmetry) of central configurations (CCs) of the planar Newtonian n-body problem with n = 8 equal
masses (and/or the spatial problem with n = 7 equal masses). Weaker unit: the complete rigorous list of
reflection-symmetric planar CCs for n = 8, 9, 10." Source gap (S1, Moczurad–Zgliczyński 2019): "For this reason we
were not able to obtain a rigorous listing of CCs for n = 8." Equivalence: translation, rescaling, rotation,
reflection, permutation (S1 §1.2). See `deep_dive.md` §1 for the definition of the symmetric class.

**Why an agent can win here (§5):** certificates are standard and re-implementable (done, F02); the symmetric class cuts
the dimension from 13 to 8; but the full n = 8 needs a new exclusion idea. See `lead.md`.

**Strongest prior art (with inspection level):** S1 MZ 2019 (full text): rigorous n = 5, 6, 7 (5, 9, 14 classes);
S2 MZ 2020 (abstract): spatial n = 5, 6; S3 Doicu–Zhao–Doicu 2020/22 (full text): non-rigorous n = 8: 20, n = 9: 42,
n = 10: 67; S4 FoCM 2023 abstract (full). `literature/sources.md`.

**Attack strategies:** A1 multistart + arb Krawczyk: done n = 3..8 (F02, F03); A2 interval B&B on the reduced
symmetric system: Python cost pilot done (F04, naive method only; red team: cost of the symmetric unit undetermined, ~1-100 CPU-h per subclass), compiled version not started; A3 completeness via Morse equality /
homotopy continuation: not started. Ledger: `work/SEARCH_LEDGER.md`.

**Kill criteria (pre-registered 2026-10-04):** K1 a rigorous n = 8 planar or symmetric-class listing is found in print
-> KILL (PRIOR_ART_COLLISION). K2 a compiled (C++ or arb, directed rounding) pilot of one 8-dimensional n = 8
symmetric subclass extrapolates to > 200 CPU-hours -> KILL the symmetric unit. K3 owner judges the symmetric-only unit
not publishable -> KILL.

**High-ceiling budget and milestones:** n/a (no route to the full n = 8 listing).

**High-value signal (brief §9.6):** none.

**Evidence so far:** `work/A1_multistart_krawczyk/` (cc_core.py, krawczyk_arb.py, multistart.py, compare.py,
mz2019_P_values.json, out/n{3..8}_s1.{txt,json}); `work/A2_symmetric_bnb/` (sym_bnb_pilot.py,
out/pilot_scaling.txt). All agent-written: correlated verification. Red team 2026-10-04 (`red_team/RED_TEAM_2026-10-04.md`): independent mpmath.iv certifier confirms F02/F03 (54/54 certified, distinctness certified, 28 controls pass); F04 label downgraded to `OBSERVED_PATTERN`; level 2 and PARK upheld.

**Next gate:** owner decision (parked). If reopened: compiled interval B&B with directed rounding + Krawczyk exclusion
+ S1 cluster tests for the n = 8 subclass (a,p) = (6,1); measure CPU-hours against K2; tabulate the 18 symmetric n = 8
classes by (a,p).

**Human-only items:** none required. Optional: Google Scholar "cited by" for S1/S2 (search not available to the agent).

## Level history
| date | from → to | why (evidence) |
|---|---|---|
| 2026-10-04 | 0 → 1 | novelty/competition gate written before compute (`deep_dive.md` §2, F01) |
| 2026-10-04 | 1 → 2 | S1's lists for n = 3..7 reproduced (2, 4, 5, 9, 14 classes), every class Krawczyk-certified in arb (F02) |
