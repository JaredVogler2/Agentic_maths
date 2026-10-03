# PS-L024 deep dive: monotone (switching-curve) server allocation in a two-stage tandem queue with abandonments

Run 2026-10-03, branch claude/jolly-faraday-hmxakl. Sections 1–2 were written before any heavy compute (about 1
CPU-minute of pilot had been spent, `work/A3_sweep/pilot_sweep.py`, seed 1).

## 1. Frozen statement

Source: Zayas-Cabán & Cochran, PEIS 37(3) (2023) 833–851, doi:10.1017/S0269964822000213, Section 5.1 "Rationale",
pp. 839–840 (full text read):

> "In the single-server Markovian model with preemption and abandonments during service, one might conjecture that if
> it is optimal to serve in station 1 (2) in state (𝑥1, 𝑥2), then it is also optimal to serve at station 1 (2) when
> there are more customers in station 1 (2) in state (𝑥1 + 1, 𝑥2) ((𝑥1, 𝑥2 + 1)). To show such a result, standard
> approaches include sample path arguments or a smoothed rate truncation approach. For either approach, abandonments
> lead to having to show several inequalities, such as submodularity, of the value function for the discounted cost
> problem and the relative value function for the long-run average cost problem (cf., [10]). Unfortunately,
> submodularity remains elusive when the number of jobs at each station is zero; that is, at the boundary of the state
> space. Despite this, the optimal server allocation policy might still have a threshold or switching curve structure,
> but proving such a result without submodularity or convexity is difficult."

and the conclusion (p. 845): "one way to show the optimality of switching curve policies is to show convexity and
submodularity of the value function ... We have attempted to prove these results in general, but up to this point
have been unable to do so."

**Model (Section 3 and the operator T of Section 4.1, p. 836), N = 1 server.** State (x1, x2) ∈ Z+². Poisson arrivals
λ1 to station 1 and λ2 to station 2. Every customer present at station c (waiting or in service) abandons at rate βc
(total rate xc·βc) and costs Kc on abandonment; holding cost hc per customer per unit time. The server works at one
station; service at station c has rate µc (preemptive). A station-1 completion joins station 2 with probability p and
leaves with q = 1 − p. The cost rate in T is x1(h1 + β1K1) + x2(h2 + β2K2). Criteria: α-discounted cost (Theorem 4.2)
and long-run average cost (Theorem 4.3; for min{β1, β2} > 0 no extra condition).

**Reading used for "optimal to serve at station c".** Write D1(x) = µ1[p f(x1−1, x2+1) + q f(x1−1, x2) − f(x)] and
D2(x) = µ2[f(x1, x2−1) − f(x)] (f = v_α or the relative value function w). In the interior (x1, x2 ≥ 1) serving
station 1 is optimal iff D1(x) ≤ D2(x) (the minimum in T). Write Δ(x) = D1(x) − D2(x).
* x1-half of the conjecture: Δ(x) ≤ 0 ⇒ Δ(x + e1) ≤ 0.
* x2-half: Δ(x) ≥ 0 ⇒ Δ(x + e2) ≥ 0.
A **strict counterexample** is a state where the hypothesis holds strictly and the conclusion fails strictly
(Δ(x) < 0 < Δ(x+e1), or Δ(x) > 0 > Δ(x+e2)); then the optimal action is unique at both states, so no tie-breaking
convention rescues the conjecture. On the boundary the action is forced by non-idling (Proposition 4.1(2)):
station 1 at (x1, 0), station 2 at (0, x2); neither half can fail there (shown in `verification/SPEC.md`), so every
counterexample is interior.

**Ambiguity noted.** The conjecture is informal ("one might conjecture"), does not fix the criterion (discounted or
average) and allows any p ∈ [0, 1] (p = 0 is the Down–Koole–Lewis model, as the paper says on p. 839). We test both
criteria and p ∈ {0, 1/2, 1} separately, and report separately what is already in the literature (p = 0).

**What counts.** A counterexample = explicit rational parameters and interior states with a strict violation,
certified in exact arithmetic on a truncated chain, with evidence that the truncation does not change the sign at the
reported states. A truncation-free proof is beyond this run (see §3 caveats).

## 2. Prior-art audit (§12)

