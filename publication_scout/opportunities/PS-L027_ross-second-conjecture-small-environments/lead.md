# PS-L027 lead record

Source: `publication_scout/raw_leads.json` (lead_id PS-L027, scout S2-07, tier A, from scout_stochastic_manufacturing.jsonl).

Title: Ross's second queueing conjecture after the 2026 finite-state counterexamples: minimal counterexamples and the
two-state (or small-state) environment case. Question (lead record, verbatim): "Leskela's formulation: for a stable
single-server queue with Cox arrivals of rate lambda(c t) driven by a stationary ergodic rate process, does c1 <= c2
imply w(c1) >= w(c2) (faster environment => smaller mean stationary workload)? Shmalo (Sept 2026) disproved the
universal claim with exact-arithmetic 64- and 128-state Markov environments. Open (per Shmalo): the minimum number of
environment states for a counterexample; an ordering characterization valid for all traffic levels; whether the
comparison holds beyond small traffic; Leskela's 'deterministic-image' Problem 2. Concretely: does the monotonicity
hold for every 2-state (or 3-state) Markov-modulated environment?"
Lead's minimal publishable improvement: "(a) A proof that the monotonicity holds for all 2-state Markov environments
... or (b) a much smaller certified counterexample (e.g., 3-6 states) with exact rational certificates."
Lead's reasons to reject quickly: "Direct and very recent competition; a 2-state positive result might already
follow from known convex-ordering results (not checked)." — **confirmed this run**: (a) is already in the literature
(F02); competition is an AI pipeline (F01).

## Comparative advantage (§5)
Levers 1 and 3: a counterexample is a finite object (rational generator, rational intensities, two speeds) whose
light-traffic certificate is a single exact/ball-arithmetic computation, and the search over generators is cheap
numerics; a lower bound on the number of states for second-order reversals reduces (F06) to a finite-dimensional
inequality about covariance functions of n-state chains, which can be attacked with symbolic algebra and interval
arithmetic. The field (a handful of authors since 1978) has not done this computation; the only recent actor is
itself an AI pipeline, which reduces the advantage to speed and to the lower-bound side, which that paper did not
attempt.
