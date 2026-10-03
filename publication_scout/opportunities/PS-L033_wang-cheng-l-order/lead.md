# PS-L033 lead record

Source lead: `publication_scout/raw_leads.json`, entry `lead_id: PS-L033` (scout S3, file `scout_reliability_combopt.jsonl`,
accessed 2026-09-27, initial status OPENNESS_UNCONFIRMED, scout promise 2).

**Question (as frozen on 2026-10-03 from the full text, see `deep_dive.md` §1).** Wang & Cheng (Comm. Statist. Theory
Methods 51(19):6741-6759, online 2021-01-06, doi:10.1080/03610926.2020.1866205) define the l-order on sorted hazard-rate
vectors and conjecture (their eq. (2)) that for parallel systems of independent exponential components
`(lam_1..lam_n) >=_l (mu_1..mu_n)  =>  T(lam) >=_lr T(mu)`. They prove it for n <= 5 (Theorem 2.1) and state that
"computer simulations show that the conjecture should hold for n <= 10" (p.3); p.7: "The conjecture for general n
components remains open".

**What the lead record got right / wrong.** Right: source, n <= 5, open. New since the lead: the author-posted full
text (columbia.edu/~bc2159/LR5.pdf) was found and read, so the definition is pinned; the authors already report
(unpublished, undescribed) simulations up to n = 10, which lowers the prior that a counterexample exists for n <= 10.

## Comparative-advantage paragraph (§5)

Classes 1, 3 and 4 apply. (1) A counterexample is expensive to find but cheap to check: for integer rates the lr
condition is the nonnegativity on (0,1) of one integer polynomial (the Wronskian in u = e^{-t}), decided exactly by
Sturm/real-root counting, so a candidate is certified in seconds. (3)/(4) The published verification stops at n = 5
(proof) with an undocumented "simulation" claim for n <= 10; an agent can (a) reduce the conjecture to an exactly
equivalent infinitesimal statement (for every sorted lam, every basic l-vector v, t -> d/dv log f_lam(t) is
nonincreasing) in which the worst basic l-vector is found by an exact greedy rule, and run adversarial optimisation
on it for n = 6..12, which is far stronger than random pair sampling; (b) the same reduction suggests a
computer-assisted proof route for n = 6 (finitely many direction types; the paper's own proof is case-based Lemma
work that an agent could mechanise with interval arithmetic). The weak point: if the conjecture is true (as the
authors' simulations and our pilot suggest), a computational attack gives only evidence; a proof for all n needs an
idea, and a proof for n = 6 alone is a thin note.