| step | done? | what was searched / read (inspection level, date) | finding |
|---|---|---|---|
| earliest relevant work | yes | Down–Koole–Lewis 2011 (abstract; full text 403); Atar–Giat–Shimkin 2010 (metadata) | DKL: cµ rule fails with abandonment; cµ/θ index (AGS) competes at large queues |
| strongest current work | yes | Zayas-Cabán–Cochran 2023 (full text, 2026-10-03) | static-priority conditions (Thm 4.5, 4.6); monotonicity left as a conjecture |
| papers citing the strongest work | yes | Semantic Scholar citations API (2 citing works, abstracts/metadata); OpenAlex count 1 | applications only (ED flow 2026, EV charging 2025); nothing on the conjecture |
| exact equations / distinctive numbers | partial | searches for "switching curve" + abandonment + single server / tandem | led to Larrañaga–Ayesta–Verloop 2013 (below) |
| equivalent formulations / older terminology | yes | "multi-class abandonment queue", "competing queues with abandonment", "cµ/θ rule" | p = 0 case is the two-class single-server abandonment queue ("SM1" of LAV 2013) |
| recent preprints (last 24 months) | yes | arXiv abstracts: 2601.15636, 2606.26544, 2511.08523 (Ayhan, Andradóttir, Down, Wu) | all throughput / rate-control problems; none addresses this conjecture |
| theses / dissertations | partial | Blok 2016 (Leiden thesis, title only); Salch 2013 (title only) | not read; could contain p = 0 policy pictures |
| code and data repositories | yes (web) | no code for this model found | – |
| author pages / errata | partial | Koole publication page (DKL link is to Springer); no erratum for ZC&C found on cambridge.org | – |
| negative results that could rule out the idea | **yes** | **Larrañaga, Ayesta & Verloop 2013, Perf. Eval. 70(10) (full text, Sections 1–3.3)** | **For p = 0 the conjecture is already contradicted in print**: their Proposition 1 (fluid, proved) gives a switching curve *decreasing* in n1 with class 1 served below it, and Section 3.3/Fig. 3 report the same shape for the stochastic SM1 model by value iteration. ZC&C cite this paper as [30]. |
| source that poses the question verbatim | yes | ZC&C Section 5.1 (quoted in §1) | – |
| competition (date checked) | yes, 2026-10-03 | no AI-assisted or recent work on this conjecture found; niche | low competition |
| "assume it is already solved" | partial | LAV 2013 read; DKL 2011 and Blok 2016 thesis not accessible / not read | p = 0: literature identification (numerical evidence, fluid proof). p > 0: no source found |

