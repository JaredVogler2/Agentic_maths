# Deep dive PS-L004 (+ PS-L005, PS-L010) — Open-shop normality threshold Nor(3), Sviridenko's conjecture, 3/2 bound

**Date:** 2026-09-27 (orchestrator). **Status:** `OPEN_CONFIRMED_AS_OF_2026-09-27` (Nor(3) per Sevastyanov 2019);
no new result yet (pilots reproduce known bounds only).

## 1. Frozen statements

Classical open shop O3||Cmax: jobs j with operation lengths p_{ij} ≥ 0 on machines i = 1..3, no preemption; ML = max
machine load, JL = max job length, LB = max(ML, JL); o_max = max p_{ij}. An instance is *normal* if OPT = LB.
* **Q1 (PS-L004):** Nor(3) = inf{x : every instance with ML ≥ x·o_max is normal}. Known **4 ≤ Nor(3) ≤ 7**
  (lower: Sevastyanov 1995 instance; upper: Sevastianov 1998, Ann. Oper. Res. 83:179–211, as reported in
  Sevastyanov 2019). Surveys (Woeginger STACS 2018; *Elements of Scheduling* Ch. 11) cite only the older 8.5.
* **Q2 (PS-L010), Sviridenko's conjecture:** OPT ≤ LB + o_max for every instance (any m). No counterexample known
  (Sevastyanov 2019). For m = 3 it is implied by OPT ≤ (4/3) LB only when LB ≤ 3 o_max, and by normality when
  ML ≥ 7 o_max, so the open window for m = 3 is 3 o_max < LB < 7 o_max (our derivation).
* **Q3 (PS-L005):** OPT ≤ (3/2) LB for every instance (Woeginger OP 10); proved (with 4/3) for m = 3 by a 200 h
  computer case analysis (Sevastianov & Tchernykh, ESA 1998); open for m ≥ 4.

## 2. Prior-art audit

Full details and hashes in `LITERATURE/openshop_normality_sources.md`. Read in full: Woeginger 2018; Woeginger EoS
Ch. 11; Sevastyanov 2019 (SEMI 16:406–426); Chernykh–Sevastyanov 2017 (abstract). Metadata/abstract only:
Sevastyanov 1995 (MOR), Sevastianov 1998 (AOR), Kononov–Sevastianov–Tchernykh 1999 (AOR 92), Strusevich 2022 (C&OR
review), Ahmadian et al. 2021 (EJOR review). OpenAlex: all 52 works citing Sevastyanov 1995 checked by title — none
improves Nor(3). **Gap:** the two reviews (2021, 2022) and the 1998 paper itself are unread (paywalls); Chernykh's
routing-open-shop papers may contain classical m = 3 normality refinements.

## 3. Pilots (`pilots/eta3/`)

* Exact CP-SAT normality oracle (`normal.py`, ~2 ms per small instance) and exact optimum (`opt.py`); padding with
  single-operation dummy jobs preserves abnormality, so equal-load instances suffice for lower-bound search.
* Structured and hill-climbing searches (K ≤ 30): best abnormal ratio = the known construction (1 + 3(K−1)/K → 4).
* Sviridenko gap search (m = 3, 4, ≤ 9 jobs, K = 6): best (OPT − LB)/o_max = 0.5 (a violation needs > 1).
* Hand analysis: extra full unit jobs *add* flexibility (cyclic staircases), so beating 4 needs a new rigidity idea.

## 4. Scores (for the cluster, driven by Q1)

| criterion | score | evidence |
|---|---|---|
| Novelty opportunity | 4 | Sevastyanov (2019) states the exact Nor(m) is open; the gap [4, 7] has stood since 1998. |
| Publication significance | 4 | Closing or narrowing a named open problem of open-shop theory (listed by Woeginger) matters to scheduling theory. |
| LLM/coding-agent tractability | 2 | Naive searches only reproduce known bounds; an improvement needs either a new construction idea or a new proof method. |
| Verification strength | 5 | Abnormality of an integer instance is a finite infeasibility claim (SAT/DRAT or exhaustive); normality is an explicit schedule. |
| Compute feasibility | 4 | Oracle calls are milliseconds; a computer-assisted upper-bound proof could be heavy (1998: 200 h for the 4/3 result). |
| Data accessibility | 5 | Synthetic. |
| Time to first falsifiable result | 3 | Days for a serious structured search; weeks for a proof attempt. |
| Path to minimum publishable unit | 3 | A new lower bound (> 4) would be publishable immediately; failing that, only evidence (not publishable alone). |
| Prior-art saturation risk (5 = low) | 4 | Dormant; one expert group (Novosibirsk); reviews unread. |
| Venue fit | 5 | J. Scheduling, OR Letters, Discrete Applied Math., Annals of OR, EJOR. |
| Reproducibility | 5 | Certificates are explicit instances/schedules. |
| Human-expert dependency (5 = low) | 3 | A proof-side result would need specialist review; the 1998 paper should be read by someone with access. |

## 5. Decision

`KEEP` as the **exploratory, high-variance** project (IE scheduling; different method and failure mode from the two
counterexample projects). Kill criteria: 2 CPU-days of structured search (multi-job staircases, non-uniform fillers,
two-operation jobs, symmetric constructions) without a ratio above 4, and no proof idea for an upper bound below 7.
