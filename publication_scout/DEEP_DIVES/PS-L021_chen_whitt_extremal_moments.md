# Deep dive PS-L021 — Chen–Whitt extremal GI/GI/1 higher-moment orderings (withdrawn theorems)

**Date:** 2026-09-27 (orchestrator). **Status after this dive:** `CANDIDATE_COUNTEREXAMPLE` (exact finite-n
counterexamples to cases (a), (b), (c) of display (1), found by computation and confirmed by an independent brute-force
implementation; steady-state violation seen in floating point only). Nothing here is peer reviewed; no human has
checked it.

## 1. Frozen statement

GI/GI/1 queue, FCFS, starting empty: W_0 = 0, W_n = (W_{n−1} + V_{n−1} − U_{n−1})^+. Interarrival U ~ F with mean 1,
scv c_a², support in [0, M_a]; service V ~ G with mean ρ < 1, scv c_s², support in [0, ρ M_s] (parameterisation of
Chen–Whitt 2021 preprint §2.2). Special two-point laws (same source):
F_0 = {0 w.p. c²/(1+c²); 1+c² w.p. 1/(1+c²)}; F_u = {1 − c²/(M−1) w.p. (M−1)²/(c²+(M−1)²); M w.p. c²/(c²+(M−1)²)};
G_0, G_u the same shapes for the service class (scaled by ρ).

Display (1) of Chen & Whitt, *Applying optimization theory to study extremal GI/GI/1 transient mean waiting times*,
Queueing Systems (2022), DOI 10.1007/s11134-021-09725-8, quoting Theorems 1 and 3 of Chen & Whitt (2021a), for all
1 ≤ n ≤ ∞ and k ≥ 2, "for interarrival-time and service-time distributions with bounded support":
* (a) E[W_n(F_u,G)^k] ≤ E[W_n(F,G)^k] ≤ E[W_n(F_0,G)^k] for all G;
* (b) E[W_n(F,G_0)^k] ≤ E[W_n(F,G)^k] ≤ E[W_n(F,G_u)^k] for all F;
* (c) E[W_n(F_u,G_0)^k] ≤ E[W_n(F,G)^k] ≤ E[W_n(F_0,G_u)^k] for all F and G.

Correction (Chen & Whitt, Queueing Systems 102 (2022) 553–556, DOI 10.1007/s11134-022-09797-0), as returned by
WebFetch: "The error in Lemma 5 invalidates the proofs of Theorems 1 and 3. The error in Theorem 5 invalidates the proof
of Theorem 2. Thus, Theorems 1–3 become conjectures remaining to be proved or disproved."

**Target:** prove or disprove (a)–(c) for k ≥ 2; minimum publishable unit = certified counterexamples (finite n, and
steady state) plus the positive part that survives (n = 1 is classical), or a corrected statement.

## 2. Prior-art audit

| step | done? | what was read (inspection, date) | finding |
|---|---|---|---|
| earliest relevant work | yes | Whitt (1984) and Daley–Kreinin–Trengove (1992) cited in the 2022 paper (not read) | k = 1 extremal problem long open |
| strongest current work | yes | Chen–Whitt 2021 preprint `Extremal_Opt_040421sub.pdf` (full text, sha256 `4212b6c4…fd1f`); published version `Chen_Whitt_Opt_2022.pdf` (full text, sha256 `ebc39961…87f2`); correction (full text via Springer redirect) | display (1) and definitions as above; after the correction (1) is conjectural for k ≥ 2 |
| original 2021a paper | **no** | Springer paywall; not open access (Unpaywall); Whitt's index page Cloudflare-protected | exact hypotheses of Theorems 1–3 not read; the authors' own restatement is used |
| papers citing 2021a | yes | Semantic Scholar list of 16 citing works (2026-09-27): corrections, Chen–Whitt follow-ups (cumulants 2022; three-/two-point 2021b working paper), van Eekelen–van Leeuwaarden 2022 (3-page note), Páles–Szostok 2025 (general orders; abstract read, no queueing content), robust pricing 2024, M/M/s random rate 2023 | no publication found proving or disproving (a)–(c) for k ≥ 2 |
| exact phrases | yes | WebSearch for "Extremal GI/GI/1" with counterexample / second moment / three-point | nothing beyond the Chen–Whitt papers |
| theses | **blocked** | Yan Chen, *Extremal queueing theory*, PhD thesis, Columbia 2022 (existence per search snippet); Academic Commons protected by an anti-bot challenge | may contain updated statements; must be checked by a human before any claim |
| working paper 2021b (three- and two-point distributions) | no | not accessible | studies k = 1 counterexamples (per the 2022 paper) |
| code / data | – | none published | – |