**Openness label:** `PARTIAL_PRIOR_ART`. For p = 0 (a case the conjecture as worded includes), non-monotone optimal
policies of exactly this kind were published in 2013 (floating-point value iteration, plus a proved fluid analogue).
For the genuinely tandem case p > 0 no published counterexample or proof was found (searched as above; DKL full text
and Blok's thesis not read, and they concern p = 0 only).

**Mechanism (from LAV 2013, not ours).** With effective costs c̃c = hc + βcKc, the cµ index c̃cµc governs small
queues and the cµ/θ index c̃cµc/βc governs large ones; when the two orderings disagree the preferred station changes
as the state grows, which yields a switching curve of the "wrong" orientation. The pilot sweep found strict
violations in 26 of 300 random parameter sets (floating point, L = 40), including p = 0 and p > 0 cases.

## 3. Feasibility pilot and results (exploratory; certified parts marked)

* **A1 float policy iteration** (`work/A1_float_policy_iteration/mdp.py`): uniformisation-free continuous-time policy
  iteration on {0..L}², two boundary rules (block; smoothed-rate truncation). Reproduces the static priorities of
  Theorems 4.5/4.6 (condition 2) instantly (F01).
* **Pilot sweep** (`work/A3_sweep/pilot_sweep.py`, seed 1, 300 log-uniform draws, ~20 s): 26/300 with strict
  violations. Rational-grid search (`grid_search.py`, 2 × 1,500 draws): ~7% hits, all p values, both halves, both
  criteria.
* **A2 exact certification** (`work/A2_exact_certification/`): exact rational policy iteration (python-flint) on
  L = 14, 20, 30; 39 certificates at L = 14 checked by `verification/verify_certificates.py` (substitution only,
  stdlib) — 8,775 states, 40 strict violations, 9/9 negative controls rejected.
* **A4 exact truncation bound** (`verification/truncation_bound.py`): for discounted criteria, a coupling with an
  M/M/∞ process bounds |v − v_L|; 24 of 27 discounted claims are lifted to the infinite-state model (all p > 0 cases;
  C6 at p = 0; not C5, D2).
* **A3 paper's own design** (`paper_design_sweep.py`, 6,400 instances, ~30 CPU-min): 23.5% have a strict violation
  (float; 205/205 stored hits persist at L = 80) (F05).
* Total compute this run: about 60 CPU-minutes on one or two cores.

**Outcome.** The conjecture is false as stated, for both criteria and for p ∈ {0, 1/4, 1/2, 1}, on truncated
chains (exact) and — for the discounted criteria and p > 0 — on the infinite-state model, conditional on the coupling
lemma. For p = 0 this was already known in substance (LAV 2013, F02). Findings F01–F05.

## 4. Scores (0–5, each with one evidence sentence)

| criterion | score | evidence |
|---|---|---|
| Novelty opportunity | 2 | p = 0 is prior art (LAV 2013, cited by the conjecture's authors); p > 0 counterexamples are not in any source found, but they follow the same known mechanism (§2). |
| Significance / impact if correct | 3 | Disproves a conjecture printed in ZC&C 2023 Section 5.1 (pp. 839–840), but the statement is informal ("one might conjecture") and its p = 0 case was already contradicted in print, so it is scored below the nominal 5. |
| Agent comparative advantage | 4 | The authors never solved the MDP; exact PI + substitution checks found and certified 40 violations in minutes. |
| Verification strength | 4 | Exact rational certificates with an independent substitution checker and negative controls; the infinite-state lift for discounting rests on a short coupling lemma not yet reviewed. |
| Compute feasibility | 5 | Everything ran on one or two cores in about an hour. |
| Data accessibility | 5 | Synthetic model; the paper is open access (CC-BY). |
| Time to first falsifiable result | 5 | First violation found in the 20-second pilot. |
| Path to minimum publishable unit | 2 | A short correction note is conceivable, but with p = 0 prior art and the known cµ vs cµ/θ mechanism, the stand-alone value is small. |
| Prior-art saturation risk (5 = low) | 3 | Niche; the p = 0 literature (DKL 2011, LAV 2013, Blok 2016 thesis) is not fully read, and DKL full text was inaccessible. |
| Venue fit | 2 | PEIS / OR Letters accept short notes, but a note that mainly says "one might conjecture X; X is false, as LAV 2013 suggested at p = 0" is a weak fit. |
| Reproducibility | 5 | `verify_certificates.py` reproduces all claims from committed certificates in ~10 s. |
| Human-expert dependency (5 = low) | 4 | Reviewable from the definitions; an expert should confirm the model reading and the coupling lemma. |

Lead class (§5.1): published conjecture with exact small-case checks. Gates for track P: comparative advantage 4 ≥ 3,
verification 4 ≥ 3: pass. EV per run: P(correct and novel) moderate (the counterexamples are very likely correct;
novelty only for p > 0), value low-to-moderate (significance 3, venue 2), P(terminal) moderate, remaining runs ~2–3
(red team, average-cost argument, write-up) → low EV, below the lane's typical GO projects.

## 5. Decision

Gates: safety pass (pure mathematics); data ethics n/a; IP/employment n/a (track P); licenses pass (CC-BY source,
our own code).

High-ceiling test (§5.1): fails (significance 3).

**Decision: PARK** (after the red-team pass already scheduled by the orchestrator). Reason: the question is
answered — the conjecture is false (certified on truncated chains for both criteria; lifted to the infinite model for
discounting, p > 0) — and what remains (average-cost lift, an explanation of the C3/C4 shape, a short note) has low
expected value because the p = 0 case and the mechanism were already in LAV 2013. Re-open as GO only if (a) the red
team confirms the model reading and the coupling lemma, and (b) the owner wants a short correction note to PEIS; or
if the Ayhan (2022) open-problem text turns out to ask a question this machinery can answer.

Kill criteria that would end the parked project: the red team finds a model-reading error that removes the p > 0
violations (K4), or a source with p > 0 counterexamples appears (K3, → rediscovery).
