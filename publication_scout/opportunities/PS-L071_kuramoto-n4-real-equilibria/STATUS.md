# PS-L071 status

Track(s): P · Ladder level: 7 · Label: `INDEPENDENTLY_VERIFIED_CANDIDATE` · Status: active · Role: secondary (high-value signal) · Lead class
(brief §5.1): finite search with cheap exact verification
Responsible human: Jared Vogler · Conception record: n/a (track P)

**Frozen statement (quote the source's wording):** "It is open as to whether or not this bound is tight for any case
n >= 4" (Lindberg et al., arXiv:2010.03069, Sec. IV-B; bound = C(2n-2, n-1) = 20 for K4); "It is an open question
(first posed in [2, Question 5.1]) whether the upper bound of C(2n-2,n-1) can be achieved for n >= 4" (Coss et al.,
arXiv:1705.06568v2, Sec. 1). See deep_dive.md §1.

**Why an agent can win here (§5):** cheap exact verification of any found instance; small parameter space (5-8 dims).

**Strongest prior art (with inspection level):** MNMH arXiv:1603.05908 (full text): 16 real, conjecture <= 16;
Lindberg et al. arXiv:2010.03069 (full text): 18 found numerically, 20 open; Harris–Hauenstein–Szanto arXiv:2002.04707
(full text Sec. 4): uniform coupling max 10.

**Attack strategies:** A1 hill-climb screening + exact certification: done 2026-10-03, best 18 (signed), 16 (positive);
A2 exact analysis of the P = 0 case: done 2026-10-03 (F06 reduction; cap conjecture open, F07); A3 discriminant-aware CMA-ES search: done 2026-10-03, 886,361 screened evaluations, found 20 (F05); A4 blow-up mechanism + integer family (F08). Ledger: `work/SEARCH_LEDGER.md`.

**Kill criteria (pre-registered 2026-10-03):** if A2 proves the P = 0 cap is 18 and A3 (>= 10^6 evaluations) finds no
20 with P != 0, retire the 20 target.

**High-ceiling budget and milestones (brief §8.5; campaigns only):** not a campaign (probe only).

**High-value signal (brief §9.6): 2026-10-03, F05 (certified K4 instance with all 20 equilibria real, all couplings positive) + F08 (integer family), next milestone level 8 (owner bibliographic checks T1/T2/T4) and Part C (SPEC + minimal checker + CI gate, rigorous blow-up proof, note).**
Statement fidelity (red_team/STATEMENT_FIDELITY_2026-10-03.md): answers exactly the open question in Bates–Breiding–Chen–Hauenstein–Leykin–Sottile, arXiv:2302.08585 ("It remains unknown if all 20 complex equilibria can be real"); answers for n = 4 the question Coss et al. (arXiv:1705.06568) attribute to Baillieul–Byrnes Q5.1; refutes the MNMH (arXiv:1603.05908) at-most-16 conjecture as stated (nonzero P and either sign allowed there). Does NOT answer Lindberg et al. (arXiv:2010.03069) Question 1 as worded (zero injections); at P = 0 the cap may be 18 (F06, Conjecture C class-2 part, open).
Kill-rule status: the pre-registered rule (retire the 20 target if A2 proves an 18 cap at P = 0 and A3 finds no 20) is moot: A3 found and certified 20.

**Part C progress (2026-10-03, claude/jolly-faraday-tnc5k0): C4–C6 done locally, CI not yet observed.** C4:
`verification/manifest.sha256` (17 frozen files). C5: `verification/SPEC.md` + `verification/minimal_checker.py`
(standard library only, independent of project code): F05 -> D = 20, squarefree, back-substitution of the RUR into all
six defining equations exact, 20 real (Sturm + 20 isolating intervals), ~106 s on one core; F08 N = 20 -> 20 real
(finding F09). C6: `verification/verify_publication.sh` (stages S0 pinned deps, S1 manifest, S2 minimal checker, S3
cross-implementation, S4 negative controls, S5 assumption audit, S6 family stress, S7 evidence JSON, S8 PASS) passed
locally (`verification/verify_publication_local_2026-10-03.log`); workflow `.github/workflows/ps-l071-publication.yml`.
Checklist: `expert_review/HANDOFF_CHECKLIST.md`. Red team 2026-10-03c (`red_team/REDTEAM_2026-10-03c_partC.md`, Krawczyk + sympy F5B, no project code): all Part C claims survive. Level stays 7 (8 = owner bibliographic checks; 9 needs the CI gate
green on GitHub).

**Evidence so far:** verification/minimal_checker.py + verify_publication.sh (Part C gate), verification/exact_count.py (+ mnmh_table1_reproduction.out), verification/krawczyk_angles.py,
findings/F02, F04 certificate_params.json + exact_count.out + independent_checks.out.

**Next gate:** level 8 remains the bibliographic/priority gate. A 2026-10-05 freshness search again found the general K4/arbitrary-coupling literature explicitly describing 18 real equilibria versus 20 complex and asking whether all 20 can be real, with no indexed 2024–2026 all-20 construction found; see `literature/PRIORITY_RECHECK_2026-10-05.md`. Direct Baillieul–Byrnes / published Lindberg / MathSciNet–zbMATH checks and independent expert verification remain required.

**Human-only items:** specialist bibliographic check (MathSciNet; Lindberg thesis) before any claim that the certified
18 or the positive-coupling 16 is new.

## Level history
| date | from → to | why (evidence) |
|---|---|---|
| 2026-10-03 | 0 → 1 | openness of the 20 question checked (deep_dive.md §2) |
| 2026-10-03 | 1 → 2 | MNMH Table I 16-real instance reproduced exactly (verification/mnmh_table1_reproduction.out) |
| 2026-10-03 | 2 → 3 | certified 18 (F02) and positive-coupling 16 (F04) |
| 2026-10-03 | 3 → 4 | F05 survived a hostile red team (red_team/REDTEAM_2026-10-03b_A3.md) |
| 2026-10-03 | 4 → 5 | independent reconstruction from the parameter file only (Singular vdim, PARI polsturm, msolve; no A3 code) |
| 2026-10-03 | 5 → 6 | mechanism stated precisely: blow-up count #real = 5 + n_A + n_B + n_C, exact-count confirmed in 4 scaling regimes; integer family F08 (work/A4_mechanism/) |
| 2026-10-03 | 6 → 7 | certificate adequate for a finite claim (§11: exact checker, 3 further independent methods, negative controls) + statement-fidelity check done (red_team/STATEMENT_FIDELITY_2026-10-03.md) |

**CI gate (C6), 2026-10-04:** green on GitHub, run 37165915448 at `d2ca44ae` (PS_L071 publication verification). Level 9 becomes available once level 8 (owner T1/T2/T4) is met.


2026-10-04 top-50 pass 3: F05's 20 simple real equilibria plus the implicit-function theorem yields a nonempty open neighborhood of positive-coupling K4 parameters with all 20 equilibria real. This strengthens the isolated witness without changing the evidence ladder; bibliography/expert review remains the gate.