Openness label: `OPEN_CONFIRMED_AS_OF_2026-09-27` for "prove or disprove (1) for k ≥ 2" in the published literature
we could access; **the dissertation gap is a real risk** (`NOVELTY_REQUIRES_EXPERT_REVIEW`).

## 3. Pilots (code in `pilots/chen_whitt/`)

* `cw_lattice.py`: exact E[W_n^k] (Fractions, Lindley recursion) and a fast float lattice version.
* `cw_search.py SEED TRIALS`: random 3-point F and G on a rational lattice (plus F_0, F_u, G_0, G_u), n = 1..8,
  k ∈ {2, 3}; flags every violation of (a) and (b) in floating point.
* `cw_verify.py`: re-checks flagged cases with the exact recursion **and** with an independent brute-force enumeration
  over all 2n-tuples of (U, V) using W_n = max(0, max_j Σ_{i ≥ j} (V_i − U_i)) (written separately; no recursion).
* `cw_breakdown.py`: 5 seeds × 400 trials → 621 parameter sets; float violations: (a) lower 34, (a) upper 138,
  (b) lower 1,927, (b) upper 611 (k = 2 and 3), for every n = 2..8; **none at n = 1** (consistent with the
  Tchebycheff-system argument, which does hold for n = 1).
* Exact confirmations (both implementations agree to the last digit), n = 2, k = 2, ρ = 3/4:
  * F = F_u(c_a² = 2, M_a = 13/4) = {1/9: 81/113, 13/4: 32/113}; G = {1/12: 107/156, 13/6: 17/56, 10/3: 23/2184}
    (mean 3/4, scv 7/4, support ⊂ [0, 33/8]); G_0 = {0: 7/11, 33/16: 4/11}; G_u = {11/24: 81/88, 33/8: 7/88}.
    E[W_2(F_u,G_0)²] = 2.187077 > E[W_2(F_u,G)²] = 2.169264: **violates (b) (lower) and (c) (lower)**.
  * Two further exact cases (F three-point) in `cw_verify.py` output.
* `cw_steady.py` (float, not rigorous): same F_u, G: E[W²] = 55.8043 versus 55.8892 for G_0, i.e. the (b)/(c) lower
  violation persists in steady state with a 0.15% margin.

## 4. Scores

| criterion | score | evidence |
|---|---|---|
| Novelty opportunity | 5 | Published theorems were withdrawn to conjectures in 2022 and we already hold exact counterexamples for finite n; no later resolution found in 16 citing works. |
| Publication significance | 4 | Corrects the status of results in *Queueing Systems* by a leading author and clarifies which extremal statements survive; the k = 1 main conjecture is untouched, which limits impact. |
| LLM/coding-agent tractability | 5 | The counterexamples came from a few hundred lines of exact arithmetic within an hour. |
| Verification strength | 5 | Finite-n claims are exact rational identities checkable by a 30-line program; two independent implementations already agree. |
| Compute feasibility | 5 | Seconds per parameter set on one CPU; steady-state certification needs only 1-D lattice computations with rigorous tail bounds. |
| Data accessibility | 5 | Synthetic distributions only. |
| Time to first falsifiable result | 5 | Achieved on day 1. |
| Path to minimum publishable unit | 4 | A certified counterexample note is ready in principle; a stronger paper adds the steady-state case, the mechanism, and which statements survive. |
| Prior-art saturation risk (5 = low) | 3 | Low literature saturation, but Chen's 2022 dissertation (unread) may already contain counterexamples. |
| Venue fit | 4 | Queueing Systems (which published the theorems and correction), OR Letters, Stochastic Models, PEIS. |
| Reproducibility | 5 | Pure Python, deterministic seeds, exact arithmetic, minutes to reproduce. |
| Human-expert dependency (5 = low) | 4 | Needs one expert check of the exact theorem hypotheses (2021a) and of the dissertation; otherwise self-contained. |

Competition 2024–2026: low (no follow-up papers found; the original student has left academia per a search snippet).

## 5. Decision

**PROMOTE** (primary-project candidate). Kill criteria: (i) the 2021a theorems carry a hypothesis that excludes all our
counterexamples (e.g. G with a smooth density *and* our smoothed counterexamples fail); (ii) the dissertation or another
source already publishes these counterexamples; (iii) an error in our model reading that a third implementation or an
expert exposes.

Immediate next steps: (1) third implementation in another language (C with GMP rationals); (2) minimal / cleanest
counterexamples for each of (a)-lower, (a)-upper, (b)-lower, (b)-upper, (c)-lower, (c)-upper, and a search for (c)-upper
(the headline); (3) smoothed (continuous) counterexamples; (4) rigorous steady-state certification (monotone
convergence lower bounds plus Chernoff tail upper bounds, exact arithmetic); (5) mechanism for n = 2 (explicit
formula); (6) novelty re-audit using terms derived from the result.
